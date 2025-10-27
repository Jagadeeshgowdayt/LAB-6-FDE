# LAB-6-FDE - Airflow ETL Project

A simple Apache Airflow ETL pipeline that reads a messy `users.csv` file, cleans the data, and loads it into a PostgreSQL database.

## Project Overview

This project demonstrates a basic ETL (Extract, Transform, Load) pipeline using:
- **Apache Airflow**: Workflow orchestration
- **Docker & Docker Compose**: Containerization
- **PostgreSQL**: Data storage
- **Pandas**: Data cleaning and transformation

## Features

- Reads messy CSV data with:
  - Extra whitespace
  - Mixed case emails
  - Missing names
  - Invalid email formats
  - Duplicate entries
- Cleans the data by:
  - Trimming whitespace
  - Normalizing email addresses to lowercase
  - Removing rows with missing names
  - Validating email format
  - Removing duplicates
- Loads cleaned data into PostgreSQL `final_users` table

## Project Structure

```
LAB-6-FDE/
├── docker-compose.yml      # Docker Compose configuration for Airflow & PostgreSQL
├── Dockerfile              # Custom Airflow image with pandas installed
├── dags/
│   └── etl_users_dag.py   # Airflow DAG for ETL pipeline
├── data/
│   └── users.csv          # Sample messy users data
├── logs/                  # Airflow logs (created automatically)
├── plugins/               # Airflow plugins (if needed)
└── README.md              # This file
```

## Prerequisites

- Docker (20.10 or higher)
- Docker Compose (1.29 or higher)
- At least 4GB of RAM allocated to Docker

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/Jagadeeshgowdayt/LAB-6-FDE.git
cd LAB-6-FDE
```

### 2. Set Environment Variables

On Linux/Mac:
```bash
echo -e "AIRFLOW_UID=$(id -u)" > .env
```

On Windows (PowerShell):
```powershell
echo "AIRFLOW_UID=50000" > .env
```

### 3. Start the Services

```bash
docker-compose up -d
```

This will:
- Build the custom Airflow image with pandas
- Start PostgreSQL database
- Initialize Airflow database
- Create an admin user (username: `admin`, password: `admin`)
- Start Airflow webserver and scheduler

### 4. Access Airflow UI

1. Wait for services to start (about 2-3 minutes)
2. Open your browser and go to: http://localhost:8080
3. Login with:
   - **Username**: `admin`
   - **Password**: `admin`

### 5. Configure PostgreSQL Connection

1. In Airflow UI, go to **Admin** > **Connections**
2. Click on `postgres_default` connection
3. Edit with the following details:
   - **Connection Type**: Postgres
   - **Host**: `postgres`
   - **Schema**: `airflow`
   - **Login**: `airflow`
   - **Password**: `airflow`
   - **Port**: `5432`
4. Click **Save**

### 6. Run the ETL Pipeline

1. In Airflow UI, go to **DAGs**
2. Find the `etl_users_pipeline` DAG
3. Toggle it **ON** (unpause)
4. Click the **Play** button and select **Trigger DAG**
5. Click on the DAG name to view execution details

### 7. Verify the Results

Connect to PostgreSQL to verify the data was loaded:

```bash
docker-compose exec postgres psql -U airflow -d airflow
```

Then run:
```sql
SELECT * FROM final_users;
```

You should see the cleaned user data!

## Stopping the Services

```bash
docker-compose down
```

To remove all data (including database):
```bash
docker-compose down -v
```

## DAG Details

### Tasks in the Pipeline

1. **create_table**: Creates the `final_users` table in PostgreSQL
2. **clean_data**: Reads `users.csv`, cleans the data, and validates emails
3. **load_to_postgres**: Loads cleaned data into the `final_users` table

### Data Cleaning Rules

- Remove leading/trailing whitespace from name and email
- Convert emails to lowercase
- Remove rows with missing or empty names
- Validate email format using regex pattern
- Remove duplicate email addresses
- Add timestamp for when the record was created

## Sample Data

The `data/users.csv` file contains intentionally messy data:
- Extra whitespace in names and emails
- Mixed case emails (e.g., UPPERCASE, lowercase)
- Missing names
- Invalid email formats
- Duplicate entries

## Technologies Used

- **Apache Airflow 2.7.1**: Workflow orchestration
- **PostgreSQL 13**: Relational database
- **Python 3.9**: Programming language
- **Pandas 2.0.3**: Data manipulation library
- **Docker & Docker Compose**: Containerization

## Troubleshooting

### Services won't start
- Ensure Docker is running
- Check if ports 8080 and 5432 are available
- Increase Docker memory allocation to at least 4GB

### DAG not appearing
- Check `dags/` folder permissions
- Wait a few minutes for Airflow to scan for DAGs
- Check scheduler logs: `docker-compose logs airflow-scheduler`

### Connection errors
- Ensure `postgres_default` connection is configured correctly
- Wait for PostgreSQL to be healthy before running DAG

### Permission errors
- Make sure the `.env` file has the correct `AIRFLOW_UID`
- Run: `sudo chown -R $(id -u):$(id -g) logs/ dags/ plugins/ data/`

## License

This project is for educational purposes.