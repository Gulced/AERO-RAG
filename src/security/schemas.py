from enum import Enum

class Decision(str,Enum):
    ALLOW='ALLOW'
    BLOCK='BLOCK'
    REVIEW='REVIEW'
    ERROR='ERROR'
    UNAVAILABLE='UNAVAILABLE'
    DISABLED='DISABLED'

class SecurityStop(RuntimeError):
    def __init__(self, result):
        self.result=result
        super().__init__(f"Güvenlik denetimi {result['decision']}: {result.get('reason','')}")
