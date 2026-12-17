FROM python:3.13.18-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir --disable-pip-version-check -r requirements.txt
COPY config/ config/
COPY manage.py check_vault.py ./
USER 10001:10001
CMD ["python", "check_vault.py"]
