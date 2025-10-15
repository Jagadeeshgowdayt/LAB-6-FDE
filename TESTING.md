# Testing the Airflow ETL Pipeline

This document explains how to test the ETL pipeline and what to expect.

## Testing Steps

### 1. Start the Services

```bash
# Using the setup script (recommended)
./setup.sh

# Or manually
# Linux/Mac
echo "AIRFLOW_UID=$(id -u)" > .env
# Windows or if id command not available
# echo "AIRFLOW_UID=50000" > .env

docker compose up -d
```

### 2. Access Airflow UI

1. Wait 2-3 minutes for services to initialize
2. Open browser: http://localhost:8080
3. Login: `admin` / `admin`

### 3. Configure PostgreSQL Connection

1. Go to **Admin** > **Connections**
2. Click on `postgres_default`
3. Update the connection:
   - **Connection Type**: Postgres
   - **Host**: `postgres`
   - **Schema**: `airflow`
   - **Login**: `airflow`
   - **Password**: `airflow`
   - **Port**: `5432`
4. Click **Test** to verify, then **Save**

### 4. Run the ETL Pipeline

1. Go to **DAGs** page
2. Find `etl_users_pipeline`
3. Toggle it **ON** (click the toggle button)
4. Click the **Play** button (▶) and select **Trigger DAG**
5. Click on the DAG name to view execution details
6. Watch the tasks complete:
   - `create_table` (creates PostgreSQL table)
   - `clean_data` (cleans CSV data)
   - `load_to_postgres` (loads cleaned data)

### 5. Verify the Results

#### View Logs in Airflow UI

Click on each task to see the logs:

**clean_data task logs** will show:
```
Original data shape: (20, 2)
Cleaned data shape: (13, 2)
```

This shows that 7 rows were removed during cleaning!

#### Connect to PostgreSQL

```bash
docker compose exec postgres psql -U airflow -d airflow
```

Then run:
```sql
-- View all cleaned data
SELECT * FROM final_users;

-- Count records
SELECT COUNT(*) FROM final_users;

-- View specific users
SELECT * FROM final_users WHERE name LIKE 'John%';
```

Expected output: 13 clean records

#### Exit PostgreSQL
```sql
\q
```

## What Gets Cleaned?

### Original Data Issues (20 rows)

The `data/users.csv` file contains:
- ✅ Valid entries: 13 rows
- ❌ Extra whitespace: 7 rows (all get cleaned)
- ❌ Mixed case emails: 5 rows (normalized to lowercase)
- ❌ Missing names: 3 rows (removed)
- ❌ Invalid emails: 4 rows (removed)

### Cleaning Process

1. **Whitespace Removal**
   - Before: `"  Jane Smith  "` → After: `"Jane Smith"`
   - Before: `"  JANE.SMITH@EXAMPLE.COM  "` → After: `"JANE.SMITH@EXAMPLE.COM"`

2. **Email Normalization**
   - Before: `"JANE.SMITH@EXAMPLE.COM"` → After: `"jane.smith@example.com"`
   - Before: `"DAVID.LEE@EXAMPLE.COM"` → After: `"david.lee@example.com"`

3. **Invalid Entry Removal**
   - Missing names: `""` → Removed
   - Invalid emails: `"bob@invalid"`, `"frank.miller@"`, `"larry@"` → Removed
   - Malformed: `"not-an-email"` → Removed

4. **Duplicate Removal**
   - If same email appears twice, keeps first occurrence only

### Final Result

**Input**: 20 messy rows  
**Output**: 13 clean rows in `final_users` table

Clean data includes:
```
name                | email
--------------------|--------------------------------
John Doe           | john.doe@example.com
Jane Smith         | jane.smith@example.com
Alice Williams     | alice.williams@example.com
Charlie Brown      | charlie.brown@example.com
David Lee          | david.lee@example.com
Emma Davis         | emma.davis@example.com
George Wilson      | george.wilson@example.com
Helen Taylor       | helen.taylor@example.com
Isabel Martinez    | isabel.martinez@example.com
Jack Anderson      | jack.anderson@example.com
Kate Thomas        | kate.thomas@example.com
Mary White         | mary.white@example.com
Nathan Harris      | nathan.harris@example.com
```

## Troubleshooting

### Services won't start
```bash
# Check Docker status
docker ps

# View logs
docker compose logs airflow-webserver
docker compose logs airflow-scheduler
docker compose logs postgres

# Restart services
docker compose down
docker compose up -d
```

### DAG not appearing
```bash
# Check DAG validation
docker compose exec airflow-webserver airflow dags list

# Check for errors
docker compose exec airflow-webserver airflow dags list-import-errors

# Wait a few minutes for scheduler to scan
```

### Connection test fails
- Ensure host is `postgres` (not `localhost`)
- Verify all credentials are correct
- Wait for PostgreSQL to be fully started

### Permission errors
```bash
# Fix folder permissions
sudo chown -R $(id -u):$(id -g) logs/ dags/ plugins/ data/

# Or recreate with correct user
echo "AIRFLOW_UID=$(id -u)" > .env
docker compose down -v
docker compose up -d
```

## Cleaning Up

### Stop services but keep data
```bash
docker compose down
```

### Remove everything (including database)
```bash
docker compose down -v
```

### Start fresh
```bash
docker compose down -v
rm -rf logs/*
./setup.sh
```

## Expected Timeline

- **First start**: 5-10 minutes (builds image, initializes database)
- **Subsequent starts**: 1-2 minutes
- **DAG execution**: 10-30 seconds

## Verification Checklist

- [ ] Docker and Docker Compose installed
- [ ] Services started successfully
- [ ] Airflow UI accessible at http://localhost:8080
- [ ] Logged in with admin/admin
- [ ] postgres_default connection configured
- [ ] etl_users_pipeline DAG visible
- [ ] DAG toggled ON
- [ ] DAG triggered successfully
- [ ] All 3 tasks completed (green)
- [ ] PostgreSQL contains 13 clean records
- [ ] Data looks correct in final_users table
