"""Prefect orchestration layer for the ``my_mlops_project`` Kedro pipelines.

Kedro owns all the pipeline *logic*; Prefect only orchestrates the *run order*,
adding a UI, scheduling, retries and observability on top. Each Kedro pipeline
is wrapped as a Prefect task, and tasks are composed into flows that mirror the
8-stage DAG. This keeps a single source of truth (the Kedro pipelines) while
demonstrating production-style orchestration.

Run it:
    # terminal 1 - launch the Prefect UI at http://127.0.0.1:4200
    .\\.venv-mlops\\Scripts\\python.exe -m prefect server start

    # terminal 2 - execute the full orchestration flow
    .\\.venv-mlops\\Scripts\\python.exe kedro_prefect_flow.py
"""
from pathlib import Path

from kedro.framework.session import KedroSession
from kedro.framework.startup import bootstrap_project
from prefect import flow, get_run_logger, task

# Absolute path to the Kedro project root (this file lives next to ``src/``).
PROJECT_ROOT = Path(__file__).parent
# Register the Kedro project so KedroSession can discover settings/pipelines.
bootstrap_project(PROJECT_ROOT)


@task(name="run-kedro-pipeline", retries=1)
def run_kedro_task(pipeline_name: str) -> None:
    """Run a single Kedro pipeline by its registered name.

    A fresh ``KedroSession`` is created per task so each pipeline run is
    isolated and independently retryable, so any stage can also be run on its own.

    Args:
        pipeline_name: A key registered in
            ``pipeline_registry.register_pipelines`` (e.g. ``"data_quality"``,
            ``"model_train"``).

    Raises:
        Exception: Any pipeline failure is re-raised so Prefect marks the task
            (and its flow) as failed rather than silently passing.
    """
    logger = get_run_logger()
    logger.info(f"Starting Kedro pipeline: {pipeline_name}")
    # A new session per pipeline keeps runs isolated and independently retryable.
    with KedroSession.create(project_path=PROJECT_ROOT) as session:
        session.run(pipeline_name=pipeline_name)
    logger.info(f"Finished Kedro pipeline: {pipeline_name}")


@flow(name="Data Quality Flow")
def flow_data_quality() -> None:
    """Great Expectations data unit tests (the fail-loud quality gate)."""
    run_kedro_task("data_quality")


@flow(name="Training Flow", description="Clean -> engineer features -> split -> train")
def flow_training() -> None:
    """Preprocess the data and train the candidate models."""
    # Sequential calls create an implicit dependency chain: each waits for the
    # previous to finish before starting.
    run_kedro_task("data_cleaning")
    run_kedro_task("data_feat_engineering")
    run_kedro_task("data_split")
    run_kedro_task("model_train")


@flow(name="Selection and Serving Flow", description="Pick champion -> batch predict")
def flow_selection_serving() -> None:
    """Select the champion (MLflow registry + SHAP) and score the batch."""
    run_kedro_task("model_selection")
    run_kedro_task("model_predict")


@flow(name="Drift Monitoring Flow")
def flow_drift() -> None:
    """Evidently + statistical drift checks on a held-out sample."""
    run_kedro_task("data_drifts")


@flow(name="Full Orchestration Flow", description="Runs the entire 8-stage DAG in order")
def full_pipeline() -> None:
    """Top-level flow: chains every stage in order.

    ``flow_training`` depends on ``flow_data_quality``, ``flow_selection_serving``
    depends on ``flow_training``, and ``flow_drift`` runs last, exactly the
    sequence Kedro runs with ``kedro run``.
    """
    flow_data_quality()
    flow_training()
    flow_selection_serving()
    flow_drift()


if __name__ == "__main__":
    # Executing the script runs the full DAG locally (no server required; the
    # server/UI is only needed to *watch* runs).
    full_pipeline()
