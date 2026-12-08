import logging
import os
import time
from collections import defaultdict, deque
from threading import Lock

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import HTTPException
from werkzeug.middleware.proxy_fix import ProxyFix

from demo_analysis import demo_analysis
from gemini_service import GeminiError, analyze_with_gemini
from schemas import to_response

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

MIN_CHARS = 40
MAX_CHARS = 5000

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024
# Barındırma vekilinin arkasında hız sınırının gerçek istemci IP'sini görmesi için.
if os.getenv("TRUST_PROXY") == "1":
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1)


def _number(name, default, low, high):
    try:
        value = float(os.getenv(name, default))
    except ValueError:
        return default
    return value if low <= value <= high else default


def settings():
    """Ayarlar her istekte ortam değişkenlerinden okunur."""
    key = os.getenv("GEMINI_API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL", "").strip()
    mode = "demo" if not key else "gemini" if model else "misconfigured"
    return {
        "key": key,
        "model": model,
        "mode": mode,
        "timeout": _number("GEMINI_TIMEOUT_SECONDS", 45, 10, 120),
        "rate_limit": int(_number("RATE_LIMIT_PER_MINUTE", 10, 1, 1000)),
    }


# Tek süreçli kullanım için bellek içi hız sınırı (API kotasını korur).
_hits = defaultdict(deque)
_hits_lock = Lock()


def rate_limited(client_id, limit):
    now = time.monotonic()
    with _hits_lock:
        hits = _hits[client_id]
        while hits and now - hits[0] > 60:
            hits.popleft()
        if len(hits) >= limit:
            return True
        hits.append(now)
        return False


def fail(message, status, code):
    return jsonify({"error": message, "code": code}), status


@app.get("/")
def home():
    config = settings()
    return render_template("index.html", mode=config["mode"], min_chars=MIN_CHARS,
                           max_chars=MAX_CHARS, timeout=int(config["timeout"]))


@app.get("/api/status")
def status():
    config = settings()
    return jsonify({"mode": config["mode"], "model": config["model"] if config["mode"] == "gemini" else None})


@app.post("/api/analyze")
def analyze():
    # Yalnızca application/json kabul edilir; başka sitelerden basit form gönderimini engeller.
    if not request.is_json:
        return fail("İstek JSON biçiminde olmalı.", 415, "invalid_input")
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("text"), str):
        return fail("Geçersiz istek: 'text' alanı metin olmalı.", 400, "invalid_input")

    # Tarayıcı satır sonlarını tek karakter sayar; sunucu da aynı şekilde saymalı.
    text = data["text"].replace("\r\n", "\n").replace("\x00", "").strip()
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        return fail("Metin geçersiz karakterler içeriyor.", 400, "invalid_input")
    if len(text) < MIN_CHARS:
        return fail(f"Daha anlamlı bir değerlendirme için en az {MIN_CHARS} karakterlik bir metin gir.", 400, "too_short")
    if len(text) > MAX_CHARS:
        return fail(f"Metin en fazla {MAX_CHARS} karakter olabilir.", 400, "too_long")

    config = settings()
    # Demo yalnızca anahtar yoksa veya kullanıcı açıkça isterse kullanılır.
    if data.get("demo") is True or config["mode"] == "demo":
        return jsonify(to_response(demo_analysis(text), text, "demo"))
    if config["mode"] == "misconfigured":
        return fail("GEMINI_MODEL ayarlanmamış. Sunucu ayarlarını tamamla.", 503, "config")
    if rate_limited(request.remote_addr, config["rate_limit"]):
        return fail("Çok sık istek gönderdin. Bir dakika sonra tekrar dene.", 429, "rate_limit")

    try:
        analysis = analyze_with_gemini(text, api_key=config["key"], model=config["model"],
                                       timeout=config["timeout"])
    except GeminiError as error:
        return fail(error.message, error.status, error.code)
    return jsonify(to_response(analysis, text, "gemini"))


@app.errorhandler(HTTPException)
def http_error(error):
    if not request.path.startswith("/api/"):
        return error
    messages = {404: "Adres bulunamadı.", 405: "Bu istek yöntemi desteklenmiyor.", 413: "İstek çok büyük."}
    return fail(messages.get(error.code, "İstek işlenemedi."), error.code, "http")


@app.errorhandler(Exception)
def unexpected_error(error):
    app.logger.error("Beklenmeyen hata: %s", type(error).__name__)
    return fail("Beklenmeyen bir hata oluştu.", 500, "internal")


@app.after_request
def security_headers(response):
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; style-src 'self' https://fonts.googleapis.com; "
        "font-src https://fonts.gstatic.com; object-src 'none'; base-uri 'none'; frame-ancestors 'none'"
    )
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    if request.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")
