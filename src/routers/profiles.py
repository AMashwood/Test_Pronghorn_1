from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, BackgroundTasks
from typing import Optional, List
import uuid
import httpx
from starlette.responses import JSONResponse, Response
from starlette.status import HTTP_202_ACCEPTED
from datetime import datetime

from models import SubmitProfileRequest, ProfileOptions, JobResponse, ProfileResult, JobStatusEnum, DatasetSummary
from services import profiler, storage, auth
from utils.logger import logger
from config import settings

router = APIRouter(prefix="/api/v1/profiles", tags=["Profiles"], dependencies=[Depends(auth.get_api_key)])
profiles_router = APIRouter(prefix="/api/v1", tags=["Profiles"], dependencies=[Depends(auth.get_api_key)]) # For dataset specific routes

@router.post("/", response_model=JobResponse)
async def submit_profile_job(
    background_tasks: BackgroundTasks,
    file: Optional[UploadFile] = File(None, description="CSV file to upload"),
    url: Optional[str] = Form(None, description="URL to a public CSV file"),
    options_json: Optional[str] = Form(None, alias="options", description="JSON string of profiling options")
) -> JobResponse:
    user_id = "authenticated_user" # In a real app, get from auth token
    job_id = uuid.uuid4()
    dataset_name = file.filename if file else (url.split('/')[-1] if url else f"dataset-{job_id}")

    options = ProfileOptions.model_validate_json(options_json) if options_json else ProfileOptions()

    if not file and not url:
        raise HTTPException(status_code=400, detail="Either a file or a URL must be provided.")

    if file and url:
        raise HTTPException(status_code=400, detail="Cannot provide both a file and a URL.")

    file_content = None
    if file:
        if file.size > settings.MAX_FILE_SIZE_MB * 1024 * 1024:
            logger.warning(f"File upload exceeds max size for job {job_id}", job_id=job_id, file_size=file.size)
            raise HTTPException(status_code=413, detail=f"File size exceeds {settings.MAX_FILE_SIZE_MB}MB limit.")
        file_content = await file.read()
        logger.info(f"Received file upload for job {job_id}", job_id=job_id, filename=file.filename)
    elif url:
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(url)
                response.raise_for_status()
                file_content = response.content
                if len(file_content) > settings.MAX_FILE_SIZE_MB * 1024 * 1024:
                    logger.warning(f"URL content exceeds max size for job {job_id}", job_id=job_id, url=url, content_size=len(file_content))
                    raise HTTPException(status_code=413, detail=f"URL content size exceeds {settings.MAX_FILE_SIZE_MB}MB limit.")
            logger.info(f"Fetched CSV from URL for job {job_id}", job_id=job_id, url=url)
        except httpx.RequestError as e:
            logger.error(f"Failed to fetch CSV from URL for job {job_id}: {e}", job_id=job_id, url=url, error=str(e))
            raise HTTPException(status_code=400, detail=f"Failed to fetch CSV from URL: {e}")
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error fetching CSV from URL for job {job_id}: {e.response.status_code}", job_id=job_id, url=url, status_code=e.response.status_code)
            raise HTTPException(status_code=e.response.status_code, detail=f"HTTP error fetching CSV from URL: {e}")

    await storage.store_job(job_id, JobStatusEnum.QUEUED, dataset_name, user_id)
    
    # Check if dataset already exists to get its ID
    existing_dataset = await storage.get_dataset_by_name(dataset_name)
    dataset_id = existing_dataset.dataset_id if existing_dataset else uuid.uuid4()

    background_tasks.add(process_profiling_job, job_id, file_content, dataset_name, options, user_id, dataset_id)

    logger.info(f"Profiling job {job_id} submitted and queued.", job_id=job_id)
    return JobResponse(job_id=job_id, status=JobStatusEnum.QUEUED, profile_id=None)

async def process_profiling_job(
    job_id: uuid.UUID,
    file_content: bytes,
    dataset_name: str,
    options: ProfileOptions,
    user_id: str,
    dataset_id: uuid.UUID
):
    await storage.update_job_status(job_id, JobStatusEnum.RUNNING)
    try:
        profile_id, profile_result = await profiler.run_profiling_job(job_id, file_content, dataset_name, options, user_id)
        await storage.store_profile(profile_result, dataset_id)
        await storage.update_job_status(job_id, JobStatusEnum.SUCCEEDED, profile_id=profile_id)
    except Exception as e:
        await storage.update_job_status(job_id, JobStatusEnum.FAILED, error_message=str(e))

@router.get("/{job_id}", response_model=JobResponse)
async def get_profiling_job_status(job_id: uuid.UUID) -> JobResponse:
    job = await storage.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")
    logger.info(f"Retrieved status for job {job_id}", job_id=job_id, status=job.status)
    return job

@router.get("/{profile_id}/results", response_model=ProfileResult)
async def get_profile_results(profile_id: uuid.UUID) -> ProfileResult:
    profile = await storage.get_profile(profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found.")
    logger.info(f"Retrieved results for profile {profile_id}", profile_id=profile_id)
    return profile

@profiles_router.get("/datasets", response_model=List[DatasetSummary])
async def list_all_datasets() -> List[DatasetSummary]:
    datasets_list = await storage.list_datasets()
    logger.info(f"Listing all datasets. Found {len(datasets_list)}.", count=len(datasets_list))
    return datasets_list

@router.get("/{profile_id}/report", response_class=Response)
async def download_profile_report(profile_id: uuid.UUID, format: str = "json"):
    profile = await storage.get_profile(profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found.")

    if format == "json":
        content = profile.model_dump_json(indent=2).encode('utf-8')
        logger.info(f"Downloading JSON report for profile {profile_id}", profile_id=profile_id, format=format)
        return Response(content=content, media_type="application/json", headers={
            "Content-Disposition": f"attachment; filename=\"profile_{profile_id}.json\""
        })
    elif format == "pdf" or format == "png":
        # Placeholder for PDF/PNG generation - requires a dedicated reporting library
        logger.warning(f"PDF/PNG report generation not implemented for profile {profile_id}", profile_id=profile_id, format=format)
        raise HTTPException(status_code=501, detail=f"Report format '{format}' not yet supported. Only JSON is available.")
    else:
        raise HTTPException(status_code=400, detail="Unsupported report format. Choose 'json'.")
