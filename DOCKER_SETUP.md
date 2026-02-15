# Docker Setup Guide

## Prerequisites
- Docker installed on your system
- Docker Compose installed (usually included with Docker Desktop)

## Quick Start

### 1. Configure Environment Variables

Copy the example environment file:
```bash
cp .env.example .env
```

Edit `.env` and set your values:
- `OPENAI_API_KEY`: Your OpenAI API key
- `MYSQL_PASSWORD`: Your MySQL root password
- `MYSQL_DATABASE`: Your database name

### 2. Build and Run with Docker Compose

**Start all services (app + MySQL):**
```bash
docker-compose up -d
```

**View logs:**
```bash
docker-compose logs -f
```

**Stop services:**
```bash
docker-compose down
```

**Stop and remove volumes:**
```bash
docker-compose down -v
```

### 3. Access the Application

Open your browser and navigate to:
```
http://localhost:7860
```

## Using Existing MySQL Database

If you already have a MySQL database running, you can use just the app container:

### Option 1: Modify docker-compose.yml

Remove the `mysql` service section and update `MYSQL_HOST` in your `.env`:
```env
MYSQL_HOST=your_existing_mysql_host
```

Then run:
```bash
docker-compose up -d mysql-query-whisperer
```

### Option 2: Use Dockerfile directly

**Build the image:**
```bash
docker build -t mysql-query-whisperer .
```

**Run the container:**
```bash
docker run -d \
  --name mysql-query-whisperer \
  -p 7860:7860 \
  -e OPENAI_API_KEY=your_key \
  -e MYSQL_HOST=your_host \
  -e MYSQL_USER=your_user \
  -e MYSQL_PASSWORD=your_password \
  -e MYSQL_DATABASE=your_database \
  -v $(pwd)/vectorstore:/app/vectorstore \
  mysql-query-whisperer
```

## Useful Docker Commands

**View running containers:**
```bash
docker ps
```

**View application logs:**
```bash
docker logs -f mysql-query-whisperer
```

**Restart the application:**
```bash
docker restart mysql-query-whisperer
```

**Execute commands inside container:**
```bash
docker exec -it mysql-query-whisperer bash
```

**Rebuild after code changes:**
```bash
docker-compose up -d --build
```

## Troubleshooting

### Container won't start
1. Check logs: `docker logs mysql-query-whisperer`
2. Verify environment variables in `.env`
3. Ensure MySQL is accessible from the container

### Can't connect to MySQL
- If using `docker-compose`, use `MYSQL_HOST=mysql` (service name)
- If using external MySQL, ensure it accepts connections from Docker network
- Check firewall settings

### Vector store issues
- The vector store will be initialized on first run
- Volumes persist the vector store between container restarts
- To reset: `docker-compose down -v` and restart

## Production Deployment

For production, consider:
1. Use secrets management instead of `.env` file
2. Set up proper logging and monitoring
3. Use a reverse proxy (nginx/traefik) with SSL
4. Configure resource limits in docker-compose.yml
5. Use managed database services instead of containerized MySQL
6. Enable backup strategies for MySQL data volume

## Network Configuration

The application runs on port 7860 by default. To change:

In `docker-compose.yml`:
```yaml
ports:
  - "8080:7860"  # Maps host port 8080 to container port 7860
```

Or when using `docker run`:
```bash
-p 8080:7860
```
