# Değişiklik Özeti, Test Sonuçları ve Sınırlılıklar

## Yapılanlar
- OpenAI ve `requests` kaldırıldı; `google-genai` (Interactions API, `store=False`) eklendi.
- AI, şema ve demo kodu ayrı modüllere taşındı.
- Rapor sekiz bölüme çıkarıldı; radar grafiği, yüklenme ekranı, iptal ve yeni analiz butonu eklendi.
- Girdi doğrulama, zaman aşımı, hız sınırı ve güvenlik başlıkları eklendi.
- Mevcut koyu tema ve mor/turkuaz palet korundu.

## Eski kodda düzeltilen hatalar
- Yapay zekâ hatası sessizce yutulup demo sonucu gösteriliyordu.
- Demo skorlarında hiç ipucu olmayan sinyal 45/100 görünüyordu.
- "İyi" gibi büyük İ ile başlayan sözcükler tanınmıyordu.
- JSON nesnesi olmayan veya `text` alanı metin olmayan istekler sunucuyu çökertiyordu.
- `debug=True` her zaman açıktı.
- Dar telefonlarda alttaki üç kutu sıkışıyordu.

## Test sonuçları (8 Aralık 2026, Python 3.13, Linux)
| Kontrol | Sonuç |
|---|---|
| Python derleme ve `node --check` | Geçti |
| `pytest` (temiz sanal ortamda) | 37/37 geçti |
| Anahtarsız demo modu | Geçti |
| Hatalı girdiler (boş, kısa, uzun, yanlış tür, bozuk JSON, büyük gövde) | Geçti |
| Gemini SDK isteği ve hata kodları (**yerel sahte sunucu**) | Geçti |
| Tarayıcı: 1280, 390, 320 px genişlik (Chromium) | Yatay taşma yok |
| Tarayıcı: yüklenme, hata, demoya geçiş, iptal, yeni analiz | Geçti (Gemini çağrısı taklit edildi) |

## Test EDİLMEYENLER
- **Canlı Gemini bağlantısı test edilmedi** (gerçek API anahtarı yok). `python check_gemini.py` ile doğrula.
- Gerçek model çıktısının kalitesi ve sistem talimatına (teşhis koymama, prompt injection direnci) uyumu.
- Windows, macOS, Safari ve gerçek telefon. Test ortamında Google Fonts yüklenemedi; ekran yedek yazı tipiyle denendi.

## Bilinen sınırlılıklar
- Model yine de hatalı veya aşırı yorum üretebilir; şema doğrulaması anlam doğruluğunu denetlemez.
- Alıntı kontrolü yalnızca alıntının metinde geçtiğini doğrular, yorumu desteklediğini değil.
- Hız sınırı bellektedir; yeniden başlatınca sıfırlanır ve çok süreçli sunucuda paylaşılmaz.
- Demo modu basit sözcük sayımıdır.
- Uygulamada kullanıcı hesabı yoktur; internete bu haliyle açılmamalıdır.
