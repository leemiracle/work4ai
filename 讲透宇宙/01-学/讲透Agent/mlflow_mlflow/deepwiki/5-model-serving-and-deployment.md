<!-- source: DeepWiki mcp.deepwiki.com · repo mlflow/mlflow · page 5 Model Serving and Deployment · fetched 2026-11-13 -->

# Model Serving and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlflow/models/cli.py](mlflow/models/cli.py)
- [mlflow/models/docker_utils.py](mlflow/models/docker_utils.py)
- [mlflow/models/python_api.py](mlflow/models/python_api.py)
- [mlflow/models/wheeled_model.py](mlflow/models/wheeled_model.py)
- [mlflow/projects/backend/local.py](mlflow/projects/backend/local.py)
- [mlflow/pyfunc/backend.py](mlflow/pyfunc/backend.py)
- [mlflow/pyfunc/scoring_server/__init__.py](mlflow/pyfunc/scoring_server/__init__.py)
- [mlflow/rfunc/backend.py](mlflow/rfunc/backend.py)
- [mlflow/utils/cli_args.py](mlflow/utils/cli_args.py)
- [mlflow/utils/conda.py](mlflow/utils/conda.py)
- [mlflow/utils/virtualenv.py](mlflow/utils/virtualenv.py)
- [tests/models/test_cli.py](tests/models/test_cli.py)
- [tests/models/test_model_input_examples.py](tests/models/test_model_input_examples.py)
- [tests/models/test_python_api.py](tests/models/test_python_api.py)
- [tests/models/test_wheeled_model.py](tests/models/test_wheeled_model.py)
- [tests/projects/test_project_spec.py](tests/projects/test_project_spec.py)
- [tests/projects/test_projects_cli.py](tests/projects/test_projects_cli.py)
- [tests/projects/test_utils.py](tests/projects/test_utils.py)
- [tests/pyfunc/test_scoring_server.py](tests/pyfunc/test_scoring_server.py)
- [tests/pyfunc/test_virtualenv.py](tests/pyfunc/test_virtualenv.py)
- [tests/pyfunc/utils.py](tests/pyfunc/utils.py)
- [tests/resources/dockerfile/Dockerfile_conda](tests/resources/dockerfile/Dockerfile_conda)
- [tests/resources/dockerfile/Dockerfile_default](tests/resources/dockerfile/Dockerfile_default)
- [tests/resources/dockerfile/Dockerfile_install_mlflow](tests/resources/dockerfile/Dockerfile_install_mlflow)
- [tests/resources/dockerfile/Dockerfile_install_mlflow_virtualenv](tests/resources/dockerfile/Dockerfile_install_mlflow_virtualenv)
- [tests/resources/dockerfile/Dockerfile_java_flavor](tests/resources/dockerfile/Dockerfile_java_flavor)
- [tests/resources/dockerfile/Dockerfile_no_model_uri](tests/resources/dockerfile/Dockerfile_no_model_uri)
- [tests/resources/dockerfile/Dockerfile_sagemaker_conda](tests/resources/dockerfile/Dockerfile_sagemaker_conda)
- [tests/resources/dockerfile/Dockerfile_sagemaker_virtualenv](tests/resources/dockerfile/Dockerfile_sagemaker_virtualenv)
- [tests/resources/dockerfile/Dockerfile_sagemaker_virtualenv_no_java](tests/resources/dockerfile/Dockerfile_sagemaker_virtualenv_no_java)
- [tests/resources/dockerfile/Dockerfile_with_mlflow_home](tests/resources/dockerfile/Dockerfile_with_mlflow_home)
- [tests/rfunc/__init__.py](tests/rfunc/__init__.py)
- [tests/rfunc/test_backend.py](tests/rfunc/test_backend.py)

</details>



This wiki page introduces MLflow's model serving and deployment capabilities (Section 5 of the TOC). It covers the various methods for deploying trained models for inference, including local REST servers, containerized deployments, and distributed batch inference.

**Scope**: This page focuses on model deployment mechanisms and serving infrastructure. For information about the PyFunc universal model interface that enables these deployment options, see [PyFunc Model System](#4). For environment packaging and environment manager details, see [Environment and Configuration](#10).

## Overview

MLflow provides multiple deployment options for models after they are trained and logged, enabling flexible serving across different environments and requirements:

| Deployment Method | Use Case | Key Components |
| :---------------- | :------- | :------------- |
| **Scoring Server** | Local development, low-latency serving | Flask/Uvicorn-based REST API exposing endpoints like `/invocations` [mlflow/pyfunc/scoring_server/__init__.py:1-14]() |
| **Docker Container** | Production deployment, cloud platforms | Docker image building and serving via `docker_utils.py`, Dockerfile templates, and CLI integrations [mlflow/models/python_api.py:20-90]() |
| **Spark UDF** | Batch inference at scale | Distributed inference via PySpark UDFs using the stdin protocol [mlflow/pyfunc/backend.py:43-43]() |
| **Cloud Managed Platforms** | Managed serving in cloud environments | SageMaker deployment client, batch deployment tools, and Java scoring server (covered in [SageMaker Deployment](#5.5)) |

All these deployment methods leverage the `PyFuncModel` interface, which provides a consistent `predict()` API abstraction regardless of the original model flavor or ML framework.

Sources: [mlflow/pyfunc/scoring_server/__init__.py:1-14](), [mlflow/models/python_api.py:20-90](), [mlflow/pyfunc/backend.py:43-43]()

---

## High-Level Serving Architecture

```mermaid
graph TB
  subgraph "ModelArtifacts"
    MLmodel["MLmodel"] --> ModelFiles["Model Files"]
    CondaYAML["conda.yaml"] --> EnvSpecs["Environment Specifications"]
    PythonEnvYAML["python_env.yaml"] --> EnvSpecs
    UVLock["uv.lock"] --> EnvSpecs
  end

  subgraph "EnvironmentPreparation"
    LoadModel["load_model()"] --> PyFuncBackend["PyFuncBackend"]
    PyFuncBackend --> PrepareEnv["prepare_env()"]
    PrepareEnv --> Environment["Isolated Environment (virtualenv/conda/uv)"]
  end

  subgraph "DeploymentBackends"
    Environment --> ScoringServer["mlflow.pyfunc.scoring_server"]
    Environment --> DockerUtils["mlflow.models.docker_utils"]
    Environment --> Deployments["mlflow.deployments (e.g., SageMaker)"]
  end

  subgraph "Inference"
    ScoringServer --> Invocations["HTTP /invocations Endpoint"]
    DockerUtils --> DockerImage["Docker Image Serving HTTP API"]
    Deployments --> CloudServer["Managed Cloud Scoring Server"]
  end
```

**Diagram: Model Serving Architecture**

Key concepts:

1. **Artifact Loading**: Model artifacts such as the `MLmodel` descriptor, serialized model files, and environment specification files (`conda.yaml`, `python_env.yaml`, `uv.lock`) are downloaded and loaded to prepare for serving [mlflow/pyfunc/backend.py:131]().
2. **Environment Preparation**: The `PyFuncBackend` determines the environment manager to use (`virtualenv`, `conda`, `uv`, or `local`) and prepares an isolated environment with the correct dependencies for serving the model [mlflow/pyfunc/backend.py:114-172]().
3. **Model Wrapping**: The model is loaded into a `PyFuncModel` instance through the load process, exposing a consistent `predict()` interface regardless of flavor [mlflow/pyfunc/scoring_server/__init__.py:51-54]().
4. **Deployment and Serving**: The prepared environment serves the model through the scoring server REST API, Docker container image, or managed cloud deployment tools [mlflow/models/cli.py:102-104]().
5. **Inference APIs**: Consumers make prediction requests via standardized HTTP endpoints, mainly the `/invocations` endpoint provided by the scoring server [mlflow/pyfunc/scoring_server/__init__.py:13]().

Sources: [mlflow/pyfunc/backend.py:114-172](), [mlflow/pyfunc/scoring_server/__init__.py:51-54](), [mlflow/models/cli.py:102-104]()

---

## Serving Command Entry Points and Backend Integration

```mermaid
graph LR
  subgraph "CLI Commands"
    ServeCmd["mlflow.models.cli.serve()"] --> GetFlavor["mlflow.models.flavor_backend_registry.get_flavor_backend()"]
    PredictCmd["mlflow.models.cli.predict()"] --> PythonAPI["mlflow.models.python_api.predict()"]
    GenDockerCmd["mlflow.models.cli.generate_dockerfile()"] --> GetFlavor
    PrepareEnvCmd["mlflow.models.cli.prepare_env()"] --> GetFlavor
  end

  subgraph "Flavor Backend"
    GetFlavor --> PyFuncBackendClass["mlflow.pyfunc.backend.PyFuncBackend"]
    PyFuncBackendClass --> ServeMethod["PyFuncBackend.serve()"]
    PyFuncBackendClass --> BuildImageMethod["PyFuncBackend.build_image()"]
    PyFuncBackendClass --> PrepareEnvMethod["PyFuncBackend.prepare_env()"]
  end

  subgraph "Serving Infrastructure"
    ServeMethod --> ScoringApp["mlflow.pyfunc.scoring_server"]
    BuildImageMethod --> DockerGen["mlflow.models.docker_utils.generate_dockerfile()"]
    PythonAPI --> PyFuncPredict["mlflow.pyfunc.backend._mlflow_pyfunc_backend_predict()"]
  end
```

**Diagram: Model Serving CLI and Backend Integration**

Components:

- **`mlflow models serve` (CLI)**: Launches a local REST serving process on a specified host and port, calling `get_flavor_backend()` which returns `PyFuncBackend`, and then invokes `PyFuncBackend.serve()` to start the scoring server [mlflow/models/cli.py:25-44](), [mlflow/models/cli.py:102-104]().
- **`mlflow models predict` (CLI)**: Runs a prediction request on a saved model, routed through `mlflow.models.python_api.predict()` which prepares the environment and executes the model [mlflow/models/cli.py:116-161](), [mlflow/models/python_api.py:97-108]().
- **`mlflow.models.python_api.predict`**: Core prediction entry function that handles environment setup and invokes model prediction in isolated environments [mlflow/models/python_api.py:97-108]().
- **`mlflow models generate-dockerfile`**: Generates a Dockerfile based on model environment and dependencies via `docker_utils.generate_dockerfile()` called by `PyFuncBackend.build_image()` [mlflow/models/cli.py:200](), [mlflow/models/python_api.py:83-90]().
- **`mlflow models prepare-env`**: Prepares the environment prior to serving or prediction for faster startup by calling `PyFuncBackend.prepare_env()` [mlflow/models/cli.py:180-197]().
- **`PyFuncBackend`**: Central flavor backend class implementing environment preparation, serving, prediction, and docker image building [mlflow/pyfunc/backend.py:67-172]().

Sources: [mlflow/models/cli.py:25-44](), [mlflow/models/cli.py:102-104](), [mlflow/models/cli.py:116-161](), [mlflow/models/python_api.py:97-108](), [mlflow/models/cli.py:200](), [mlflow/models/python_api.py:83-90](), [mlflow/models/cli.py:180-197](), [mlflow/pyfunc/backend.py:67-172]()

---

## Detailed Child Pages for Serving and Deployment

For more technical depth on each serving and deployment approach, consult the child pages:

- **[Serving Architecture](#5.1)**
  Explains preparation of isolated environments for serving including the choice of environment managers (`conda`, `virtualenv`, `uv`), environment packaging, and details of the `PyFuncBackend` class responsible for serving Python models.
  Sources: [mlflow/pyfunc/backend.py:67-71]()

- **[Scoring Server](#5.2)**
  Details the Flask- and Uvicorn-based scoring server that exposes REST endpoints for health checks and model invocations, including `ScoringServerClient` and the stdin-based Spark UDF serving protocol.
  Sources: [mlflow/pyfunc/scoring_server/__init__.py:1-14]()

- **[Docker and Container Deployment](#5.3)**
  Covers building Docker images for MLflow models including `docker_utils.py`, Dockerfile templates, various Dockerfile variants for environment managers, the `docker/` and `docker-compose/` project directories, and Helm chart support for Kubernetes deployments.
  Sources: [mlflow/models/python_api.py:20-90]()

- **[Spark UDF Integration](#5.4)**
  Documents serving MLflow models as distributed UDFs in Apache Spark including `spark_udf()`, autologging for PySpark ML, Spark datasource autologging, and support for Spark Connect.
  Sources: [mlflow/pyfunc/backend.py:43-43]()

- **[SageMaker Deployment](#5.5)**
  Documents deployment of models to Amazon SageMaker, including the deployment client, batch deployment options, and the Java scoring server for Java-based serving.
  Note: This page integrates AWS SageMaker-specific tooling beyond core MLflow serving.

Sources: [mlflow/pyfunc/backend.py:67-71](), [mlflow/pyfunc/scoring_server/__init__.py:1-14](), [mlflow/models/python_api.py:20-90](), [mlflow/pyfunc/backend.py:43-43]()

---

# Summary

MLflow supports flexible, extensible serving and deployment strategies through a unified PyFunc interface backed by robust environment management. Serving can be performed locally via a REST scoring server, containerized for cloud deployment, distributed using Spark UDFs, or deployed to managed cloud platforms. The backend infrastructure encapsulated primarily in `PyFuncBackend` provides environment preparation, serving, prediction, and Docker image building capabilities. The CLI commands under `mlflow models` interact with these backends to enable seamless deployment workflows.

For detailed implementation and usage instructions, refer to the child pages:

- [Serving Architecture](#5.1)
- [Scoring Server](#5.2)
- [Docker and Container Deployment](#5.3)
- [Spark UDF Integration](#5.4)
- [SageMaker Deployment](#5.5)

Sources: [mlflow/models/cli.py:25-200](), [mlflow/models/python_api.py:1-152](), [mlflow/pyfunc/backend.py:1-172](), [mlflow/pyfunc/scoring_server/__init__.py:1-185]()

---

