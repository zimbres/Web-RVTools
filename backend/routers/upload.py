import io
from fastapi import APIRouter, HTTPException, UploadFile
from services import store
from services.csv_parser import parse_csv_files, parse_zip
from models import UploadResponse

router = APIRouter(prefix="/api")


@router.post("/upload", response_model=UploadResponse)
async def upload_files(files: list[UploadFile]):
    parsed: dict = {}

    for upload in files:
        content = await upload.read()
        filename = upload.filename or ""

        if filename.endswith(".zip"):
            parsed.update(parse_zip(io.BytesIO(content)))
        else:
            parsed.update(
                parse_csv_files([(filename, io.BytesIO(content))])
            )

    if not parsed:
        raise HTTPException(
            status_code=422,
            detail="No RVTools CSV files found. Files must be named RVTools_tab*.csv.",
        )

    store.set_store(parsed, "csv")
    tabs = store.get_tabs()
    return UploadResponse(source="csv", tabs=tabs, tab_count=len(tabs))


@router.delete("/upload")
def delete_upload():
    store.clear_store()
    return {"status": "cleared"}
