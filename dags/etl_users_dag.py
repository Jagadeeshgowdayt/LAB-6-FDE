"""
ETL DAG to clean messy users.csv and load into PostgreSQL
"""
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.providers.postgres.hooks.postgres import PostgresHook
from airflow.providers.postgres.operators.postgres import PostgresOperator
import pandas as pd
import re


# Default arguments for the DAG
default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}


def clean_data(**context):
    """
    Read users.csv, clean the data, and save cleaned data
    """
    # Read the CSV file
    df = pd.read_csv('/opt/airflow/data/users.csv')
    
    print(f"Original data shape: {df.shape}")
    print(f"Original data:\n{df.head(10)}")
    
    # Clean the data
    # 1. Strip whitespace from all string columns
    df['name'] = df['name'].str.strip()
    df['email'] = df['email'].str.strip()
    
    # 2. Convert email to lowercase
    df['email'] = df['email'].str.lower()
    
    # 3. Remove rows with missing name
    df = df[df['name'].notna() & (df['name'] != '')]
    
    # 4. Validate email format using regex
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    df = df[df['email'].apply(lambda x: bool(re.match(email_pattern, str(x))))]
    
    # 5. Remove duplicate emails
    df = df.drop_duplicates(subset=['email'], keep='first')
    
    # 6. Reset index
    df = df.reset_index(drop=True)
    
    print(f"Cleaned data shape: {df.shape}")
    print(f"Cleaned data:\n{df}")
    
    # Push cleaned data to XCom for next task
    context['task_instance'].xcom_push(key='cleaned_data', value=df.to_dict('records'))
    
    return f"Cleaned {len(df)} records"


def load_to_postgres(**context):
    """
    Load cleaned data into PostgreSQL final_users table
    """
    # Get cleaned data from XCom
    cleaned_data = context['task_instance'].xcom_pull(task_ids='clean_data', key='cleaned_data')
    
    if not cleaned_data:
        print("No cleaned data to load")
        return "No data to load"
    
    # Convert back to DataFrame
    df = pd.DataFrame(cleaned_data)
    
    print(f"Loading {len(df)} records to PostgreSQL")
    
    # Get PostgreSQL connection
    pg_hook = PostgresHook(postgres_conn_id='postgres_default')
    engine = pg_hook.get_sqlalchemy_engine()
    
    # Load data to PostgreSQL
    df.to_sql('final_users', engine, if_exists='replace', index=False)
    
    print(f"Successfully loaded {len(df)} records to final_users table")
    
    return f"Loaded {len(df)} records"


# Define the DAG
with DAG(
    'etl_users_pipeline',
    default_args=default_args,
    description='ETL pipeline to clean users.csv and load to PostgreSQL',
    schedule_interval=None,  # Manual trigger only
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=['etl', 'users', 'postgres'],
) as dag:
    
    # Task 1: Create table in PostgreSQL
    create_table = PostgresOperator(
        task_id='create_table',
        postgres_conn_id='postgres_default',
        sql="""
        CREATE TABLE IF NOT EXISTS final_users (
            name VARCHAR(255) NOT NULL,
            email VARCHAR(255) NOT NULL UNIQUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """,
    )
    
    # Task 2: Clean the data
    clean_data_task = PythonOperator(
        task_id='clean_data',
        python_callable=clean_data,
    )
    
    # Task 3: Load to PostgreSQL
    load_data_task = PythonOperator(
        task_id='load_to_postgres',
        python_callable=load_to_postgres,
    )
    
    # Define task dependencies
    create_table >> clean_data_task >> load_data_task
