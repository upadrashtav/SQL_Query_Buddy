# Database Setup Instructions

## Export Your Current Data

Run this command to export your existing retail_db database:

```bash
mysqldump -u root -p retail_db > init-scripts/retail_db_backup.sql
```

Enter your password when prompted: `Gotohell8*`

This will create the SQL dump file in the init-scripts folder that Docker will automatically load.

## What Happens Next

When you run `docker-compose up -d`:
1. MySQL container starts
2. Creates `retail_db` database
3. Automatically loads `init-scripts/retail_db_backup.sql`
4. Your data is ready to use in the containerized MySQL

The init-scripts folder is already mounted in docker-compose.yml, so any .sql files here will be loaded automatically on first startup.
