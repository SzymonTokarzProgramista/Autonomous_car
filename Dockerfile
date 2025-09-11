FROM python:3.11-slim

WORKDIR ./app

RUN get-apt update && apt install -y \
build essentialls

COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

COPY /api /api
CMD ["python", "app.py"]