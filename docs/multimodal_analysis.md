# Çok modlu PDF hazırlığı

FAA AC 120-92D fiziksel 116 ve 117. sayfalar yerel PyMuPDF ile PNG olarak çıkarıldı. Görsel incelemede 116 (basılı E-2), Figure E-1 Accountable Executive Decision Process; 117 (E-3), Figure E-2 Verifying the Accountable Executive akış diyagramıdır. Metin çıkarımında sırasıyla 96 ve 93 karakter bulundu; diyagram içindeki bilgi yalnız metin çıkarımına güvenilerek tam elde edilemez. Sayfa görüntüleri ve PDF dosyasının SHA-256 ilişkisi [metadata.json](pdf_visuals/metadata.json) içindedir.

`src/pdf_visuals.py` seçilmiş sayfaları kaynak dosyasını değiştirmeden yerel PNG'ye çevirir; dosya ve görsel hash'i, fiziksel/basılı sayfa, resim ve çizim sayısını saklar. [candidates.json](pdf_visuals/candidates.json) iki PDF'de otomatik tespit edilen 61 potansiyel sayfayı listeler. Figure/Table başlıkları, resim nesneleri veya içerikler sayfası yanlış pozitif içerebilir; şekil, grafik, tablo ve diyagram türü için bu adaylar henüz doğrulanmamıştır. İki seçilmiş sayfanın türü yerel görsel incelemeyle belirlendi.

PNG'ler herhangi bir multimodal modele otomatik gönderilmedi; görsel model analizi, OCR ve doğruluk değerlendirmesi yapılmadı. Gelecekte kullanıcı yalnız uygun ücretsiz ve izinli yöntemle, verilerin paylaşım koşullarını değerlendirerek manuel analiz yapabilir.
