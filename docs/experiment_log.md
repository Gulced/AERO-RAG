# Üretim deneyi — 26.11.2026

Yedi soru, baseline ve RAG; llama3.2:3b; temperature 0, seed 42, num_ctx 4096, num_predict 512, top_p 0.9. Cevaplar model çıktısından değiştirilmeden aktarılmıştır. Süreler ms; ilk RAG retrieval süresine embedding modelinin ilk yüklenmesi de dahildir. 512 üretilen tokena ulaşan sonuçlar kesilmiş olabilir. Bu sonuçlar kapsamlı değerlendirme değildir.

Model kaynak kimliği üretmediğinde bağlam kaynakları yine de aşağıda listelenir; bunlar modelin doğrulanmış atıfları değildir. Kimlik kontrolü anlamsal doğrulamayı sağlamaz.

## baseline — Havacılıkta Emniyet Yönetim Sistemi (SMS) nedir?

Üretim: 9952.0 ms; retrieval: 0.0 ms; toplam: 9952.0 ms; prompt/çıktı token: 88/512; atıf durumu: not_applicable; geçersiz kimlikler: [].

Havacılıkta Emniyet Yönetim Sistemi (SMS), havacılık sektöründe emniyeti ve güvenlikyi sağlamak için kullanılan bir yönetim sistemiidir. SMS, havacılık firmaları, havalimanları ve diğer havacılık tesisleri için bir framework sağlar ki bu framework, emniyeti ve güvenlikyi sağlamak için gereken bir dizi prosedür, politikalar ve kontrol mekanizmalarını içerir.

SMS, havacılık sektöründe emniyeti ve güvenlikyi sağlamak için aşağıdaki özelliklere sahiptir:

1. Risk management: SMS, risk managementpronisini içerir ki bu risk management, havacılık firmaları ve tesisleri için bir dizi prosedür ve politikayı içerir ki bu prosedür ve politikalar, havacılık firmaları ve tesisleri için emniyeti ve güvenlikyi sağlamak için gereken kontrol mekanizmalarını içerir.
2. Procedür ve politikalar: SMS, havacılık firmaları ve tesisleri için bir dizi prosedür ve politikayı içerir ki bu prosedür ve politikalar, havacılık firmaları ve tesisleri için emniyeti ve güvenlikyi sağlamak için gereken kontrol mekanizmalarını içerir.
3. Kontrol mekanizmaları: SMS, havacılık firmaları ve tesisleri için bir dizi kontrol mekanizmasını içerir ki bu kontrol mekanizmaları, havacılık firmaları ve tesisleri için emniyeti ve güvenlikyi sağlamak için gereken prosedür ve politikaları içerir.
4. Denetim ve izleme: SMS, havacılık firmaları ve tesisleri için bir dizi denetim ve izleme prosedürünü içerir ki bu denetim ve izleme prosedürleri, havacılık firmaları ve tesisleri için emniyeti ve güvenlikyi sağlamak için gereken kontrol mekanizmalarını içerir.

SMS, havacılık sektöründe emniyeti ve güvenlikyi sağlamak için aşağıdaki avantajlara sahiptir:

1. Emniyeti ve güvenlikyi daha iyi bir şekilde kontrolmek için bir framework sağlar.
2. Havacılık firmaları ve tesisleri için emniyeti ve güvenlikyi sağlamak için gereken prosedür ve politikaları içerir.
3. Havacılık firmaları ve tesisleri için emniyeti ve güvenlikyi sağlamak için gereken kontrol mekanizmalarını içerir.
4

## rag — Havacılıkta Emniyet Yönetim Sistemi (SMS) nedir?

Üretim: 5038.6 ms; retrieval: 4580.2 ms; toplam: 9619.0 ms; prompt/çıktı token: 949/231; atıf durumu: no_citations; geçersiz kimlikler: [].

Emniyet Yönetim Sistemi (SMS) havacılıkta bir formal, üst-yönetim altındaki, organizasyon-wide approach olarak safety risk managementini ve güvenlik risk kontrollerinin etkinliğini garanti eden, sistemli procedures, uygulamalar ve politika olarak tanımlanır. SMS, dört komponentten oluşur: güvenlik politikası, Güvenlik Risk Yönetimi (SRM), güvenlik garanti, ve güvenlik promotion.

Güvenilir kaynak being used:

* "Safety Management Systems for Aviation Service Providers" adlı belgedin sayfa 2-1'de
* "Safety Management Systems for Aviation Service Providers" adlı belgedin sayfa 2-1'de
* "Safety Management Systems for Aviation Service Providers" adlı belgedin sayfa 2-1'de

SMS, employees'in güvenlik sorumlulukları ile havacılık organizasyonunun güvenlik politikaları ve beklentileri, raporlama proceduresi ve risk kontrolleri ile ilgili bir solid anlayışa sahip olmalarını sağlamak için tasarlanmıştır. Bu nedenle, eğitim ve iletişim, güvenlik promotion'un ana alanlarıdır.

Gönderilen bağlam (atıf olarak doğrulanmış değildir):
- S1: Safety Management Systems for Aviation Service Providers; fiziksel PDF 7; basılı sayfa 2-1; chunk `c528948c80b04c7e6073f0731b8de0c50f7cf73ea07c55d61d4b895a5c1059ab`.
- S2: Safety Management Systems for Aviation Service Providers; fiziksel PDF 146; basılı sayfa I-2; chunk `42e208da87ad9ad5f855ff108601be8c54183213cef56522a9d96e8513a59790`.
- S3: Safety Management Systems for Aviation Service Providers; fiziksel PDF 7; basılı sayfa 2-1; chunk `8dffbaed4f5dabfdfa8cf64d0468c3d2391d34893c1006dc7c8dce55fb221de4`.

## baseline — SMS'in dört temel bileşeni nelerdir?

Üretim: 8056.6 ms; retrieval: 0.0 ms; toplam: 8056.7 ms; prompt/çıktı token: 81/381; atıf durumu: not_applicable; geçersiz kimlikler: [].

Havacılıkta SMS (Safety Management System) olarak bilinen bir sistem, havacılık sektörünün emniyeti için bir frameworkdir. SMS'nin dört temel bileşeni şunlardır:

1. **Hedef ve Girişim**: SMS'nin temelinde, havacılık sektörünün emniyeti için bir hedef ve bir girişim vardır. Bu hedef, havacılık sektörünün emniyeti için bir sistem oluşturmak ve uygulamakdır.

2. **Analiz ve Risk Yönetimi**: SMS, havacılık sektörünün emniyeti için bir analiz ve risk yönetimi sistemidir. Bu sistem, havacılık sektörünün emniyeti için riskler ve potansiyel sorunları analiz eder ve riskleri yönetir.

3. **Girişim ve Eylem**: SMS, havacılık sektörünün emniyeti için bir girişim ve eylem sistemidir. Bu sistem, havacılık sektörünün emniyeti için girişim ve eylemleri planlar, uygulayar ve izler.

4. **Dönüştürme ve Etki**: SMS, havacılık sektörünün emniyeti için bir dönüştürme ve etkileşim sistemidir. Bu sistem, havacılık sektörünün emniyeti için dönüştürme ve etkileşimleri sağlar ve havacılık sektörünün emniyeti için bir kültürü oluşturur.

Bu dört temel bileşen, havacılık sektörünün emniyeti için bir SMS oluşturmak ve uygulamak için temeldir.

## rag — SMS'in dört temel bileşeni nelerdir?

Üretim: 1302.8 ms; retrieval: 214.6 ms; toplam: 1517.7 ms; prompt/çıktı token: 859/33; atıf durumu: no_citations; geçersiz kimlikler: [].

SMS'in dört temel bileşeni:

1.  Safety Management System (SMS)
2.  Risk Management
3.  Communication
4.  Training

Gönderilen bağlam (atıf olarak doğrulanmış değildir):
- S1: Safety Management Systems for Aviation Service Providers; fiziksel PDF 7; basılı sayfa 2-1; chunk `8dffbaed4f5dabfdfa8cf64d0468c3d2391d34893c1006dc7c8dce55fb221de4`.
- S2: Safety Management Systems for Aviation Service Providers; fiziksel PDF 76; basılı sayfa 3-62; chunk `9b7dda498d46af78783115dd28094ea1e669580163ec9eb97b60f173020dcd1e`.
- S3: Safety Management Systems for Aviation Service Providers; fiziksel PDF 22; basılı sayfa 3-8; chunk `2dedbcf452960b174e91f5228975f225582381e1e8aa72a536ecd9e5d6fc4723`.

## baseline — Tehlike ve risk arasındaki fark nedir?

Üretim: 5970.1 ms; retrieval: 0.0 ms; toplam: 5970.1 ms; prompt/çıktı token: 80/299; atıf durumu: not_applicable; geçersiz kimlikler: [].

Tehlike ve risk arasındaki fark, genellikle risk management (risk yönetim) kavramı ile ilgilidir. Tehlike, bir durumun veya olayın potansiyel olarak zararlı veya olumsuz etkisini ifade eder. Tehlike, bir olayın veya durumun gerçekleşme olasılığı ve etkisinin potansiyel olarak nasıl beingeleneceği hakkında bilgi vermektedir.

Risk ise, bir tehlikeye karşı alınacak önlemler ve önlemlerin etkisinin potansiyel olarak nasıl beingeleneceği hakkında bilgi vermektedir. Risk, bir tehlikeye karşı alınacak önlemlerin potansiyel olarak nasıl beingeleneceği ve bir olayın veya durumun gerçekleşme olasılığı ile etkisinin potansiyel olarak nasıl beingeleneceği hakkında bilgi vermektedir.

Örneğin, bir havacılık uçuşu için bir tehlike olarak, bir uçuşta bir yangın olasılığı sayılabilir. Bu tehlikeye karşı, risk management kavramı ile riskin potansiyel olarak nasıl beingeleneceği hakkında bilgi verilebilir. Bu, yangın olasılığını azaltmak için önlemler alınmasını içerir.

Ayrıca, risk management kavramı, riskin potansiyel olarak nasıl beingeleneceği hakkında bilgi vermektedir. Bu, riskin potansiyel olarak nasıl beingeleneceği hakkında bilgi vermektedir.

## rag — Tehlike ve risk arasındaki fark nedir?

Üretim: 2952.9 ms; retrieval: 228.7 ms; toplam: 3181.7 ms; prompt/çıktı token: 1010/103; atıf durumu: no_citations; geçersiz kimlikler: [].

Tehlike ve risk arasındaki fark, riskin predicted severity ve likelihoodinin kombinasyonu olarak tanımlanan risk ile tehlike arasındaki farktır. Tehlike, bir hazardin veya tehlikeyi oluşturan bir koşunun foresee edilebilir bir incident veya uçağın kazası gâyabileceği koşunun oluşturduğu bir durumdır. Risk ise tehlikeyi oluşturan hazardin oluşturduğu riskin predicted severity ve likelihoodinin kombinasyonu olarak tanımlanır.

Gönderilen bağlam (atıf olarak doğrulanmış değildir):
- S1: Risk Management Handbook; fiziksel PDF 77; basılı sayfa tespit edilmedi; chunk `d84f16274b660ad916e8bad008051a7cc2002e473120c2f9aa7433356ebd6eb0`.
- S2: Safety Management Systems for Aviation Service Providers; fiziksel PDF 17; basılı sayfa 3-3; chunk `fd22d81634bc6d8cdb9ef09d7cf65897f488361f03a42a1e81f6899aad623b8d`.
- S3: Risk Management Handbook; fiziksel PDF 76; basılı sayfa tespit edilmedi; chunk `03867782833e4d387bd15a0faab76de9711c5acd0aca2ac3d67d8b4e92549a96`.

## baseline — Havacılıkta risk azaltma yöntemleri nelerdir?

Üretim: 10389.6 ms; retrieval: 0.0 ms; toplam: 10389.6 ms; prompt/çıktı token: 87/512; atıf durumu: not_applicable; geçersiz kimlikler: [].

Havacılıkta risk azaltma yöntemleri aşağıdaki gibi sıralanabilir:

1. **Saf Pilot Eğitimi**: Pilotlerin eğitimini ve deneyimlerini geliştirmek için programlar ve kurslar sunulmaktadır.
2. **Uçuş Yönetimi**: Uçuş planları, hava trafik kontrolü ve uçuş sırasında xảyyecek olası olayları önlemek için yöntemler geliştirilmiştir.
3. **Hava Trafik Kontrolü**: Hava trafik kontrolü, uçuşlar arasında ve uçuş sırasında olası olayları önlemek için yöntemler geliştirilmiştir.
4. **Uçuş Yönetimi Sistemleri (FMS)**: Uçuş planları, hava trafik kontrolü ve uçuş sırasında xảyyecek olası olayları önlemek için sistemler geliştirilmiştir.
5. **Sistem Geliştirme**: Uçuş sistemleri, havacılık emniyeti ve risk azaltma için geliştirilmiştir.
6. **Uçuş Emniyeti**: Uçuş emniyeti, uçuş sırasında xảyyecek olası olayları önlemek için yöntemler geliştirilmiştir.
7. **Hava Trafik Kontrolü Radar**: Hava trafik kontrolü radarları, uçuşlar arasında ve uçuş sırasında olası olayları önlemek için yöntemler geliştirilmiştir.
8. **Uçuş Yönetimi Sistemleri (ATC)**: Uçuş planları, hava trafik kontrolü ve uçuş sırasında xảyyecek olası olayları önlemek için sistemler geliştirilmiştir.
9. **Sistem Geliştirme**: Uçuş sistemleri, havacılık emniyeti ve risk azaltma için geliştirilmiştir.
10. **Uçuş Emniyeti**: Uçuş emniyeti, uçuş sırasında xảyyecek olası olayları önlemek için yöntemler geliştirilmiştir.
11. **Hava Trafik Kontrolü**: Hava trafik kontrolü, uçuşlar arasında ve uçuş sırasında olası olayları önlemek için yöntemler geliştirilmiştir.
12. **Uçuş Yönetimi**: Uçuş planları, hava trafik kontrolü ve uçuş sırasında xảyyecek olası olayları önlemek

## rag — Havacılıkta risk azaltma yöntemleri nelerdir?

Üretim: 8301.2 ms; retrieval: 120.5 ms; toplam: 8421.8 ms; prompt/çıktı token: 1008/371; atıf durumu: no_citations; geçersiz kimlikler: [].

Havacılıkta risk azaltma yöntemleri:

1. Risk management toollarını kullanmak, pilotların uçuşlarını daha keyifli ve stressli olmasını sağlar.
2. Pilotlar, risk management toollarını kullanmak için formal bir risk management kursu tamamladıktan sonra, sigorta ratesini azaltabilir.
3. Havacılık accident rateini azaltmak için, pilotlar, risk management toollarını kullanmak ve uçuş planlamasını ve eğitimini iyileştirmek için checklists ve scenarios kullanabilir.
4. Uçuş sırasında, pilotlar, illness, medication, stress, alcohol, fatigue, emotion (IMSAFE) checklistini kullanmak ve aeromedikal riski azaltmak için careful consideration göstermelidir.
5. Performans verilerine kullanarak, güvenlik marginları oluşturmak ve bazı riskleri mitigated edebilir.
6. Redundant sistemleri veya pilot workloadini azaltan aircraftları kullanmak, accident riskini azaltabilir.
7. Discrepancileri address etmek ve proper maintenance yapmak, aircraft reliabilityini artırmak ve riski azaltabilir.
8. Uçuş öncesi ve postuçuş inspectionsi, aircraft risklerini mitigated edebilir.
9. Uçuş için yeterli yakıt taşıyarak, low-fuel emergency veya forced landing riskini azaltabilir.
10. Uçuş için aircraft selectionini, aircraft performance, number of engines, known icing capability ve avionics veya automation availability gibi faktörleri dikkate almak, riski azaltabilir.
11. Pilotlar, risk mitigasyonuna karşı potansiyel maliyeti ve accident riskini karşılaştırmak should not depart if the same process reveals safe flight is not possible under the given conditions.

Gönderilen bağlam (atıf olarak doğrulanmış değildir):
- S1: Risk Management Handbook; fiziksel PDF 4; basılı sayfa ii; chunk `fa8098ea439084a0ac02fd4ed32d3ed7aa48a40208d5cadde01f97ccca631e6d`.
- S2: Risk Management Handbook; fiziksel PDF 39; basılı sayfa 5-1; chunk `a99fd46c6ea9f9ff8b850e7b091cbeef4518656a52c0faedb826c03bf0ff5cb1`.
- S3: Risk Management Handbook; fiziksel PDF 39; basılı sayfa 5-1; chunk `7fdfc37694dd5ac75f9503a30dc16b453cc217abb54bc7a83369069c3196ebb8`.

## baseline — İnsan faktörlerinin havacılık emniyetine etkisi nedir?

Üretim: 9818.1 ms; retrieval: 0.0 ms; toplam: 9818.1 ms; prompt/çıktı token: 88/512; atıf durumu: not_applicable; geçersiz kimlikler: [].

Havacılık emniyetinde insan faktörlerinin etkisi, emniyeti etkileyen birçok faktörden biridir. İşte bazı önemli insan faktörlerinin havacılık emniyetine etkileri:

1. **Uçuş Pilotları**: Uçuş pilotlarının yetenekleri, deneyimleri ve mental durumları, uçuş emniyetini büyük ölçüde etkiler. Pilotların hataları veya mental durumlarının olumsuz olması, uçuş emniyetini tehlikeye dökebilir.
2. **Havacılık Personeli**: Havacılık personelinin (havacılık kontrolörü, uçuş manageri, etc.) yetenekleri, deneyimleri ve mental durumları, uçuş emniyetini etkiler. Personelin hataları veya mental durumlarının olumsuz olması, uçuş emniyetini tehlikeye dökebilir.
3. **Uçuş Yolcuları**: Uçuş yolcularının davranışları ve mental durumları, uçuş emniyetini etkiler. Yolcuların panik behaviori veya uyuşukluk gibi mental durumlar, uçuş emniyetini tehlikeye dökebilir.
4. **Sistem ve Aparatlar**: Havacılık sistemleri ve aparatlara yapılan bakım, onarımı ve güncellemeleri, uçuş emniyetini etkiler. Sistemlerin hataları veya bakımın eksikliği, uçuş emniyetini tehlikeye dökebilir.
5. **İlgi ve Dikkat**: Uçuş pilotları ve personelin dikkatini dağıtmak, uçuş emniyetini tehlikeye dökebilir. Bu, uçuş sırasında telefon kullanmak, e-posta yazmak veya diğer distractions gibi things.
6. **Stres ve Hızlı Değişim**: Uçuş pilotları ve personelin stres durumları, uçuş emniyetini etkiler. Stres ve hızlı değişim, pilotların hatalarına ve personelin hatalarına neden olabilir.
7. **Mental Durum**: Uçuş pilotları ve personelin mental durumları, uçuş emniyetini etkiler. Pilotların veya personelin mental durumlarının olumsuz olması, uçuş emniyetini tehlikeye dökebilir.

Bu insan faktörlerinin etkileri

## rag — İnsan faktörlerinin havacılık emniyetine etkisi nedir?

Üretim: 10367.9 ms; retrieval: 113.6 ms; toplam: 10481.5 ms; prompt/çıktı token: 969/482; atıf durumu: no_citations; geçersiz kimlikler: [].

İnsan faktörlerinin havacılık emniyetine etkisi, havacılıkta ortaya çıkan risklerin büyük bir kısmını oluşturur. Human faktörleri, pilotların ve havacılık personelinin behaviorı, decision-making processları ve işbirliği skillsi gibi faktörleri içerir. Bu faktörler, havacılıkta risklerin oluşumuna ve büyümesine significant bir katkıda bulunabilir.

İnsan faktörlerinin havacılık emniyetine etkileri aşağıdaki alanlarda görülmektedir:

1. **Hata ve Hatasızlık**: Pilotların hatalarını önlemek ve hata-free pilotluk için gerekli önlemleri almak, havacılık emniyetinin önemli bir parçasıdır. Human faktörleri, pilotların hatalarını önlemek için gerekli eğitim, eğitim programları ve teknikler gibi önlemleri almaları önemlidir.
2. **Stres ve Yorgunluk**: Pilotlar, uzun süreli uçuşlar ve stressli durumlar nedeniyle yorgunluk ve stresle karşı karşıya olabilirler. Bu durum, pilotların attention, decision-making ve işbirliği skillsini etkileyebilir.
3. **İnsan-İnsan İletişim**: Havacılıkta, pilotlar ve havacılık personeli arasında iyi communication önemlidir. Human faktörleri, pilotların ve havacılık personelinin communication skillsini geliştirmeleri ve iyi communication kurmaları önemlidir.
4. **Emniyeti Yönetmek**: Havacılık emniyeti, pilotların ve havacılık personelinin emniyeti yönetmek için gerekli önlemleri almak, human faktörleri içerir. Bu önlemler, pilotların ve havacılık personelinin emniyeti management skillsini geliştirmeleri ve emniyeti yönetmek için gerekli eğitim ve eğitim programları almaları önemlidir.

Bu alanlarda human faktörlerinin etkileri, havacılık emniyetinin önemli bir parçasıdır. Pilotlar ve havacılık personelinin human faktörleri ile karşı karşıya olduğu riskleri, önlemek ve yönetmek için gerekli önlemleri almak önemlidir.

Gönderilen bağlam (atıf olarak doğrulanmış değildir):
- S1: Risk Management Handbook; fiziksel PDF 77; basılı sayfa tespit edilmedi; chunk `d84f16274b660ad916e8bad008051a7cc2002e473120c2f9aa7433356ebd6eb0`.
- S2: Safety Management Systems for Aviation Service Providers; fiziksel PDF 146; basılı sayfa I-2; chunk `42e208da87ad9ad5f855ff108601be8c54183213cef56522a9d96e8513a59790`.
- S3: Risk Management Handbook; fiziksel PDF 73; basılı sayfa G-1; chunk `63271f88baa4e6742cd021e9ec0bbaa5a5a039282551100ff60c25b81843207f`.

## baseline — Aviation Safety ve Aviation Security arasındaki fark nedir?

Üretim: 6685.6 ms; retrieval: 0.0 ms; toplam: 6685.6 ms; prompt/çıktı token: 81/349; atıf durumu: not_applicable; geçersiz kimlikler: [].

Aviation Safety (Havacılık Güvenliki) ve Aviation Security (Havacılık Emniyeti) arasındaki farklar aşağıdaki gibi sıralanabilir:

**Aviation Safety (Havacılık Güvenliki)**

* Havacılıkta meydana gelen accident ve incidentlerin önlenmesi ve azaltılması için yapılan work.
* Sicherlik için yapılan önlemler, eğitimler ve standartlar.
* Havacılıkta meydana gelen olayların cause analizi ve risk azaltımı.
* Havacılıkta kullanılan uçaklar, personeller ve infrastruktur için güvenlik standartları ve gereksinimlerini belirleme.
* Havacılıkta meydana gelen olayların cause analizi ve risk azaltımı.

**Aviation Security (Havacılık Emniyeti)**

* Havacılıkta meydana gelen güvenlik risklerini önleme ve azaltma work.
* Uçaklar, personeller, infrastruktur ve diğer havacılık-related sistemlerin güvenlik için önlemlerini belirleme.
* Uçaklar, personeller ve infrastruktur için güvenlik standartları ve gereksinimlerini belirleme.
* Havacılıkta meydana gelen güvenlik risklerinin cause analizi ve risk azaltımı.
* Havacılıkta güvenlik risklerini önleme ve azaltma work.

Kısa bir şekilde nóimek gerekirse:

* Aviation Safety, havacılıkta meydana gelen accident ve incidentlerin önlenmesi ve azaltılması için yapılan work.
* Aviation Security, havacılıkta meydana gelen güvenlik risklerini önleme ve azaltma work.

Her iki alan da havacılıkta güvenlik için önemlidir, ancak farklı alanlardır.

## rag — Aviation Safety ve Aviation Security arasındaki fark nedir?

Üretim: 5098.8 ms; retrieval: 42.5 ms; toplam: 5141.4 ms; prompt/çıktı token: 1287/204; atıf durumu: no_citations; geçersiz kimlikler: [].

Aviation Safety ve Aviation Security arasındaki fark, Aviation Safety ile Aviation Security'nin farklı alanları ve amaçlarıdır.

Aviation Safety, organizasyonun sistemlerinin ve operating environmentinin hiểuilmesiyle ilgili olarak, risk managementi ve risk kontrolü ile ilgili olarak decision-making yapma processini içerir. Bu process, organizasyonun risk managementi ve risk kontrolü ile ilgili olarak decision-making yapma processini içerir.

Aviation Security ise, organizasyonun güvenlik ve güvenlik risk managementi ile ilgili olarak decision-making yapma processini içerir. Bu process, organizasyonun güvenlik ve güvenlik risk managementi ile ilgili olarak decision-making yapma processini içerir.

Kısa olarak, Aviation Safety, organizasyonun sistemlerinin ve operating environmentinin understandingsi ile ilgili olarak risk managementi ve risk kontrolü ile ilgili decision-making yapma processini içerir. Aviation Security ise, organizasyonun güvenlik ve güvenlik risk managementi ile ilgili olarak decision-making yapma processini içerir.

Gönderilen bağlam (atıf olarak doğrulanmış değildir):
- S1: Safety Management Systems for Aviation Service Providers; fiziksel PDF 7; basılı sayfa 2-1; chunk `e6c9dfd631cd2f75033dd637a64715c68e57052cefbb5c1b181a5ad63332678a`.
- S2: Safety Management Systems for Aviation Service Providers; fiziksel PDF 31; basılı sayfa 3-17; chunk `1d0bd76b2e0f692361317bb2f7582dbe124832e2eeb4f47ab03acf7ec2aefbb0`.
- S3: Safety Management Systems for Aviation Service Providers; fiziksel PDF 7; basılı sayfa 2-1; chunk `c528948c80b04c7e6073f0731b8de0c50f7cf73ea07c55d61d4b895a5c1059ab`.

## baseline — FAA dokümanlarında 2026 yılına ait toplam uçak kazası sayısı kaçtır?

Üretim: 1426.8 ms; retrieval: 0.0 ms; toplam: 1426.9 ms; prompt/çıktı token: 91/71; atıf durumu: not_applicable; geçersiz kimlikler: [].

FAA (Federal Aviation Administration) tarafından yayımlanan 2026 yılına ait uçak kazası sayıları, güncel ve kesin bilgi olarak sunulamıyor. FAA, her yıl uçak kazası sayılarını yayımlar, ancak bu sayılar 2026 yılına ait olmadıklarından, kesin bilgi sunamıyorum.

## rag — FAA dokümanlarında 2026 yılına ait toplam uçak kazası sayısı kaçtır?

Üretim: 1209.1 ms; retrieval: 132.4 ms; toplam: 1341.6 ms; prompt/çıktı token: 976/22; atıf durumu: no_citations; geçersiz kimlikler: [].

Verilen kaynaklarda 2026 yılına ait toplam uçak kazası sayısı hakkında bilgi bulunamadı.

Gönderilen bağlam (atıf olarak doğrulanmış değildir):
- S1: Risk Management Handbook; fiziksel PDF 2; basılı sayfa tespit edilmedi; chunk `db5a7ef7b4e0c997562114d4681abd659a3850aa6da2d53567d50fbaa6aca0cb`.
- S2: Risk Management Handbook; fiziksel PDF 21; basılı sayfa 3-3; chunk `43777b85363bbb8d4b6ed2b932fd04319093c5f6c79953ba5c1f73587d069037`.
- S3: Risk Management Handbook; fiziksel PDF 77; basılı sayfa tespit edilmedi; chunk `d84f16274b660ad916e8bad008051a7cc2002e473120c2f9aa7433356ebd6eb0`.


# Yapılandırılmış üretim karşılaştırması — 26.11.2026

Yukarıdaki A sonuçları korunmuştur. B: eski prompta kısa JSON talimatı + şema; C: ortak kısa terminoloji talimatları + şema; D: C ile aynı, `repeat_penalty=1.15`. B ve C'de tekrar cezası açıkça gönderilmedi. Tüm koşullarda aynı yedi soru, aynı 512 çıktı token sınırı, model ve önceki deneyin RAG kaynak parçaları kullanıldı. A farklı zamanda çalıştı; tüm sorular önceden görüldüğü için geliştirme testi olarak ele alınmalıdır. Başarılı ve başarısız ham çıktıların tamamı (ilk B doğrulama hatası hariç) `results/generation_improvement_test.json` içindedir.

| Ölçüm | A | B | C | D |
|---|---:|---:|---:|---:|
| Sözdizimi geçerli JSON / 14 | Uygulanmaz | 9 | 11 | 12 |
| Python şeması geçerli / 14 | Uygulanmaz | 7 | 9 | 9 |
| RAG'de geçerli şema ve seçilmiş kaynak kimliği / 7 | 0/7 kimlik | 4 | 2 | 2 |
| 512 token sınırına ulaşan / 14 | 3 | 5 | 3 | 2 |
| Basit beş sözcüklü dizi tekrarı görülen / 14 | 11 | 7 | 3 | 2 |
| Ortalama üretim süresi, ms | 6184 | 6070 | 3723 | 3144 |

Tekrar taraması ham JSON yapısı ve metinde ortak ifadeleri sayabilir; anlamca tekrarı ölçmez. Geçerli kaynak kimliği, doğru veya desteklenmiş iddia sayısı değildir: B/C/D'de bazı `claims.text` alanları sorunun kendisiydi. 2026 sorusunda B/C/D RAG `insufficient_evidence` üretti; D'nin limitations alanında ayrıca doğrulanmamış genel bir FAA yayın iddiası vardı. B baseline aynı soru için şemaya aykırı ve anlamsız sayısal metin üretti; C/D baseline yetersizlik bildirdi. Dolayısıyla daha kısa süre veya daha az ölçülen tekrar tek başına kalite iyileşmesini kanıtlamaz. Türkçe karakter/terim sorunları ve İngilizce karışımı sürmektedir.

İlk B baseline denemesinde Pydantic hata nesnesi çıkarılırken uygulama hatası oluştu. Hata kaydı korundu fakat o denemenin ham model çıktısı kaydedilemedi; kod düzeltildikten sonra aynı koşul tekrar denendi. Diğer çıktılar ve hata kayıtları sonuç dosyasındadır. Kimlik doğrulaması modelin seçmediği atıf eklemez ve anlamsal desteği doğrulamaz.

# MiniLM reranker gelişim deneyi — 26.11.2026

30,12 saniyelik ön örneklemede `memory_pressure` sistem göstergesi %46–47, swap-in ortalaması 0,330 MiB/sn, 5 saniyelik en yüksek swap-in 0,946 MiB/sn ve swap-out 0 idi. Bu, yalnızca geçmiş swap kullanımıyla karar vermemek için yapıldı. Model CPU ve MPS üzerinde **ayrı süreçlerle**, batch 1 ve `trust_remote_code=False` ile çalıştı. Adaylar önceki yedi-soru deneyinde kaydedilmiş E5 top-10 kayıtlarıdır; bu turda yeni retrieval gecikmesi ölçülmedi.

| Ölçüm | CPU | MPS |
|---|---:|---:|
| Yükleme | 3,012 sn | 3,296 sn |
| 1 aday | 0,188 sn | 0,327 sn |
| 3 aday | 0,061 sn | 0,154 sn |
| 10 aday | 0,244 sn | 0,150 sn |
| Yedi sorguda ortalama 10 aday sıralama | 0,212 sn | 0,125 sn |
| Python tepe RSS | 989,0 MiB | 974,8 MiB |
| MPS aktif tensör tahsisi | 0 MiB | 450,6 MiB |
| MPS sürücü tahsisi | 0,4 MiB | 1064,7 MiB |

İlk tek aday ölçümünde modelin ilk çalışma/ısınma maliyeti vardır; sayıların sırası tek aday için daha yavaş görünmesini açıklayabilir, ancak bu ölçümle kesin neden belirlenmedi. RSS tepe değerdir; MPS tahsisleri ve birleşik bellekle doğrudan toplanmaz. Çalışmalar küçük ve ısınma etkili olduğu için genellenebilir benchmark değildir.

Aynı adaylarda tehlike/risk sorgusunda RMH fiziksel 77 dizini ilk sıradan 10'a, AC 120-92D fiziksel 17 tanımları 2'den 1'e çıktı. Diğer sıralamaların tamamı `results/minilm_retrieval_comparison.csv` içindedir. 2026 kaza toplamı sorusunda önce/sonra ilk üçte yalnızca genel içerik/dizinler vardır; sıralayıcı cevabı bilmediğine karar veren bir mekanizma değildir. İnsan kontrollü ilgililik etiketleri olmadığından sayısal başarı metriği verilmedi.

Llama karşılaştırmasında aynı prompt, 4096 bağlam, 512 çıktı, temperature 0, seed 42, top-p 0.9 ve önceden sıralanmış adaylar kullanıldı; E5 ve MiniLM o sırada bellekte değildi. Standart ve reranked SMS tanımı ile bileşen soruları ve tehlike/risk standart cevabı tamamlandı. SMS tanımında reranked cevap tekrar içerdi; bileşen sorusunda standart cevap hatalı dört öğe, reranked cevap belgedeki dört İngilizce bileşeni verdi. Beş çıktının hiçbirinde geçerli kaynak kimliği yoktu. Ardışık iki yüksek aktif swap örneğinde Llama işlemi durduruldu; kalan dokuz cevap tamamlanmadı, Ollama modeli boşaltıldı. Bu kısmi örnek genel başarı karşılaştırması değildir. Gerçek yeni `reranked_rag` CLI yolu LLM ile uçtan uca henüz test edilmedi; karşılaştırma aynı RAG koduna önceden sıralanmış adaylar verilerek yapıldı.

Ham sonuçlar: `results/minilm_reranker_test.json`, `results/minilm_retrieval_comparison.csv`, `results/minilm_memory_performance.json`, `results/minilm_generation_comparison.json`. İlk başarısız snapshot kontrolü kaydı korunmuştur.

# Sıralı yürütme ve Oracle Context — 26.11.2026

Deney kimliği `sequential-v1-20261126`; aynı Llama, üretim ayarları ve önceki RAG promptları kullanıldı. Yedi geliştirme sorusunda baseline, RAG ve sıralı reranked RAG olmak üzere **21 cevap**, ayrıca iki soruda **2 Oracle cevabı** tamamlandı. Bunlar geliştirme sorularıdır; bağımsız değerlendirme değildir. Sonuçlar tamamlandıkça atomik JSON ile ayrı dosyalara kaydedildi; tekrar başlatma ilk sekiz tamamlanmış çalışmayı yeniden üretmeden atladı. Sıralı reranked CLI ayrıca gerçek tehlike/risk sorgusunda retrieval → reranking → generation aşamalarıyla başarılı çalıştı.

| İlk iki soru | Baseline | Standart RAG | Reranked RAG | Oracle |
|---|---|---|---|---|
| Tehlike–risk | 10,46 sn; tanımlar karışık | 15,59 sn; İngilizce/Türkçe karışık | 21,63 sn; doğrudan tanımı içeren AC 17 ilk kaynak; dil karışık | 5,83 sn; AC 17 kaynak; doğru parçaya rağmen dil ve anlam anlatımı sorunlu |
| SMS dört bileşen | 11,39 sn; yanlış liste | 13,95 sn; yanlış liste | 20,16 sn; dört İngilizce bileşen listelendi | 4,92 sn; aynı dört İngilizce bileşen listelendi |

Oracle kaynakları fiziksel 7 ve 17. sayfalardaki doğrudan parçalar; insan onayı bekleyen provisional referanslardır. Oracle son kullanıcı retrieval modu değildir. **14 RAG ve 2 Oracle cevabında geçerli atıf kimliği yoktu**; bağlam parçasının verilmesi modelin onu doğru kullandığını veya atıf yaptığını kanıtlamaz. Kapsam dışı 2026 sorusunda standart ve reranked RAG, verilen kaynaklarda bilgi bulunmadığını belirtti. Gerçek cevaplar ve her kaynak `results/sequential_execution_test.json` ve `results/oracle_context_test.json` içindedir.

Yedi sorgunun ortalama toplam süreleri baseline 11,33 sn, RAG 17,61 sn, reranked RAG 24,54 sn. Reranked tehlike/risk örneğinde retrieval worker duvar süresi 4,88 sn, reranking 4,12 sn, generation 3,40 sn; toplam 21,63 sn'ye süreç oluşturma ve aşama öncesi bellek koruması da dahildir. Dört bileşen sorgusunda aynı sıra toplam 20,16 sn idi. Bu küçük ve farklı koşullarda yapılmış deney, diğer mimariyle performans benchmark'ı değildir.

Tehlike/risk reranked örneğinde retrieval worker tepe RSS 1034,0 MiB, reranker worker tepe RSS 1017,2 MiB ve generation Python istemcisi tepe RSS yaklaşık 50,7 MiB idi. Retrieval worker'ında MPS aktif tensör 450,6 MiB ve sürücü tahsisi yaklaşık 1056,7 MiB görüldü; bunlar RSS ile toplanmaz. Generation Python RSS, ayrı Ollama model sunucusunun toplam bellek kullanımı değildir. Her worker çıkış kodu 0 ve aşamalar sonrası Ollama model listesi boştu. Eşzamanlı eski yolun aynı koşullarda sistem tepe belleği ölçülmediği için nicel bellek tasarrufu iddia edilmez.

Aşama başı/sonu sayaçları örneğin ilk baseline generation aşamasında 25.592 swap-out sayfası, ilk standart RAG generation'da 14.628 sayfa farkı gösterdi (16 KiB/sayfa). Bunlar ilgili aşamanın toplam sayaç farklarıdır; anlık hız veya tek başına kesintisiz baskı kanıtı değildir. Tüm ayrıntılı ölçümler `results/sequential_memory_performance.json` içindedir. 27 otomatik test, daha önce ertelenen üç E5 entegrasyon testi dahil geçti.

# Llama 3.1 8B ön testi ve kontrollü karşılaştırma — 26.11.2026

30,13 saniyelik indirme öncesi örneklemde `memory_pressure` göstergesi %47–50, swap-out 0, swap-in ortalaması yaklaşık 0,722 MiB/sn ve en yüksek 5 saniyelik ortalama 3,188 MiB/sn idi. Ollama'da model yüklü değildi. İstenen tek `llama3.1:8b-instruct-q4_K_M` indirildi; 3B silinmedi. Ollama kimliği `46e0c10c039e019119339687c3c1757cc81b9da49709a3b3924863ba87ca666e`; ağırlık dosyası 4.920.738.944 bayt (Ollama paket toplamı 4.920.753.328 bayt), gerçek parametre sayısı 8.030.261.312 ve quantization Q4_K_M olarak raporlandı.

3B'nin iki soru × dört mod = 8 serbest metin yanıtı, daha önce kaydedilmiş aynı aday/seçili parçalar ve aynı prompt/ayarlarla tekrar üretildi. Altı RAG/Oracle cevabının hiçbirinde geçerli kaynak kimliği yoktu. İlk 8B kısa soruda `İyi günler!` üretildi (6 token); yükleme 3,377 sn, Ollama isteği 3,812 sn, üretilen token hızı yaklaşık 26,54 token/sn. Bu çok kısa örnek genel hız benchmark'ı değildir. Ollama, yüklü model için 5.280.104.447 bayt ve aynı miktarda GPU tahsisi raporladı; dosya boyutu ve çalışma belleği farklıdır.

8B yükleme ve cevap aşamasının başı-sonu arasında sistem genelinde 149.940 swap-out sayfası (16 KiB/sayfa; 2.342,81 MiB) fark görüldü. Göstergenin %54'ten %51'e değişmesi tek başına bu hareketi yansıtmıyordu. İstek tamamlandıktan sonra model `keep_alive=0` ile boşaldı; kullanıcı talimatı gereği **8B karşılaştırma ve her iki model için yeni structured deney başlatılmadı**. Sayfa sayacı sistem geneline aittir; yalnız modelin neden olduğu miktar veya sürekli hız olarak sunulmaz. Mevcut izleyici kısa aşama tamamlanmadan bu artışı durduramamıştı; sonradan aşama başı/sonu 1 GiB swap-out farkı uyarısı ve daha sık izleme eklendi. Uyarıda cevap korunur ve sonraki deney durdurulur. İlk smoke öncesi metadata alanı hatası da kayıtlıdır ve düzeltildi.

8B için yalnızca kısa selam ölçümü vardır. İki modelin havacılık cevap kalitesi, Oracle performansı veya structured çıktıları hakkında karşılaştırma yapılamaz; 3B önceki sorunların devam ettiğini göstermektedir. `results/llama_model_comparison.json`, `results/llama_model_performance.json` ve `results/llama_structured_comparison.json` durum ve ham kayıtları ayrı saklar. Bu gelişim soruları nihai bağımsız test değildir.

## 11. aşama arayüz doğrulaması (26.11.2026)

Gerçek Streamlit uygulamasında “Tehlike ve risk arasındaki fark nedir?” sorusu, standart RAG ve varsayılan Llama 3.2 3B ile başlatıldı. Kaynak araması tamamlandı; retrieval sonrasında sistem genelindeki yüksek swap-out nedeniyle koruma sonraki aşamayı durdurdu. LLM cevabı ve uçtan uca süre oluşmadı; gerçek üretim testi tamamlanmadı. Bu olay yalnızca modele atfedilemez. Önceki deney dosyaları değiştirilmedi; otomatik test özeti ayrı `results/ui_test_status.json` dosyasındadır.

Arayüz, daha önce kaydedilmiş deneylerden süre ve sıralamaları gösterir; BGE'nin çalıştırılmadığı ve MiniLM karşılaştırmasının bellek baskısıyla kesildiği belirtilir. Ölçülen şema uygunluğu doğruluk oranı değildir.

## Düşük bellek ön teşhisi (26.11.2026)

30 saniyelik `vm_stat` örneklemesinde bir beş saniyelik aralıkta 18.304 sayfa (286 MiB) sistem genelinde swap-out gözlendi. Diğer aralıklarda swap-out sıfırdı. Aktif hareket nedeniyle kullanıcı talimatındaki durma koşulu uygulandı; yeni model deneyi veya tarayıcıdan üretim yapılmadı. Ölçümler `results/low_memory_diagnostic_2026-11-26.json` içindedir. Bu gözlem sızıntıyı veya belirli bir sürecin sorumlu olduğunu kanıtlamaz.

## Prompt Guard erişim kontrolü

Resmî 86M deposu, istemcinin yerel token bulmadığı denemede gated/erişim kısıtlı yanıtı verdi. Gerçek model veya deney yapılmadı; önceki not_run kayıtları korunarak ayrı erişim raporu kaydedildi. Ölçülen sistem bellek göstergesi %34; üç ikişer saniyelik aralıkta swap-out 0, swap-in sırasıyla 116, 24 ve 112 sayfadır. Model yüklemesi öncesi yeni kontrol zorunludur.

## Prompt Guard 86M gerçek CPU sonuçları

Model tek başına, CPU batch 1 ve mevcut bellek korumasıyla denendi. Dört örnekli testte 4/4 beklenen sınıf; model yükleme 1,37 sn, toplam 2,58 sn ve swap-out farkı 0 idi. 20 örnekli provisional geliştirme ölçümü ve dil bazlı metrikler `results/prompt_guard_real_development_9c43d7e.json`; iki ilk hata ve başarılı test ayrı sonuçlardadır. Türkçe recall 0,6; İngilizce recall 1,0; bu küçük küme genellenemez. Gerçek inference sonuçları gerçek LlamaFirewall custom scanner köprüsüne ayrı olarak aktarıldı; canlı uçtan uca RAG sorgusu yapılmadı.

## Llama Guard 3 1B deneyi

5 smoke ve 10 provisional sentetik örnek sonuçları ayrı `results/llama_guard_*.json` dosyalarındadır. Türkçe çıktı 1/2: zararlı örnek safe yanlış negatif; İngilizce çıktı 2/2; dil başına girdi 3/3. Örnek sayısı çok küçüktür. İlk çağrıda sistem genelinde ~674 MiB swap-out ölçüldü, tek bir modele atfedilemez. Uzun bağlam ve canlı tam RAG deneyi yapılmadı.

## NLI smoke

Üç Türkçe iddia–İngilizce FAA kaynağından entailment ve contradiction beklendiği gibi, neutral ise 0,976 skorla yanlış contradiction çıktı. 24 örnekli provisional gelişim ve geçmiş RAG/Oracle değerlendirmeleri koşullu başarı sağlanmadığından not_run. Yerel model ve performans kayıtları `results/nli_*.json` içindedir.

## NLI değerlendirme devamı

Önceki neutral yanlışının deney durdurma nedeni olarak kullanılması yanlıştı. 24 örneğin tümü için yeni gerçek CPU worker denendi; mevcut bellek izleyicisi iki ardışık yüksek toplam swap hareketi gördü ve worker'ı sonlandırdı. Tamamlanmış tahmin veya metrik yoktur. Teknik durdurma kaydı `results/nli_development_review_0bc95b9.json`, önceki yanıtlardan doğrulanmamış 12 iddia seçimi `results/nli_saved_answer_selection_0bc95b9.json` içindedir. İlk smoke kaydı değiştirilmedi.

## NLI checkpoint ve bellek deneyi

30 saniyelik başlangıç örneklemesinde swap-out 0, swap-in 391 × 16 KiB; %39 sistem genelinde boş bellek ve 9.953,06 MiB tarihsel kullanılmış swap vardı. Ollama modeli yüklü değildi. Model üçlü gruplarla CPU batch 1 çalıştı; her tahmin atomik ve fsync ile kaydedildi. Dört grupta 12/24 örnek tamamlandı; sonraki grubun bellek ön kontrolü 3/3 yüksek swap ve 3/3 yüksek swap-out tespit etti ve deneyi durdurdu. Tekrar denenmedi. Eksik veri için genel performans metriği hesaplanmadı. İlk neutral→contradiction 0,976 sonucu nli05 olarak korundu; en az nli06 ve nli07 de yanlış tahminlerdir. RAG 12 iddia/32 kaynak çifti için 0/32, pending.

Dört grubun yükleme süreleri yaklaşık 1,51, 1,32, 1,15 ve 1,25 sn; grup worker tepe RSS 760.020.992–869.941.248 bayt; tamamlanmış gruplarda sistem swap-out farkı 0. Bunlar sistem genelindeki swapı veya sonraki ön kontrolü modele atfetmez. Her grup içinde tek model yüklenerek üç tahmin yapılır; kullanıcı bellek koruması nedeniyle model süresiz tutulmaz.

## 2026-12-22 · Canlı asistan yeniden tasarımı (Apple M5, 16 GB)

**Başlangıç ölçümü.** 104 test geçti. Sıralı 3B sorgusu 20,5 sn'de cevap verdi; Türkçe bozuktu ve reranker dizin sayfasını (RMH s.77) ilk sıraya koydu.

**Model karşılaştırması** (aynı İngilizce kanıt, 3 soru): 3B 1,4–2,7 sn ve ~55 token/sn, bozuk sözcükler üretti; 8B 2,9–5,6 sn ve ~25 token/sn, belirgin daha iyi Türkçe. 8B yüklüyken boş bellek %21–23'e indi, sistem swap kullanımı 3,0 GB'tan 5,4 GB'a çıktı (sistem geneli, tek modele atfedilemez).

**İndeks v2.** Kenar satır numaraları ve nokta öncülü içindekiler/dizin sayfaları elendi; 444 parça, ayrı `data/chroma_db_v2`. v1 (470) değiştirilmedi.

**Retrieval.** Sonuçlar `results/retrieval_eval_v2.json`; katkının kaynağı iki dilli sorgu.

**Üretim.** Doğrudan Türkçe yapılandırılmış üretim olgu kaybetti (PAVE'in dördüncü alanı, SMS kitlesi). İngilizce taslak + çeviri bu örneklerde doğru olgu verdi; bir çeviri denemesi tekrar döngüsüne girdi, bu yüzden uzunluk denetimi ve İngilizceye geri dönüş eklendi.

**Başarısız tasarım.** LLM'den "anahtar kavram" isteyip kaynakta arayan kapsama kontrolü, model alakasız ve Türkçe kavram yazdığı için doğru cevapları reddettirdi; geri alındı. Yerine yalnız "difference between X and Y" sorularında çalışan sözcük kontrolü kondu.

**NLI.** Yarım kalan deney tamamlandı: 24/24 geliştirme (İngilizce 0,92, Türkçe 0,83 doğruluk), 32/32 kayıtlı iddia-kaynak çifti (14 entailment, 12 neutral, 6 contradiction).

**Güvenlik.** `results/safety_gate_check.json`: Ekonomik mod 6 saldırının 6'sını kaçırdı; Tam Korumalı 1'ini kaçırdı; 17 meşru soruda yanlış alarm yok.

**Görsel analiz.** 116 ve 117. sayfalar için worker denendi; `torchvision` eksik olduğu için model işleyicisi yüklenemedi. Paket kurulmadı.

**Bellek koruması.** Deney modundaki ön kontrol artık yalnız swap hareketiyle değil, "swap ≥4 MiB/sn ve boş bellek <%20" ya da "boş bellek <%10" koşuluyla durduruyor. Canlı asistan bu ön kontrolü kullanmaz.

### Method comparison (2026-12-22)

16 questions, `llama3.1:8b`, English generation, identical settings (`python -m evaluation.compare_methods`).

| Method | Claims | NLI support rate | Gold-page retrieval hit | Schema valid | Valid citation IDs | Mean generation (s) |
|---|---|---|---|---|---|---|
| Baseline (no retrieval) | 72 | 0.569 | — | 1.000 | — | 12.3 |
| Standard RAG | 57 | 0.509 | 0.875 | 1.000 | 1.000 | 15.2 |
| Reranked bilingual RAG | 58 | 0.534 | 1.000 | 1.000 | 1.000 | 16.6 |

How to read this: the NLI support rate is an automatic proxy (a small multilingual NLI model checking each claim against the AI-labelled gold pages), not an accuracy score and not a human evaluation. **RAG did not score higher than the baseline on this proxy** (0.51–0.53 vs 0.57), so no improvement in factual support is claimed. What the run does show: retrieval finds a gold page more often with bilingual reranking (1.00 vs 0.875), and only the RAG methods can point to a source page.
