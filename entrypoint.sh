#!/bin/bash

# Apply database migrations
echo "Applying database migrations..."
python manage.py migrate

# Create superuser if it doesn't exist
echo "Creating superuser..."
export DJANGO_SUPERUSER_PASSWORD=admin123
python manage.py createsuperuser --username admin --email admin@example.com --noinput || echo "Superuser already exists"

# Start Gunicorn
echo "Starting server..."
# Increased timeout to 120s for heavy model preloading and added --preload
gunicorn --bind 0.0.0.0:8000 --timeout 120 --preload knowledge_assistant.wsgi:application
