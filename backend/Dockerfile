FROM python:3.13-slim
WORKDIR /srv
COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt
COPY backend backend
COPY ml/models ml/models
WORKDIR /srv/backend
EXPOSE 8000
CMD ["fastapi", "run", "app/main.py", "--port", "8000"]
