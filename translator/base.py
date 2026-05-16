from abc import ABC, abstractmethod


class BaseTranslator(ABC):
    """
    Abstract base class for all translators.
    To add a new model, create a new class that inherits from this.
    """

    @abstractmethod
    def translate(self, text: str) -> str:
        """
        Translate English text to Thai.
        Must be implemented by all subclasses.
        """
        raise NotImplementedError

    def should_skip(self, text: str) -> bool:
        """
        Returns True if the text should NOT be translated.
        e.g. single numbers, formulas, empty strings
        """
        text = text.strip()
        if not text:
            return True
        if len(text) <= 2:
            return True
        # Skip if mostly numbers/symbols (likely a formula or page number)
        alpha_count = sum(c.isalpha() for c in text)
        if alpha_count < len(text) * 0.3:
            return True
        return False