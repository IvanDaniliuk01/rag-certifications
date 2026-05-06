from abc import ABC, abstractmethod

from src.domain.models import PageText


class PdfLoaderPort(ABC):
    @abstractmethod
    def load(self, path: str) -> list[PageText]: ...
