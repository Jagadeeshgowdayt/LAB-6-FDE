FROM apache/airflow:2.7.1-python3.9

USER root
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

USER airflow

# Install pandas and other required Python packages
RUN pip install --no-cache-dir \
    pandas==2.0.3 \
    psycopg2-binary==2.9.7 \
    apache-airflow-providers-postgres==5.6.0
