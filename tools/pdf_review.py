import json
import math
import sys
from pathlib import Path

import fitz
from PIL import Image, ImageDraw


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python tools/pdf_review.py <input.pdf> <output_dir>")

    pdf_path = Path(sys.argv[1])
    out_dir = Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)

    doc = fitz.open(pdf_path)
    summary = []
    text_chunks = []
    thumbs = []

    thumb_w = 220
    thumb_h = 310
    for page_index, page in enumerate(doc):
        images = page.get_images(full=True)
        text = page.get_text()
        summary.append(
            {
                "page": page_index + 1,
                "images": len(images),
                "text_sample": text[:500],
            }
        )
        text_chunks.append(f"\n\n--- PAGE {page_index + 1} ---\n{text}")

        pix = page.get_pixmap(matrix=fitz.Matrix(0.22, 0.22), alpha=False)
        image = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        canvas = Image.new("RGB", (thumb_w, thumb_h), (255, 255, 255))
        image.thumbnail((thumb_w, thumb_h - 24))
        canvas.paste(image, ((thumb_w - image.width) // 2, 20))
        draw = ImageDraw.Draw(canvas)
        draw.text((6, 4), f"Page {page_index + 1}", fill=(0, 0, 0))
        thumbs.append(canvas)

    cols = 5
    rows = math.ceil(len(thumbs) / cols)
    sheet = Image.new("RGB", (cols * thumb_w, rows * thumb_h), (238, 238, 238))
    for index, image in enumerate(thumbs):
        sheet.paste(image, ((index % cols) * thumb_w, (index // cols) * thumb_h))

    sheet.save(out_dir / "contact_sheet.jpg", quality=90)
    (out_dir / "pdf_text.txt").write_text("".join(text_chunks), encoding="utf-8")
    (out_dir / "summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print(f"pages {len(doc)}")
    print(f"images total {sum(item['images'] for item in summary)}")
    print(f"wrote {out_dir.resolve()}")


if __name__ == "__main__":
    main()
