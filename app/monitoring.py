import os
from typing import Callable

from prometheus_client import Histogram
from prometheus_fastapi_instrumentator import Instrumentator, metrics
from prometheus_fastapi_instrumentator.metrics import Info

# Let's use environment variables METRICS_NAMESPACE and METRICS_SUBSYSTEM for logical grouping of metrics
NAMESPACE = os.environ.get("METRICS_NAMESPACE", "fastapi")
SUBSYSTEM = os.environ.get("METRICS_SUBSYSTEM", "model")

instrumentator = Instrumentator(
    should_group_status_codes=True,
    should_ignore_untemplated=True,
    should_instrument_requests_inprogress=True,
    # Requests to /metrics (Prometheus scrapes) and /health (Docker health checks) come from
    # the infrastructure, not from users: don't let them inflate the request metrics
    excluded_handlers=["/metrics", "/health"],
    inprogress_name="fastapi_inprogress",
    inprogress_labels=True,
)

# ----- add metrics -----

instrumentator.add(
    metrics.request_size(
        should_include_handler=True,
        should_include_method=True,
        should_include_status=True,
        metric_namespace=NAMESPACE,
        metric_subsystem=SUBSYSTEM,
    )
)
instrumentator.add(
    metrics.response_size(
        should_include_handler=True,
        should_include_method=True,
        should_include_status=True,
        metric_namespace=NAMESPACE,
        metric_subsystem=SUBSYSTEM,
    )
)
instrumentator.add(
    metrics.latency(
        should_include_handler=True,
        should_include_method=True,
        should_include_status=True,
        metric_namespace=NAMESPACE,
        metric_subsystem=SUBSYSTEM,
        # A prediction takes about a millisecond: buckets must be fine-grained in that range,
        # or every request would fall into the first bucket and percentiles would be meaningless
        buckets=(0.0005, 0.001, 0.0025, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1),
    )
)
instrumentator.add(
    metrics.requests(
        should_include_handler=True,
        should_include_method=True,
        should_include_status=True,
        metric_namespace=NAMESPACE,
        metric_subsystem=SUBSYSTEM,
    )
)


# ----- custom metrics -----
def model_output(
    metric_name: str = "model_output",
    metric_doc: str = "Output value of model",
    metric_namespace: str = "",
    metric_subsystem: str = "",
    buckets=(0, 1, 2),
) -> Callable[[Info], None]:
    METRIC = Histogram(
        metric_name,
        metric_doc,
        labelnames=["model_type"],
        buckets=buckets,
        namespace=metric_namespace,
        subsystem=metric_subsystem,
    )
    METRIC.labels("SVC")
    METRIC.labels("LogisticRegression")

    def instrumentation(info: Info) -> None:
        if info.modified_handler == "/models/{type}":
            predicted_flower_type = info.response.headers.get("X-model-prediction") # type: ignore
            model_type = info.response.headers.get("X-model-type") # type: ignore
            if predicted_flower_type:
                METRIC.labels(model_type).observe(float(predicted_flower_type))

    return instrumentation


instrumentator.add(model_output(metric_namespace=NAMESPACE, metric_subsystem=SUBSYSTEM))
