# Spy Cat Agency (SCA) Management System

A FastAPI-based backend application for managing spy cats, their missions, and targets. This system allows the Spy Cat Agency to efficiently track and manage their feline operatives, assign missions, and monitor target completion.

## Features

### Spy Cat Management
- Create, read, update (salary), and delete spy cats
- Validate cat breeds using TheCatAPI
- Track experience and salary for each cat

### Mission Management
- Create missions with 1-3 targets in a single request
- Assign cats to missions (one active mission per cat)
- List and retrieve mission details
- Delete missions (only if not assigned to a cat)
- Automatic mission completion when all targets are completed

### Target Management
- Targets are created along with missions
- Update target notes (frozen when target or mission is completed)
- Mark targets as completed
- Automatic mission completion when all targets are completed

## Prerequisites

- **Python 3.10+** (tested with Python 3.12)
- **PostgreSQL** database (version 12 or higher)
- **pip** (Python package manager)

## Installation


### 1. Create a Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

## Configuration

### 1. Environment Variables

Create a `.env` file in the root directory:

```env
DB_URL=postgresql://username:password@localhost:5432/cat_agency_db
```

Replace with your actual PostgreSQL credentials:
- `username`: Your PostgreSQL username
- `password`: Your PostgreSQL password
- `localhost:5432`: Your database host and port (default: localhost:5432)
- `cat_agency_db`: Your database name

### 2. Database Setup

1. **Create the database:**

```sql
CREATE DATABASE cat_agency_db;
```

2. **Run database migrations:**

```bash
alembic upgrade head
```

This will create all necessary tables (cats, missions, targets) in your database.

## Running the Application

### Development Mode

Start the FastAPI development server with auto-reload:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The application will be available at:
- **API**: http://localhost:8000
- **Interactive API Documentation (Swagger UI)**: http://localhost:8000/docs
- **Alternative API Documentation (ReDoc)**: http://localhost:8000/redoc

## API Documentation

Once the server is running, you can access:

- **Swagger UI**: http://localhost:8000/docs - Interactive API documentation where you can test endpoints
- **ReDoc**: http://localhost:8000/redoc - Alternative API documentation

### API Endpoints

#### Cats (`/cats`)
- `POST /cats` - Create a new spy cat
- `GET /cats` - List all spy cats
- `GET /cats/{cat_id}` - Get a single spy cat
- `PATCH /cats/{cat_id}` - Update a spy cat's salary
- `DELETE /cats/{cat_id}` - Remove a spy cat

#### Missions (`/missions`)
- `POST /missions` - Create a mission with targets (1-3 targets required)
- `GET /missions` - List all missions
- `GET /missions/{mission_id}` - Get a single mission
- `DELETE /missions/{mission_id}` - Delete a mission (only if not assigned)
- `PATCH /missions/{mission_id}/assign` - Assign a cat to a mission

#### Targets (`/targets`)
- `PATCH /targets/{target_id}` - Update target (mark completed, update notes)
