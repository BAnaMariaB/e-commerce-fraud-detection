

# Data science in Production

## Overview

This project implements a data pipeline and prediction system
using  Data Engineering and MLOps tools.

It includes: - Data ingestion with validation (Great Expectations) -
Automated pipelines (Apache Airflow) - Model serving (FastAPI) - User
interface (Streamlit) - Database storage (PostgreSQL) - Full
containerization (Docker Compose)

The system simulates a fraud detection pipeline.

## Prerequisites

-   Docker\
-   Docker Compose\
-   Git

## Setup Instructions

### 1. Clone repo

git clone `git@github.com:nimishabusanwiar/dsp_project.git`{=html}
cd dsp_project <br>

### 2. Create .env

cp .env.example .env

Fill with: <br>
POSTGRES_USER=postgres POSTGRES_PASSWORD=postgres
POSTGRES_DB=app_db AIRFLOW_DB=airflow_db
DATABASE_URL=postgresql://postgres:postgres@db:5432/app_db
AIRFLOW\_\_DATABASE\_\_SQL_ALCHEMY_CONN=postgresql+psycopg2://postgres:postgres@db:5432/airflow_db
MODEL_PATH=/app/model_service/artifacts/model.pkl TEAMS_WEBHOOK_URL=
AIRFLOW\_\_CORE\_\_FERNET_KEY=E0Rm2SnOMzffKzebTZG8m8X3c6h5GdlZQnoiB3rfGDE=

### 3. Start services

docker compose up --build -d

### 4. Check containers

docker compose ps

### 5. Verify Airflow connection

docker compose exec airflow-webserver airflow connections getpostgres_default

## Data Preparation

**Pause ingestion:** <br>
docker compose exec airflow-webserver airflow dags pause data_ingestion_pipeline
<br>

**Split data:** <br>
docker compose exec airflow-webserver python /opt/airflow/scripts/split_data.py --input_path /opt/airflow/data/original_data/transactions.csv --output_folder /opt/airflow/data/raw_data --n_files 30
<br>

**Inject errors:** <br>
docker compose exec airflow-webserver bash -c 'for i in 0 2 4 6 8 10 12 14; do python /opt/airflow/scripts/inject_errors.py --input_path /opt/airflow/data/raw_data data_part\_${i}.csv --output_path /opt/airflow/data/raw_data/data_part_${i}.csv --error_prob 0.15; done'
<br>

## Run Pipelines

docker compose exec airflow-webserver airflow dags unpause data_ingestion_pipeline  <br>
docker compose exec airflow-webserver airflow dags unpause prediction_pipeline <br>

## Get Airflow admin password

**Linux / Mac** <br>
docker compose logs airflow-webserver | grep "Password for user"

<br>
**Windows PowerShell**<br>
docker compose logs airflow-webserver | Select-String "Password for user"

## Access

Streamlit: http://localhost:8501\
FastAPI: http://localhost:8000/docs\
Airflow: http://localhost:8081

## Commands

### View logs
docker compose logs -f
### Restart services
docker compose restart
### Stop services
docker compose down
### Full reset (⚠️ deletes everything)
docker compose down -v <br>
docker compose up --build -d


# E- Commerce Fraud Detection 

The system includes:

 1.A FastAPI - API serving predictions with at least /health and /predict endpoints
 
 2.Streamlit webapp - prediction page that calls the API
 
 3.PostgreSQL database - predictions table, API reads/writes via SQLAlchemy
 
 4.Docker Compose - all 3 services running together with docker compose up
 
 5.Data splitting script - takes a dataset and splits it into N files in raw_data
 
 6.Data error injection script - takes a clean dataset and injects errors with configurable probability ( 7 error types)
 
 All services run together using Docker Compose.

## Tech Stack Used 

  FastAPI  
  Streamlit  
  PostgreSQL  
  SQLAlchemy  
  Docker & Docker Compose  

## Features

### API Endpoints

 1.`GET /health`  
  Health check endpoint for container readiness.

 2.`GET /predictions`  
  Retrieves previously stored predictions.

 3.`POST /predict` (Single Prediction)  
  Accepts feature input for a single sample.  
  Returns prediction and stores it in the database.

 4.`POST /predict` (Batch Prediction)  
  Accepts multiple records in a single request.  
  Returns predictions for all records and stores them in the database

## Streamlit Web App

The web application:

  Checks API health
  Sends prediction requests to the API
  Displays prediction results
  Displays past predictions


All interactions go through the API.

## Database

PostgreSQL stores:

- Input features
  
- Prediction results
  
- Timestamps

The API interacts with the database using SQLAlchemy ORM.


## Utility Scripts

### 1.Data Splitting
`scripts/split_data.py`

Splits a dataset into N smaller files inside a target directory.

### 2.Error Injection
`scripts/inject_errors.py`

Injects configurable data quality issues (minimum 7 error types including nulls, invalid ranges, datatype issues, duplicates, and schema errors).

## For Running the Project

### 1.Build and Start Services

     - docker compose up --build

### 2.Access Services

- Streamlit: http://localhost:8501
  
- API: http://localhost:8000
    
- PostgreSQL: runs internally within Docker network  

## Note :

 1.All services are containerized.
 
 2.Services communicate via Docker network.
 
 3.No direct model access from the web application.



