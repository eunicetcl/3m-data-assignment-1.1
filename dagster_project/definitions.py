import os
import subprocess
from datetime import datetime, timedelta, timezone
from typing import Dict, List

from dagster import (
    Definitions,
    DefaultScheduleStatus,
    IOManager,
    Field,
    In,
    Nothing,
    Out,
    Permissive,
    RunRequest,
    RunsFilter,
    ScheduleDefinition,
    SensorEvaluationContext,
    StringSource,
    job,
    op,
    resource,
    sensor,
)
from great_expectations.data_context import FileDataContext


class MeltanoInvoker:
    """Small wrapper around the Meltano CLI so Dagster can orchestrate ELT jobs."""

    def __init__(self, environment: str = "dev", project_dir: str = ".", env: Dict[str, str] | None = None):
        self.environment = environment
        self.project_dir = project_dir
        self.env = env or {}

    def run(self, command: List[str]) -> None:
        full_cmd = ["meltano", "--environment", self.environment, *command]
        run_env = {**os.environ, **self.env}
        subprocess.run(full_cmd, check=True, cwd=self.project_dir, env=run_env)


class BigQueryTableIOManager(IOManager):
    def __init__(self, project: str, dataset: str):
        self.project = project
        self.dataset = dataset

    def handle_output(self, context, obj):
        table_name = context.name
        context.log.info(
            "Writing output placeholder to %s.%s.%s (handled by Meltano/target)",
            self.project,
            self.dataset,
            table_name,
        )

    def load_input(self, context):
        table_name = context.name
        context.log.info(
            "Loading input placeholder from %s.%s.%s for downstream Dagster assets",
            self.project,
            self.dataset,
            table_name,
        )


@resource(
    config_schema={
        "environment": StringSource,
        "project_dir": StringSource,
        "env": Permissive(),
    }
)
def meltano_resource(init_context):
    return MeltanoInvoker(
        environment=init_context.resource_config.get("environment", "dev"),
        project_dir=init_context.resource_config.get("project_dir", "."),
        env=init_context.resource_config.get("env", {}),
    )


@resource(
    config_schema={
        "project": StringSource,
        "dataset": StringSource,
    }
)
def bigquery_io_manager(init_context):
    return BigQueryTableIOManager(
        project=init_context.resource_config.get("project"),
        dataset=init_context.resource_config.get("dataset"),
    )


@resource(
    config_schema={"root_dir": Field(StringSource, default_value="great_expectations")}
)
def gx_context(init_context):
    return FileDataContext(project_root_dir=init_context.resource_config.get("root_dir"))


@op(
    required_resource_keys={"meltano"},
    ins={"start_after": In(Nothing)},
    out=Out(Nothing),
    config_schema={"job": StringSource},
)
def run_meltano_job(context):
    job_name = context.op_config["job"]
    context.log.info("Triggering Meltano job: %s", job_name)
    context.resources.meltano.run(["run", job_name])


@op(
    required_resource_keys={"gx_context"},
    ins={"start_after": In(Nothing)},
    out=Out(Nothing),
    config_schema={"checkpoint": StringSource},
)
def run_great_expectations(context):
    checkpoint_name = context.op_config["checkpoint"]
    context.log.info("Running Great Expectations checkpoint: %s", checkpoint_name)
    result = context.resources.gx_context.run_checkpoint(checkpoint_name=checkpoint_name)
    if not result.success:
        raise RuntimeError(f"Great Expectations checkpoint failed: {checkpoint_name}")
    context.log.info("Checkpoint %s succeeded", checkpoint_name)


@job(
    resource_defs={
        "meltano": meltano_resource,
        "bigquery_io_manager": bigquery_io_manager,
        "gx_context": gx_context,
    }
)
def price_job():
    run_great_expectations.with_config({"checkpoint": "prices_checkpoint"})(
        start_after=run_meltano_job.with_config({"job": "elt_prices"})()
    )


@job(
    resource_defs={
        "meltano": meltano_resource,
        "bigquery_io_manager": bigquery_io_manager,
        "gx_context": gx_context,
    }
)
def sentiment_job():
    run_great_expectations.with_config({"checkpoint": "vix_checkpoint"})(
        start_after=run_meltano_job.with_config({"job": "elt_vix"})()
    )
    run_great_expectations.with_config({"checkpoint": "fear_greed_checkpoint"})(
        start_after=run_meltano_job.with_config({"job": "elt_fear_greed"})()
    )


@job(
    resource_defs={
        "meltano": meltano_resource,
        "bigquery_io_manager": bigquery_io_manager,
        "gx_context": gx_context,
    }
)
def news_job():
    run_great_expectations.with_config({"checkpoint": "news_checkpoint"})(
        start_after=run_meltano_job.with_config({"job": "elt_news"})()
    )


def _late_run_sensor(job_to_run, name: str, max_age_hours: int):
    @sensor(name=name, job=job_to_run)
    def _sensor(context: SensorEvaluationContext):
        runs = context.instance.get_runs(filters=RunsFilter(job_name=job_to_run.name), limit=1)
        now = datetime.now(timezone.utc)
        if not runs:
            yield RunRequest(run_key=f"{job_to_run.name}-bootstrap-{now.isoformat()}")
            return
        last_run = runs[0]
        if last_run.end_time:
            last_end = datetime.fromtimestamp(last_run.end_time, tz=timezone.utc)
            if now - last_end > timedelta(hours=max_age_hours):
                yield RunRequest(run_key=f"{job_to_run.name}-{now.isoformat()}")
    return _sensor


price_sensor = _late_run_sensor(price_job, "price_backfill_sensor", max_age_hours=36)
sentiment_sensor = _late_run_sensor(sentiment_job, "sentiment_backfill_sensor", max_age_hours=36)
news_sensor = _late_run_sensor(news_job, "news_backfill_sensor", max_age_hours=36)


definitions = Definitions(
    jobs=[price_job, sentiment_job, news_job],
    schedules=[
        ScheduleDefinition(
            name="daily_prices",
            job=price_job,
            cron_schedule="0 1 * * *",
            default_status=DefaultScheduleStatus.RUNNING,
            execution_timezone="UTC",
        ),
        ScheduleDefinition(
            name="daily_sentiment",
            job=sentiment_job,
            cron_schedule="15 1 * * *",
            default_status=DefaultScheduleStatus.RUNNING,
            execution_timezone="UTC",
        ),
        ScheduleDefinition(
            name="daily_news",
            job=news_job,
            cron_schedule="30 1 * * *",
            default_status=DefaultScheduleStatus.RUNNING,
            execution_timezone="UTC",
        ),
    ],
    sensors=[price_sensor, sentiment_sensor, news_sensor],
    resources={
        "meltano": meltano_resource,
        "bigquery_io_manager": bigquery_io_manager,
        "gx_context": gx_context,
    },
)
