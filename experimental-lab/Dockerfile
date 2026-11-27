FROM python:3.12-slim

WORKDIR /app

# Create unprivileged runtime user
RUN useradd --create-home --shell /bin/bash cglab

COPY engine/requirements.txt /app/engine/requirements.txt
RUN pip install --no-cache-dir -r /app/engine/requirements.txt

COPY engine /app/engine
COPY experimental-lab /app/experimental-lab

ENV PYTHONPATH=/app/engine
USER cglab
EXPOSE 8765

CMD ["python", "-m", "commonground.v3.web_server", "--host", "0.0.0.0", "--port", "8765", "--static-dir", "/app/experimental-lab/static"]
