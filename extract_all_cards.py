from PIL import Image
import pytesseract
import pandas as pd
import os
import re


# ==========================
# TESSERACT PATH
# ==========================

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

CARDS_FOLDER = "output/detected_cards"

files = [
    f for f in os.listdir(CARDS_FOLDER)
    if f.lower().endswith(".jpg")
]

print("TOTAL IMAGES FOUND:", len(files))

all_data = []
# ==========================
# LOOP THROUGH ALL CARDS
# ==========================

for file in sorted(files):
    if not file.lower().endswith(".jpg"):
        continue

    image_path = os.path.join(
        CARDS_FOLDER,
        file
    )

    try:

        img = Image.open(image_path)

        # ==========================
        # FULL CARD OCR
        # ==========================

        text = pytesseract.image_to_string(
            img,
            config="--psm 6"
        )

        # ==========================
        # VOTER ID OCR
        # ==========================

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

        # ==========================
        # AGE/GENDER OCR
        # ==========================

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
        # ==========================
        # NAME
        # ==========================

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

        # ==========================
        # AGE
        # ==========================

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
        # ==========================
        # GENDER
        # ==========================

        # ==========================
        # GENDER
        # ==========================

        gender = ""

        ag_upper = ag_text.upper()

        if any(x in ag_upper for x in [
            "FEMALE",
            "FEMAL",
            "FEMA1E",
            "FEMAIE"
        ]):
            gender = "Female"

        elif "MALE" in ag_upper:
            gender = "Male"
        # ==========================
        # VOTER ID
        # ==========================

        # ==========================
        # VOTER ID
        # ==========================

        voter_id = ""

        clean_text = voter_text.upper()

        clean_text = clean_text.replace("/", "")
        clean_text = clean_text.replace("\\", "")
        clean_text = clean_text.replace(" ", "")
        clean_text = clean_text.replace("?","")

        voter_match = re.search(
            r'[A-Z]{3}[A-Z0-9]{7}',
            clean_text
        )

        if voter_match:
            voter_id = voter_match.group()

            # First 3 letters (keep unchanged)
            prefix = voter_id[:3]

            # Remaining numeric part
            number = voter_id[3:]

            # OCR corrections only in numeric part
            number = number.replace("Q", "0")
            number = number.replace("O", "0")
            number = number.replace("I", "1")
            number = number.replace("L", "1")
            number = number.replace("S", "5")

            voter_id = prefix + number
        # SAVE RECORD
        # ==========================
        print(
            f"{file} | "
            f"Name={name} | "
            f"Age={age} | "
            f"Gender={gender} | "
            f"VoterID={voter_id}"
        )

        # ==========================
        # VALIDATION
        # ==========================

        valid_record = True

        if name.strip() == "":
            valid_record = False

        if age == "":
            valid_record = False
        elif not age.isdigit():
            valid_record = False
        elif int(age) < 18:
            valid_record = False

        if gender.strip() == "":
            valid_record = False

        if voter_id.strip() == "":
            valid_record = False

        if not re.fullmatch(
                r'[A-Z]{3}[0-9]{7}',
                voter_id
        ):
            valid_record = False

        # ==========================
        # SAVE ONLY VALID RECORDS
        # ==========================

        if valid_record:

            all_data.append({
                "Name": name,
                "Age": age,
                "Gender": gender,
                "Voter_ID": voter_id
            })

            print("VALID:", file)

        else:

            print("SKIPPED:", file)

    except Exception as e:

        print(
            f"Error in {file}: {e}"
        )

# ==========================
# EXPORT TO EXCEL
# ==========================
# ==========================
# EXPORT TO EXCEL
# ==========================

print("\n====================")
print("TOTAL IMAGES FOUND :", len(files))
print("TOTAL RECORDS COLLECTED :", len(all_data))
print("====================")
print("Last processed image:", file)
print("Total records collected:", len(all_data))
df = pd.DataFrame(all_data)

print("\n===== DATAFRAME PREVIEW =====")
print(df.head(10))

# ==========================
# SUMMARY
# ==========================

missing_name = (df["Name"] == "").sum()
missing_age = (df["Age"] == "").sum()
missing_voter = (df["Voter_ID"] == "").sum()

print("\n===== SUMMARY =====")
print("Total Records :", len(df))
print("Missing Names :", missing_name)
print("Missing Ages :", missing_age)
print("Missing Voter IDs :", missing_voter)

# ==========================
# SAVE EXCEL
# ==========================

excel_file = "all_voters.xlsx"

# ==========================
# APPEND TO EXISTING EXCEL
# ==========================

if os.path.exists(excel_file):

    old_df = pd.read_excel(excel_file)

    final_df = pd.concat(
        [old_df, df],
        ignore_index=True
    )

    # Remove duplicate voter IDs
    final_df = final_df.drop_duplicates(
        subset=["Voter_ID"],
        keep="first"
    )

else:

    final_df = df
print("\n===== EXCEL INFO =====")
print("Current Extraction Records :", len(df))
print("Final Excel Records :", len(final_df))

print("Saving to:", os.path.abspath(excel_file))
final_df.to_excel(
    excel_file,
    index=False
)

print("\n====================")
print("EXCEL SAVED SUCCESSFULLY")
print("TOTAL RECORDS WRITTEN :", len(final_df))
print("FILE :", excel_file)
print("====================")
print("\n====================")
print("TOTAL RECORDS IN CURRENT PDF :", len(df))
print("TOTAL RECORDS IN EXCEL :", len(final_df))
print("Excel Saved : all_voters.xlsx")
print("====================")