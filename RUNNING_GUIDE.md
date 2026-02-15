# Running the Application

## Option 1: Run Locally (Terminal)

Uses your local MySQL instance on localhost:3306

```bash
# Activate virtual environment (if using one)
.venv\Scripts\Activate.ps1

# Run the application
python app.py
```

The app will:
- Use `.env` file configuration
- Connect to `localhost:3306`
- Access your local `retail_db` database

Access at: http://localhost:7860

---

## Option 2: Run in Docker

Uses containerized MySQL with your data loaded

### First Time Setup:

1. **Export your database**:
```bash
mysqldump -u root -p retail_db > init-scripts/retail_db_backup.sql
```

2. **Start Docker containers**:
```bash
docker-compose up -d
```

This will:
- Start MySQL container on port 3307 (external)
- Load your data from `init-scripts/retail_db_backup.sql`
- Start the application container
- Connect app to containerized MySQL

Access at: http://localhost:7860

### Subsequent Runs:

```bash
# Start
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down

# Stop and remove data (fresh start)
docker-compose down -v
```

---

## Key Differences

| Aspect | Local | Docker |
|--------|-------|--------|
| MySQL Location | localhost:3306 | Container (external 3307) |
| Config File | `.env` | `.env.docker` |
| Data Source | Your local MySQL | Containerized MySQL |
| Command | `python app.py` | `docker-compose up -d` |
| Isolation | None | Fully isolated |
| Portability | Requires local setup | Runs anywhere with Docker |

---

## Switching Between Modes

You can run both modes independently:

- **Local mode** doesn't interfere with Docker
- **Docker mode** uses different MySQL port (3307 external)
- Both can run simultaneously if needed

Just make sure to stop one before starting the other on port 7860!
