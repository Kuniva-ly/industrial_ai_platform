FROM apache/airflow:3.4.1-python3.11

COPY --chown=airflow:0 pyproject.toml /opt/project/
COPY --chown=airflow:0 src /opt/project/src
RUN pip install --no-cache-dir "apache-airflow==3.4.1" /opt/project