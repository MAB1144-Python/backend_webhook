# Django + Docker Setup Commands

## Step 1: Create Project Structure and Files

### 1.1 Create requirements.txt
```bash
# Create requirements.txt file
echo "Django==4.2.7
djangorestframework==3.14.0
django-cors-headers==4.3.1
python-decouple==3.8
psycopg2-binary==2.9.7
gunicorn==21.2.0
whitenoise==6.6.0
celery==5.3.4
redis==5.0.1" > requirements.txt
```

### 1.2 Create Dockerfile
```bash
# Create Dockerfile
echo "FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        postgresql-client \
        build-essential \
        libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/
RUN pip install --upgrade pip
RUN pip install -r requirements.txt

COPY . /app/

RUN adduser --disabled-password --gecos '' appuser
RUN chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

CMD [\"gunicorn\", \"--bind\", \"0.0.0.0:8000\", \"backend.wsgi:application\"]" > Dockerfile
```

### 1.3 Create docker-compose.yml
```bash
# Create docker-compose.yml
echo "version: '3.8'

services:
  web:
    build: .
    command: python manage.py runserver 0.0.0.0:8000
    volumes:
      - .:/app
    ports:
      - \"8000:8000\"
    depends_on:
      - db
      - redis
    environment:
      - DEBUG=1
      - DATABASE_URL=postgresql://postgres:password@db:5432/backend_db
      - REDIS_URL=redis://redis:6379/0
    env_file:
      - .env

  db:
    image: postgres:15
    volumes:
      - postgres_data:/var/lib/postgresql/data/
    environment:
      - POSTGRES_DB=backend_db
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=password
    ports:
      - \"5432:5432\"

  redis:
    image: redis:7-alpine
    ports:
      - \"6379:6379\"

  celery:
    build: .
    command: celery -A backend worker -l info
    volumes:
      - .:/app
    depends_on:
      - db
      - redis
    environment:
      - DATABASE_URL=postgresql://postgres:password@db:5432/backend_db
      - REDIS_URL=redis://redis:6379/0
    env_file:
      - .env

volumes:
  postgres_data:" > docker-compose.yml
```

### 1.4 Create .env file
```bash
# Create .env file
echo "SECRET_KEY=django-insecure-your-secret-key-here-change-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0
DATABASE_URL=postgresql://postgres:password@db:5432/backend_db
REDIS_URL=redis://redis:6379/0
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000" > .env
```

### 1.5 Create .dockerignore
```bash
# Create .dockerignore
echo ".git
.gitignore
README.md
Dockerfile
.dockerignore
node_modules
npm-debug.log
.env
.venv
venv/
__pycache__
.pytest_cache
.coverage" > .dockerignore
```

## Step 2: Build and Create Django Project

### 2.1 Build Docker containers
```bash
docker-compose build
```

### 2.2 Create Django project
```bash
# Create Django project inside the container
docker-compose run --rm web django-admin startproject backend .
```

### 2.3 Update Django settings
After creating the project, you'll need to update the settings.py file manually or use the following command to create a new settings file:

```bash
# Create a backup of original settings
docker-compose run --rm web cp backend/settings.py backend/settings_original.py
```

## Step 3: Run the Project

### 3.1 Start all services
```bash
# Start all services in detached mode
docker-compose up -d
```

### 3.2 Run database migrations
```bash
# Make migrations
docker-compose exec web python manage.py makemigrations

# Apply migrations
docker-compose exec web python manage.py migrate
```

### 3.3 Create superuser
```bash
# Create Django superuser
docker-compose exec web python manage.py createsuperuser
```

### 3.4 Collect static files
```bash
# Collect static files
docker-compose exec web python manage.py collectstatic --noinput
```

## Step 4: Verify Installation

### 4.1 Check running containers
```bash
# Check if all containers are running
docker-compose ps
```

### 4.2 View logs
```bash
# View web service logs
docker-compose logs web

# Follow logs in real-time
docker-compose logs -f web
```

### 4.3 Test the application
```bash
# Open your browser and go to: http://localhost:8000
# You should see the Django welcome page
```

## Step 5: Development Commands

### 5.1 Create a new Django app
```bash
# Create a new Django app
docker-compose exec web python manage.py startapp myapp
```

### 5.2 Access Django shell
```bash
# Access Django shell
docker-compose exec web python manage.py shell
```

### 5.3 Access database shell
```bash
# Access PostgreSQL database
docker-compose exec db psql -U postgres -d backend_db
```

### 5.4 Run tests
```bash
# Run Django tests
docker-compose exec web python manage.py test
```

## Step 6: Stop and Clean Up

### 6.1 Stop services
```bash
# Stop all services
docker-compose down
```

### 6.2 Stop and remove volumes
```bash
# Stop services and remove volumes (WARNING: This will delete your database data)
docker-compose down -v
```

### 6.3 Rebuild after changes
```bash
# Rebuild containers after making changes to Dockerfile or requirements.txt
docker-compose up --build
```

## Quick Start Command Sequence

If you want to run everything in sequence quickly:

```bash
# 1. Create all configuration files (run the echo commands above first)

# 2. Build and start
docker-compose build
docker-compose run --rm web django-admin startproject backend .
docker-compose up -d

# 3. Setup database
docker-compose exec web python manage.py makemigrations
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser

# 4. Verify
docker-compose ps
```

## Troubleshooting

### If containers fail to start:
```bash
# Check container logs
docker-compose logs

# Rebuild containers
docker-compose build --no-cache
docker-compose up
```

### If database connection fails:
```bash
# Check if database container is running
docker-compose ps db

# Restart database service
docker-compose restart db
```

### If port conflicts occur:
```bash
# Check what's using the port
netstat -an | findstr :8000

# Change port in docker-compose.yml from "8000:8000" to "8001:8000"
```