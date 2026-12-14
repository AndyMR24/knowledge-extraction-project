from dataclasses import dataclass
from pathlib import Path
from pypdf import PdfReader

def _validate_string(text: str) -> None:
    if not isinstance(text, str):
        raise TypeError("The extracted text is not a string")

def _validate_page_number(number: int) -> None:
    if type(number) != int:
        raise TypeError("The page number must be an int")

    if number < 1:
        raise ValueError("The page number must be positive")

@dataclass
class ExtractedTextSection():
    text: str
    page_number: int | None = None

    def __post_init__(self):
        _validate_string(self.text)

        if self.page_number is not None:
            _validate_page_number(self.page_number)



def extract_text_from_text_file(path: str | Path) -> list[ExtractedTextSection]:
    with open(path, "r", encoding="utf-8") as file:
        return [ExtractedTextSection(text=file.read())]



def extract_text_from_pdf(path: str | Path) -> list[ExtractedTextSection]:
    res = []
    reader = PdfReader(path)

    for index, page in enumerate(reader.pages, start=1):
        text = page.extract_text()

        if text is None:
            text = ""

        res.append(ExtractedTextSection(text=text, page_number=index))

    return res
