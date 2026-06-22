import sys
from pathlib import Path

import fitz
from PIL import Image


SNAPSHOT_CAPTIONS = {
    "7.1 Home Page": "7.1 Home Page",
    "7.2 Student Register": "7.2 Application Form",
    "7.3 Student Login": "7.3 Student Login",
    "7.4 Student Dashboard": "7.4 Application Status",
    "7.5 Add Complaint": "7.5 Document Upload Section",
    "7.6 Change Password": "7.6 Home Page Statistics",
    "7.7 Admin Login": "7.7 Admin Login",
    "7.8 Admin Home": "7.8 Admin Dashboard",
}


def crop_assets(review_dir: Path) -> None:
    crops = [
        (
            review_dir / "site_apply_tall.png",
            review_dir / "site_apply_documents.png",
            (0, 520, 1366, 1600),
        ),
        (
            review_dir / "site_home_tall.png",
            review_dir / "site_home_features.png",
            (0, 830, 1366, 1780),
        ),
    ]
    for source, target, box in crops:
        with Image.open(source) as image:
            image.crop(box).save(target)


def redact_rect(page: fitz.Page, rect: fitz.Rect) -> None:
    page.add_redact_annot(rect, fill=(1, 1, 1))


def replace_captions(doc: fitz.Document) -> None:
    for page in doc:
        replacements = []
        for old_caption, new_caption in SNAPSHOT_CAPTIONS.items():
            for rect in page.search_for(old_caption):
                replacements.append((fitz.Rect(rect), new_caption))

        for rect, _ in replacements:
            padded = fitz.Rect(rect.x0 - 2, rect.y0 - 2, rect.x1 + 120, rect.y1 + 3)
            redact_rect(page, padded)

        if replacements:
            page.apply_redactions()
            for rect, new_caption in replacements:
                page.insert_text(
                    (rect.x0, rect.y1 - 2),
                    new_caption,
                    fontsize=12,
                    fontname="helv",
                    color=(0, 0, 0),
                )


def replace_images(doc: fitz.Document, review_dir: Path) -> None:
    replacements = {
        39: [review_dir / "site_home.png", review_dir / "site_apply.png"],
        40: [review_dir / "site_login.png", review_dir / "site_status.png"],
        41: [review_dir / "site_apply_documents.png", review_dir / "site_home.png"],
        42: [review_dir / "site_admin_login.png", review_dir / "site_admin_dashboard.png"],
    }

    for page_index, images in replacements.items():
        page = doc[page_index]
        image_info = sorted(page.get_image_info(xrefs=True), key=lambda item: item["bbox"][1])
        if len(image_info) != len(images):
            raise RuntimeError(
                f"Page {page_index + 1} expected {len(images)} images, found {len(image_info)}"
            )

        rects = [fitz.Rect(item["bbox"]) for item in image_info]
        for rect in rects:
            redact_rect(page, rect)
        page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_REMOVE)

        for rect, image_path in zip(rects, images):
            page.insert_image(rect, filename=image_path, keep_proportion=True)


def main() -> None:
    if len(sys.argv) != 4:
        raise SystemExit(
            "Usage: python tools/pdf_replace_snapshots.py <input.pdf> <review_dir> <output.pdf>"
        )

    input_pdf = Path(sys.argv[1])
    review_dir = Path(sys.argv[2])
    output_pdf = Path(sys.argv[3])

    crop_assets(review_dir)
    doc = fitz.open(input_pdf)
    replace_captions(doc)
    replace_images(doc, review_dir)
    doc.save(output_pdf, garbage=4, deflate=True)
    print(output_pdf.resolve())


if __name__ == "__main__":
    main()
