# Gemini API Kurulum Rehberi

1. https://aistudio.google.com/apikey adresinde Google hesabınla bir API anahtarı oluştur.
2. Proje klasöründe `.env.example` dosyasını `.env` adıyla kopyala.
   - Windows: `copy .env.example .env`
   - macOS/Linux: `cp .env.example .env`
3. `.env` içini doldur:
   ```
   GEMINI_API_KEY=anahtarin
   GEMINI_MODEL=gemini-4-hydrogen
   ```
4. Bağlantıyı doğrula (gerçek bir istek gönderir, kotandan harcar):
   ```
   python check_gemini.py
   ```
5. `BAŞARILI` yazısını gördüysen `python app.py` ile başlat. Raporda **GEMINI ANALİZİ** etiketi görünür.

## Model seçimi
8 Aralık 2026'da resmî dokümantasyondan bakıldı:
- `gemini-4-hydrogen`: kararlı sürüm, yapılandırılmış çıktı destekli. https://aistudio.google.com/docs/models/gemini-4-hydrogen
- `gemini-3.8-flash`: alternatif. https://ai.google.dev/gemini-api/docs/deprecations

Model listesi sık değişir. Ücretsiz kota ve fiyatı kendi hesabında kontrol et: https://ai.google.dev/gemini-api/docs/pricing

## Sorun giderme
| Mesaj kodu | Olası neden |
|---|---|
| `auth` | Anahtar yanlış, iptal edilmiş veya yetkisiz |
| `model` | `GEMINI_MODEL` adı hatalı ya da model hesabına kapalı |
| `quota` | Kota doldu; bekle veya planını kontrol et |
| `timeout` | `GEMINI_TIMEOUT_SECONDS` değerini artır |
| `bad_request` | Model bu istek biçimini desteklemiyor; diğer modeli dene |
| `connection` | İnternet, güvenlik duvarı veya proxy |

`.env` dosyasını değiştirdikten sonra uygulamayı yeniden başlat. Sistemde aynı adlı ortam değişkeni tanımlıysa `.env` yerine o kullanılır.

## Güvenlik
- Anahtarı koda, HTML/JavaScript'e veya ekran görüntüsüne koyma.
- Yanlışlıkla GitHub'a yüklersen anahtarı hemen iptal edip yenisini oluştur.
- Ücretsiz katmanda Google gönderilen içeriği ürünlerini geliştirmek için kullanabilir; gerçek kişisel veri gönderme.
