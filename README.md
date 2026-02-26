# Data Profile Generator (FastAPI Application)

This project implements a Data Profile Generator as a FastAPI application in Python, addressing the core requirements outlined in the project specification. It supports CSV ingestion, basic preprocessing, automated schema detection, and generates comprehensive data profiles. 

## Project Structure

- `src/main.py`: Main FastAPI application entry point.
- `src/config.py`: Application settings and environment variables.
- `src/models.py`: Pydantic models for API request/response validation.
- `src/routers/profiles.py`: API endpoints for data profiling.
- `src/services/profiler.py`: Core logic for CSV parsing, preprocessing, and profiling using Pandas.
- `src/services/storage.py`: (MVP) In-memory storage for profiles and job states.
- `src/services/auth.py`: Simple API key authentication.
- `src/utils/logger.py`: Structured logging configuration.

## Features Implemented (MVP Scope)

- **CSV Ingestion**: Via file upload (`multipart/form-data`) and public HTTP(S) URL.
- **Basic Preprocessing**: Auto-detection of delimiter, encoding, and header.
- **Automated Schema Detection**: Inference of column names, types, and nullability.
- **Core Profiling Outputs**: Row/column counts, missing values, distinct counts, summary statistics (numeric/categorical), date/time ranges, duplicate rows.
- **Data Quality Rules Summary**: Basic checks based on inferred types.
- **REST API**: Endpoints for submitting profiling jobs, retrieving results, and listing datasets.
- **Audit Log**: Basic logging of job activities.
- **Authentication**: Simple API Key based authentication for API access.
- **Containerized Deployment**: `Dockerfile` provided for easy deployment.

## How to Launch the Full Application

This project consists of a FastAPI backend (API) and a Vue.js frontend (UI). To run the complete application, you need to launch both components.

### 1. Prerequisites

-   Python 3.9+
-   Node.js (LTS recommended) and npm (Node Package Manager)
-   Docker (optional, for containerized deployment of the backend)

### 2. Backend Setup & Run (API)

1.  **Navigate to the project root directory**.
2.  **Create a Python virtual environment** (recommended):
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: .\venv\Scripts\activate
    ```
3.  **Install backend dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
4.  **Create a `.env` file** in the project root with your API key and other settings:
    ```
    API_KEY="your_secret_api_key_here"
    MAX_FILE_SIZE_MB=200
    PROFILE_RETENTION_DAYS=90
    ```
    **Important**: Remember this API_KEY as you will need it for frontend requests.
5.  **Run the FastAPI application**:
    ```bash
    uvicorn src.main:app --reload
    ```
    The backend API will be available at `http://127.0.0.1:8000`.

### 3. Frontend Setup & Run (UI)

1.  **Navigate into the frontend directory**:
    ```bash
    cd frontend
    ```
2.  **Install frontend dependencies**:
    ```bash
    npm install
    ```
3.  **Configure API Base URL** (if different from default):
    Ensure the `frontend/.env` file has the correct backend API URL. By default, it should point to `http://localhost:8000`:
    ```
    VITE_API_BASE_URL=http://localhost:8000/api/v1
    ```
4.  **Run the Vue.js development server**:
    ```bash
    npm run dev
    ```
    The frontend UI will typically be available at `http://localhost:5173` (or similar, as indicated by the `npm run dev` output).

### 4. Full Application Access

Once both the backend (API) and frontend (UI) are running, you can access the Data Profile Generator application through your web browser at the frontend's address (e.g., `http://localhost:5173`). You will need to provide the `API_KEY` configured in your backend's `.env` file to authenticate with the application.

### 5. Backend Containerized Deployment (Docker - Optional)

If you prefer to run the backend using Docker:
1.  **Build the Docker image** (from the project root):
    ```bash
    docker build -t data-profile-generator .
    ```
2.  **Run the Docker container**:
    ```bash
    docker run -d -p 8000:8000 --env-file ./.env data-profile-generator
    ```
    Ensure the `.env` file exists in the project root as described in step 2.4.


## API Documentation

Once the application is running, you can access the interactive API documentation (Swagger UI) at:

`http://127.0.0.1:8000/docs`

## Limitations & Future Enhancements

This MVP implementation focuses on core functionality. Key areas for future work include:

-   **User Interface (UI)**: The specification includes UI requirements (upload page, results dashboard, history page). This Python script provides the backend API; a separate frontend application (e.g., Vue.js, React) would be needed to fulfill these.
-   **Distributed Processing**: For very large files, integration with Dask or Spark workers would be required (NFR4).
-   **Persistent Storage**: Current profile and job data is in-memory. A PostgreSQL database (for metadata) and S3/GCS (for large outputs/transformed data) would be needed (FR7, NFR7, NFR12).
-   **Advanced Authentication/Authorization**: Integration with corporate SSO (SAML/OIDC) and full RBAC (NFR9).
-   **Data Quality Rules Engine**: Expansion of custom rules and failing row samples (FR12).
-   **Recommendations Engine**: Implementation of automatic recommendations (FR14).
-   **Observability**: Full Prometheus metrics, OpenTelemetry tracing, and centralized structured logging (NFR17, NFR18, NFR19).
-   **Robust Error Handling**: More sophisticated retry mechanisms, dead-letter queues (NFR5, NFR6).
-   **Data Governance**: Integration with data catalogs (DGR4) and explicit PII masking (NFR10).
-   **Production Readiness**: Further hardening, security scanning, CI/CD pipeline, and deployment automation (OR1, OR2, OR3).
