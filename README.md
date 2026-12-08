# PERSONA AI — İletişim Biçimi Analiz Asistanı

## Proje künyesi
| Alan | Bilgi |
|---|---|
| Projenin adı | AI Persona |
| Konusu ve amacı | Kullanıcıların yazdıkları metinleri analiz ederek yazılı iletişim biçimleri hakkında geri bildirim sunan AI destekli web uygulaması |
| Temel teknolojiler | Python 3.13, Flask 3.1.3, Google Gemini API (google-genai 3.8.0), Pydantic 2.14.4, HTML, CSS, JavaScript |
| Canlı demo URL | _(yayına alınınca eklenecek)_ |
| GitHub kaynak kod | _(depo açılınca eklenecek)_ |
| Öğrenci | M. Miraç Gündüz |
| Dersin adı ve kodu | _(eklenecek)_ |
| Danışman | Öğr. Gör. Celal DEMİR |

Belgeler: [Proje makalesi](PROJE_MAKALESI.md) · [Yol haritası](docs/yol-haritasi/README.md) · [Gemini kurulumu](GEMINI_KURULUM.md) · [Yayına alma](docs/YAYINA_ALMA.md)

PERSONA AI, kullanıcının paylaştığı yazılı metindeki gözlemlenebilir iletişim ve ifade ipuçlarını analiz eden bir web uygulaması prototipidir.

> Önemli: Uygulama kişilik teşhisi, psikolojik değerlendirme veya bilimsel kişilik puanı üretmez. Metin analizi kişinin tamamını temsil etmez.

## Özellikler
- Google Gemini ile Türkçe, yapılandırılmış (JSON) analiz
- Sekiz bölümlük rapor: genel değerlendirme, iletişim tarzı, dil sinyalleri, gözlemler, güçlü yönler, öneriler, sınırlılıklar, güven düzeyi
- Veriden dinamik çizilen radar grafiği ve gösterge çubukları
- Metinde geçmeyen alıntıların sunucuda elenmesi
- Yüklenme ekranı, iptal, anlaşılır hata bildirimleri, "Yeni analiz" butonu
- API anahtarı yoksa açıkça işaretlenen yerel demo analizi
- Mobil uyumlu arayüz, 40–5000 karakter girdi sınırı

## Kurulum
Python 3.10+ gereklidir.

```bash
python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
python app.py
```
Tarayıcıdan `http://127.0.0.1:5000` adresini aç. Anahtar tanımlamazsan uygulama demo modunda çalışır; demo modu yapay zekâ değildir.

Gerçek analiz için: [GEMINI_KURULUM.md](GEMINI_KURULUM.md)

## Ortam değişkenleri
| Değişken | Zorunlu | Açıklama |
|---|---|---|
| `GEMINI_API_KEY` | Canlı analiz için | Boşsa demo modu |
| `GEMINI_MODEL` | Anahtar varsa | Örn. `gemini-4-hydrogen` |
| `GEMINI_TIMEOUT_SECONDS` | Hayır | 10–120, varsayılan 45 |
| `RATE_LIMIT_PER_MINUTE` | Hayır | IP başına canlı istek, varsayılan 10 |
| `FLASK_DEBUG` | Hayır | Yalnızca geliştirirken `1` |

## API
- `GET /api/status` → `{"mode": "demo" | "gemini" | "misconfigured", "model": ...}`
- `POST /api/analyze` → gövde: `{"text": "...", "demo": false}`. Hata yanıtı: `{"error": "...", "code": "..."}`

## Dosya yapısı
```text
PersonaAI/
├── app.py              # Flask yolları, girdi doğrulama, hata yönetimi
├── gemini_service.py   # Gemini çağrısı ve sistem talimatı
├── schemas.py          # JSON şeması ve yanıt doğrulama
├── demo_analysis.py    # Anahtarsız yerel demo
├── check_gemini.py     # Canlı bağlantı kontrolü
├── templates/index.html
├── static/ (app.js, style.css)
├── tests/
├── docs/               # Yol haritası ve yayına alma rehberi
├── .cursor/rules/      # AI asistanı kuralları
└── PROJE_MAKALESI.md
```

## Testler
```bash
pip install -r requirements-dev.txt
python -m pytest
```
Testler gerçek Gemini'ye istek göndermez ve anahtar gerektirmez.

## Kullanılan teknolojiler
- Python + Flask: backend ve API
- google-genai (Gemini Interactions API): yapay zekâ analizi
- Pydantic: JSON doğrulama
- HTML, CSS, JavaScript: arayüz

## Güvenlik ve etik ilkeler
- API anahtarı yalnızca sunucuda tutulur; `.env` Git'e eklenmez.
- Uygulama metinleri diske veya veritabanına yazmaz, loglara metin koymaz. Gemini çağrısı `store=False` ile yapılır.
- Canlı modda metin Google'a gönderilir; Google'ın veri koşulları ayrıca geçerlidir.
- Kullanıcı metni güvenilmeyen veri olarak JSON içinde gönderilir; modele araç verilmez, çıktı doğrulanır. Bu, prompt injection riskini azaltır ama sıfırlamaz.
- Başkalarına ait özel yazışmalar izinsiz yüklenmemelidir.
- İnternete açmadan önce: üretim WSGI sunucusu (ör. waitress, gunicorn), HTTPS, kimlik doğrulama ve kalıcı hız sınırı gerekir.

## Geliştirme yol haritası
1. Analiz geçmişi için açık rızalı kullanıcı hesabı
2. Birden fazla metni zaman içinde karşılaştırma
3. Kullanıcıya özel iletişim hedefleri ve pratik egzersizler
4. Kaynak ve yöntem açıklaması bulunan analiz raporu
5. PDF rapor çıktısı ve sunum modu

## Üniversite sunumu için özet
**Problem:** İnsanlar yazılı iletişim biçimlerindeki alışkanlıkları fark etmekte zorlanabilir.

**Çözüm:** PERSONA AI, kullanıcının kendi seçtiği metinlerdeki ifade sinyallerini anlaşılır bir rapora dönüştürür.

**Özgün değer:** Kişiyi sabit bir kişilik etiketine yerleştirmek yerine, gözlemlenebilir yazılı iletişim özelliklerine ve geliştirilebilir becerilere odaklanır.
