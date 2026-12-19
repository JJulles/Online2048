# Python backend
# Build an image with the Python 3.14 image
from python:3.14.0-slim

# Set the working directory to `/backend`
workdir /app

# Copy `requirements.txt`
copy server/requirements.txt .

# Install the Python dependencies
run pip install --no-cache-dir -r requirements.txt

# Copy the current directory `.` in the project to the workdir `backend`
copy server/ ./server
copy specs_routes/ ./specs_routes

# To access app.py
workdir /app/server

# Expose the port, doesn't open it but inform
expose 5001
cmd ["python", "-m", "flask", "--app", "app", "run", "--host=0.0.0.0", "--port=5001"]