#!/bin/sh
# wait-for-mysql.sh - Wait for MySQL to be ready before starting the app

echo "Waiting for MySQL to be ready..."

# Wait for MySQL to accept connections
max_attempts=60
attempt=0

while [ $attempt -lt $max_attempts ]; do
    if nc -z localhost 3306 2>/dev/null; then
        echo "MySQL port is open, waiting for database to be ready..."
        # Give MySQL extra time to finish initialization
        sleep 10
        echo "MySQL is ready! Starting application..."
        exec python app.py
        exit 0
    fi
    
    attempt=$((attempt + 1))
    echo "Attempt $attempt/$max_attempts: MySQL not ready yet..."
    sleep 2
done

echo "ERROR: MySQL did not become ready in time"
exit 1
