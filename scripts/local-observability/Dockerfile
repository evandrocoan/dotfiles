ARG PYTHON_IMAGE=python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64
FROM ${PYTHON_IMAGE} AS dependencies
WORKDIR /build
RUN pip install --no-cache-dir poetry==2.3.3
ENV POETRY_VIRTUALENVS_IN_PROJECT=true
COPY pyproject.toml poetry.lock ./
RUN poetry install --only observability --no-root --no-interaction

FROM ${PYTHON_IMAGE} AS api
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY --from=dependencies /build/.venv /opt/venv
COPY observability.py service_observations.py /app/
WORKDIR /app
USER 10001:10001
CMD ["/opt/venv/bin/python", "-m", "uvicorn", "observability:create_app", "--factory", "--ws", "none", "--host", "0.0.0.0", "--port", "8080"]

FROM ${PYTHON_IMAGE} AS plugin
ADD --checksum=sha256:bc0cf6c9fc56f8596e7e48b87d95ba7045d0c61776a68f30d7386375d4d0c48e https://github.com/grafana/grafana-infinity-datasource/releases/download/v4.1.8/yesoreyeram-infinity-datasource-4.1.8.zip /tmp/infinity.zip
RUN python -m zipfile -e /tmp/infinity.zip /plugins
RUN python -c "from pathlib import Path; [p.chmod(0o755) for p in Path('/plugins').rglob('gpx_*') if p.is_file()]"

FROM grafana/grafana:13.3.2@sha256:81556409ba48b2b922e0adb69a2511337d8ba7578f11962eefa6149a2d815101 AS grafana
COPY --from=plugin --chown=472:0 /plugins /opt/grafana-plugins
ENV GF_PATHS_PLUGINS=/opt/grafana-plugins
