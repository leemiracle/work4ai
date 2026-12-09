<!-- source: DeepWiki mcp.deepwiki.com · repo data-privacy-stack/presidio · page 7 Deployment and Infrastructure · fetched 2026-11-28 -->

# Deployment and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docker-compose.yml](docker-compose.yml)
- [docs/build_release.md](docs/build_release.md)
- [docs/getting_started/getting_started_images.md](docs/getting_started/getting_started_images.md)
- [docs/getting_started/getting_started_text.md](docs/getting_started/getting_started_text.md)
- [docs/samples/deployments/app-service/index.md](docs/samples/deployments/app-service/index.md)
- [docs/samples/deployments/data-factory/index.md](docs/samples/deployments/data-factory/index.md)
- [docs/samples/deployments/data-factory/presidio-data-factory-template-gallery-http.md](docs/samples/deployments/data-factory/presidio-data-factory-template-gallery-http.md)
- [docs/samples/deployments/data-factory/presidio-data-factory.md](docs/samples/deployments/data-factory/presidio-data-factory.md)
- [docs/samples/deployments/index.md](docs/samples/deployments/index.md)
- [docs/samples/deployments/k8s/charts/presidio/values.yaml](docs/samples/deployments/k8s/charts/presidio/values.yaml)
- [docs/samples/deployments/k8s/deployment/deploy-presidio.sh](docs/samples/deployments/k8s/deployment/deploy-presidio.sh)
- [docs/samples/deployments/k8s/index.md](docs/samples/deployments/k8s/index.md)
- [docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/src/api/Dockerfile](docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/src/api/Dockerfile)
- [docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/src/client_app/Dockerfile](docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/src/client_app/Dockerfile)
- [docs/samples/deployments/spark/index.md](docs/samples/deployments/spark/index.md)
- [presidio-anonymizer/Dockerfile](presidio-anonymizer/Dockerfile)
- [presidio-anonymizer/Dockerfile.dev](presidio-anonymizer/Dockerfile.dev)
- [presidio-anonymizer/Dockerfile.windows](presidio-anonymizer/Dockerfile.windows)

</details>



Presidio is designed as a collection of stateless, modular services that can be deployed across a variety of environments, from local development setups to large-scale cloud data pipelines. The system supports containerized deployment via Docker and Kubernetes, managed cloud services like Azure App Service, and distributed processing frameworks such as Apache Spark and Microsoft Fabric.

## Deployment Strategies Overview

The codebase provides multiple entry points for deployment, ranging from simple Python package installations to complex multi-service orchestrations.

| Target | Mechanism | Key Artifacts |
| :--- | :--- | :--- |
| **Local / Dev** | `pip`, `uv`, or Docker Compose | `docker-compose.yml`, `presidio-anonymizer/Dockerfile` |
| **Container Orchestration** | Kubernetes / Helm | `docs/samples/deployments/k8s/charts/presidio` |
| **Managed Cloud** | Azure App Service | ARM Templates, `az webapp` CLI |
| **Data Pipelines** | Azure Data Factory | HTTP REST or Databricks/Spark jobs |
| **Big Data** | Apache Spark / Fabric | Pandas UDFs, initialization scripts |

### Service Architecture in Deployment

The following diagram illustrates how the code entities map to deployed services within a standard containerized environment.

**System to Code Mapping: Containerized Services**
```mermaid
graph TD
    subgraph "Natural Language Space (User/Client)"
        User["Client Application / User"]
    end

    subgraph "Code Entity Space (Container Environment)"
        direction TB
        subgraph "presidio-analyzer service"
            A_App["app.py (Flask/FastAPI)"]
            A_Engine["AnalyzerEngine [presidio-analyzer/presidio_analyzer/analyzer_engine.py]"]
            NLP["NlpEngine [presidio-analyzer/presidio_analyzer/nlp_engine/nlp_engine.py]"]
            A_App --> A_Engine
            A_Engine --> NLP
        end

        subgraph "presidio-anonymizer service"
            AN_App["app.py (Flask/FastAPI)"]
            AN_Engine["AnonymizerEngine [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py]"]
            AN_App --> AN_Engine
        end
        
        subgraph "presidio-image-redactor service"
            I_App["app.py (Flask/FastAPI)"]
            I_Engine["ImageRedactorEngine [presidio-image-redactor/presidio_image_redactor/image_redactor_engine.py]"]
            I_App --> I_Engine
        end

        subgraph "LLM Provider"
            OLL["Ollama [docker-compose.yml]"]
        end
    end

    User -- "HTTP POST /analyze" --> A_App
    User -- "HTTP POST /anonymize" --> AN_App
    User -- "HTTP POST /redact" --> I_App
    A_App -- "OLLAMA_HOST" --> OLL
```
**Sources:** [presidio-anonymizer/Dockerfile:1-31](), [docker-compose.yml:1-77]()

---

## Docker and Docker Compose

Presidio provides production-ready `Dockerfiles` for each microservice, supporting Linux (Debian-slim) and Windows Server Core environments [presidio-anonymizer/Dockerfile:1-31](), [presidio-anonymizer/Dockerfile.windows:1-21](). The build process utilizes `uv` or `poetry` for deterministic dependency management. The services are orchestrated via `docker-compose.yml`, which manages multi-container setups including the `ollama` service for LLM-based analysis [docker-compose.yml:1-16]().

For details on Docker variants (Transformers, Stanza, Dev) and health check patterns, see [Docker and Docker Compose](#7.1).

**Sources:** [presidio-anonymizer/Dockerfile:1-31](), [presidio-anonymizer/Dockerfile.windows:1-21](), [docker-compose.yml:1-77]()

---

## Kubernetes and Cloud Deployments

For production-grade orchestration, Presidio supports deployment to Kubernetes clusters via Helm charts and deployment scripts [docs/samples/deployments/k8s/index.md:1-84](). The deployment involves scaling stateless pods for the analyzer, anonymizer, and image redactor services. Health checks are standardized across containers using `curl` against the `/health` endpoint [presidio-anonymizer/Dockerfile:29-30]().

Additionally, Presidio can be deployed to **Azure App Service** and integrated with cloud services using ARM templates and container web apps [docs/samples/deployments/app-service/index.md:1-93]().

For details on Helm values, ARM templates, and OpenAI integration, see [Kubernetes and Cloud Deployments](#7.2).

**Sources:** [presidio-anonymizer/Dockerfile:29-30](), [docs/samples/deployments/k8s/index.md:1-84](), [docs/samples/deployments/app-service/index.md:1-93]()

---

## Data Factory and Spark Integration

Presidio integrates into big data workflows via **Azure Data Factory (ADF)** and **Apache Spark / Microsoft Fabric** [docs/samples/deployments/data-factory/presidio-data-factory.md:1-95](), [docs/samples/deployments/spark/index.md:1-161](). 
1.  **Azure Data Factory:** Utilizes templates for HTTP-based PII detection or Databricks-based processing pipelines.
2.  **Apache Spark / Microsoft Fabric:** Presidio can be initialized on Spark clusters using initialization scripts and Pandas UDFs to process large distributed datasets.

**System to Code Mapping: Spark UDF Execution**
```mermaid
graph LR
    subgraph "Natural Language Space (Big Data)"
        DF["Spark DataFrame"]
    end

    subgraph "Code Entity Space (Cluster Worker Node)"
        direction TB
        UDF["pandas_udf [docs/samples/deployments/spark/index.md]"]
        Func["anonymize_text()"]
        B_Analyzer["AnalyzerEngine [presidio-analyzer/presidio_analyzer/analyzer_engine.py]"]
        B_Anonymizer["AnonymizerEngine [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py]"]

        UDF -- "s.apply()" --> Func
        Func -- "analyze()" --> B_Analyzer
        Func -- "anonymize()" --> B_Anonymizer
    end

    DF -- "Column: value" --> UDF
```
**Sources:** [docs/samples/deployments/spark/index.md:1-50](), [docs/samples/deployments/data-factory/presidio-data-factory.md:1-95]()

For details on Spark cluster configuration, Microsoft Fabric notebooks, and OpenTelemetry integration, see [Spark, Fabric, and Telemetry](#7.3).

---

