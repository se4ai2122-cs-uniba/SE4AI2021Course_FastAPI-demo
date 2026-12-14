import os
from typing import Callable

from prometheus_client import Counter
from prometheus_fastapi_instrumentator import Instrumentator, metrics
from prometheus_fastapi_instrumentator.metrics import Info

from app.schemas import IrisType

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
def model_predictions(
    metric_name: str = "predictions",
    metric_doc: str = "Number of predictions, by model and predicted class",
    metric_namespace: str = "",
    metric_subsystem: str = "",
    model_types=("SVC", "LogisticRegression"),
) -> Callable[[Info], None]:
    # The model output is a class label, not a measured quantity: a counter with one series
    # per (model, class) pair tells directly how many times each class has been predicted
    METRIC = Counter(
        metric_name,
        metric_doc,
        labelnames=["model_type", "predicted_class"],
        namespace=metric_namespace,
        subsystem=metric_subsystem,
    )
    # Initialize every series to 0, so that classes never predicted yet still show up
    for model_type in model_types:
        for iris_type in IrisType:
            METRIC.labels(model_type, iris_type.name)

    def instrumentation(info: Info) -> None:
        if info.modified_handler == "/models/{type}" and info.response:
            prediction = info.response.headers.get("X-model-prediction")
            model_type = info.response.headers.get("X-model-type")
            if prediction is not None and model_type:
                predicted_class = IrisType(int(prediction)).name
                METRIC.labels(model_type, predicted_class).inc()

    return instrumentation


instrumentator.add(
    model_predictions(metric_namespace=NAMESPACE, metric_subsystem=SUBSYSTEM)
)
