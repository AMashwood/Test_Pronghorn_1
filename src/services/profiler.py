import pandas as pd
import numpy as np
import chardet
import io
from typing import Dict, Any, Optional, List, Tuple
import uuid
from datetime import datetime
import asyncio

from models import ProfileOptions, ProfileResult, ColumnStats, DataQualityIssue
from utils.logger import logger
from services import storage

async def run_profiling_job(
    job_id: uuid.UUID,
    file_content: bytes,
    dataset_name: str,
    options: ProfileOptions,
    user_id: str
) -> Tuple[uuid.UUID, ProfileResult]:
    try:
        logger.info(f"Starting profiling job {job_id} for dataset {dataset_name}", job_id=job_id, dataset_name=dataset_name, user=user_id)

        # 1. Detect encoding, delimiter, header
        detected_encoding = options.encoding or chardet.detect(file_content)['encoding'] or 'utf-8'
        file_str = file_content.decode(detected_encoding)
        
        # Use csv.Sniffer for delimiter detection
        try:
            sniffer = csv.Sniffer()
            dialect = sniffer.sniff(file_str[:1024]) # Sniff first 1KB
            detected_delimiter = options.delimiter or dialect.delimiter
            detected_has_header = options.has_header if options.has_header is not None else sniffer.has_header(file_str[:1024])
        except csv.Error:
            logger.warning(f"CSV Sniffer failed for job {job_id}. Falling back to default delimiter and header detection.", job_id=job_id)
            detected_delimiter = options.delimiter or ','
            detected_has_header = options.has_header if options.has_header is not None else True # Assume header if sniffing fails

        # 2. Load data into DataFrame
        df = await asyncio.to_thread(pd.read_csv,
            io.StringIO(file_str),
            delimiter=detected_delimiter,
            header=0 if detected_has_header else None,
            encoding=detected_encoding,
            na_values=options.null_values or ['NA', '', 'NULL', '-']
        )

        # 3. Apply sampling if specified
        if options.sample_rows and options.sample_rows < len(df):
            if options.random_sample:
                df = df.sample(n=options.sample_rows, random_state=42)
            else:
                df = df.head(options.sample_rows)
        
        logger.info(f"Data loaded and sampled for job {job_id}. Shape: {df.shape}", job_id=job_id, shape=df.shape)

        # 4. Preprocessing & Transformations (basic)
        if options.transformations:
            # Example: trim whitespace for all string columns
            if options.transformations.get('trim_whitespace'):
                for col in df.select_dtypes(include=['object']).columns:
                    df[col] = df[col].str.strip()
            # More transformations can be added here

        # 5. Automated Schema Detection and Type Casting
        inferred_types = {}
        for col in df.columns:
            try:
                # Attempt to infer more specific types
                inferred_series = pd.to_datetime(df[col], errors='coerce')
                if not inferred_series.isna().all() and (inferred_series.notna().sum() / len(df) > 0.8): # majority are dates
                    df[col] = inferred_series
                    inferred_types[col] = 'datetime'
                else:
                    inferred_series = pd.to_numeric(df[col], errors='coerce')
                    if not inferred_series.isna().all() and (inferred_series.notna().sum() / len(df) > 0.8): # majority are numbers
                        df[col] = inferred_series
                        inferred_types[col] = str(df[col].dtype)
                    else:
                        inferred_types[col] = 'string' # Default to string
            except Exception:
                inferred_types[col] = 'string'
        
        # Apply schema override if provided
        if options.schema_override:
            for col, dtype in options.schema_override.items():
                if col in df.columns:
                    try:
                        if dtype == 'datetime':
                            df[col] = pd.to_datetime(df[col], errors='coerce')
                        elif dtype == 'integer':
                            df[col] = pd.to_numeric(df[col], errors='coerce').astype(pd.Int64Dtype())
                        elif dtype == 'float':
                            df[col] = pd.to_numeric(df[col], errors='coerce')
                        elif dtype == 'boolean':
                            df[col] = df[col].astype('bool')
                        inferred_types[col] = dtype
                    except Exception as e:
                        logger.warning(f"Schema override failed for column {col} with type {dtype}: {e}", job_id=job_id, column=col)
                        inferred_types[col] = 'string'


        # 6. Core Profiling & Analytics
        columns_profile: Dict[str, ColumnStats] = {}
        data_quality_issues: List[DataQualityIssue] = []
        
        for col_name in df.columns:
            col_data = df[col_name]
            col_stats = {"type": inferred_types.get(col_name, str(col_data.dtype))}

            # Completeness
            missing_count = col_data.isna().sum()
            col_stats["completeness"] = 1.0 - (missing_count / len(col_data)) if len(col_data) > 0 else 0.0
            
            # Data Quality: Null Threshold
            if col_stats["completeness"] < 0.9: # Example threshold
                data_quality_issues.append(DataQualityIssue(
                    rule_name="HighNullRate",
                    description=f"Column '{col_name}' has a high null rate ({100*(1-col_stats['completeness']):.2f}%).",
                    column=col_name,
                    severity="warning"
                ))

            # Unique Count & Top K
            unique_count = col_data.nunique()
            col_stats["unique_count"] = unique_count
            if unique_count > 0:
                col_stats["top_k_values"] = col_data.value_counts(dropna=True).head(5).to_dict()
            
            # Numeric stats
            if pd.api.types.is_numeric_dtype(col_data):
                col_stats["mean"] = col_data.mean()
                col_stats["std"] = col_data.std()
                col_stats["median"] = col_data.median()
                col_stats["min"] = col_data.min()
                col_stats["max"] = col_data.max()
                col_stats["percentiles"] = col_data.quantile([0.1, 0.25, 0.5, 0.75, 0.9]).to_dict()
                col_stats["skew"] = col_data.skew()
                
                # Outlier detection (IQR method)
                Q1 = col_data.quantile(0.25)
                Q3 = col_data.quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                col_stats["outliers"] = ((col_data < lower_bound) | (col_data > upper_bound)).sum()
            
            # Datetime stats
            if pd.api.types.is_datetime64_any_dtype(col_data):
                col_stats["date_range"] = {"min": str(col_data.min()), "max": str(col_data.max())}
            
            columns_profile[col_name] = ColumnStats(**col_stats)

        # Duplicate rows
        duplicate_rows_count = df.duplicated().sum()

        # Recommendations (basic placeholders)
        recommendations = []
        for col_name, stats in columns_profile.items():
            if stats.completeness < 0.5:
                recommendations.append({"column": col_name, "action": "consider_dropping", "reason": "high_null_rate"})
            if stats.unique_count == len(df) and stats.type in ['integer', 'string']:
                recommendations.append({"column": col_name, "action": "candidate_key", "reason": "all_unique_values"})

        profile_id = uuid.uuid4()
        profile_result = ProfileResult(
            profile_id=profile_id,
            dataset_name=dataset_name,
            row_count=len(df),
            column_count=len(df.columns),
            duplicate_rows=duplicate_rows_count,
            columns=columns_profile,
            data_quality_issues=data_quality_issues,
            recommendations=recommendations,
            generated_at=datetime.now(),
            source_info={
                "type": "upload" if file_content else "url",
                "detected_encoding": detected_encoding,
                "detected_delimiter": detected_delimiter,
                "detected_has_header": detected_has_header
            },
            audit_info={
                "user": user_id,
                "job_id": job_id,
                "timestamp": datetime.now()
            }
        )

        logger.info(f"Profiling job {job_id} completed successfully. Profile ID: {profile_id}", job_id=job_id, profile_id=profile_id)
        return profile_id, profile_result

    except Exception as e:
        logger.error(f"Profiling job {job_id} failed: {e}", job_id=job_id, error=str(e), exc_info=True)
        raise


import csv # Import csv module for sniffer
