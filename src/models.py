from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
import uuid
from datetime import datetime

class ProfileOptions(BaseModel):
    sample_rows: Optional[int] = Field(None, description="Number of rows to sample for profiling. If not provided, full dataset is used.")
    random_sample: Optional[bool] = Field(False, description="If true, use random sampling instead of first N rows.")
    delimiter: Optional[str] = Field(None, description="CSV delimiter (e.g., ',', ';', '\t'). If not provided, auto-detected.")
    encoding: Optional[str] = Field(None, description="CSV encoding (e.g., 'utf-8', 'iso-8859-1'). If not provided, auto-detected.")
    has_header: Optional[bool] = Field(None, description="Whether the CSV has a header row. If not provided, auto-detected.")
    null_values: Optional[List[str]] = Field(None, description="List of strings to be considered as null values.")
    transformations: Optional[Dict[str, Any]] = Field(None, description="Advanced transformation steps (e.g., {'trim_whitespace': True}).")
    schema_override: Optional[Dict[str, str]] = Field(None, description="Optional schema to override auto-detection.")

class SubmitProfileRequest(BaseModel):
    url: Optional[str] = Field(None, description="URL to a public CSV file.")
    options: Optional[ProfileOptions] = Field(None, description="Profiling options.")

class ColumnStats(BaseModel):
    type: str
    completeness: float
    unique_count: int
    top_k_values: Optional[List[Dict[str, Any]]] = None
    entropy: Optional[float] = None
    mean: Optional[float] = None
    std: Optional[float] = None
    median: Optional[float] = None
    percentiles: Optional[Dict[str, float]] = None
    min: Optional[Any] = None
    max: Optional[Any] = None
    skew: Optional[float] = None
    outliers: Optional[int] = None
    date_range: Optional[Dict[str, Any]] = None

class DataQualityIssue(BaseModel):
    rule_name: str
    description: str
    column: Optional[str] = None
    severity: str
    sample_rows: Optional[List[Dict[str, Any]]] = None

class ProfileResult(BaseModel):
    profile_id: uuid.UUID
    dataset_name: str
    row_count: int
    column_count: int
    duplicate_rows: int
    columns: Dict[str, ColumnStats]
    data_quality_issues: List[DataQualityIssue]
    recommendations: List[Dict[str, Any]]
    generated_at: datetime
    source_info: Dict[str, Any]
    audit_info: Dict[str, Any]

class JobStatusEnum(str, BaseModel):
    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"

class JobResponse(BaseModel):
    job_id: uuid.UUID
    status: JobStatusEnum
    profile_id: Optional[uuid.UUID] = None
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    metrics: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None

class DatasetSummary(BaseModel):
    dataset_id: uuid.UUID
    dataset_name: str
    latest_profile_id: Optional[uuid.UUID] = None
    last_profiled_at: Optional[datetime] = None
    owner: str

