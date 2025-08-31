# Prosty obraz do uruchomienia jako worker/cron
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PYTHONUNBUFFERED=1
# Domyślny entrypoint: uruchamia scheduler (można nadpisać w serwisie)
CMD ["python", "-m", "src.cli", "run-scheduler"]