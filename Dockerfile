# =====================================================================
# Dockerfile - Containerize the Flask Task Manager application
# =====================================================================
# Using a small, official Python image keeps our final image lightweight
FROM python:3.11-slim

# Set the working directory inside the container
WORKDIR /app

# Install Python dependencies first (Docker caches this layer
# so subsequent builds are fast when only code changes)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application source code
COPY app/ ./app/

# Expose port 5000 (Flask's default)
EXPOSE 5000

# Health check so Docker / orchestrators know the app is alive
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')" || exit 1

# Run with Gunicorn (production-grade WSGI server)
# 2 workers is reasonable for a demo; tune as required
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app.app:app"]
