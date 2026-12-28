"""DAG AI4I : ingestion vers Bronze, puis transformation vers Silver."""

from airflow.sdk import dag, task


@dag(schedule=None, catchup=False, tags=["bronze", "silver"])
def ai4i_ingestion():
    @task(retries=2)
    def ingest() -> None:
        from industrial_ai.ingestion.ai4i import main

        main()

    @task(retries=2)
    def build_silver() -> None:
        from industrial_ai.processing.silver import main

        main()


    @task(retries=2)
    def build_gold() -> None:
        from industrial_ai.processing.gold import main

        main()

    ingest() >> build_silver() >> build_gold()


ai4i_ingestion()