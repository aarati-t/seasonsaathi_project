import boto3
import re
import uuid

AWS_REGION = "eu-west-1"
S3_BUCKET = "bharat-aat-s3-ocr"

textract = boto3.client("textract", region_name=AWS_REGION)
s3 = boto3.client("s3", region_name=AWS_REGION)


# -------------------------
# OCR ENTRY FUNCTION
# -------------------------

def extract_soil_data(file_path):

    if file_path.lower().endswith(".pdf"):
        text = textract_pdf(file_path)
    else:
        text = textract_image(file_path)

    soil_data = parse_soil_report(text)

    return {
        "raw_text": text,
        "soil_data": soil_data
    }


# -------------------------
# IMAGE OCR
# -------------------------

def textract_image(file_path):

    with open(file_path, "rb") as f:
        img = f.read()

    response = textract.detect_document_text(
        Document={"Bytes": img}
    )

    lines = []

    for block in response["Blocks"]:
        if block["BlockType"] == "LINE":
            lines.append(block["Text"])

    return "\n".join(lines)


# -------------------------
# PDF OCR (via S3)
# -------------------------

def textract_pdf(file_path):

    key = f"soil_reports/{uuid.uuid4()}.pdf"

    s3.upload_file(file_path, S3_BUCKET, key)

    response = textract.detect_document_text(
        Document={
            "S3Object": {
                "Bucket": S3_BUCKET,
                "Name": key
            }
        }
    )

    lines = []

    for block in response["Blocks"]:
        if block["BlockType"] == "LINE":
            lines.append(block["Text"])

    return "\n".join(lines)


# -------------------------
# SIMPLE SOIL PARSER (~20 lines)
# -------------------------

def parse_soil_report(text):

    text = text.lower()

    def find_value(pattern):
        match = re.search(pattern, text)
        return float(match.group(1)) if match else None

    ph = find_value(r"ph\s*[:\-]?\s*([0-9.]+)")
    nitrogen = find_value(r"nitrogen\s*[:\-]?\s*([0-9.]+)")
    phosphorus = find_value(r"phosphorus\s*[:\-]?\s*([0-9.]+)")
    potassium = find_value(r"potassium\s*[:\-]?\s*([0-9.]+)")

    soil_type = "unknown"

    if ph:
        if ph < 6:
            soil_type = "acidic"
        elif ph > 7.5:
            soil_type = "alkaline"
        else:
            soil_type = "neutral"

    return {
        "soil_type": soil_type,
        "ph": ph,
        "nitrogen": nitrogen,
        "phosphorus": phosphorus,
        "potassium": potassium
    }