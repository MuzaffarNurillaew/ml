# Minimal image for the Streamlit app: `make docker`, then open http://localhost:8501
# Uses requirements-docker.txt (app runtime only, no Jupyter) instead of the full requirements.txt
# to keep the image small (make requirements-docker regenerates it from uv.lock).
FROM python:3.12-slim
WORKDIR /app
COPY requirements-docker.txt .
RUN pip install --no-cache-dir --default-timeout=120 -r requirements-docker.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app/Home.py", "--server.address=0.0.0.0", "--server.port=8501"]
