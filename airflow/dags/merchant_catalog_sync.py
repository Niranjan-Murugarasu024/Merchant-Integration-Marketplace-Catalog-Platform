"""Airflow DAG that triggers configured merchant syncs through the platform API.

Set Airflow Variable MERCHANT_INTEGRATION_IDS to a comma-separated list of
IntegrationConnection UUIDs. Set MERCHANT_PLATFORM_API_URL to the reachable
base URL of this application (default: http://merchant-app:8000).
"""
from datetime import datetime, timedelta
import os
import requests
from airflow import DAG
from airflow.models import Variable
from airflow.operators.python import PythonOperator
from airflow.operators.empty import EmptyOperator

API_URL = os.getenv("MERCHANT_PLATFORM_API_URL", "http://merchant-app:8000").rstrip("/")


def trigger_sync(connection_id: str) -> None:
    response = requests.post(
        f"{API_URL}/api/v1/integrations/{connection_id}/sync",
        timeout=(10, 300),
    )
    response.raise_for_status()
    result = response.json()
    if result.get("status") == "FAILED":
        raise RuntimeError(result.get("error_message") or f"Sync failed for {connection_id}")


def build_dag():
    integration_ids = [
        item.strip() for item in Variable.get("MERCHANT_INTEGRATION_IDS", default_var="").split(",")
        if item.strip()
    ]
    with DAG(
        dag_id="merchant_catalog_sync",
        description="Schedule catalog synchronization for configured merchant integrations",
        start_date=datetime(2024, 1, 1),
        schedule="@hourly",
        catchup=False,
        default_args={"owner": "integrations-engineering", "retries": 1, "retry_delay": timedelta(minutes=2)},
        tags=["catalog", "merchant-integrations"],
    ) as dag:
        start = EmptyOperator(task_id="start")
        if not integration_ids:
            finish = EmptyOperator(task_id="no_integrations_configured")
            start >> finish
        else:
            tasks = []
            for connection_id in integration_ids:
                task = PythonOperator(
                    task_id=f"sync_{connection_id.replace('-', '_')}",
                    python_callable=trigger_sync,
                    op_kwargs={"connection_id": connection_id},
                )
                start >> task
                tasks.append(task)
            finish = EmptyOperator(task_id="finish")
            for task in tasks:
                task >> finish
    return dag


globals()["merchant_catalog_sync"] = build_dag()
