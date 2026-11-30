from abc import ABC,abstractmethod
class Verifier(ABC):
    @abstractmethod
    def verify(self,claim,source): ...
