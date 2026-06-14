import cv2
import os
from pdf2image import convert_from_path
from pdf2image.pdf2image import pdfinfo_from_path


POPPLER_PATH = r"C:\poppler\poppler-26.02.0\Library\bin"

PDF_FOLDER = "pdfs"
OUTPUT_FOLDER = "output/detected_cards"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# ======================`====
# DELETE OLD CARD IMAGES
# ==========================

for f in os.listdir(OUTPUT_FOLDER):

    file_path = os.path.join(
        OUTPUT_FOLDER,
        f
    )

    if os.path.isfile(file_path):
        os.remove(file_path)

print("Old card images deleted.")

# ==========================
# PROCESS ALL PDF FILES
# ==========================

count = 0

pdf_files = [
    f for f in os.listdir(PDF_FOLDER)
    if f.lower().endswith(".pdf")
]

for pdf_file in pdf_files:

    pdf_path = os.path.join(
        PDF_FOLDER,
        pdf_file
    )

    print(f"\nProcessing PDF: {pdf_file}")

    pdf_info = pdfinfo_from_path(
        pdf_path,
        poppler_path=POPPLER_PATH
    )

    total_pages = pdf_info["Pages"]

    pages = convert_from_path(
        pdf_path,
        dpi=300,
        first_page=3,
        last_page=total_pages - 1,
        poppler_path=POPPLER_PATH
    )

    for page_no, page in enumerate(
        pages,
        start=3
    ):

        print(
            f"  Processing Page {page_no}"
        )

        temp_image = (
            f"temp_{pdf_file}_{page_no}.jpg"
        )

        page.save(temp_image)

        img = cv2.imread(temp_image)

        gray = cv2.cvtColor(
            img,
            cv2.COLOR_BGR2GRAY
        )

        thresh = cv2.threshold(
            gray,
            180,
            255,
            cv2.THRESH_BINARY_INV
        )[1]

        contours, _ = cv2.findContours(
            thresh,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

        for cnt in contours:

            x, y, w, h = cv2.boundingRect(cnt)

            if w > 600 and h > 250:

                crop = img[
                    y:y+h,
                    x:x+w
                ]

                save_path = os.path.join(
                    OUTPUT_FOLDER,
                    f"card_{count}.jpg"
                )

                cv2.imwrite(
                    save_path,
                    crop
                )

                count += 1

        if os.path.exists(temp_image):
            os.remove(temp_image)

print("\n====================")
print(f"TOTAL CARDS DETECTED: {count}")
print("====================")