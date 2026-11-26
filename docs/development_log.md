# Geliştirme günlüğü

- 26.11.2026: İki resmî FAA PDF'si indirildi ve 228 fiziksel sayfa incelendi.
- 26.11.2026: Sayfa bazlı parçalama ve E5/Chroma retrieval oluşturuldu; 225 sayfa ve 470 chunk indekslendi. İlk denemedeki token sınırı ve üstbilgi ayıklama hataları düzeltilip indeks yeniden oluşturuldu; önceki denemeler korundu.
- 26.11.2026: Baseline ve RAG üretim modları, Ollama adaptörü, kaynak kimliği denetimi ve CLI eklendi. İlk CLI denemesinde sonuç nesnesindeki zorunlu alan hatası düzeltildi. Otomatik testler ve gerçek model sorguları ayrı çalıştırıldı.
- 26.11.2026: JSON Schema ile isteğe bağlı structured üretim ve şema/kimlik kontrolleri eklendi. İlk Pydantic hata raporlama kodunda yanlış anahtar kullanıldığı otomatik testle saptandı; düzeltildi. Bu sırada ilk B baseline denemesinin ham cevabı doğrulama hatasından önce kaydedilemedi; hata kaydı korundu ve aynı koşul yeniden denendi. İlk deney dosyası değişmedi.
