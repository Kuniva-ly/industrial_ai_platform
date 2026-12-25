"""DAG d'ingestion du dataset AI4I vers Bronze."""

from airflow.sdk import dag, task


@dag(schedule=None, catchup=False, tags=["bronze"])
def ai4i_ingestion():
    @task(retries=2)
    def ingest() -> None:
        from industrial_ai.ingestion.ai4i import main

        main()

    ingest()


ai4i_ingestion()