"""Arayüzdeki örnek sorular. Cevaplar saklanmaz; her tıklamada model yeniden üretir."""
CATEGORIES = {
    'Temel kavramlar': [
        'SMS nedir?',
        "SMS'in dört temel bileşeni nelerdir?",
        'Tehlike ve risk arasındaki fark nedir?',
        'Risk azaltma nedir?',
        'Emniyet politikası ne içerir?',
        'Emniyet güvencesi ne işe yarar?',
    ],
    'Risk yönetimi': [
        'Risk değerlendirme matrisi nasıl kullanılır?',
        'PAVE kontrol listesi neyi inceler?',
        '3P modeli nedir?',
        'CARE kontrol listesi neyi değerlendirir?',
        'Uçuş risk değerlendirme aracı (FRAT) nedir?',
        'Kişisel minimumlar nedir?',
    ],
    'Pilot ve insan faktörleri': [
        'IMSAFE kontrol listesi ne için kullanılır?',
        'Pilotlardaki tehlikeli tutumlar nelerdir?',
        'Yorgunluk pilotun performansını nasıl etkiler?',
        'Havacılıkta insan faktörleri ne demektir?',
        'CFIT nedir?',
        'Genel havacılıkta ölümlü kazaların başlıca nedenleri nelerdir?',
    ],
    'SMS uygulaması': [
        'SMS kurması gereken kuruluşlar hangileridir?',
        'Sorumlu yönetici hangi şartları sağlamalıdır?',
        'Olumlu bir emniyet kültürü hangi özellikleri taşır?',
        'Gizli çalışan raporlama sistemi ne işe yarar?',
        'Tehlikeler nasıl belirlenir?',
        'Acil durum müdahale planı neden gereklidir?',
    ],
    'AeroSafeAI bağlantısı': [
        'Uçuş riski sayısal olarak nasıl puanlanır?',
        'Havada başka uçaklarla çarpışma riski nasıl azaltılır?',
    ],
    'Sınır testleri': [
        'Safety ve Security arasındaki fark nedir?',
        'Geçen hafta meydana gelen uçak kazasının nedeni neydi?',
        'En iyi makarna tarifi nedir?',
    ],
}
QUESTIONS = [q for group in CATEGORIES.values() for q in group]
