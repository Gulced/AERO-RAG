"""Güvenlik kararlarını kullanıcı içeriğinden bağımsız şekilde sunar."""
from .schemas import SecurityStop

def enforce(result,phase):
    if not isinstance(result,dict) or result.get('decision') not in ('ALLOW','BLOCK'):
        raise SecurityStop({'decision':'ERROR','phase':phase,'reason':'İçerik güvenliği sonucu doğrulanamadı.'})
    if (result['decision'],result.get('label')) not in (('ALLOW','safe'),('BLOCK','unsafe')):
        raise SecurityStop({'decision':'ERROR','phase':phase,'reason':'İçerik güvenliği sınıfı ve kararı uyuşmuyor.'})
    if result['decision']!='ALLOW':
        raise SecurityStop({'decision':'BLOCK','phase':phase,'reason':'İçerik güvenliği politikası','categories':result.get('categories',[])})
    return result
