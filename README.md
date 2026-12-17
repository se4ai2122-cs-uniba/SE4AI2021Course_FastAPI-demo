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

## Drift detection with Evidently

The data received in production may gradually become different from the data used to train our models: this is called *data drift*. The notebook `notebooks/drift-detection with evidently.ipynb` shows how to detect it using [Evidently](https://docs.evidentlyai.com/introduction).

In the notebook, the training data is compared with three simulated batches of production data:

| Scenario         | What happens                                              | Is there a drift? | Does the model still work? |
| ---------------- | --------------------------------------------------------- | ----------------- | -------------------------- |
| Baseline         | Flowers are similar to those in the training data         | No                | Yes                        |
| Inches           | A client sends measurements in inches, not in centimeters | Yes               | No                         |
| Mostly virginica | One species becomes much more frequent than the others    | Yes               | Yes                        |

### Run the notebook

Evidently is installed by `uv sync`, together with the other project requirements. Then, you can either:

- open the notebook in VS Code and select the Python interpreter in `.venv` as kernel;
- or launch JupyterLab, and open the notebook from there:

  ```bash
  uv run --with jupyterlab jupyter lab
  ```

Evidently reports are interactive: expand a feature to compare its distribution in the two datasets, or open the *Tests* tab to see which checks failed.

The last cells show how to automate the check, and save a report to `notebooks/drift-report.html`. You can open this file in any browser.
