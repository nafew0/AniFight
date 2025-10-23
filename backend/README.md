# AniFight Backend

Django REST API backend for the AniFight game.

## Requirements

- Python 3.9+
- PostgreSQL 15+
- Virtual environment (venv)

## Installation

### 1. Create Virtual Environment

```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configure Environment Variables

```bash
cp .env.example .env
nano .env  # Edit with your settings
```

Required environment variables:
- `DJANGO_SECRET_KEY` - Django secret key (generate a new one for production)
- `DEBUG` - Set to `False` in production
- `ALLOWED_HOSTS` - Comma-separated list of allowed hosts
- `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` - Database credentials
- `CORS_ALLOWED_ORIGINS` - Comma-separated list of allowed CORS origins
- `CSRF_TRUSTED_ORIGINS` - Comma-separated list of trusted origins

### 4. Database Setup

Make sure PostgreSQL is running and create the database:

```bash
# Create database (run in PostgreSQL)
CREATE DATABASE anifight_db;
CREATE USER anifight_user WITH PASSWORD 'your-password';
GRANT ALL PRIVILEGES ON DATABASE anifight_db TO anifight_user;
```

Run migrations:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py collectstatic --noinput
```

### 5. Load Initial Data (Optional)

```bash
python manage.py seed_default_data  # Creates default game template
python manage.py load_top3_anime    # Loads sample anime data
```

## Running the Development Server

```bash
source venv/bin/activate
python manage.py runserver
```

The API will be available at: http://localhost:8000

Admin panel: http://localhost:8000/admin

## Production Deployment

For production, use Gunicorn:

```bash
pip install gunicorn
gunicorn anifight.wsgi:application --bind 0.0.0.0:8000
```

See [DEPLOYMENT.md](../DEPLOYMENT.md) for complete production setup instructions.

## API Endpoints

- `GET /api/templates/` - List all published game templates
- `GET /api/anime/` - List all anime
- `GET /api/characters/` - List all characters (supports `?anime_ids=1,2,3` filter)
- `POST /api/draw/` - Draw a random character
- `POST /api/score/` - Calculate game scores

See [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for detailed API documentation.

## Importing Data

Use the Django admin interface to import anime and character data via CSV:

1. Go to http://localhost:8000/admin
2. Navigate to "Animes" or "Characters"
3. Click the "Import" button
4. Upload your CSV file

Sample CSV files are available in [sample_data/](sample_data/)

## Package Versions

- Django 4.2.25
- Django REST Framework 3.15.2
- PostgreSQL driver: psycopg2-binary 2.9.10
- See [requirements.txt](requirements.txt) for complete list

## Project Structure

```
backend/
├── anifight/          # Django project settings
├── api/               # REST API endpoints
├── game/              # Game models and admin
├── core/              # Core utilities
├── sample_data/       # Sample CSV files
├── manage.py          # Django management script
└── requirements.txt   # Python dependencies
```
