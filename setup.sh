#!/bin/bash

# Setup script for Airflow ETL Project
# This script helps initialize the environment and start the services

set -e

echo "=========================================="
echo "Airflow ETL Project - Setup Script"
echo "=========================================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi
echo "✅ Docker is installed: $(docker --version)"

# Check if Docker Compose is installed
if ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi
echo "✅ Docker Compose is installed: $(docker compose version)"

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo ""
    echo "Creating .env file..."
    if [[ "$OSTYPE" == "linux-gnu"* ]] || [[ "$OSTYPE" == "darwin"* ]]; then
        echo "AIRFLOW_UID=$(id -u)" > .env
    else
        echo "AIRFLOW_UID=50000" > .env
    fi
    echo "✅ Created .env file with AIRFLOW_UID=$(cat .env | cut -d= -f2)"
else
    echo "✅ .env file already exists"
fi

# Create necessary directories
echo ""
echo "Creating necessary directories..."
mkdir -p dags logs plugins data
echo "✅ Directories created"

# Validate docker-compose.yml
echo ""
echo "Validating docker-compose.yml..."
docker compose config > /dev/null 2>&1
echo "✅ docker-compose.yml is valid"

# Build and start services
echo ""
echo "=========================================="
echo "Starting services..."
echo "=========================================="
echo ""
echo "This will take several minutes on first run..."
echo ""

docker compose up -d

echo ""
echo "=========================================="
echo "Waiting for services to be ready..."
echo "=========================================="
echo ""
echo "This may take 2-3 minutes..."

# Wait for Airflow webserver to be ready
MAX_RETRIES=60
RETRY_COUNT=0
while [ $RETRY_COUNT -lt $MAX_RETRIES ]; do
    if docker compose ps | grep -q "airflow-webserver.*running"; then
        if curl -s http://localhost:8080/health > /dev/null 2>&1; then
            echo ""
            echo "✅ Airflow webserver is ready!"
            break
        fi
    fi
    RETRY_COUNT=$((RETRY_COUNT+1))
    echo -n "."
    sleep 3
done

if [ $RETRY_COUNT -eq $MAX_RETRIES ]; then
    echo ""
    echo "⚠️  Services are starting but may need more time."
    echo "Please wait a few more minutes and check http://localhost:8080"
fi

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "🎉 Airflow is now running!"
echo ""
echo "📊 Access Airflow UI:"
echo "   URL: http://localhost:8080"
echo "   Username: admin"
echo "   Password: admin"
echo ""
echo "📝 Next steps:"
echo "   1. Open http://localhost:8080 in your browser"
echo "   2. Login with admin/admin"
echo "   3. Configure postgres_default connection:"
echo "      - Go to Admin > Connections"
echo "      - Edit postgres_default:"
echo "        Host: postgres"
echo "        Schema: airflow"
echo "        Login: airflow"
echo "        Password: airflow"
echo "        Port: 5432"
echo "   4. Enable and trigger the 'etl_users_pipeline' DAG"
echo ""
echo "📚 To stop services: docker compose down"
echo "📚 To view logs: docker compose logs -f"
echo ""
