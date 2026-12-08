# AI Persona: Yazılı İletişim Biçimi İçin Yapay Zekâ Destekli Geri Bildirim

## Özet
AI Persona, kullanıcının kendi yazdığı metni inceleyip iletişim biçimi hakkında Türkçe, kanıta dayalı ve ihtiyatlı geri bildirim sunan bir web uygulamasıdır. Kişilik testi veya psikolojik değerlendirme değildir.

## 1. Problem tanımı
İnsanlar mesaj, e-posta veya paragraf yazarken karşı tarafın metni nasıl okuyacağını her zaman fark edemez. Fazla temkinli, fazla dolaylı veya soru içermeyen bir anlatım yanlış anlaşılabilir. Genel amaçlı sohbet araçlarına sormak ise iki risk taşır: yanıtın biçimi her seferinde değişir ve araç kişi hakkında dayanaksız yargılar üretebilir. Bu proje, yalnızca metinde görülen ipuçlarına bağlı kalan, tutarlı biçimde sunulan bir geri bildirim aracı hedefler.

## 2. Hedef kitle
- Yazılı iletişimini geliştirmek isteyen üniversite öğrencileri
- Staj ve iş başvurusu metni yazanlar
- Ekip içi yazışmalarının tonunu gözden geçirmek isteyenler

Uygulama işe alım, not verme veya başkalarını değerlendirme amacıyla kullanılmak üzere tasarlanmamıştır.

## 3. Çözüm mimarisi
```text
Tarayıcı (HTML/CSS/JS)
      │  POST /api/analyze  (metin)
      ▼
Flask (app.py): girdi doğrulama, hız sınırı
      │
      ├── anahtar yok ──► demo_analysis.py (sözcük sayımı)
      └── anahtar var ──► gemini_service.py ──► Google Gemini API
                                   │
                                   ▼
                      schemas.py: JSON doğrulama, alıntı kontrolü
                                   │
                                   ▼
                      Rapor kartları ve grafikler
```

Temel tasarım kararları:
- **Anahtar sunucuda:** Tarayıcı Gemini'ye doğrudan bağlanmaz.
- **Yapılandırılmış çıktı:** Model belirlenen JSON şemasına göre yanıt verir; sunucu yanıtı yeniden doğrular.
- **Kanıt kontrolü:** Metinde geçmeyen alıntılar rapordan çıkarılır.
- **Veritabanı yok:** Kullanıcı metni saklanmadığı için veritabanına gerek duyulmamıştır.
- **Demo modu ayrımı:** Yapay zekâ kullanılmayan sonuç açıkça etiketlenir.

## 4. Güvenlik ve etik
Kullanıcı metni güvenilmeyen veri sayılır ve talimatlardan ayrı gönderilir. Bu, prompt injection riskini azaltır ama tamamen ortadan kaldırmaz. Sistem talimatı klinik teşhisi ve hassas özellik tahminini yasaklar; modelin buna her durumda uyacağı garanti edilemez. Canlı modda metin Google'a gönderilir ve Google'ın veri koşulları geçerlidir.

## 5. Kazanımlar
Bu projede çalışılan konular:
- Flask ile REST uç noktası tasarımı
- Üretken yapay zekâ API entegrasyonu ve yapılandırılmış çıktı
- Sistem talimatı tasarımı
- Girdi ve çıktı doğrulama, hata yönetimi
- Otomatik test yazımı ve duyarlı arayüz tasarımı
- Yapay zekâ destekli geliştirme sürecini faz faz planlama

## 6. Sınırlılıklar
- Tek bir metin, kişinin genel iletişim biçimini temsil etmez.
- Model hatalı veya aşırı yorum yapabilir.
- Demo modu bağlamı ve ironiyi anlayamaz.
- Göstergeler bilimsel olarak doğrulanmış ölçümler değildir.

## 7. Gelecek çalışmalar
İki metni karşılaştırma, raporu PDF olarak indirme ve farklı yazı türlerine (e-posta, başvuru mektubu) göre öneriler.
