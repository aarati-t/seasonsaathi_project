from fastapi import FastAPI, Form, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from mangum import Mangum

from models import AnalyzeRequest, AnalyzeResponse
from service import analyze_request
import os

print("SYS PATH:", sys.path)
print("APP FILES:", os.listdir('/var/task/app'))
print("TASK FILES:", os.listdir('/var/task'))

app = FastAPI(title='SeasonSaathi API', version='1.0.0')

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)


@app.get('/health')
def health():
    return {'ok': True, 'service': 'seasonsaathi-api'}


@app.post("/api/v1/analyze")
async def analyze(
    farmer_id: str = Form(...),
    crop: str = Form(...),
    irrigation: str = Form(...),
    village: str = Form(...),
    question: str = Form(...),
    machinery: str = Form("unknown"),
    soil_report: UploadFile | None = File(None)
):

    payload = {
        "farmer_id": farmer_id,
        "crop": crop,
        "irrigation": irrigation,
        "village": village,
        "question": question,
        "machinery": machinery
    }

    if soil_report:
        UPLOAD_DIR = "/tmp" if os.getenv("AWS_EXECUTION_ENV") else "uploads"
        os.makedirs(UPLOAD_DIR, exist_ok=True)

        filename = os.path.basename(soil_report.filename).replace(" ", "_")
        path = os.path.join(UPLOAD_DIR, filename)

        with open(path, "wb") as f:
            f.write(await soil_report.read())

        payload["soil_report_path"] = path

    return analyze_request(payload)

handler = Mangum(app)
lambda_handler = handler
