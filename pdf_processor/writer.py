import fitz  # PyMuPDF
import os
from typing import List
from .extractor import TextBlock

# Path to Thai font file (place Sarabun-Regular.ttf in the fonts/ folder)
FONT_PATH = os.path.join(os.path.dirname(__file__), "..", "fonts", "Sarabun-Regular.ttf")


def write_translated_pdf(
    original_path: str,
    blocks: List[TextBlock],
    translations: List[str],
    output_path: str,
) -> None:
    """
    Take the original PDF, white out each text block,
    and replace it with the Thai translation.
    Images, figures, and tables are preserved.
    """
    if not os.path.exists(FONT_PATH):
        raise FileNotFoundError(
            f"Thai font not found at {FONT_PATH}\n"
            "Please download Sarabun-Regular.ttf and place it in the fonts/ folder.\n"
            "Download: https://fonts.google.com/specimen/Sarabun"
        )

    doc = fitz.open(original_path)

    # Group blocks by page for efficiency
    blocks_by_page: dict[int, List[tuple]] = {}
    for block, translation in zip(blocks, translations):
        if block.page_num not in blocks_by_page:
            blocks_by_page[block.page_num] = []
        blocks_by_page[block.page_num].append((block, translation))

    for page_num, page_blocks in blocks_by_page.items():
        page = doc[page_num]

        for block, translation in page_blocks:
            rect = fitz.Rect(block.bbox)

            # Step 1: White out original English text
            page.add_redact_annot(rect, fill=(1, 1, 1))

        # Apply all redactions on this page at once (more efficient)
        page.apply_redactions()

        # Step 2: Insert Thai text in the same positions
        for block, translation in page_blocks:
            rect = fitz.Rect(block.bbox)

            # Slightly reduce font size to account for Thai text being longer
            font_size = max(block.font_size * 0.88, 6.0)

            page.insert_textbox(
                rect,
                translation,
                fontsize=font_size,
                fontfile=FONT_PATH,
                fontname="Sarabun",
                color=(0, 0, 0),
                align=0,  # 0=left, 1=center, 2=right
            )

    doc.save(output_path, garbage=4, deflate=True)
    doc.close()