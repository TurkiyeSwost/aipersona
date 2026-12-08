"""Gerçek anahtarınla Gemini bağlantısını ve modeli doğrular: python check_gemini.py"""

import sys

from app import settings
from gemini_service import GeminiError, analyze_with_gemini

SAMPLE = ("Bir konuda karar vermeden önce farklı ihtimalleri düşünmeyi severim. "
          "Bazen düşüncelerimi doğrudan söylemekte zorlanıyorum. Sen ne dersin?")


def main():
    config = settings()
    if config["mode"] != "gemini":
        print("HATA: GEMINI_API_KEY ve GEMINI_MODEL ayarlanmalı (.env dosyası veya ortam değişkeni).")
        return 1
    print(f"Model deneniyor: {config['model']} (örnek metin gönderiliyor)")
    try:
        result = analyze_with_gemini(SAMPLE, api_key=config["key"], model=config["model"],
                                     timeout=config["timeout"])
    except GeminiError as error:
        print(f"BAŞARISIZ [{error.code}]: {error.message}")
        return 1
    print(f"BAŞARILI: yanıt şemaya uygun. Başlık: {result.headline}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
