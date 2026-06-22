import sys
from pathlib import Path

import fitz


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python tools/pdf_image_info.py <input.pdf>")

    doc = fitz.open(Path(sys.argv[1]))
    for page_index, page in enumerate(doc):
        image_info = page.get_image_info(xrefs=True)
        if not image_info:
            continue

        print(f"PAGE {page_index + 1}")
        for item in image_info:
            x0, y0, x1, y1 = item["bbox"]
            print(
                " "
                f"bbox=({x0:.1f}, {y0:.1f}, {x1:.1f}, {y1:.1f}) "
                f"xref={item.get('xref')} "
                f"size={item.get('width')}x{item.get('height')}"
            )


if __name__ == "__main__":
    main()
