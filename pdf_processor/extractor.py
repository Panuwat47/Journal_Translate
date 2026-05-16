import fitz  # PyMuPDF
from dataclasses import dataclass
from typing import List


@dataclass
class TextBlock:
    page_num: int
    bbox: tuple        # (x0, y0, x1, y1)
    text: str
    font_size: float


def extract_text_blocks(pdf_path: str) -> List[TextBlock]:
    """
    Extract all text blocks from a PDF file with their positions.
    Images and non-text elements are ignored.
    """
    doc = fitz.open(pdf_path)
    blocks: List[TextBlock] = []

    for page_num, page in enumerate(doc):
        page_dict = page.get_text("dict")

        for block in page_dict["blocks"]:
            # type 0 = text, type 1 = image
            if block["type"] != 0:
                continue

            text_parts = []
            font_sizes = []

            for line in block["lines"]:
                for span in line["spans"]:
                    text_parts.append(span["text"])
                    font_sizes.append(span["size"])
                text_parts.append("\n")

            text = "".join(text_parts).strip()

            if not text:
                continue

            avg_font_size = sum(font_sizes) / len(font_sizes) if font_sizes else 10.0

            blocks.append(
                TextBlock(
                    page_num=page_num,
                    bbox=tuple(block["bbox"]),
                    text=text,
                    font_size=avg_font_size,
                )
            )

    doc.close()
    return blocks