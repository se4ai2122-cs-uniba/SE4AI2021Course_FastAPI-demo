# FastAPI Lab

This demo project, developed for the Software Engineering for AI-enabled Systems course at the University of Bari (Department of Computer Science), demonstrates how to serve machine learning models using FastAPI.

The scripts in this project are freely inspired by the [Made with ML](https://madewithml.com) tutorial: "[APIs for Machine Learning](https://madewithml.com/courses/mlops/api/)".

## Project setup

Install all project requirements with `uv`:

```bash
uv sync
```

## (Optional) Retrain the models

The `models/` folder already contains two pickled models. Pickles are tied to the scikit-learn version that produced them, so if you upgrade scikit-learn, regenerate them:

```bash
uv run python scripts/train.py
```

## Launch the server

Use the FastAPI CLI via `uv` to launch the application in development mode (with auto-reload):

```bash
uv run fastapi dev app/api.py
```

In detail:

- `fastapi dev` runs a development server with auto-reload;
- `app/api.py` is the entrypoint module for the app;
- You can pass `--host` and `--port` to customize bind address and port (defaults are `127.0.0.1:8000`).

**Observation**. For production, prefer an ASGI server setup (e.g., `uvicorn` or `gunicorn` with multiple `uvicorn` workers). The `fastapi dev` command is intended for development only.

To run the API in Docker together with the monitoring stack, see [Monitoring with Prometheus and Grafana](#monitoring-with-prometheus-and-grafana).

## Try the API

We can now test that the application is working. These are some of the possibilities:

- visit [localhost:8000](http://localhost:8000/)
- use `curl`

  ```bash
  curl -X GET http://localhost:8000/
  ```

- access the API programmatically, e.g.:

  ```python
  import json
  import requests

  response = requests.get("http://localhost:8000/")
  print(json.loads(response.text))
  ```

- use an external tool like [Postman](https://www.postman.com), which lets you execute and manage tests that can be saved and shared with others.

### Accessing the documentation

We can access the [Swagger UI](https://swagger.io/tools/swagger-ui/) for our documentation by going to the `/docs` endpoint. Alternatively, the documentation generated via [Redoc](https://github.com/Redocly/redoc) is accessible at the `/redoc` endpoint.

### Requests to try

#### Virginica (2)

```json
{
  "sepal_length": 6.4,
  "sepal_width": 2.8,
  "petal_length": 5.6,
  "petal_width": 2.1
}
```

#### Setosa (0)

```json
{
  "sepal_length": 5.7,
  "sepal_width": 3.8,
  "petal_length": 1.7,
  "petal_width": 0.3
}
```

## Monitoring with Prometheus and Grafana

We can monitor our application using [Prometheus](https://prometheus.io) and [Grafana](https://grafana.com), and generate traffic with [Locust](https://locust.io).
The whole stack is defined in `docker-compose.yml`, so the only requirement is [Docker](https://docs.docker.com/get-docker/) (with Docker Compose, included in Docker Desktop) up and running.

### Launch the stack

From the project root, build the images and start all services in the background:

```bash
docker compose up -d --build
```

The `--build` flag rebuilds the API image, so that it includes your latest code changes; you can omit it if nothing changed since the last build.
Make sure that no other process (e.g., the development server launched with `fastapi dev`) is already using port `8000`.

Check that all services are running (the first health check runs after about 30 seconds, then the `app` service should be reported as `healthy`):

```bash
docker compose ps
```

The following services are now available:

| Service    | URL                                     | Description                                                            |
| ---------- | --------------------------------------- | ---------------------------------------------------------------------- |
| API        | [localhost:8000](http://localhost:8000) | The FastAPI application; metrics are exposed at `/metrics`             |
| Prometheus | [localhost:9090](http://localhost:9090) | Scrapes the API metrics every 5 seconds                                |
| Grafana    | [localhost:4444](http://localhost:4444) | Dashboards; log in with username `admin` and password `admin_password` |
| Locust     | [localhost:8089](http://localhost:8089) | Load testing web UI                                                    |

Grafana is provisioned automatically with a Prometheus data source and the *Iris API* dashboard (defined in `grafana/provisioning/dashboards/iris-api.json`): you can find it under *Dashboards* in the Grafana menu. It has two sections:

- **Service health**: request rate, error rate and latency of the API (the so-called *RED* metrics: Rate, Errors, Duration);
- **Model behaviour**: how predictions are split between the two models and, for each model, how often each Iris class is predicted, also over time.

Hover over the ⓘ icon next to a panel title to read what the panel shows. To see the query behind a panel, open its menu and choose *Edit*.

### Generate some traffic

The dashboard stays empty until the API receives some requests. To simulate users, open the Locust UI at [localhost:8089](http://localhost:8089), choose the number of users and the ramp-up rate (the host is already set to the API service), and click *Start*.
The simulated users behave as described in `locust/locustfile.py`. Some of their requests deliberately ask for a model that does not exist, so the *Error rate* panel has something to show. While the test is running, the charts in Grafana are updated in real time.

### Inspect the logs

```bash
docker compose logs -f app  # or prometheus, grafana, locust
```

### Stop the stack

```bash
docker compose down
```

Prometheus and Grafana data are stored in Docker volumes, so they survive a restart. To delete them as well, run `docker compose down -v`.
