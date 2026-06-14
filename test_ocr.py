from PIL import Image
import pytesseract
import re

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

img = Image.open("output/detected_cards/card_772.jpg")

# FULL CARD OCR
text = pytesseract.image_to_string(
    img,
    config="--psm 6"
)

# -------------------
# VOTER ID OCR
# -------------------

w, h = img.size

voter_crop = img.crop(
    (
        int(w * 0.55),
        0,
        w,
        int(h * 0.30)
    )
)

voter_crop = voter_crop.resize(
    (
        voter_crop.width * 3,
        voter_crop.height * 3
    )
)

voter_text = pytesseract.image_to_string(
    voter_crop,
    config="--psm 6"
)

# -------------------
# AGE/GENDER OCR
# -------------------

ag_crop = img.crop(
    (
        0,
        int(h * 0.40),
        int(w * 0.80),
        int(h * 0.80)
    )
)

ag_text = pytesseract.image_to_string(
    ag_crop,
    config="--psm 6"
)

print("\nFULL OCR:\n")
print(text)

print("\nAGE/GENDER OCR:\n")
print(ag_text)

print("\nVOTER OCR:\n")
print(voter_text)

# -------------------
# NAME
# -------------------

name = ""

for line in text.split("\n"):

    line = line.strip()

    # Skip father/husband lines
    if re.search(
        r'Father|Husband|Others',
        line,
        re.IGNORECASE
    ):
        continue

    if re.match(
        r'^(Name|Narne|Nane|Mame)\s*[:=+]',
        line,
        re.IGNORECASE
    ):

        name = re.sub(
            r'^(Name|Narne|Nane|Mame)\s*[:=+]\s*',
            '',
            line,
            flags=re.IGNORECASE
        ).strip()


        break

# -------------------
# AGE
# -------------------

# ==========================
# AGE
# ==========================

age = ""

age_match = re.search(
    r'Age\s*[^0-9]*([0-9]{1,3})',
    ag_text,
    re.IGNORECASE
)

if age_match:
    age = age_match.group(1)
# -------------------
# GENDER
# -------------------

gender = ""

ag_upper = ag_text.upper()

if "FEMALE" in ag_upper:
    gender = "Female"
elif "MALE" in ag_upper:
    gender = "Male"

# -------------------
# VOTER ID
# -------------------

voter_id = ""

print("RAW VOTER TEXT:")
print(repr(voter_text))

clean_text = voter_text.upper()

clean_text = clean_text.replace("/", "7")
clean_text = clean_text.replace("\\", "")
clean_text = clean_text.replace(" ", "")
clean_text = clean_text.replace("?","")

voter_match = re.search(
    r'NIE[A-Z0-9]{7}',
    clean_text
)

if voter_match:
    voter_id = voter_match.group()

    prefix = voter_id[:3]
    number = voter_id[3:]

    number = number.replace("S", "3")
    number = number.replace("O", "0")

    voter_id = prefix + number
# -------------------
# RESULT
# -------------------

print("\n===== EXTRACTED DATA =====")

print("Name     :", name)
print("Age      :", age)
print("Gender   :", gender)
print("Voter ID :", voter_id)