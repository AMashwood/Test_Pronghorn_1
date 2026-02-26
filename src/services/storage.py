import uuid
from typing import Dict, Any, Optional
from datetime import datetime
from models import JobResponse, ProfileResult, JobStatusEnum, DatasetSummary
from utils.logger import logger

# In-memory storage for MVP
jobs: Dict[uuid.UUID, JobResponse] = {}
profiles: Dict[uuid.UUID, ProfileResult] = {}
datasets: Dict[uuid.UUID, DatasetSummary] = {}

async def store_job(job_id: uuid.UUID, status: JobStatusEnum, dataset_name: str, owner: str) -> None:
    job = JobResponse(
        job_id=job_id,
        status=status,
        started_at=datetime.now(),
        dataset_name=dataset_name,
        owner=owner
    )
    jobs[job_id] = job
    logger.info(f"Job {job_id} stored with status {status}", job_id=job_id, status=status)

async def update_job_status(job_id: uuid.UUID, status: JobStatusEnum, profile_id: Optional[uuid.UUID] = None, error_message: Optional[str] = None) -> None:
    if job_id in jobs:
        job = jobs[job_id]
        job.status = status
        if status == JobStatusEnum.SUCCEEDED or status == JobStatusEnum.FAILED:
            job.finished_at = datetime.now()
        if profile_id:
            job.profile_id = profile_id
        if error_message:
            job.error_message = error_message
        jobs[job_id] = job
        logger.info(f"Job {job_id} updated to status {status}", job_id=job_id, status=status)
    else:
        logger.warning(f"Attempted to update non-existent job {job_id}", job_id=job_id)

async def get_job(job_id: uuid.UUID) -> Optional[JobResponse]:
    return jobs.get(job_id)

async def store_profile(profile_result: ProfileResult, dataset_id: Optional[uuid.UUID] = None) -> None:
    profiles[profile_result.profile_id] = profile_result
    logger.info(f"Profile {profile_result.profile_id} stored.", profile_id=profile_result.profile_id)

    # Update dataset summary
    if dataset_id:
        if dataset_id not in datasets:
            datasets[dataset_id] = DatasetSummary(
                dataset_id=dataset_id,
                dataset_name=profile_result.dataset_name,
                owner=profile_result.audit_info.get("user", "unknown")
            )
        dataset = datasets[dataset_id]
        dataset.latest_profile_id = profile_result.profile_id
        dataset.last_profiled_at = profile_result.generated_at
        datasets[dataset_id] = dataset
        logger.info(f"Dataset {dataset_id} updated with latest profile {profile_result.profile_id}", dataset_id=dataset_id, profile_id=profile_result.profile_id)


async def get_profile(profile_id: uuid.UUID) -> Optional[ProfileResult]:
    return profiles.get(profile_id)

async def list_datasets() -> List[DatasetSummary]:
    return list(datasets.values())

async def get_dataset_by_name(dataset_name: str) -> Optional[DatasetSummary]:
    for ds in datasets.values():
        if ds.dataset_name == dataset_name:
            return ds
    return None
