from unittest.mock import Mock, patch
from pypdf.errors import PdfReadError
import pytest
from app.extractor import ExtractedTextSection, extract_text_from_text_file, extract_text_from_pdf

def test_create_extracted_text_section():
    text = "Some text"
    page_number = 1
    
    section = ExtractedTextSection(
        text=text,
        page_number=page_number
    )

    assert isinstance(section, ExtractedTextSection)
    assert section.text == text
    assert section.page_number == page_number

    section = ExtractedTextSection(
        text=text,
    )

    assert isinstance(section, ExtractedTextSection)
    assert section.text == text
    assert section.page_number is None

def test_create_extracted_text_section_with_missing_required_fields():
    with pytest.raises(TypeError):
        ExtractedTextSection(
            text=None # type: ignore[reportArgumentType]
        )

def test_create_extracted_text_section_with_invalid_text():
    with pytest.raises(TypeError):
        ExtractedTextSection(
            text=3 # type: ignore[reportArgumentType]
        )

    with pytest.raises(TypeError):
        ExtractedTextSection(
            text=True # type: ignore[reportArgumentType]
        )

def test_create_extracted_text_section_with_invalid_page_number():
    with pytest.raises(ValueError):
        ExtractedTextSection(
            text="Some text",
            page_number=0 # type: ignore[reportArgumentType]
        )

    with pytest.raises(ValueError):
        ExtractedTextSection(
            text="Some text",
            page_number=-1 # type: ignore[reportArgumentType]
        )



def test_extract_text(tmp_path):
    content = "Hello, World!"
    path = tmp_path / "example.txt"
    path.write_text(content, encoding="utf-8")

    assert path.exists()

    extracted_text = extract_text_from_text_file(path)

    assert len(extracted_text) == 1
    assert extracted_text[0].text == content
    assert extracted_text[0].page_number is None

def test_extract_text_from_empty_file(tmp_path):
    content = ""
    path = tmp_path / "example.txt"
    path.write_text(content, encoding="utf-8")

    assert path.exists()

    extracted_text = extract_text_from_text_file(path)

    assert len(extracted_text) == 1
    assert extracted_text[0].text == content
    assert extracted_text[0].page_number is None

def test_extract_text_from_nonexistent_file(tmp_path):
    path = tmp_path / "missing.txt"

    with pytest.raises(FileNotFoundError):
        extract_text_from_text_file(path)



def test_extract_text_from_pdf(tmp_path):
    first_page = Mock()
    first_page.extract_text.return_value = "First page"

    second_page = Mock()
    second_page.extract_text.return_value = "Second page"

    with patch("app.extractor.PdfReader") as mock_reader:
        mock_reader.return_value.pages = [first_page, second_page]

        path = tmp_path / "example.pdf"

        extracted_text = extract_text_from_pdf(path)

        assert len(extracted_text) == 2
        assert extracted_text[0].text == "First page"
        assert extracted_text[0].page_number == 1
        assert extracted_text[1].text == "Second page"
        assert extracted_text[1].page_number == 2

def test_extract_text_from_empty_pdf(tmp_path):
    page = Mock()
    page.extract_text.return_value = None

    with patch("app.extractor.PdfReader") as mock_reader:
        mock_reader.return_value.pages = [page]

        path = tmp_path / "example.pdf"

        extracted_text = extract_text_from_pdf(path)

        assert len(extracted_text) == 1
        assert extracted_text[0].text == ""
        assert extracted_text[0].page_number == 1

def test_extract_text_from_invalid_pdf(tmp_path):
    with patch("app.extractor.PdfReader") as mock_reader:
        mock_reader.side_effect = PdfReadError("Something went wrong")

        path = tmp_path / "example.pdf"

        with pytest.raises(PdfReadError):
            extract_text_from_pdf(path)