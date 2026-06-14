from typing import Optional

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import StreamingResponse

from app.domain.schemas import DatasetCreate, DatasetResponse, DatasetListResponse, DatasetUpdate
from app.services.dataset_service import DatasetService

router = APIRouter()


@router.post("/upload", response_model=DatasetResponse)
async def upload_dataset(
    request: Request,
    file: UploadFile = File(...),
    solution_name: str = Form(...),
    indicator_type: str = Form(...),
    actual_ph: Optional[float] = Form(None),
    lighting_condition: Optional[str] = Form(None),
    camera_angle: Optional[str] = Form(None),
    distance_cm: Optional[float] = Form(None),
):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    content = await file.read()
    metadata = DatasetCreate(
        solution_name=solution_name,
        indicator_type=indicator_type,
        actual_ph=actual_ph,
        lighting_condition=lighting_condition,
        camera_angle=camera_angle,
        distance_cm=distance_cm,
    )

    service = DatasetService(request.app.state.db)
    return await service.upload(content, file.filename or "image.jpg", metadata)


@router.get("", response_model=DatasetListResponse)
async def list_datasets(
    request: Request,
    page: int = 1,
    page_size: int = 20,
    solution_name: Optional[str] = None,
):
    service = DatasetService(request.app.state.db)
    return await service.list(page=page, page_size=page_size, solution_name=solution_name)


@router.get("/export/csv")
async def export_dataset(request: Request):
    service = DatasetService(request.app.state.db)
    csv_content = await service.export_csv()
    return StreamingResponse(
        iter([csv_content]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=dataset_export.csv"},
    )


@router.get("/{dataset_id}", response_model=DatasetResponse)
async def get_dataset(request: Request, dataset_id: str):
    service = DatasetService(request.app.state.db)
    result = await service.get(dataset_id)
    if not result:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return result


@router.put("/{dataset_id}", response_model=DatasetResponse)
async def update_dataset(request: Request, dataset_id: str, data: DatasetUpdate):
    service = DatasetService(request.app.state.db)
    result = await service.update(dataset_id, data)
    if not result:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return result


@router.delete("/{dataset_id}")
async def delete_dataset(request: Request, dataset_id: str):
    service = DatasetService(request.app.state.db)
    deleted = await service.delete(dataset_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return {"message": "Dataset deleted successfully"}
