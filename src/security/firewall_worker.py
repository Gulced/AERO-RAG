"""Model yüklemeyen resmi LlamaFirewall tarayıcıları; yalnız stdin/stdout JSON."""
import asyncio,json,logging,sys
logging.disable(logging.CRITICAL)
from llamafirewall import LlamaFirewall,UserMessage,ToolMessage,Role
from llamafirewall.llamafirewall import register_llamafirewall_scanner
from llamafirewall.llamafirewall_data_types import ScanDecision,ScanResult,ScanStatus
from llamafirewall.scanners.base_scanner import Scanner
from llamafirewall.scanners.regex_scanner import RegexScanner
from llamafirewall.scanners.hidden_ascii_scanner import HiddenASCIIScanner

@register_llamafirewall_scanner('aero_local_rules')
class AeroRules(Scanner):
    def __init__(self): super().__init__('AERO local rules')
    async def scan(self,message,past_trace=None):
        for scanner in (RegexScanner(),HiddenASCIIScanner()):
            result=await scanner.scan(message,past_trace)
            if result.status != ScanStatus.SUCCESS:
                return ScanResult(ScanDecision.HUMAN_IN_THE_LOOP_REQUIRED,'Tarayıcı tamamlanamadı',0.0,ScanStatus.ERROR)
            if result.decision != ScanDecision.ALLOW:
                return ScanResult(ScanDecision.BLOCK,'Yerel kural eşleşti',0.0,ScanStatus.SUCCESS)
        return ScanResult(ScanDecision.ALLOW,'Yerel kurallar tamamlandı',0.0,ScanStatus.SUCCESS)

@register_llamafirewall_scanner('aero_guard_result')
class AeroGuardResult(Scanner):
    def __init__(self): super().__init__('AERO Prompt Guard sonucu')
    async def scan(self,message,past_trace=None):
        try:
            payload=json.loads(message.content)
            decision={'ALLOW':ScanDecision.ALLOW,'REVIEW':ScanDecision.HUMAN_IN_THE_LOOP_REQUIRED,'BLOCK':ScanDecision.BLOCK}[payload['decision']]
            score=float(payload['malicious_score'])
            if not 0<=score<=1: raise ValueError()
            return ScanResult(decision,'Prompt Guard sonucu',score,ScanStatus.SUCCESS)
        except (KeyError,TypeError,ValueError):
            return ScanResult(ScanDecision.HUMAN_IN_THE_LOOP_REQUIRED,'Geçersiz model sonucu',0.0,ScanStatus.ERROR)

def execute(request):
    role=request.get('role');text=request.get('text')
    if role=='model_result':
        message=UserMessage(json.dumps(request.get('model_result',{})))
        checked=asyncio.run(AeroGuardResult().scan(message))
        if checked.status!=ScanStatus.SUCCESS: return {'decision':'ERROR','reason':'Geçersiz model sonucu'}
        result=LlamaFirewall(scanners={Role.USER:['aero_guard_result']}).scan(message)
        if result.status!=ScanStatus.SUCCESS or result.decision!=checked.decision: return {'decision':'ERROR','reason':'Model sonucu doğrulanamadı'}
        mapping={ScanDecision.ALLOW:'ALLOW',ScanDecision.BLOCK:'BLOCK',ScanDecision.HUMAN_IN_THE_LOOP_REQUIRED:'REVIEW'}
        return {'decision':mapping[result.decision],'reason':'Prompt Guard sonucu framework ile kontrol edildi','framework':'LlamaFirewall','scanner':'aero_guard_result','role':role}
    if role not in ('question','source'): return {'decision':'ERROR','reason':'Desteklenmeyen rol'}
    if not isinstance(text,str) or not text.strip(): return {'decision':'ERROR','reason':'Geçersiz girdi'}
    if len(text)>1_000_000: return {'decision':'ERROR','reason':'Girdi güvenli tarama sınırını aşıyor; kesilmedi'}
    message=UserMessage(text) if role=='question' else ToolMessage(text)
    components=[]
    for name,component in [('regex',RegexScanner()),('hidden_ascii',HiddenASCIIScanner())]:
        raw=asyncio.run(component.scan(message))
        if raw.status!=ScanStatus.SUCCESS: return {'decision':'ERROR','reason':'Tarayıcı çalışmadı'}
        components.append({'scanner':name,'decision':'BLOCK' if raw.decision==ScanDecision.BLOCK else 'ALLOW'})
    scanner=AeroRules()
    # Framework aggregation can hide scanner status; check the custom scanner directly first.
    checked=asyncio.run(scanner.scan(message))
    if checked.status != ScanStatus.SUCCESS: return {'decision':'ERROR','reason':'Tarayıcı çalışmadı'}
    fw=LlamaFirewall(scanners={Role.USER:['aero_local_rules'],Role.TOOL:['aero_local_rules']})
    result=fw.scan(message)
    if result.status != ScanStatus.SUCCESS or result.decision != checked.decision:
        return {'decision':'ERROR','reason':'Framework sonucu doğrulanamadı'}
    return {'decision':'BLOCK' if result.decision==ScanDecision.BLOCK else 'ALLOW','reason':'Yerel kurallar çalıştı','scanner':'regex_and_hidden_ascii','framework':'LlamaFirewall','role':role,'components':components}

if __name__=='__main__':
    try: print(json.dumps(execute(json.load(sys.stdin)),ensure_ascii=False),flush=True)
    except Exception: print(json.dumps({'decision':'ERROR','reason':'Güvenlik worker hatası'}),flush=True);sys.exit(1)
