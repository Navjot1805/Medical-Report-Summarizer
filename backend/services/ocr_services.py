
import pymupdf
import pytesseract

from PIL import Image
from io import BytesIO

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def extract_text(file_content: bytes, file_type: str) -> str:

    extracted_pages = []

    # PDF processing
    if file_type == "application/pdf":

        pdf = pymupdf.open(
            stream=file_content,
            filetype="pdf"
        )

        try:
            for page in pdf:

                # Try native PDF text extraction
                text = page.get_text("text").strip()

                # Fallback to OCR for scanned pages
                if len(text) < 20:

                    pix = page.get_pixmap(
                        matrix=pymupdf.Matrix(300 / 72, 300 / 72),
                        alpha=False
                    )

                    image = Image.open(
                        BytesIO(pix.tobytes("png"))
                    )

                    text = pytesseract.image_to_string(
                        image,
                        config="--psm 6"
                    ).strip()

                # Append regardless of extraction method
                extracted_pages.append(text)

        finally:
            pdf.close()

    # Image processing
    elif file_type in ("image/jpeg", "image/png"):

        image = Image.open(BytesIO(file_content))

        text = pytesseract.image_to_string(
            image,
            config="--psm 6"
        ).strip()

        extracted_pages.append(text)

    else:
        raise ValueError("Unsupported file type")

    return "\n".join(extracted_pages)
