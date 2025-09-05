from fastapi import FastAPI, UploadFile, Form, File, BackgroundTasks
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import shutil
import json
import uuid

from processorhelper import process_file, UPLOAD_DIR, RESULTS_DIR

app = FastAPI()

# Allow CORS for frontend dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/upload/")
async def upload_file(
    background_tasks: BackgroundTasks,
    file: UploadFile,
    group_by: str = Form("product"),
    agg_by: str = Form("gross_profit")
):
    file_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / f"{file_id}_{file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    result_file = RESULTS_DIR / f"{file_id}.json"
    background_tasks.add_task(process_file, file_path, group_by, agg_by, result_file)
    return {"status": "processing", "result_file": f"{file_id}.json"}


@app.get("/results/")
async def get_results(result_file: str):
    file_path = RESULTS_DIR / result_file
    if not file_path.exists():
        return {"status": "pending"}
    with open(file_path) as f:
        result_json = json.load(f)
    return {"status": "done", **result_json}
