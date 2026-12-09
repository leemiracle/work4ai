# Page: Presidio Overview

# Presidio Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.MD](README.MD)
- [docs/design.md](docs/design.md)
- [docs/development.md](docs/development.md)
- [docs/faq.md](docs/faq.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [docs/presidio_V2.md](docs/presidio_V2.md)
- [docs/project_transition.md](docs/project_transition.md)
- [docs/samples/docker/index.md](docs/samples/docker/index.md)
- [presidio-analyzer/pyproject.toml](presidio-analyzer/pyproject.toml)
- [presidio-analyzer/uv.lock](presidio-analyzer/uv.lock)
- [presidio-anonymizer/pyproject.toml](presidio-anonymizer/pyproject.toml)
- [presidio-anonymizer/uv.lock](presidio-anonymizer/uv.lock)
- [presidio-cli/pyproject.toml](presidio-cli/pyproject.toml)
- [presidio-cli/uv.lock](presidio-cli/uv.lock)
- [presidio-image-redactor/pyproject.toml](presidio-image-redactor/pyproject.toml)
- [presidio-image-redactor/uv.lock](presidio-image-redactor/uv.lock)
- [presidio-structured/pyproject.toml](presidio-structured/pyproject.toml)
- [presidio-structured/uv.lock](presidio-structured/uv.lock)
- [presidio/pyproject.toml](presidio/pyproject.toml)

</details>



Presidio is a context-aware, pluggable, and customizable SDK designed for the identification and anonymization of Private Identifying Information (PII) in text and images [README.MD:1-3](). It provides a modular framework for building data protection pipelines that can be deployed across various environments, from local Python scripts to large-scale Spark or Kubernetes clusters [README.MD:47-54]().

The project is designed around three core goals:
1. **Democratize de-identification** by providing transparent, accessible privacy technology [README.MD:41-43]().
2. **Ensure extensibility** to meet specific business needs through custom recognizers and operators [README.MD:44]().
3. **Support multi-platform flows**, facilitating both automated and semi-automated PII protection [README.MD:45]().

For installation instructions and environment setup, see [Getting Started](#1.1). For a deep dive into system architecture and pipeline design, see [Architecture and Design](#1.2).

Sources: [README.MD:1-3](), [README.MD:41-54]()

## Modular Architecture

Presidio is composed of several independent packages that can be used individually or orchestrated together. This modularity allows developers to use specific components—like the detection engine—without necessarily adopting the entire anonymization suite [CONTRIBUTING.MD:13-18]().

### Core Packages
| Package | Role | Key Functionality | Source Reference |
| :--- | :--- | :--- | :--- |
| `presidio-analyzer` | **Detection Engine** | Uses NLP, Regex, and Logic to find PII in text | [presidio-analyzer/pyproject.toml:5-8]() |
| `presidio-anonymizer` | **Transformation Engine** | Replaces, masks, or encrypts detected PII | [presidio-anonymizer/pyproject.toml:5-8]() |
| `presidio-image-redactor` | **Visual PII Redactor** | Combines OCR with the analyzer to redact images and DICOM files | [presidio-image-redactor/pyproject.toml:5-8]() |
| `presidio-structured` | **Tabular Data Protection** | Analyzes and anonymizes DataFrames and JSON objects | [presidio-structured/pyproject.toml:5-8]() |
| `presidio-cli` | **Command Line Interface** | Wraps the analyzer for terminal-based PII checking | [presidio-cli/pyproject.toml:5-8]() |

Sources: [CONTRIBUTING.MD:13-18](), [presidio-analyzer/pyproject.toml:5-8](), [presidio-anonymizer/pyproject.toml:5-8](), [presidio-image-redactor/pyproject.toml:5-8](), [presidio-structured/pyproject.toml:5-8](), [presidio-cli/pyproject.toml:5-8]()

### System Data Flow and Code Mapping
The following diagram bridges the Natural Language Space to the Code Entity Space, mapping high-level input data to concrete classes and methods across packages.

**PII Protection Pipeline: Data to Code Mapping**
```mermaid
graph LR
    subgraph NaturalLanguageSpace
    A["RawTextOrImage"]
    end

    subgraph presidioanalyzer
    B["AnalyzerEngine.analyze()"]
    C["RecognizerRegistry"]
    D["NlpEngine"]
    end

    subgraph presidioanonymizer
    E["AnonymizerEngine.anonymize()"]
    F["OperatorsFactory"]
    end

    subgraph ResultSpace
    G["AnonymizedOutput"]
    end

    A --> B
    B -- "uses" --> C
    B -- "uses" --> D
    B -- "RecognizerResult" --> E
    E -- "uses" --> F
    E --> G
```
Sources: [docs/index.md:51-57](), [docs/faq.md:67-76](), [presidio-analyzer/pyproject.toml:26-36]()

## The PII Detection-to-Anonymization Pipeline

The standard Presidio workflow follows a "Detection-to-Anonymization" pattern. This separation of concerns allows for a "human-in-the-loop" approach where detection results can be reviewed before permanent transformation is applied [README.MD:41-45]().

1. **Analysis Phase**: The `presidio-analyzer` processes text using a variety of recognizers. It leverages `spacy`, `stanza`, or `transformers` via an `NlpEngine` abstraction to understand context and improve accuracy [presidio-analyzer/pyproject.toml:26-52]().
2. **Anonymization Phase**: The results from the analyzer (locations of PII and their types) are passed to the `presidio-anonymizer`. The `AnonymizerEngine` applies specific operator logic (e.g., `Redact`, `Hash`, `Mask`) to produce the final output [presidio-anonymizer/pyproject.toml:5-8]().

**Component Relationship Diagram**
```mermaid
graph TD
    subgraph presidioanalyzerpackage
    AE["AnalyzerEngine.analyze()"]
    RR["RecognizerRegistry"]
    NE["NlpEngine"]
    AE --> RR
    AE --> NE
    end

    subgraph presidioanonymizerpackage
    AN["AnonymizerEngine.anonymize()"]
    OP["OperatorsFactory"]
    AN --> OP
    end

    subgraph presidioimageredactorpackage
    IR["ImageRedactorEngine"]
    OCR["TesseractOCR"]
    IR -- "calls" --> AE
    IR -- "uses" --> OCR
    end

    AE -- "List[RecognizerResult]" --> AN
```
Sources: [docs/index.md:30-40](), [docs/development.md:11-15](), [presidio-image-redactor/pyproject.toml:25-36]()

## Deployment and Integration

Presidio is designed to be environment-agnostic. Each core package includes an `app.py` script to facilitate deployment as a stateless REST API [docs/development.md:14](). 

* **Python SDK**: Direct integration into Python applications or notebooks [docs/index.md:68]().
* **Docker and Kubernetes**: Scalable microservices using `docker-compose` or Helm charts [docs/development.md:74-84](), [docs/installation.md:91-118]().
* **Big Data**: Integration with PySpark for large-scale data processing [README.MD:51]().

Sources: [docs/development.md:9-17](), [docs/faq.md:77-89](), [presidio-analyzer/pyproject.toml:38-43](), [docs/installation.md:104-130]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [README.MD](README.MD)
- [docs/build_release.md](docs/build_release.md)
- [docs/design.md](docs/design.md)
- [docs/development.md](docs/development.md)
- [docs/faq.md](docs/faq.md)
- [docs/getting_started/getting_started_images.md](docs/getting_started/getting_started_images.md)
- [docs/getting_started/getting_started_text.md](docs/getting_started/getting_started_text.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [docs/project_transition.md](docs/project_transition.md)
- [docs/samples/deployments/app-service/index.md](docs/samples/deployments/app-service/index.md)
- [docs/samples/deployments/k8s/charts/presidio/values.yaml](docs/samples/deployments/k8s/charts/presidio/values.yaml)
- [docs/samples/deployments/k8s/deployment/deploy-presidio.sh](docs/samples/deployments/k8s/deployment/deploy-presidio.sh)
- [docs/samples/deployments/k8s/index.md](docs/samples/deployments/k8s/index.md)
- [presidio-analyzer/pyproject.toml](presidio-analyzer/pyproject.toml)
- [presidio-analyzer/uv.lock](presidio-analyzer/uv.lock)
- [presidio-anonymizer/pyproject.toml](presidio-anonymizer/pyproject.toml)
- [presidio-anonymizer/uv.lock](presidio-anonymizer/uv.lock)
- [presidio-cli/pyproject.toml](presidio-cli/pyproject.toml)
- [presidio-cli/uv.lock](presidio-cli/uv.lock)
- [presidio-image-redactor/pyproject.toml](presidio-image-redactor/pyproject.toml)
- [presidio-image-redactor/uv.lock](presidio-image-redactor/uv.lock)
- [presidio-structured/pyproject.toml](presidio-structured/pyproject.toml)
- [presidio-structured/uv.lock](presidio-structured/uv.lock)
- [presidio/pyproject.toml](presidio/pyproject.toml)

</details>



Presidio provides a modular, extensible framework for protecting and de-identifying Personally Identifiable Information (PII) across natural language text, images, and structured datasets [README.MD:1-3](). This page covers environment setup, package installation, first-run examples for text analysis and image redaction, and links to containerized deployment options.

---

## Installation and Environment Setup

Presidio supports Python versions 3.10 through 3.14 [presidio-analyzer/pyproject.toml:14-18](), [presidio-anonymizer/pyproject.toml:14-18](), [presidio-image-redactor/pyproject.toml:14-18](). Packages can be installed using `pip` or managed via development tools like `uv` [docs/development.md:19-23]().

### Python Package Installation

To perform PII detection and anonymization in text, install `presidio-analyzer` and `presidio-anonymizer` along with a Natural Language Processing (NLP) engine [docs/installation.md:27-29]().

| NLP Engine | Installation Command | Runtime Requirement |
| :--- | :--- | :--- |
| **spaCy (Default)** | `pip install presidio_analyzer presidio_anonymizer` | `python -m spacy download en_core_web_lg` [docs/installation.md:31-37]() |
| **Transformers** | `pip install "presidio_analyzer[transformers]" presidio_anonymizer` | `python -m spacy download en_core_web_sm` (for tokenization) [docs/installation.md:39-45]() |
| **Stanza** | `pip install "presidio_analyzer[stanza]" presidio_anonymizer` | Models loaded lazily [docs/installation.md:53-58]() |

**GPU Acceleration (Optional):** For Linux with NVIDIA GPUs, install hardware-specific dependencies (e.g., `pip install "spacy[cuda12x]"`). Apple Silicon (MPS) is detected automatically [docs/installation.md:65-72]().

Sources: [docs/installation.md:27-72](), [presidio-analyzer/pyproject.toml:26-52]()

### Image Redaction Prerequisites

The `presidio-image-redactor` package requires an Optical Character Recognition (OCR) engine—typically **Tesseract OCR**—to extract text coordinates from image pixels [docs/installation.md:74-90]().

1. **Install Tesseract OCR**: Follow system-specific installation binaries [docs/installation.md:88-90]().
2. **Install Package**:
   ```sh
   pip install presidio_image_redactor
   python -m spacy download en_core_web_lg
   ```

Sources: [docs/installation.md:74-90](), [presidio-image-redactor/pyproject.toml:25-36]()

---

## First-Run Examples

### Text De-identification Pipeline

The standard text de-identification pipeline bridges raw text input strings through `AnalyzerEngine` to generate detection results (`RecognizerResult`), which are subsequently processed by `AnonymizerEngine` and `OperatorFactory` [README.MD:22]().

**Text Pipeline Data Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
    A["RawTextString"]
    end

    subgraph "Code Entity Space - presidio-analyzer"
    B["AnalyzerEngine.analyze()"]
    C["RecognizerRegistry"]
    D["NlpEngine"]
    end

    subgraph "Code Entity Space - presidio-anonymizer"
    E["AnonymizerEngine.anonymize()"]
    F["OperatorFactory"]
    end

    A --> B
    B --> C
    B --> D
    B -- "List[RecognizerResult]" --> E
    E --> F
    F -- "EngineResult" --> G["AnonymizedText"]
```
Sources: [docs/installation.md:27-36](), [presidio-analyzer/pyproject.toml:6-8](), [presidio-anonymizer/pyproject.toml:6-8]()

**Python Example:**
```python
from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine

text = "My phone number is 212-555-5555"

# 1. Initialize Engines
analyzer = AnalyzerEngine()
anonymizer = AnonymizerEngine()

# 2. Detect PII entities
results = analyzer.analyze(text=text, entities=["PHONE_NUMBER"], language='en')

# 3. Anonymize based on detection results
anonymized_result = anonymizer.anonymize(text=text, analyzer_results=results)
print(anonymized_result.text)
```
Sources: [docs/installation.md:27-36]()

---

### Image Redaction Pipeline

Image redaction coordinates optical character recognition with PII entity matching via `ImageRedactorEngine` and `ImageAnalyzerEngine` [README.MD:53]().

**Image Redaction Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
    IMG["InputImagePIL"]
    end

    subgraph "Code Entity Space"
    RE["ImageRedactorEngine"]
    IA["ImageAnalyzerEngine"]
    OCR["TesseractOCR"]
    AN["AnalyzerEngine"]
    end

    IMG --> RE
    RE --> IA
    IA --> OCR
    IA --> AN
    RE -- "redact()" --> OUT["RedactedImagePIL"]
```
Sources: [docs/installation.md:74-90](), [presidio-image-redactor/pyproject.toml:6-8]()

**Python Example:**
```python
from PIL import Image
from presidio_image_redactor import ImageRedactorEngine

# Load image
image = Image.open("ocr_text.png")

# Initialize and redact
engine = ImageRedactorEngine()
redacted_image = engine.redact(image, fill=(0, 0, 0))

redacted_image.save("redacted.png")
```
Sources: [docs/installation.md:74-90]()

---

## Deployment Options

### Docker Microservices

Official container images are hosted on the **GitHub Container Registry (GHCR)** under the Data Privacy Stack organization [docs/installation.md:100-102](), [docs/build_release.md:20-26](). Legacy Microsoft Container Registry (`mcr.microsoft.com`) images are deprecated [docs/installation.md:100-102]().

| Service | Container Image | Default Port Mapping |
| :--- | :--- | :--- |
| **Analyzer** | `ghcr.io/data-privacy-stack/presidio-analyzer` | `-p 5002:3000` [docs/installation.md:115-115]() |
| **Anonymizer** | `ghcr.io/data-privacy-stack/presidio-anonymizer` | `-p 5001:3000` [docs/installation.md:117-117]() |
| **Image Redactor** | `ghcr.io/data-privacy-stack/presidio-image-redactor` | `-p 5003:3000` [docs/installation.md:129-129]() |

**Docker Compose Deployment:**
To run the full multi-service cluster locally [docs/development.md:77-85]():
```sh
docker-compose up --build -d
```
Sources: [docs/installation.md:91-130](), [docs/development.md:77-85](), [docs/build_release.md:20-38]()

### Kubernetes Deployments

Presidio provides Helm charts for orchestrating deployments in Kubernetes clusters [docs/samples/deployments/k8s/index.md:66-84]().

1. Navigate to the chart directory: `docs/samples/deployments/k8s/charts/presidio` [docs/samples/deployments/k8s/index.md:66-84]().
2. Deploy using Helm:
   ```sh
   helm install presidio-cluster . --set tag=latest --namespace presidio
   ```
Sources: [docs/samples/deployments/k8s/index.md:66-84]()

### Cloud App Services

Presidio services can be deployed to Azure App Service using Azure CLI or ARM templates with GHCR container references [docs/build_release.md:20-26]().

```bash
az webapp create --name presidio-analyzer-app --plan myAppServicePlan \
--resource-group myResourceGroup -i ghcr.io/data-privacy-stack/presidio-analyzer:latest
```
Sources: [docs/build_release.md:20-38]()

---

# Page: Architecture and Design

# Architecture and Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.MD](README.MD)
- [docs/assets/analyze-anonymize.png](docs/assets/analyze-anonymize.png)
- [docs/assets/anonymizer-design.png](docs/assets/anonymizer-design.png)
- [docs/design.md](docs/design.md)
- [docs/development.md](docs/development.md)
- [docs/faq.md](docs/faq.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [docs/presidio_V2.md](docs/presidio_V2.md)
- [docs/project_transition.md](docs/project_transition.md)
- [docs/samples/docker/index.md](docs/samples/docker/index.md)
- [docs/text_anonymization.md](docs/text_anonymization.md)
- [presidio-anonymizer/presidio_anonymizer/entities/engine/result/engine_result.py](presidio-anonymizer/presidio_anonymizer/entities/engine/result/engine_result.py)

</details>



Presidio is designed as a modular, extensible, and stateless PII (Personally Identifiable Information) protection SDK. It follows a pipeline-oriented architecture where text or images are analyzed to identify sensitive entities, and then transformed via anonymization operators to protect privacy. The system is composed of several independent packages that can be used as Python libraries or deployed as a cluster of microservices communicating via REST APIs [docs/development.md:9-17]().

Sources: [docs/development.md:9-17]()

## System Topology and Data Flow

The core of Presidio's architecture is a unidirectional data flow from detection to transformation. This flow typically involves the `presidio-analyzer` identifying the location and type of PII, followed by the `presidio-anonymizer` applying transformations to those specific locations [docs/index.md:30-32]().

### Unidirectional PII Protection Pipeline

The standard workflow follows these steps:
1.  **Request**: A client sends raw text to the Analyzer via the `POST /analyze` endpoint [docs/samples/docker/index.md:18-20]().
2.  **Analysis**: The `AnalyzerEngine` coordinates multiple `EntityRecognizer` objects and an `NlpEngine` to produce a list of `RecognizerResult` objects [docs/faq.md:70-73]().
3.  **Handoff**: The list of `RecognizerResult` (containing entity types, start/end indices, and confidence scores) is passed to the Anonymizer [docs/faq.md:70-75]().
4.  **Anonymization**: The `AnonymizerEngine` resolves overlaps between detected entities and applies `Operator` logic (e.g., Redact, Hash, Mask) to the original text [docs/faq.md:70-75]().
5.  **Response**: The final protected text and applied transformations are returned to the user [docs/samples/docker/index.md:24-26]().

### Diagram: Analyzer to Anonymizer Pipeline
```mermaid
graph LR
    subgraph "ClientSpace"
        UserRequest["UserRequest"] -->|"POST /analyze"| API["app.py"]
    end

    subgraph "presidio-analyzer Entity Space"
        API --> AE["AnalyzerEngine.analyze()"]
        AE --> NE["NlpEngine.process_text()"]
        AE --> RR["RecognizerRegistry"]
        RR --> ER["EntityRecognizer.analyze()"]
    end

    subgraph "DataTransfer"
        AE -->|"List[RecognizerResult]"| AR["analyzer_results"]
    end

    subgraph "presidio-anonymizer Entity Space"
        AR -->|"POST /anonymize"| AN_API["app.py"]
        AN_API --> ANE["AnonymizerEngine.anonymize()"]
        ANE --> OF["OperatorsFactory"]
        OF --> OP["Operator.operate()"]
    end

    subgraph "OutputSpace"
        ANE -->|"EngineResult"| FinalText["ProtectedText"]
    end
```
Sources: [docs/index.md:30-32](), [docs/samples/docker/index.md:18-26](), [docs/faq.md:70-75]()

---

## Stateless Service Architecture

Presidio services are designed to be stateless, facilitating horizontal scaling in environments like Kubernetes, Docker, or Spark [README.MD:51-52]().

| Feature | Implementation Detail |
| :--- | :--- |
| **Persistence** | None. Services do not maintain a database; all state is passed in the request [docs/faq.md:32-33](). |
| **API Protocol** | REST over HTTP (V2). Replaced legacy gRPC for better customizability [docs/presidio_V2.md:5-7](). |
| **Concurrency** | Handled via Python WSGI/ASGI servers (Flask) within Docker containers [docs/development.md:95-99](), [docs/installation.md:93-94](). |
| **Scaling** | Services can be scaled independently (e.g., more Analyzer pods for heavy NLP workloads) [docs/development.md:103-108](). |

Sources: [README.MD:51-52](), [docs/faq.md:32-33](), [docs/presidio_V2.md:5-7](), [docs/development.md:95-108](), [docs/installation.md:93-94]()

---

## Package Composition

Presidio is split into specialized packages to allow users to import only the necessary logic for their specific use case [docs/index.md:51-57]().

### 1. Presidio Analyzer (`presidio-analyzer`)
The detection engine. It encapsulates the `AnalyzerEngine`, which acts as an orchestrator for:
*   **`NlpEngine`**: Interfaces with NLP frameworks like spaCy, Stanza, or Transformers to provide lemmas and NER tokens [docs/installation.md:28-58]().
*   **`RecognizerRegistry`**: Manages the lifecycle of `EntityRecognizer` instances, including loading predefined and custom recognizers [CONTRIBUTING.md:53-69]().
*   **`PatternRecognizer`**: A base class for PII entity recognizers using regular expressions or deny-lists [CONTRIBUTING.md:63-65]().

### 2. Presidio Anonymizer (`presidio-anonymizer`)
The transformation engine. It handles:
*   **`AnonymizerEngine`**: Processes the text based on `analyzer_results` and `OperatorConfig` [docs/presidio_V2.md:139-150]().
*   **`DeanonymizeEngine`**: Reverses reversible transformations like decryption [docs/faq.md:70-73]().

### 3. Presidio Image Redactor (`presidio-image-redactor`)
Extends the pipeline to visual data:
*   Uses OCR (Tesseract or Document Intelligence) to convert image text to strings [docs/installation.md:88-89]().
*   Passes extracted text to the `presidio-analyzer` for identification [docs/index.md:55]().
*   Redacts PII directly on the image pixels [docs/index.md:55]().

### 4. Presidio Structured (`presidio-structured`)
A package for detecting and anonymizing PII in structured/semi-structured data such as Pandas DataFrames or JSON dictionaries [docs/index.md:56]().

### Diagram: Class Hierarchy and Relationships
```mermaid
classDiagram
    direction TB
    
    class AnalyzerEngine {
        +analyze(text, language, entities) List~RecognizerResult~
    }
    
    class RecognizerRegistry {
        +add_recognizer(recognizer)
        +get_recognizers() List~EntityRecognizer~
    }
    
    class EntityRecognizer {
        <<interface>>
        +analyze(text, nlp_artifacts) List~RecognizerResult~
    }

    class AnonymizerEngine {
        +anonymize(text, analyzer_results, operators) EngineResult
    }

    class Operator {
        <<interface>>
        +operate(text, params) str
    }

    class RecognizerResult {
        +entity_type: str
        +start: int
        +end: int
        +score: float
    }

    AnalyzerEngine *-- RecognizerRegistry : uses
    RecognizerRegistry o-- EntityRecognizer : manages
    AnalyzerEngine ..> RecognizerResult : produces
    RecognizerResult ..> AnonymizerEngine : consumed by
    AnonymizerEngine *-- Operator : executes
```
Sources: [docs/index.md:51-57](), [docs/installation.md:28-89](), [CONTRIBUTING.md:53-69](), [docs/presidio_V2.md:139-150]()

---

## REST API Surface

Presidio exposes a simplified JSON-based API. Each service typically runs on its own port in a containerized deployment (e.g., 5001 for Anonymizer, 5002 for Analyzer, 5003 for Image Redactor) [docs/development.md:95-99](), [docs/installation.md:115-129]().

### Primary Endpoints

| Service | Endpoint | Method | Purpose |
| :--- | :--- | :--- | :--- |
| **Analyzer** | `/analyze` | `POST` | Identifies PII in text [docs/samples/docker/index.md:18-20](). |
| **Analyzer** | `/recognizers` | `GET` | Lists loaded recognizers for a language [CONTRIBUTING.md:67-69](). |
| **Analyzer** | `/supportedentities` | `GET` | Lists all detectable PII types [CONTRIBUTING.md:85](). |
| **Anonymizer** | `/anonymize` | `POST` | Transforms text based on analysis results [docs/samples/docker/index.md:24-26](). |
| **Anonymizer** | `/deanonymize` | `POST` | Reverts encrypted PII to original values [docs/presidio_V2.md:17-18](). |

### Request/Response Handoff
The handoff between services is visible in the JSON structure. The `analyzer_results` produced by the Analyzer's response matches the expected input schema for the Anonymizer's `analyzer_results` field, enabling seamless integration in a single pipeline [docs/presidio_V2.md:134-178]().

Sources: [docs/development.md:95-99](), [docs/installation.md:115-129](), [docs/samples/docker/index.md:18-26](), [docs/presidio_V2.md:134-178]()

---

# Page: Presidio Analyzer

# Presidio Analyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ahds_integration.md](docs/ahds_integration.md)
- [docs/analyzer/adding_recognizers.md](docs/analyzer/adding_recognizers.md)
- [docs/analyzer/customizing_nlp_models.md](docs/analyzer/customizing_nlp_models.md)
- [docs/analyzer/developing_recognizers.md](docs/analyzer/developing_recognizers.md)
- [docs/analyzer/index.md](docs/analyzer/index.md)
- [docs/analyzer/languages.md](docs/analyzer/languages.md)
- [docs/analyzer/nlp_engines/spacy_stanza.md](docs/analyzer/nlp_engines/spacy_stanza.md)
- [docs/analyzer/nlp_engines/transformers.md](docs/analyzer/nlp_engines/transformers.md)
- [docs/samples/python/langextract/index.md](docs/samples/python/langextract/index.md)
- [e2e-tests/tests/test_package_e2e_integration_flows.py](e2e-tests/tests/test_package_e2e_integration_flows.py)
- [presidio-analyzer/README.md](presidio-analyzer/README.md)
- [presidio-analyzer/app.py](presidio-analyzer/app.py)
- [presidio-analyzer/presidio_analyzer/__init__.py](presidio-analyzer/presidio_analyzer/__init__.py)
- [presidio-analyzer/presidio_analyzer/analyzer_engine.py](presidio-analyzer/presidio_analyzer/analyzer_engine.py)
- [presidio-analyzer/presidio_analyzer/analyzer_request.py](presidio-analyzer/presidio_analyzer/analyzer_request.py)
- [presidio-analyzer/presidio_analyzer/conf/transformers.yaml](presidio-analyzer/presidio_analyzer/conf/transformers.yaml)
- [presidio-analyzer/presidio_analyzer/llm_utils/__init__.py](presidio-analyzer/presidio_analyzer/llm_utils/__init__.py)
- [presidio-analyzer/presidio_analyzer/llm_utils/langextract_helper.py](presidio-analyzer/presidio_analyzer/llm_utils/langextract_helper.py)
- [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py](presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py)
- [presidio-analyzer/tests/test_analyzer_engine.py](presidio-analyzer/tests/test_analyzer_engine.py)
- [presidio-analyzer/tests/test_recognizer_registry.py](presidio-analyzer/tests/test_recognizer_registry.py)

</details>



The `presidio-analyzer` package serves as the core PII detection engine of the Presidio ecosystem. It is responsible for identifying Personally Identifiable Information (PII) within unstructured text by orchestrating multiple detection mechanisms, including Regular Expressions (Regex), rule-based checksum validation, and Named Entity Recognition (NER) models [docs/analyzer/index.md:1-11](), [presidio-analyzer/presidio_analyzer/analyzer_engine.py:35-55]().

## System Role and Orchestration

The primary entry point for detection is the `AnalyzerEngine` class [presidio-analyzer/presidio_analyzer/analyzer_engine.py:35-55](). It coordinates the interaction between the Natural Language Processing (`NlpEngine`) layer and the `RecognizerRegistry` of PII detectors [presidio-analyzer/presidio_analyzer/analyzer_engine.py:81-110](). Designed to be stateless, `AnalyzerEngine` can be consumed either directly via the Python SDK or through the REST API exposed by `Server` in `app.py` [presidio-analyzer/app.py:37-60]().

When text is analyzed, the engine executes a multi-step request pipeline:
1. **NLP Processing**: Invokes `NlpEngine.process_text()` to extract tokens, lemmas, and entities into `NlpArtifacts` [docs/analyzer/index.md:155-162]().
2. **Recognizer Execution**: Queries the `RecognizerRegistry` for matching recognizers and invokes their `analyze()` methods [presidio-analyzer/presidio_analyzer/analyzer_engine.py:202-212]().
3. **Context Enhancement**: Passes raw results to `LemmaContextAwareEnhancer` to adjust confidence scores based on surrounding keywords [presidio-analyzer/presidio_analyzer/analyzer_engine.py:125-133]().
4. **Filtering and Deduplication**: Filters results against `score_threshold`, `allow_list`, and resolves overlapping spans [presidio-analyzer/presidio_analyzer/analyzer_engine.py:227-234]().

For a detailed walkthrough of this execution loop, allow-lists, and the REST API endpoints, see [AnalyzerEngine and Request Pipeline](#2.1).

Sources: [presidio-analyzer/presidio_analyzer/analyzer_engine.py:35-133](), [presidio-analyzer/app.py:37-60](), [docs/analyzer/index.md:1-11]()

## Core Subsystems and Architecture

The analyzer package is divided into three major architectural pillars, each covered in detail by a child page:

### 1. Recognizer Framework
Managed via `RecognizerRegistry` [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py:31-48](), recognizers inherit from `EntityRecognizer` or `PatternRecognizer` [docs/analyzer/adding_recognizers.md:12-24](). They encapsulate regex patterns, checksum validators, deny lists, and jurisdiction-specific logic (`supported_countries`) [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py:128-143]().
* For details on generic built-ins, country-specific rules, third-party services, and LLM-based recognizers, see [Recognizer Framework](#2.2).

Sources: [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py:31-48](), [docs/analyzer/adding_recognizers.md:12-24]()

### 2. NLP Engine Layer
The `NlpEngine` abstraction handles text featurization and NER token classification [docs/analyzer/index.md:155-162](). Concrete implementations include `SpacyNlpEngine`, `StanzaNlpEngine`, `TransformersNlpEngine`, and `NoOpNlpEngine` [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py:10-16](), managed via `NlpEngineProvider` [presidio-analyzer/presidio_analyzer/analyzer_engine.py:70-74]().
* For details on model configurations (`NerModelConfiguration`), artifacts, and GPU management (`DeviceDetector`), see [NLP Engine Layer](#2.3).

Sources: [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py:10-16](), [presidio-analyzer/presidio_analyzer/analyzer_engine.py:70-74]()

### 3. Configuration and Deployment
The analyzer behavior can be driven via YAML configuration files and Pydantic validation schemas, instantiated through `AnalyzerEngineProvider` and `RecognizerRegistryProvider` [presidio-analyzer/app.py:53-57]().
* For details on environment variables, Docker image variants, and model installation scripts, see [Analyzer Configuration and Deployment](#2.4).

Sources: [presidio-analyzer/app.py:53-57]()

## System Architecture Diagrams

### Request Orchestration Flow
This diagram illustrates how requests flow from the API layer through `AnalyzerEngine` into the NLP and recognizer execution subsystems.

```mermaid
graph TD
    subgraph "API / SDK Layer"
        Req["AnalyzerRequest"] -->|parse| AE["AnalyzerEngine.analyze()"]
    end

    subgraph "Orchestration Loop"
        AE -->|call| NEP["NlpEngine.process_text()"]
        NEP -->|return| Art["NlpArtifacts"]
        AE -->|fetch| Reg["RecognizerRegistry.get_recognizers()"]
        Reg -->|iterate| Rec["EntityRecognizer.analyze()"]
    end

    subgraph "Post-Processing"
        Rec -->|raw results| CAE["LemmaContextAwareEnhancer.enhance_using_context()"]
        CAE -->|filter & deduplicate| Res["List[RecognizerResult]"]
    end
```
Sources: [presidio-analyzer/app.py:67-118](), [presidio-analyzer/presidio_analyzer/analyzer_engine.py:169-238]()

### Natural Language to Code Entity Space
This diagram maps raw natural language inputs to concrete Presidio code classes and data structures.

```mermaid
graph LR
    subgraph "Natural Language Space"
        TXT["Text: 'My phone is 212-555-5555'"]
    end

    subgraph "Code Entity Space"
        TXT --> NE["NlpEngine (SpacyNlpEngine)"]
        NE --> ARTS["NlpArtifacts"]
        ARTS --> RR["RecognizerRegistry"]
        RR --> PR["PatternRecognizer (PhoneRecognizer)"]
        PR --> RES["RecognizerResult"]
    end

    subgraph "Configuration Space"
        YAML["default_recognizers.yaml"] --> RR
    end
```
Sources: [presidio-analyzer/presidio_analyzer/analyzer_engine.py:193-212](), [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py:117-164]()

## Summary of Core Classes

| Component Name | File Reference | Primary Responsibility |
| :--- | :--- | :--- |
| `AnalyzerEngine` | [presidio-analyzer/presidio_analyzer/analyzer_engine.py]() | Main orchestration loop for analysis [presidio-analyzer/presidio_analyzer/analyzer_engine.py:35-55]() |
| `RecognizerRegistry` | [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py]() | Management and lifecycle of PII detectors [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py:31-48]() |
| `NlpEngine` | [presidio-analyzer/presidio_analyzer/nlp_engine/nlp_engine.py]() | Text tokenization, lemmatization, and NER [docs/analyzer/index.md:155-162]() |
| `EntityRecognizer` | [presidio-analyzer/presidio_analyzer/entity_recognizer.py]() | Abstract base class for all PII detectors [docs/analyzer/adding_recognizers.md:18-24]() |
| `PatternRecognizer` | [presidio-analyzer/presidio_analyzer/pattern_recognizer.py]() | Regex and deny-list based recognition [docs/analyzer/adding_recognizers.md:22-24]() |
| `AnalyzerRequest` | [presidio-analyzer/presidio_analyzer/analyzer_request.py]() | Validation and parsing of API payloads [presidio-analyzer/presidio_analyzer/analyzer_request.py:7-22]() |

Sources: [presidio-analyzer/presidio_analyzer/analyzer_engine.py:28-114](), [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py:29-54](), [presidio-analyzer/presidio_analyzer/analyzer_request.py:7-22]()

---

# Page: AnalyzerEngine and Request Pipeline

# AnalyzerEngine and Request Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/analyzer/decision_process.md](docs/analyzer/decision_process.md)
- [docs/samples/python/ahds/index.md](docs/samples/python/ahds/index.md)
- [docs/samples/python/integrating_with_external_services.ipynb](docs/samples/python/integrating_with_external_services.ipynb)
- [docs/samples/python/text_analytics/index.md](docs/samples/python/text_analytics/index.md)
- [e2e-tests/resources/test_ollama_enabled_recognizers.yaml](e2e-tests/resources/test_ollama_enabled_recognizers.yaml)
- [e2e-tests/tests/test_api_analyzer.py](e2e-tests/tests/test_api_analyzer.py)
- [presidio-analyzer/app.py](presidio-analyzer/app.py)
- [presidio-analyzer/presidio_analyzer/__init__.py](presidio-analyzer/presidio_analyzer/__init__.py)
- [presidio-analyzer/presidio_analyzer/analyzer_engine.py](presidio-analyzer/presidio_analyzer/analyzer_engine.py)
- [presidio-analyzer/presidio_analyzer/analyzer_request.py](presidio-analyzer/presidio_analyzer/analyzer_request.py)
- [presidio-analyzer/presidio_analyzer/conf/default_analyzer_full.yaml](presidio-analyzer/presidio_analyzer/conf/default_analyzer_full.yaml)
- [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py](presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py)
- [presidio-analyzer/tests/data/context_sentences_tests.txt](presidio-analyzer/tests/data/context_sentences_tests.txt)
- [presidio-analyzer/tests/test_analyzer_engine.py](presidio-analyzer/tests/test_analyzer_engine.py)
- [presidio-analyzer/tests/test_app.py](presidio-analyzer/tests/test_app.py)
- [presidio-analyzer/tests/test_context_support.py](presidio-analyzer/tests/test_context_support.py)
- [presidio-analyzer/tests/test_recognizer_registry.py](presidio-analyzer/tests/test_recognizer_registry.py)

</details>



The purpose and scope of this page is to provide a detailed technical walkthrough of `AnalyzerEngine.analyze()` and its request pipeline. It covers recognizer selection, NLP processing, context enhancement, deduplication, score thresholding, allow-list filtering, and the REST API endpoints exposed by `app.py`.

## AnalyzerEngine Orchestration

The `AnalyzerEngine` is the central orchestration component of the Presidio Analyzer service. It manages the lifecycle of a PII detection request, from initial Natural Language Processing (NLP) to the final filtering and deduplication of results.

The `AnalyzerEngine` class, defined in `presidio-analyzer/presidio_analyzer/analyzer_engine.py`, coordinates several sub-systems:
*   **`NlpEngine`**: Processes raw text into tokens, lemmas, and entities [presidio-analyzer/presidio_analyzer/analyzer_engine.py:81-83]().
*   **`RecognizerRegistry`**: Maintains the collection of available `EntityRecognizer` instances and handles their loading/validation [presidio-analyzer/presidio_analyzer/analyzer_engine.py:109-110]().
*   **`ContextAwareEnhancer`**: Adjusts confidence scores based on surrounding keywords, defaulting to `LemmaContextAwareEnhancer` [presidio-analyzer/presidio_analyzer/analyzer_engine.py:130-132]().

### Request Pipeline Data Flow

The following diagram illustrates the transformation of a request from the REST API layer into a set of PII detection results, bridging Natural Language Space with Code Entity Space.

**Analyzer Pipeline Flow**
```mermaid
graph TD
    subgraph "REST API Layer (app.py)"
        A["POST /analyze"] --> B["AnalyzerRequest"]
    end

    subgraph "Code Entity Space: AnalyzerEngine"
        B --> C["AnalyzerEngine.analyze()"]
        C --> D["NlpEngine.process_text()"]
        D --> E["NlpArtifacts"]
        E --> F["RecognizerRegistry.get_recognizers()"]
        F --> G["Recognizer Execution Loop"]
        
        subgraph "Entity Detection Loop"
            G --> H["EntityRecognizer.analyze()"]
            H --> I["RecognizerResult (Raw)"]
        end
        
        I --> J["LemmaContextAwareEnhancer.enhance_using_context()"]
        J --> K["_remove_duplicates()"]
        K --> L["Score Thresholding"]
        L --> M["Allow-list Filtering"]
    end

    M --> N["Final List[RecognizerResult]"]
```
**Sources:** [presidio-analyzer/app.py:67-105](), [presidio-analyzer/presidio_analyzer/analyzer_engine.py:169-250]()

## The analyze() Method

The core logic resides in `AnalyzerEngine.analyze()`. It follows a deterministic pipeline to identify PII:

1.  **NLP Processing**: The engine calls `self.nlp_engine.process_text` to generate `NlpArtifacts` (tokens, lemmas, NER entities) if not already provided [presidio-analyzer/presidio_analyzer/analyzer_engine.py:199-205]().
2.  **Recognizer Selection**: It retrieves relevant recognizers from the `RecognizerRegistry` based on the requested language, entities, and any `ad_hoc_recognizers` passed in the request [presidio-analyzer/presidio_analyzer/analyzer_engine.py:207-215]().
3.  **Parallel Execution**: Each selected recognizer executes its `analyze()` method independently to produce `RecognizerResult` objects [presidio-analyzer/presidio_analyzer/analyzer_engine.py:217-220]().
4.  **Context Enhancement**: The `ContextAwareEnhancer` scans the `NlpArtifacts` for keywords defined in `EntityRecognizer.context`. If a match is found near a detected entity, the score is boosted (default factor: 0.35) [presidio-analyzer/presidio_analyzer/context_aware_enhancers/lemma_context_aware_enhancer.py:37-41](), [presidio-analyzer/presidio_analyzer/analyzer_engine.py:222-228]().
5.  **Deduplication and Conflict Resolution**: The engine merges overlapping results using `_remove_duplicates`. If two results occupy the same span, the one with the higher score is kept [presidio-analyzer/presidio_analyzer/analyzer_engine.py:230-231]().
6.  **Score Thresholding**: Results with a score lower than the provided `score_threshold` (or the global `default_score_threshold`) are filtered out [presidio-analyzer/presidio_analyzer/analyzer_engine.py:233-239]().
7.  **Allow-list Filtering**: Any results matching the provided `allow_list` (via exact match or regex) are stripped from the output [presidio-analyzer/presidio_analyzer/analyzer_engine.py:241-247]().

**Sources:** [presidio-analyzer/presidio_analyzer/analyzer_engine.py:169-250](), [presidio-analyzer/presidio_analyzer/context_aware_enhancers/lemma_context_aware_enhancer.py:56-161]()

## REST API Endpoints

The `app.py` file exposes the `AnalyzerEngine` functionality via a Flask-based REST API [presidio-analyzer/app.py:40-44]().

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/analyze` | POST | Main entry point. Accepts `AnalyzerRequest` JSON and returns PII findings [presidio-analyzer/app.py:67-72](). |
| `/recognizers` | GET | Lists all loaded recognizers for a given language [presidio-analyzer/app.py:134-141](). |
| `/supportedentities` | GET | Lists all PII types the engine can currently detect [presidio-analyzer/app.py:149-155](). |
| `/health` | GET | Basic liveness probe [presidio-analyzer/app.py:62-65](). |

### Batch Processing
The API supports batch analysis through the `BatchAnalyzerEngine`. If the `text` field in the request is a list, the server utilizes `batch_engine.analyze_iterator` to process multiple strings, potentially across multiple processes if `n_process` is configured [presidio-analyzer/app.py:76-105]().

**Sources:** [presidio-analyzer/app.py:62-161](), [presidio-analyzer/presidio_analyzer/analyzer_request.py:24-42]()

## Context Enhancement Logic

The `LemmaContextAwareEnhancer` is the default implementation for context-based scoring. It uses the NLP lemmas to ensure that variations of context words (e.g., "drivers" vs "driver") are correctly identified, comparing them against the `context` list defined in each `EntityRecognizer` [presidio-analyzer/presidio_analyzer/context_aware_enhancers/lemma_context_aware_enhancer.py:12-33]().

**Context Processing Diagram**
```mermaid
graph LR
    subgraph "Natural Language Space"
        T["Text: 'My phone number is...'"]
        C["Context: 'phone'"]
    end

    subgraph "Code Entity Space: LemmaContextAwareEnhancer"
        T --> P["NlpEngine.process_text()"]
        P --> A["NlpArtifacts (Lemmas)"]
        A --> E["LemmaContextAwareEnhancer._extract_surrounding_words()"]
        E --> F["LemmaContextAwareEnhancer._find_supportive_word_in_context()"]
        F --> S["RecognizerResult.score Update"]
    end
```
**Sources:** [presidio-analyzer/presidio_analyzer/context_aware_enhancers/lemma_context_aware_enhancer.py:56-161](), [presidio-analyzer/tests/test_context_support.py:96-130]()

## Key Classes and Data Structures

| Class | File | Role |
| :--- | :--- | :--- |
| `AnalyzerEngine` | `presidio_analyzer/analyzer_engine.py` | Main orchestrator managing the detection pipeline [presidio-analyzer/presidio_analyzer/analyzer_engine.py:35]() |
| `AnalyzerRequest` | `presidio_analyzer/analyzer_request.py` | DTO for parsing and validating incoming REST API JSON [presidio-analyzer/presidio_analyzer/analyzer_request.py:7]() |
| `RecognizerResult` | `presidio_analyzer/recognizer_result.py` | Data structure representing a detected PII entity, including span and score [presidio-analyzer/presidio_analyzer/recognizer_result.py:7]() |
| `NlpArtifacts` | `presidio_analyzer/nlp_engine/nlp_artifacts.py` | Intermediate data structure containing tokens, lemmas, and entities [presidio-analyzer/presidio_analyzer/nlp_engine/__init__.py]() |
| `RecognizerRegistry` | `presidio_analyzer/recognizer_registry/recognizer_registry.py` | Registry for discovering and managing `EntityRecognizer` instances [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py:31]() |

**Sources:** [presidio-analyzer/presidio_analyzer/analyzer_engine.py:35-66](), [presidio-analyzer/presidio_analyzer/analyzer_request.py:7-42](), [presidio-analyzer/presidio_analyzer/context_aware_enhancers/lemma_context_aware_enhancer.py:12-54]()

---

# Page: Recognizer Framework

# Recognizer Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/analyzer/adding_recognizers.md](docs/analyzer/adding_recognizers.md)
- [docs/analyzer/customizing_nlp_models.md](docs/analyzer/customizing_nlp_models.md)
- [docs/analyzer/developing_recognizers.md](docs/analyzer/developing_recognizers.md)
- [docs/analyzer/index.md](docs/analyzer/index.md)
- [docs/analyzer/languages.md](docs/analyzer/languages.md)
- [docs/analyzer/nlp_engines/spacy_stanza.md](docs/analyzer/nlp_engines/spacy_stanza.md)
- [docs/analyzer/nlp_engines/transformers.md](docs/analyzer/nlp_engines/transformers.md)
- [docs/analyzer/recognizer_registry_provider.md](docs/analyzer/recognizer_registry_provider.md)
- [docs/supported_entities.md](docs/supported_entities.md)
- [e2e-tests/README.md](e2e-tests/README.md)
- [presidio-analyzer/presidio_analyzer/analysis_explanation.py](presidio-analyzer/presidio_analyzer/analysis_explanation.py)
- [presidio-analyzer/presidio_analyzer/conf/default_recognizers.yaml](presidio-analyzer/presidio_analyzer/conf/default_recognizers.yaml)
- [presidio-analyzer/presidio_analyzer/conf/transformers.yaml](presidio-analyzer/presidio_analyzer/conf/transformers.yaml)
- [presidio-analyzer/presidio_analyzer/context_aware_enhancers/context_aware_enhancer.py](presidio-analyzer/presidio_analyzer/context_aware_enhancers/context_aware_enhancer.py)
- [presidio-analyzer/presidio_analyzer/context_aware_enhancers/lemma_context_aware_enhancer.py](presidio-analyzer/presidio_analyzer/context_aware_enhancers/lemma_context_aware_enhancer.py)
- [presidio-analyzer/presidio_analyzer/entity_recognizer.py](presidio-analyzer/presidio_analyzer/entity_recognizer.py)
- [presidio-analyzer/presidio_analyzer/input_validation/schemas.py](presidio-analyzer/presidio_analyzer/input_validation/schemas.py)
- [presidio-analyzer/presidio_analyzer/input_validation/yaml_recognizer_models.py](presidio-analyzer/presidio_analyzer/input_validation/yaml_recognizer_models.py)
- [presidio-analyzer/presidio_analyzer/pattern.py](presidio-analyzer/presidio_analyzer/pattern.py)
- [presidio-analyzer/presidio_analyzer/pattern_recognizer.py](presidio-analyzer/presidio_analyzer/pattern_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/ph_passport_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/ph_passport_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/ph_tin_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/ph_tin_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/ph_umid_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/ph_umid_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/ner/huggingface_ner_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/ner/huggingface_ner_recognizer.py)
- [presidio-analyzer/presidio_analyzer/recognizer_registry/__init__.py](presidio-analyzer/presidio_analyzer/recognizer_registry/__init__.py)
- [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizers_loader_utils.py](presidio-analyzer/presidio_analyzer/recognizer_registry/recognizers_loader_utils.py)
- [presidio-analyzer/presidio_analyzer/recognizer_result.py](presidio-analyzer/presidio_analyzer/recognizer_result.py)
- [presidio-analyzer/tests/test_configuration_validator.py](presidio-analyzer/tests/test_configuration_validator.py)
- [presidio-analyzer/tests/test_entity_recognizer.py](presidio-analyzer/tests/test_entity_recognizer.py)
- [presidio-analyzer/tests/test_huggingface_ner_recognizer.py](presidio-analyzer/tests/test_huggingface_ner_recognizer.py)
- [presidio-analyzer/tests/test_lemma_context_aware_enhancer.py](presidio-analyzer/tests/test_lemma_context_aware_enhancer.py)
- [presidio-analyzer/tests/test_pattern.py](presidio-analyzer/tests/test_pattern.py)
- [presidio-analyzer/tests/test_pattern_recognizer.py](presidio-analyzer/tests/test_pattern_recognizer.py)
- [presidio-analyzer/tests/test_ph_passport_recognizer.py](presidio-analyzer/tests/test_ph_passport_recognizer.py)
- [presidio-analyzer/tests/test_ph_umid_recognizer.py](presidio-analyzer/tests/test_ph_umid_recognizer.py)
- [presidio-analyzer/tests/test_recognizer_registry_provider.py](presidio-analyzer/tests/test_recognizer_registry_provider.py)
- [presidio-analyzer/tests/test_spacy_recognizer.py](presidio-analyzer/tests/test_spacy_recognizer.py)
- [presidio-analyzer/tests/test_yaml_recognizer_models.py](presidio-analyzer/tests/test_yaml_recognizer_models.py)

</details>



The Recognizer Framework serves as the core detection layer of the `presidio-analyzer` package [docs/analyzer/index.md:3-6](). It provides a modular, extensible architecture for identifying Personal Identifiable Information (PII) across unstructured text using regular expressions, deny lists, checksum validations, Named Entity Recognition (NER) models, and external AI services [docs/analyzer/index.md:10-11]().

As a parent page, this document outlines the foundational base classes, the registry lifecycle, YAML configuration loading, country filtering mechanics, and custom recognizer development. For specialized implementations, refer to the following child pages:
- **[Generic and NER Recognizers](#2.2.1)** — Built-in detectors for global entities (`CreditCard`, `Email`, `UUID`, etc.) and NER engines (`Spacy`, `Transformers`, `GLiNER`, `HuggingFaceNerRecognizer`).
- **[Country-Specific Recognizers](#2.2.2)** — Jurisdiction-scoped recognizers (US, UK, DE, IN, SG, etc.) and checksum algorithms (Luhn, Verhoeff, Mod-23).
- **[Third-Party and LLM Recognizers](#2.2.3)** — Remote services (`AzureAILanguageRecognizer`, `AzureHealthDeidRecognizer`) and LLM extraction (`LangExtractRecognizer`).

---

## Base Classes and Lifecycle

All detection logic in Presidio is encapsulated in classes inheriting from `EntityRecognizer`, allowing the `AnalyzerEngine` to orchestrate multiple detection strategies uniformly.

### `EntityRecognizer`
The abstract base class `EntityRecognizer` defines the standard interface for all PII detectors [presidio-analyzer/presidio_analyzer/entity_recognizer.py:15-20](). It manages supported entities, language scopes, versioning, context enhancement hooks, and jurisdiction tagging via `COUNTRY_CODE` [presidio-analyzer/presidio_analyzer/entity_recognizer.py:26-49]().

### `PatternRecognizer`
`PatternRecognizer` is a concrete subclass of `LocalRecognizer` designed for rule-based detection using regular expressions and deny lists [presidio-analyzer/presidio_analyzer/pattern_recognizer.py:24-30](). It supports:
*   **Regex Patterns**: Multiple `Pattern` objects with individual confidence scores [presidio-analyzer/presidio_analyzer/pattern_recognizer.py:55-82]().
*   **Deny Lists**: Exact match lists automatically converted into optimized regular expressions [presidio-analyzer/presidio_analyzer/pattern_recognizer.py:87-92]().
*   **Validation & Invalidation**: Custom verification logic via `validate_result` and `invalidate_result` (e.g., checksum validation) [presidio-analyzer/presidio_analyzer/pattern_recognizer.py:136-156]().

### Local vs. Remote Recognizers
*   **`LocalRecognizer`**: Executes within the `presidio-analyzer` process memory (e.g., regex pattern matching, spaCy NER) [docs/analyzer/adding_recognizers.md:21-23]().
*   **`RemoteRecognizer`**: An abstract base class for delegating detection to external HTTP services or remote microservices [docs/analyzer/adding_recognizers.md:19-20]().

**Detection Mapping: Natural Language Space to Code Entity Space**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["PII Entity (e.g. Email)"]
        B["Detection Rule / Regex"]
        C["Confidence Score"]
    end

    subgraph "CodeEntitySpace"
        A --> D["EntityRecognizer"]
        D --> E["PatternRecognizer"]
        D --> F["LocalRecognizer"]
        B --> H["Pattern"]
        C --> I["RecognizerResult.score"]
    end

    D --> J["presidio_analyzer/entity_recognizer.py"]
    E --> K["presidio_analyzer/pattern_recognizer.py"]
    H --> L["presidio_analyzer/pattern.py"]
    I --> M["presidio_analyzer/recognizer_result.py"]
```
Sources: [presidio-analyzer/presidio_analyzer/entity_recognizer.py:15-59](), [presidio-analyzer/presidio_analyzer/pattern_recognizer.py:24-62](), [presidio-analyzer/presidio_analyzer/recognizer_result.py:7-42]()

---

## RecognizerRegistry and Lifecycle

The `RecognizerRegistry` manages the collection of active recognizers used by the `AnalyzerEngine` [docs/analyzer/index.md:151-154]().

*   **Loading**: Instantiates recognizers from code registrations, YAML configuration files, or ad-hoc request payloads [docs/analyzer/adding_recognizers.md:4-4]().
*   **Filtering**: Selects applicable recognizers based on language and entity filters during `get_recognizers()` calls [presidio-analyzer/tests/test_recognizer_registry.py:65-76]().
*   **Threshold Management**: Supports per-recognizer and per-entity score thresholds, falling back to global analyzer defaults [CHANGELOG.md:13-13]().
*   **Lifecycle Execution**: Triggers the `load()` method during initialization to load heavy resources or models exactly once [presidio-analyzer/presidio_analyzer/entity_recognizer.py:77-80]().

**Recognizer Registry Lifecycle Sequence**
```mermaid
sequenceDiagram
    participant App as "AnalyzerEngine"
    participant Reg as "RecognizerRegistry"
    participant Rec as "EntityRecognizer"

    App->>Reg: "load_predefined_recognizers()"
    Reg->>Rec: "load()"
    Note over Rec: "Initialize Regex / Models"
    App->>Reg: "get_recognizers(language='en')"
    Reg-->>App: "List[EntityRecognizer]"
```
Sources: [presidio-analyzer/tests/test_recognizer_registry.py:52-62](), [presidio-analyzer/presidio_analyzer/entity_recognizer.py:71-80](), [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizers_loader_utils.py:143-162]()

---

## YAML-based Loading and Configuration

Presidio supports "no-code" configuration via YAML using `RecognizerRegistryProvider` [docs/analyzer/recognizer_registry_provider.md:2-14](). The bundled `default_recognizers.yaml` file defines the standard detector suite [presidio-analyzer/presidio_analyzer/conf/default_recognizers.yaml:1-17]().

| YAML Field | Description |
| :--- | :--- |
| `type: predefined` | Loads a class already defined in the Python package [presidio-analyzer/presidio_analyzer/conf/default_recognizers.yaml:16-21](). |
| `type: custom` | Defines a new `PatternRecognizer` entirely within YAML using regex, deny lists, and scores [presidio-analyzer/presidio_analyzer/conf/default_recognizers.yaml:25-28](). |
| `country_code` | Tags the recognizer with an ISO 3166-1 alpha-2 code for jurisdiction filtering [presidio-analyzer/presidio_analyzer/conf/default_recognizers.yaml:22-24](). |
| `enabled` | Enables (`true`) or disables (`false`) the recognizer without removing it from the registry [presidio-analyzer/presidio_analyzer/conf/default_recognizers.yaml:77-77](). |
| `score_thresholds` | Configures confidence cutoffs per entity or as a default fallback [presidio-analyzer/presidio_analyzer/conf/default_recognizers.yaml:39-41](). |
| `deny_list_score` | Sets confidence scores for deny-list matches (defaults to `1.0`) [docs/analyzer/recognizer_registry_provider.md:111-112](). |

Sources: [presidio-analyzer/presidio_analyzer/conf/default_recognizers.yaml:1-41](), [presidio-analyzer/presidio_analyzer/input_validation/yaml_recognizer_models.py:34-87](), [docs/analyzer/recognizer_registry_provider.md:100-113]()

---

## Country Filtering

Recognizers can be restricted to specific jurisdictions using ISO 3166-1 alpha-2 country codes.
*   **Class-Level Declaration**: Predefined country recognizers define `COUNTRY_CODE` at the class level [presidio-analyzer/presidio_analyzer/entity_recognizer.py:43-49]().
*   **Global Filtering**: The `supported_countries` key in configuration files restricts loading to specific jurisdictions [presidio-analyzer/presidio_analyzer/conf/default_recognizers.yaml:5-13]().
*   **Reconciliation**: The `_resolve_country_code` validator ensures YAML-supplied `country_code` parameters match the class definition, raising a `ValueError` on mismatch [presidio-analyzer/presidio_analyzer/entity_recognizer.py:96-144]().
*   **Locale-Agnostic Recognizers**: Recognizers with `COUNTRY_CODE = None` are global and always loaded regardless of country filters [presidio-analyzer/presidio_analyzer/entity_recognizer.py:146-157]().

For details on jurisdiction-specific rules, see [Country-Specific Recognizers](#2.2.2).

Sources: [presidio-analyzer/presidio_analyzer/entity_recognizer.py:43-164](), [presidio-analyzer/presidio_analyzer/conf/default_recognizers.yaml:5-24]()

---

## Developing Custom Recognizers

Developers can extend Presidio's detection capabilities either in code or via YAML [docs/analyzer/adding_recognizers.md:3-4]().

1.  **Inherit**: Create a Python class inheriting from `EntityRecognizer`, `LocalRecognizer`, or `PatternRecognizer` [docs/analyzer/adding_recognizers.md:21-23]().
2.  **Implement `load()`**: Initialize any models, resources, or compiled regular expressions once during instantiation [docs/analyzer/adding_recognizers.md:110-115]().
3.  **Implement `analyze()`**: Process the input text and return a list of `RecognizerResult` objects [docs/analyzer/adding_recognizers.md:117-129]().
4.  **Register**: Add the instance to the registry via `registry.add_recognizer()` [docs/analyzer/adding_recognizers.md:52-58]().

### Ad-hoc Recognizers
For one-time analysis tasks without modifying the global registry, recognizers can be passed directly to the analysis call via `AnalyzerEngine.analyze(ad_hoc_recognizers=[...])`.

Sources: [docs/analyzer/adding_recognizers.md:3-82](), [presidio-analyzer/presidio_analyzer/entity_recognizer.py:15-81](), [presidio-analyzer/presidio_analyzer/pattern_recognizer.py:24-119]()

---

## Child Pages

- [Generic and NER Recognizers](#2.2.1)
- [Country-Specific Recognizers](#2.2.2)
- [Third-Party and LLM Recognizers](#2.2.3)

---

# Page: Generic and NER Recognizers

# Generic and NER Recognizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/samples/python/gliner.md](docs/samples/python/gliner.md)
- [presidio-analyzer/presidio_analyzer/chunkers/__init__.py](presidio-analyzer/presidio_analyzer/chunkers/__init__.py)
- [presidio-analyzer/presidio_analyzer/chunkers/text_chunker_provider.py](presidio-analyzer/presidio_analyzer/chunkers/text_chunker_provider.py)
- [presidio-analyzer/presidio_analyzer/chunkers/tokenizer_based_text_chunker.py](presidio-analyzer/presidio_analyzer/chunkers/tokenizer_based_text_chunker.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/credit_card_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/credit_card_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/date_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/date_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/email_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/email_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/iban_patterns.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/iban_patterns.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/iban_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/iban_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/mac_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/mac_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/phone_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/phone_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/url_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/url_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/uuid_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/uuid_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/ner/gliner_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/ner/gliner_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/nlp_engine_recognizers/spacy_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/nlp_engine_recognizers/spacy_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/nlp_engine_recognizers/stanza_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/nlp_engine_recognizers/stanza_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/nlp_engine_recognizers/transformers_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/nlp_engine_recognizers/transformers_recognizer.py)
- [presidio-analyzer/tests/__init__.py](presidio-analyzer/tests/__init__.py)
- [presidio-analyzer/tests/assertions.py](presidio-analyzer/tests/assertions.py)
- [presidio-analyzer/tests/conf/test_hf_recognizer_with_chunker.yaml](presidio-analyzer/tests/conf/test_hf_recognizer_with_chunker.yaml)
- [presidio-analyzer/tests/test_assertions.py](presidio-analyzer/tests/test_assertions.py)
- [presidio-analyzer/tests/test_credit_card_recognizer.py](presidio-analyzer/tests/test_credit_card_recognizer.py)
- [presidio-analyzer/tests/test_crypto_recognizer.py](presidio-analyzer/tests/test_crypto_recognizer.py)
- [presidio-analyzer/tests/test_date_recognizer.py](presidio-analyzer/tests/test_date_recognizer.py)
- [presidio-analyzer/tests/test_email_recognizer.py](presidio-analyzer/tests/test_email_recognizer.py)
- [presidio-analyzer/tests/test_gliner_recognizer.py](presidio-analyzer/tests/test_gliner_recognizer.py)
- [presidio-analyzer/tests/test_iban_recognizer.py](presidio-analyzer/tests/test_iban_recognizer.py)
- [presidio-analyzer/tests/test_mac_recognizer.py](presidio-analyzer/tests/test_mac_recognizer.py)
- [presidio-analyzer/tests/test_phone_recognizer.py](presidio-analyzer/tests/test_phone_recognizer.py)
- [presidio-analyzer/tests/test_tr_phone_number_recognizer.py](presidio-analyzer/tests/test_tr_phone_number_recognizer.py)
- [presidio-analyzer/tests/test_uk_nhs_recognizer.py](presidio-analyzer/tests/test_uk_nhs_recognizer.py)
- [presidio-analyzer/tests/test_url_recognizer.py](presidio-analyzer/tests/test_url_recognizer.py)
- [presidio-analyzer/tests/test_uuid_recognizer.py](presidio-analyzer/tests/test_uuid_recognizer.py)

</details>



This page details the implementation of built-in recognizers in Presidio, categorized into pattern-based generic recognizers and model-based Named Entity Recognition (NER) recognizers.

Sources: [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/__init__.py:1-23]()

## Generic Recognizers

Generic recognizers are primarily implemented using the `PatternRecognizer` base class, which utilizes regular expressions and deny-lists to identify PII. These recognizers often include validation logic, such as checksums, to reduce false positives.

### PatternRecognizer Implementation
The `PatternRecognizer` class serves as the foundation for most generic PII detection. It supports:
*   **Regex Matching**: Multiple `Pattern` objects can be defined for a single entity.
*   **Deny-lists**: A list of words converted into a regex at runtime.
*   **Validation**: Subclasses can override `validate_result` to perform algorithmic checks (e.g., Luhn for Credit Cards).

Sources: [presidio-analyzer/presidio_analyzer/pattern_recognizer.py:24-60]()

### Data Flow: Pattern Recognition
The following diagram illustrates how a generic recognizer processes natural language text into code execution entities.

Generic Recognizer Logic Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Input Text"]
    end

    subgraph "Code Entity Space"
        B["PatternRecognizer.analyze()"]
        C["_analyze_patterns()"]
        D["validate_result()"]
        E["AnalysisExplanation"]
        F["RecognizerResult"]
    end

    A --> B
    B --> C
    C -- "Regex Match" --> D
    D -- "True/False" --> E
    E --> F
```
Sources: [presidio-analyzer/presidio_analyzer/pattern_recognizer.py:97-203]()

### Key Built-in Generic Recognizers

| Recognizer | Entity Type | Implementation Strategy |
| :--- | :--- | :--- |
| `CreditCardRecognizer` | `CREDIT_CARD` | Regex + Luhn Checksum validation [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/credit_card_recognizer.py:10-25](). |
| `EmailRecognizer` | `EMAIL_ADDRESS` | Comprehensive RFC-compliant regex [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/email_recognizer.py:10-20](). |
| `IbanRecognizer` | `IBAN_CODE` | Regex per country + Checksum validation [presidio-analyzer/tests/test_iban_recognizer.py:20-32](). |
| `IpRecognizer` | `IP_ADDRESS` | IPv4 and IPv6 (including compressed/mapped) regex [presidio-analyzer/tests/test_ip_recognizer.py:139-163](). |
| `PhoneRecognizer` | `PHONE_NUMBER` | Wraps `python-phonenumbers` library [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/phone_recognizer.py:15-25](). |
| `UrlRecognizer` | `URL` | Regex with TLD and hostname length validation [presidio-analyzer/tests/test_url_recognizer.py:54-62](). |
| `CryptoRecognizer` | `CRYPTO` | Matches P2PKH, P2SH, and Bech32/Bech32m addresses [presidio-analyzer/tests/test_crypto_recognizer.py:18-35](). |
| `DateRecognizer` | `DATE_TIME` | Matches various date formats including ISO 8601 [presidio-analyzer/tests/test_date_recognizer.py:22-51](). |
| `MacAddressRecognizer`| `MAC_ADDRESS` | Matches standard MAC address formats [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/mac_recognizer.py:10-15](). |
| `UuidRecognizer` | `UUID` | Matches standard UUID/GUID formats [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/uuid_recognizer.py:10-15](). |

Sources: [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/__init__.py:3-11](), [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/phone_recognizer.py:15-29]()

#### PhoneRecognizer Detail
Unlike standard pattern recognizers, the `PhoneRecognizer` leverages the `phonenumbers` library to handle complex regional variations [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/phone_recognizer.py:67-70](). It iterates over `supported_regions` (defaulting to US, GB, DE, FR, IL, IN, CA, BR) and uses `PhoneNumberMatcher` [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/phone_recognizer.py:29-37](). It supports a `leniency` parameter (0-3) to control strictness [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/phone_recognizer.py:38]().

Sources: [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/phone_recognizer.py:15-49]()

---

## NER-based Recognizers

NER recognizers leverage Machine Learning models to detect entities based on context rather than strict patterns. These recognizers usually depend on an `NlpEngine` but can also operate as standalone wrappers for external models.

Sources: [presidio-analyzer/presidio_analyzer/predefined_recognizers/ner/gliner_recognizer.py:26-48]()

### GLiNERRecognizer
GLiNER is a Generalist Model for NER that allows for zero-shot detection using a bidirectional transformer [docs/samples/python/gliner.md:3-9]().

*   **Implementation**: `GLiNERRecognizer` [presidio-analyzer/presidio_analyzer/predefined_recognizers/ner/gliner_recognizer.py:26]().
*   **Ad-hoc Labels**: It can identify entities not seen during training by passing labels as input [presidio-analyzer/presidio_analyzer/predefined_recognizers/ner/gliner_recognizer.py:146-147]().
*   **Chunking**: Uses `CharacterBasedTextChunker` (default 250 chars, 50 overlap) or `TokenizerBasedTextChunker` to handle long texts [presidio-analyzer/presidio_analyzer/predefined_recognizers/ner/gliner_recognizer.py:126-134]().
*   **ONNX Support**: Supports `load_onnx_model=True` for better CPU performance and compatibility with older hardware [presidio-analyzer/presidio_analyzer/predefined_recognizers/ner/gliner_recognizer.py:75-77]().

Sources: [presidio-analyzer/presidio_analyzer/predefined_recognizers/ner/gliner_recognizer.py:26-170](), [docs/samples/python/gliner.md:80-105]()

### TransformersRecognizer
This recognizer wraps HuggingFace `transformers` pipelines for token classification.

*   **Device Detection**: Automatically detects CUDA vs CPU using `device_detector` [presidio-analyzer/presidio_analyzer/nlp_engine/device_detector.py:10-20]().
*   **Aggregation**: Supports sub-word token aggregation strategies to map model tokens back to full words.
*   **Sliding Window**: Implements text chunking with overlap to prevent loss of information at chunk boundaries.

Sources: [presidio-analyzer/presidio_analyzer/predefined_recognizers/nlp_engine_recognizers/transformers_recognizer.py:10-25]()

### Data Flow: NER Recognition
The diagram below bridges natural language text processing to code execution entities within the NER recognition pipeline.

NER Model Integration Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        Text["RawTextInput"]
    end

    subgraph "Code Entity Space"
        Engine["AnalyzerEngine"]
        Rec["GLiNERRecognizer"]
        Chunker["CharacterBasedTextChunker"]
        Model["GLiNER.predict_entities"]
        Map["model_to_presidio_entity_mapping"]
    end

    Text --> Engine
    Engine --> Rec
    Rec --> Chunker
    Chunker -- "Overlapping Chunks" --> Model
    Model -- "Model Labels" --> Map
    Map -- "RecognizerResult" --> Engine
```
Sources: [presidio-analyzer/presidio_analyzer/predefined_recognizers/ner/gliner_recognizer.py:95-108](), [presidio-analyzer/presidio_analyzer/predefined_recognizers/ner/gliner_recognizer.py:171-195]()

### Standard NLP Recognizers
These recognizers are tightly coupled with the `NlpEngine` configured in the `AnalyzerEngine`:
*   **SpacyRecognizer**: Extracts entities identified by spaCy's NER component [presidio-analyzer/presidio_analyzer/predefined_recognizers/nlp_engine_recognizers/spacy_recognizer.py:10-20]().
*   **StanzaRecognizer**: Extracts entities identified by Stanford's Stanza NLP library [presidio-analyzer/presidio_analyzer/predefined_recognizers/nlp_engine_recognizers/stanza_recognizer.py:10-19]().

Sources: [presidio-analyzer/presidio_analyzer/predefined_recognizers/nlp_engine_recognizers/spacy_recognizer.py:10-30](), [presidio-analyzer/presidio_analyzer/predefined_recognizers/nlp_engine_recognizers/stanza_recognizer.py:10-19]()

---

# Page: Country-Specific Recognizers

# Country-Specific Recognizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/recipes/german-language-support/README.md](docs/recipes/german-language-support/README.md)
- [docs/supported_entities.md](docs/supported_entities.md)
- [presidio-analyzer/presidio_analyzer/conf/default_recognizers.yaml](presidio-analyzer/presidio_analyzer/conf/default_recognizers.yaml)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/australia/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/australia/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/australia/au_abn_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/australia/au_abn_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/australia/au_acn_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/australia/au_acn_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/australia/au_medicare_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/australia/au_medicare_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/australia/au_tfn_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/australia/au_tfn_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/canada/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/canada/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/canada/ca_postal_code_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/canada/ca_postal_code_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/canada/ca_sin_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/canada/ca_sin_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/finland/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/finland/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_bsnr_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_bsnr_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_health_insurance_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_health_insurance_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_id_card_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_id_card_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_lanr_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_lanr_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_passport_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_passport_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_social_security_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_social_security_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_tax_id_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_tax_id_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_vat_id_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/germany/de_vat_id_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/in_aadhaar_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/in_aadhaar_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/in_gstin_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/in_gstin_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/in_pan_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/in_pan_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/in_passport_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/in_passport_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/in_vehicle_registration_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/in_vehicle_registration_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/in_voter_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/india/in_voter_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/italy/it_identity_card_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/italy/it_identity_card_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/italy/it_passport_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/italy/it_passport_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/kr_frn_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/kr_frn_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/kr_rrn_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/kr_rrn_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/nigeria/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/nigeria/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/nigeria/ng_nin_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/nigeria/ng_nin_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/nigeria/ng_vehicle_registration_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/nigeria/ng_vehicle_registration_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/ph_passport_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/ph_passport_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/ph_tin_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/ph_tin_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/ph_umid_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/ph_umid_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/poland/pl_pesel_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/poland/pl_pesel_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_company_registration_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_company_registration_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_driver_license_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_driver_license_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_id_number_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_id_number_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_income_tax_number_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_income_tax_number_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_license_plate_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_license_plate_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_passport_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_passport_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_phone_number_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/south_africa/za_phone_number_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/spain/es_nie_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/spain/es_nie_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/spain/es_nif_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/spain/es_nif_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/sweden/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/sweden/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/sweden/se_organisationsnummer_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/sweden/se_organisationsnummer_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/sweden/se_personnummer_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/sweden/se_personnummer_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/thai/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/thai/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/thai/th_tnin_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/thai/th_tnin_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/turkey/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/turkey/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/turkey/tr_license_plate_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/turkey/tr_license_plate_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/turkey/tr_national_id_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/turkey/tr_national_id_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/uk/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/uk/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/uk/uk_driving_licence_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/uk/uk_driving_licence_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/uk/uk_passport_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/uk/uk_passport_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/uk/uk_vehicle_registration_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/uk/uk_vehicle_registration_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/aba_routing_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/aba_routing_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/medical_license_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/medical_license_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/us_driver_license_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/us_driver_license_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/us_itin_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/us_itin_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/us_ssn_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/us_ssn_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/ip_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/ip_recognizer.py)
- [presidio-analyzer/tests/test_ca_postal_code_recognizer.py](presidio-analyzer/tests/test_ca_postal_code_recognizer.py)
- [presidio-analyzer/tests/test_ca_sin_recognizer.py](presidio-analyzer/tests/test_ca_sin_recognizer.py)
- [presidio-analyzer/tests/test_es_nie_recognizer.py](presidio-analyzer/tests/test_es_nie_recognizer.py)
- [presidio-analyzer/tests/test_es_nif_recognizer.py](presidio-analyzer/tests/test_es_nif_recognizer.py)
- [presidio-analyzer/tests/test_in_aadhaar_recognizer.py](presidio-analyzer/tests/test_in_aadhaar_recognizer.py)
- [presidio-analyzer/tests/test_in_gstin_recognizer.py](presidio-analyzer/tests/test_in_gstin_recognizer.py)
- [presidio-analyzer/tests/test_in_vehicle_registration_recognizer.py](presidio-analyzer/tests/test_in_vehicle_registration_recognizer.py)
- [presidio-analyzer/tests/test_ip_recognizer.py](presidio-analyzer/tests/test_ip_recognizer.py)
- [presidio-analyzer/tests/test_kr_brn_recognizer.py](presidio-analyzer/tests/test_kr_brn_recognizer.py)
- [presidio-analyzer/tests/test_kr_driver_license_recognizer.py](presidio-analyzer/tests/test_kr_driver_license_recognizer.py)
- [presidio-analyzer/tests/test_kr_frn_recognizer.py](presidio-analyzer/tests/test_kr_frn_recognizer.py)
- [presidio-analyzer/tests/test_kr_rrn_recognizer.py](presidio-analyzer/tests/test_kr_rrn_recognizer.py)
- [presidio-analyzer/tests/test_ng_nin_recognizer.py](presidio-analyzer/tests/test_ng_nin_recognizer.py)
- [presidio-analyzer/tests/test_ng_vehicle_registration_recognizer.py](presidio-analyzer/tests/test_ng_vehicle_registration_recognizer.py)
- [presidio-analyzer/tests/test_ph_passport_recognizer.py](presidio-analyzer/tests/test_ph_passport_recognizer.py)
- [presidio-analyzer/tests/test_ph_umid_recognizer.py](presidio-analyzer/tests/test_ph_umid_recognizer.py)
- [presidio-analyzer/tests/test_pl_pesel_recognizer.py](presidio-analyzer/tests/test_pl_pesel_recognizer.py)
- [presidio-analyzer/tests/test_se_organisationsnummer_recognizer.py](presidio-analyzer/tests/test_se_organisationsnummer_recognizer.py)
- [presidio-analyzer/tests/test_se_personnummer_recognizer.py](presidio-analyzer/tests/test_se_personnummer_recognizer.py)
- [presidio-analyzer/tests/test_th_tnin_recognizer.py](presidio-analyzer/tests/test_th_tnin_recognizer.py)
- [presidio-analyzer/tests/test_tr_license_plate_recognizer.py](presidio-analyzer/tests/test_tr_license_plate_recognizer.py)
- [presidio-analyzer/tests/test_tr_national_id_recognizer.py](presidio-analyzer/tests/test_tr_national_id_recognizer.py)
- [presidio-analyzer/tests/test_uk_driving_licence_recognizer.py](presidio-analyzer/tests/test_uk_driving_licence_recognizer.py)
- [presidio-analyzer/tests/test_uk_passport_recognizer.py](presidio-analyzer/tests/test_uk_passport_recognizer.py)
- [presidio-analyzer/tests/test_uk_vehicle_registration_recognizer.py](presidio-analyzer/tests/test_uk_vehicle_registration_recognizer.py)
- [presidio-analyzer/tests/test_us_bank_recognizer.py](presidio-analyzer/tests/test_us_bank_recognizer.py)
- [presidio-analyzer/tests/test_us_driver_license_recognizer.py](presidio-analyzer/tests/test_us_driver_license_recognizer.py)
- [presidio-analyzer/tests/test_us_itin_recognizer.py](presidio-analyzer/tests/test_us_itin_recognizer.py)
- [presidio-analyzer/tests/test_us_passport_recognizer.py](presidio-analyzer/tests/test_us_passport_recognizer.py)
- [presidio-analyzer/tests/test_us_ssn_recognizer.py](presidio-analyzer/tests/test_us_ssn_recognizer.py)
- [presidio-analyzer/tests/test_za_id_number_recognizer.py](presidio-analyzer/tests/test_za_id_number_recognizer.py)

</details>



This page documents the jurisdiction-scoped recognizers in Presidio for the US, UK, DE, IN, IT, KR, SG, AU, CA, PL, FI, ES, SE, TR, PH, NG, ZA, and TH. These recognizers detect PII entities unique to specific countries using the `COUNTRY_CODE` filtering mechanism, regex patterns, context words, and algorithmic checksum validation.

## Overview and Filtering Mechanism

Country-specific recognizers extend the `PatternRecognizer` class and reside within `presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/` [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py:8-161]().

### The `COUNTRY_CODE` Attribute
Each country-specific recognizer class defines a `COUNTRY_CODE` attribute (e.g., `COUNTRY_CODE = "kr"` in [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/kr_rrn_recognizer.py:35](), or `COUNTRY_CODE = "es"` in [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/spain/es_nie_recognizer.py:24]()). The `RecognizerRegistry` uses this attribute to filter recognizers against configured jurisdictions in `default_recognizers.yaml` [presidio-analyzer/presidio_analyzer/conf/default_recognizers.yaml:22-24]().

### Validation Strategies and Sanitization
To prevent false positives, recognizers override `validate_result(pattern_text)` [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/kr_rrn_recognizer.py:75-85]() and sanitize inputs using `EntityRecognizer.sanitize_value()` [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/spain/es_nie_recognizer.py:61-63]() to strip delimiters like hyphens or spaces before applying checksums (Modulo 11, Verhoeff, Luhn, Modulo 23, Modulo 31) or birth-date constraints.

### Data Flow: Recognition to Validation

**Pattern Matching and Validation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputText[""My RRN is 900101-1234567""]
    end

    subgraph "Code Entity Space: PatternRecognizer"
        PR_Analyze["PatternRecognizer.analyze()"]
        Regex["PATTERNS (Regex)"]
        Validate["validate_result()"]
        Sanitize["EntityRecognizer.sanitize_value()"]
        Checksum["_validate_checksum()"]
    end

    InputText --> PR_Analyze
    PR_Analyze --> Regex
    Regex -->|Match Found| Validate
    Validate --> Sanitize
    Sanitize --> Checksum
    Checksum -->|True| Result["RecognizerResult (Score 1.0)"]
    Checksum -->|False| Drop["Discard Result"]
```
**Sources:** [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/kr_rrn_recognizer.py:37-43](), [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/kr_rrn_recognizer.py:75-106](), [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/spain/es_nie_recognizer.py:61-63]()

---

## Supported Countries and Recognizers

### South Korea (KR)
Recognizers for Korean identifiers are located in `presidio_analyzer/predefined_recognizers/country_specific/korea/`. Note that the deprecated `kr` language code is accepted as a backward-compatibility alias, while modern configurations use ISO 639-1 code `ko` [CHANGELOG.md:17-17].

| Entity | Class Name | Validation Logic |
| :--- | :--- | :--- |
| `KR_RRN` | `KrRrnRecognizer` | Birthdate format, region code [0-95], and Modulo 10/11 checksum [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/kr_rrn_recognizer.py:131-143](). |
| `KR_BRN` | `KrBrnRecognizer` | Business Registration Number validation. |
| `KR_DRIVER_LICENSE` | `KrDriverLicenseRecognizer` | Regional format and serial validation. |
| `KR_PASSPORT` | `KrPassportRecognizer` | Korean Passport number recognition. |

**Sources:** [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/kr_rrn_recognizer.py:6-143](), [CHANGELOG.md:17-17]()

### Finland (FI)
*   **FI_PERSONAL_IDENTITY_CODE:** The `FiPersonalIdentityCodeRecognizer` detects Finnish Personal Identity Codes (HETU). It normalizes check characters to uppercase [CHANGELOG.md:24-24], extracts century information via separator symbols (`+`, `-`, `A`) [CHANGELOG.md:32-32], and computes a Modulo 31 checksum remainder.

**Sources:** [CHANGELOG.md:24-24](), [CHANGELOG.md:32-32]()

### Philippines (PH)
Recognizers for the Philippines are exported via `presidio_analyzer/predefined_recognizers/country_specific/philippines/__init__.py` [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/__init__.py:1-12]().

| Entity | Class Name | Validation Logic |
| :--- | :--- | :--- |
| `PH_TIN` | `PhTinRecognizer` | Weighted modulo 11 algorithm on the first 8 digits to verify the 9th check digit. |
| `PH_PASSPORT` | `PhPassportRecognizer` | Pattern-based recognition for Philippine Passports [CHANGELOG.md:39-39]. |
| `PH_UMID` | `PhUmidRecognizer` | Philippine Unified Multi-Purpose ID (UMID/CRN) in dashed and plain 12-digit formats [CHANGELOG.md:14-14]. |

**Sources:** [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/__init__.py:1-12](), [CHANGELOG.md:14-14](), [CHANGELOG.md:39-39]()

### Spain (ES)
Spanish recognizers handle national identity numbers [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/spain/es_nie_recognizer.py:6-8]().

*   **ES_NIE:** The `EsNieRecognizer` detects Foreigner Identity Numbers. It upper-cases input, replaces leading `X`, `Y`, `Z` with `0`, `1`, `2`, and performs modulo 23 checksum calculation against `TRWAGMYFPDXBNJZSQVHLCKE` [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/spain/es_nie_recognizer.py:61-77]().
*   **ES_NIF:** The `EsNifRecognizer` handles standard Spanish personal tax IDs with uppercase check-letter mod-23 validation [CHANGELOG.md:28-28].

**Sources:** [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/spain/es_nie_recognizer.py:1-77](), [CHANGELOG.md:28-28]()

### Singapore (SG)
*   **SG_UEN:** The `SgUenRecognizer` detects Unique Entity Numbers with case normalization of check characters [CHANGELOG.md:24-24] across three distinct formats (9 digits, 10-digit year prefix, and entity type codes).
*   **SG_NRIC_FIN:** Detects National Registration Identification Cards [docs/supported_entities.md:87-87].

**Sources:** [CHANGELOG.md:24-24](), [docs/supported_entities.md:87-88]()

---

## Implementation Detail: Checksum Validation Architecture

**Comparison of Checksum Implementations**
```mermaid
classDiagram
    class PatternRecognizer {
        +analyze()
        +validate_result()
    }
    class KrRrnRecognizer {
        +COUNTRY_CODE: "kr"
        +_validate_checksum(rrn)
        +_validate_region_code(code)
    }
    class SgUenRecognizer {
        +COUNTRY_CODE: "sg"
        +validate_uen_format_a(uen)
        +validate_uen_format_b(uen)
        +validate_uen_format_c(uen)
    }
    class FiPersonalIdentityCodeRecognizer {
        +COUNTRY_CODE: "fi"
        +validate_result(text)
    }

    PatternRecognizer <|-- KrRrnRecognizer
    PatternRecognizer <|-- SgUenRecognizer
    PatternRecognizer <|-- FiPersonalIdentityCodeRecognizer

    note for KrRrnRecognizer "Weights: [2,3,4,5,6,7,8,9,2,3,4,5]"
    note for SgUenRecognizer "Format-specific weights and alphabets"
    note for FiPersonalIdentityCodeRecognizer "Modulo 31 on date + individual number"
```
**Sources:** [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/korea/kr_rrn_recognizer.py:128-129](), [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/singapore/sg_uen_recognizer.py:33-40]()

---

## Other Notable Jurisdictions

### Australia (AU)
*   **AU_ABN:** Australian Business Number, validated via a weighted sum where the first digit has 1 subtracted per official ABR rules [CHANGELOG.md:29-29].
*   **AU_ACN:** Australian Company Number, validated via Modulo 10.
*   **AU_TFN, AU_MEDICARE:** Tax File Number and Medicare recognizers [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py:8-11]().

**Sources:** [CHANGELOG.md:29-29](), [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py:8-11]()

### Poland (PL)
*   **PL_PESEL:** The `PlPeselRecognizer` validates Polish PESEL national identification numbers using birth-date encoding checks and check-digit weighting `check = (10 - weighted_sum % 10) % 10` [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/poland/pl_pesel_recognizer.py:1-60]().

**Sources:** [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/poland/pl_pesel_recognizer.py:1-60]()

### United Kingdom (UK)
*   **UK_NINO:** National Insurance Number with strict regex grouping to prevent trailing numeric false positives [CHANGELOG.md:34-34].
*   **NHS, UK_DRIVING_LICENCE, UK_PASSPORT, UK_POSTCODE, UK_VEHICLE_REGISTRATION:** Additional UK recognizers [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py:144-153]().

**Sources:** [CHANGELOG.md:34-34](), [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py:144-153]()

### United States (US)
*   **US_SSN:** Social Security Number validation with explicit sample denylists [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/us_ssn_recognizer.py:1-61]().
*   **US_BANK_NUMBER, US_DRIVER_LICENSE, US_ITIN, US_PASSPORT, US_MBI, US_NPI, ABA_ROUTING:** US financial and administrative identifiers [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py:156-162]().

**Sources:** [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/us_ssn_recognizer.py:1-61](), [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py:156-162]()

### Nigeria (NG)
*   **NG_NIN:** National Identification Number using Verhoeff algorithm validation, supporting leading-zero NIIN preservation [CHANGELOG.md:30-30].
*   **NG_VEHICLE_REGISTRATION:** Nigerian vehicle registration plates [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py:75-76]().

**Sources:** [CHANGELOG.md:30-30](), [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py:75-76]()

### India (IN)
*   **IN_PAN, IN_AADHAAR, IN_PASSPORT, IN_VOTER:** Indian identity numbers [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py:48-53]().
*   **IN_VEHICLE_REGISTRATION:** Vehicle registration normalization with zero-padded district codes [CHANGELOG.md:33-33].

**Sources:** [CHANGELOG.md:33-33](), [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py:48-53]()

### South Africa (ZA)
*   **ZA_ID_NUMBER:** 13-digit national identity number utilizing birth-date checks and Luhn checksum validation [CHANGELOG.md:10-10].
*   **ZA_PASSPORT, ZA_INCOME_TAX_NUMBER, ZA_DRIVER_LICENSE, ZA_VAT_NUMBER, ZA_COMPANY_REGISTRATION, ZA_TRAFFIC_REGISTER_NUMBER, ZA_LICENSE_PLATE, ZA_MOBILE_NUMBER, ZA_TELEPHONE_NUMBER:** Comprehensive South African identifiers disabled by default [CHANGELOG.md:11-11].

**Sources:** [CHANGELOG.md:10-11]()

### Thailand (TH)
*   **TH_TNIN:** Thai National ID Number with expanded province code ranges [CHANGELOG.md:31-31].

**Sources:** [CHANGELOG.md:31-31]()

---

# Page: Third-Party and LLM Recognizers

# Third-Party and LLM Recognizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/samples/python/custom_presidio.py](docs/samples/python/custom_presidio.py)
- [docs/samples/python/example_remote_recognizer.py](docs/samples/python/example_remote_recognizer.py)
- [docs/samples/python/flair_recognizer.py](docs/samples/python/flair_recognizer.py)
- [docs/samples/python/text_analytics/__init__.py](docs/samples/python/text_analytics/__init__.py)
- [e2e-tests/resources/ollama_test_config.yaml](e2e-tests/resources/ollama_test_config.yaml)
- [presidio-analyzer/presidio_analyzer/analyzer_engine_provider.py](presidio-analyzer/presidio_analyzer/analyzer_engine_provider.py)
- [presidio-analyzer/presidio_analyzer/chunkers/base_chunker.py](presidio-analyzer/presidio_analyzer/chunkers/base_chunker.py)
- [presidio-analyzer/presidio_analyzer/chunkers/character_based_text_chunker.py](presidio-analyzer/presidio_analyzer/chunkers/character_based_text_chunker.py)
- [presidio-analyzer/presidio_analyzer/conf/langextract_config_azureopenai.yaml](presidio-analyzer/presidio_analyzer/conf/langextract_config_azureopenai.yaml)
- [presidio-analyzer/presidio_analyzer/conf/langextract_config_basic.yaml](presidio-analyzer/presidio_analyzer/conf/langextract_config_basic.yaml)
- [presidio-analyzer/presidio_analyzer/llm_utils/config_loader.py](presidio-analyzer/presidio_analyzer/llm_utils/config_loader.py)
- [presidio-analyzer/presidio_analyzer/lm_recognizer.py](presidio-analyzer/presidio_analyzer/lm_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/ahds_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/ahds_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/azure_ai_language.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/azure_ai_language.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/azure_openai_langextract_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/azure_openai_langextract_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/basic_langextract_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/basic_langextract_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/langextract_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/langextract_recognizer.py)
- [presidio-analyzer/tests/conf/test_azure_ai_language_reco.yaml](presidio-analyzer/tests/conf/test_azure_ai_language_reco.yaml)
- [presidio-analyzer/tests/test_ahds_recognizer_credential_selection.py](presidio-analyzer/tests/test_ahds_recognizer_credential_selection.py)
- [presidio-analyzer/tests/test_analyzer_engine_provider.py](presidio-analyzer/tests/test_analyzer_engine_provider.py)
- [presidio-analyzer/tests/test_azure_ai_language_recognizer.py](presidio-analyzer/tests/test_azure_ai_language_recognizer.py)
- [presidio-analyzer/tests/test_azure_openai_langextract_recognizer.py](presidio-analyzer/tests/test_azure_openai_langextract_recognizer.py)
- [presidio-analyzer/tests/test_base_chunker.py](presidio-analyzer/tests/test_base_chunker.py)
- [presidio-analyzer/tests/test_basic_langextract_recognizer.py](presidio-analyzer/tests/test_basic_langextract_recognizer.py)
- [presidio-analyzer/tests/test_character_based_text_chunker.py](presidio-analyzer/tests/test_character_based_text_chunker.py)
- [presidio-analyzer/tests/test_config_loader.py](presidio-analyzer/tests/test_config_loader.py)
- [presidio-analyzer/tests/test_text_chunker_provider.py](presidio-analyzer/tests/test_text_chunker_provider.py)
- [presidio-anonymizer/presidio_anonymizer/operators/ahds_surrogate.py](presidio-anonymizer/presidio_anonymizer/operators/ahds_surrogate.py)
- [presidio-anonymizer/tests/test_ahds_surrogate.py](presidio-anonymizer/tests/test_ahds_surrogate.py)
- [presidio-anonymizer/tests/test_ahds_surrogate_credential_selection.py](presidio-anonymizer/tests/test_ahds_surrogate_credential_selection.py)

</details>



This page documents the remote and AI-powered recognizers within the Presidio Analyzer. Unlike pattern-based or local NER recognizers, these components leverage external cloud services (Azure AI Language, Azure Health Data Services) or Large Language Models (LLMs via Azure OpenAI or Ollama) to identify PII.

## Remote Recognizer Base Class

The `RemoteRecognizer` is an abstract base class designed to facilitate communication with external APIs. It extends the `EntityRecognizer` and provides a standardized interface for sending text to a remote service and parsing the response into Presidio's `RecognizerResult` format [presidio-analyzer/presidio_analyzer/remote_recognizer.py:1-40]().

### Data Flow: Remote Recognition Pipeline

The following diagram illustrates how `RemoteRecognizer` implementations bridge the gap between Presidio's local analysis loop and external cloud PII detection services.

**External Service Integration Flow**
```mermaid
graph TD
    subgraph "Presidio Code Entity Space"
        A["AnalyzerEngine.analyze()"] -- "calls" --> B["RemoteRecognizer.analyze()"]
        B -- "prepares" --> C["HTTP Request/SDK Client"]
        D["RecognizerResult"] -- "returned to" --> A
    end

    subgraph "Natural Language Space (External)"
        C -- "Raw Text" --> E["Cloud Service (Azure AI / AHDS)"]
        E -- "Entities + Scores" --> F["JSON Response"]
    end

    F -- "parsed by" --> B
    B -- "instantiates" --> D
```
**Sources:** [presidio-analyzer/presidio_analyzer/remote_recognizer.py:5-25](), [presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/ahds_recognizer.py:99-137]()

---

## Azure Health Data Services (AHDS) Recognizer

The `AzureHealthDeidRecognizer` integrates with the Azure Health Data Services de-identification API. It is specifically tuned for Protected Health Information (PHI) and PII within medical contexts [presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/ahds_recognizer.py:30-31]().

### Implementation Details
- **Class:** `AzureHealthDeidRecognizer` [presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/ahds_recognizer.py:30-31]()
- **Operation:** Uses the `DeidentificationOperationType.TAG` operation to identify entities without modifying the original text [presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/ahds_recognizer.py:113-117]().
- **Authentication:** Utilizes `get_azure_credential()` which defaults to a restricted credential chain (Managed Identity, Workload Identity) for production and `DefaultAzureCredential` for development if `ENV=development` is set [presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/ahds_recognizer.py:71-74]().

### Supported Entities
It dynamically fetches supported entities from the `PhiCategory` enum provided by the Azure SDK [presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/ahds_recognizer.py:81-89](). It returns results as `RecognizerResult` objects with scores rounded to two decimal places [presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/ahds_recognizer.py:129-136]().

**Sources:** [presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/ahds_recognizer.py:1-149]()

---

## Azure AI Language Recognizer

The `AzureAILanguageRecognizer` leverages Azure's Text Analytics PII endpoint. It supports a wide range of global PII categories including financial, personal, and IT-related entities [presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/azure_ai_language.py:18-19]().

### Setup and Configuration
1. **Requirements:** `pip install "presidio-analyzer[azure-ai-language]"` (requires `azure-ai-textanalytics`) [presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/azure_ai_language.py:61-68]().
2. **Environment Variables:** Requires `AZURE_AI_KEY` and `AZURE_AI_ENDPOINT` [presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/azure_ai_language.py:99-111]().
3. **Integration:** Can be added programmatically to the `RecognizerRegistry` or via YAML configuration using `MockAzureAiLanguageRecognizer` for testing [presidio-analyzer/tests/conf/test_azure_ai_language_reco.yaml:6-12]().

**Sources:** [presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/azure_ai_language.py:1-171](), [presidio-analyzer/tests/test_azure_ai_language_recognizer.py:24-60]()

---

## LLM-Based Recognizers (LangExtract)

Presidio provides LLM-based recognition through the `LangExtractRecognizer` and its specializations like `AzureOpenAILangExtractRecognizer` and `BasicLangExtractRecognizer`. These recognizers use the `LangExtract` library to extract PII using prompt engineering.

### LangExtract Architecture

The LLM recognizer bridges Presidio's entity types to LLM prompts using Jinja2 templates and YAML-based configurations.

**LLM Entity Extraction Flow**
```mermaid
graph TD
    subgraph "Presidio Code Entity Space"
        G["LangExtractRecognizer"] -- "calls" --> H["LangExtractHelper.extract_entities()"]
        H -- "uses" --> I["ModelConfig (Ollama/AzureOpenAI)"]
        H -- "renders" --> J["Jinja2 Template"]
        K["RecognizerResult"] -- "created from" --> H
    end

    subgraph "Natural Language Space"
        J -- "System Message + Context" --> L["LLM Provider (Ollama/Azure OpenAI)"]
        L -- "Structured JSON" --> H
    end

    I -- "loaded from" --> M["langextract_config_*.yaml"]
```
**Sources:** [presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/langextract_recognizer.py:20-60](), [presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/basic_langextract_recognizer.py:10-30]()

### Supported LLM Providers
- **Ollama**: For local model deployment (e.g., `qwen2.5:1.5b`) [presidio-analyzer/tests/test_basic_langextract_recognizer.py:10-10]()
- **Azure OpenAI**: For cloud-based deployment (e.g., `gpt-4o`)

### Configuration (YAML)
LLM recognizers rely on configuration files like `langextract_config_basic.yaml`:
- `entity_mappings`: Maps LLM-generated labels to Presidio internal entity types (e.g., `email: EMAIL_ADDRESS`) [presidio-analyzer/tests/test_basic_langextract_recognizer.py:21-21]()
- `prompt_file`: Points to the Jinja2 template used for the system prompt [presidio-analyzer/tests/test_basic_langextract_recognizer.py:33-33]()

**Sources:** [presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/azure_openai_langextract_recognizer.py:1-45](), [presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/basic_langextract_recognizer.py:1-102]()

---

## Text Chunkers

When processing long documents with LLM or remote recognizers, token limits and context windows require text splitting. Presidio includes character-based chunkers with word boundary preservation under `presidio_analyzer.chunkers` [presidio-analyzer/presidio_analyzer/chunkers/character_based_text_chunker.py:1-126]().

### CharacterBasedTextChunker
- **Class:** `CharacterBasedTextChunker` (inherits from `BaseTextChunker`) [presidio-analyzer/presidio_analyzer/chunkers/character_based_text_chunker.py:17-17]()
- **Behavior:** Splits text into overlapping chunks of size `chunk_size` with `chunk_overlap`, automatically extending chunk boundaries to nearest whitespace or newline (`WORD_BOUNDARY_CHARS`) to avoid splitting tokens mid-word [presidio-analyzer/presidio_analyzer/chunkers/character_based_text_chunker.py:20-126]().

**Sources:** [presidio-analyzer/presidio_analyzer/chunkers/character_based_text_chunker.py:1-126]()

---

## AHDS Surrogate Operator (Anonymizer Integration)

While not a recognizer, the `AHDSSurrogate` operator in `presidio-anonymizer` works in tandem with `AzureHealthDeidRecognizer`. It uses the AHDS service to generate contextually relevant "surrogates" (e.g., replacing a real name with a fake but realistic name) [presidio-anonymizer/presidio_anonymizer/operators/ahds_surrogate.py:43-50]().

### Entity Mapping
The operator maintains an `ENTITY_TYPE_MAPPING` to translate Presidio's granular entities into AHDS-compatible categories [presidio-anonymizer/presidio_anonymizer/operators/ahds_surrogate.py:52-195]():

| Presidio Entity | AHDS Category |
| :--- | :--- |
| `PERSON`, `PATIENT`, `CONDITION` | `PATIENT` |
| `PHONE_NUMBER`, `PHONE` | `PHONE` |
| `US_SSN`, `SSN` | `SOCIAL_SECURITY` |
| `CREDIT_CARD`, `IBAN_CODE`, `CRYPTO` | `ACCOUNT` |
| `LOCATION`, `ADDRESS`, `CITY` | `LOCATION_OTHER` / `STREET` / `CITY` |
| `IP_ADDRESS`, `URL`, `MAC_ADDRESS` | `IP_ADDRESS` / `URL` / `MAC_ADDRESS` |

**Sources:** [presidio-anonymizer/presidio_anonymizer/operators/ahds_surrogate.py:52-195]()

---

# Page: NLP Engine Layer

# NLP Engine Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/analyzer/nlp_engines/gpu_usage.md](docs/analyzer/nlp_engines/gpu_usage.md)
- [docs/samples/python/transformers_recognizer/__init__.py](docs/samples/python/transformers_recognizer/__init__.py)
- [docs/samples/python/transformers_recognizer/configuration.py](docs/samples/python/transformers_recognizer/configuration.py)
- [docs/samples/python/transformers_recognizer/index.md](docs/samples/python/transformers_recognizer/index.md)
- [docs/samples/python/transformers_recognizer/transformer_recognizer.py](docs/samples/python/transformers_recognizer/transformer_recognizer.py)
- [presidio-analyzer/install_nlp_models.py](presidio-analyzer/install_nlp_models.py)
- [presidio-analyzer/presidio_analyzer/batch_analyzer_engine.py](presidio-analyzer/presidio_analyzer/batch_analyzer_engine.py)
- [presidio-analyzer/presidio_analyzer/conf/slim.yaml](presidio-analyzer/presidio_analyzer/conf/slim.yaml)
- [presidio-analyzer/presidio_analyzer/nlp_engine/__init__.py](presidio-analyzer/presidio_analyzer/nlp_engine/__init__.py)
- [presidio-analyzer/presidio_analyzer/nlp_engine/device_detector.py](presidio-analyzer/presidio_analyzer/nlp_engine/device_detector.py)
- [presidio-analyzer/presidio_analyzer/nlp_engine/ner_model_configuration.py](presidio-analyzer/presidio_analyzer/nlp_engine/ner_model_configuration.py)
- [presidio-analyzer/presidio_analyzer/nlp_engine/nlp_artifacts.py](presidio-analyzer/presidio_analyzer/nlp_engine/nlp_artifacts.py)
- [presidio-analyzer/presidio_analyzer/nlp_engine/nlp_engine.py](presidio-analyzer/presidio_analyzer/nlp_engine/nlp_engine.py)
- [presidio-analyzer/presidio_analyzer/nlp_engine/nlp_engine_provider.py](presidio-analyzer/presidio_analyzer/nlp_engine/nlp_engine_provider.py)
- [presidio-analyzer/presidio_analyzer/nlp_engine/slim_spacy_nlp_engine.py](presidio-analyzer/presidio_analyzer/nlp_engine/slim_spacy_nlp_engine.py)
- [presidio-analyzer/presidio_analyzer/nlp_engine/spacy_nlp_engine.py](presidio-analyzer/presidio_analyzer/nlp_engine/spacy_nlp_engine.py)
- [presidio-analyzer/presidio_analyzer/nlp_engine/stanza_nlp_engine.py](presidio-analyzer/presidio_analyzer/nlp_engine/stanza_nlp_engine.py)
- [presidio-analyzer/presidio_analyzer/nlp_engine/transformers_nlp_engine.py](presidio-analyzer/presidio_analyzer/nlp_engine/transformers_nlp_engine.py)
- [presidio-analyzer/presidio_analyzer/remote_recognizer.py](presidio-analyzer/presidio_analyzer/remote_recognizer.py)
- [presidio-analyzer/tests/conftest.py](presidio-analyzer/tests/conftest.py)
- [presidio-analyzer/tests/test_batch_analyzer_engine.py](presidio-analyzer/tests/test_batch_analyzer_engine.py)
- [presidio-analyzer/tests/test_device_detector.py](presidio-analyzer/tests/test_device_detector.py)
- [presidio-analyzer/tests/test_nlp_engine_provider.py](presidio-analyzer/tests/test_nlp_engine_provider.py)
- [presidio-analyzer/tests/test_slim_spacy_nlp_engine.py](presidio-analyzer/tests/test_slim_spacy_nlp_engine.py)
- [presidio-analyzer/tests/test_spacy_nlp_engine.py](presidio-analyzer/tests/test_spacy_nlp_engine.py)
- [presidio-analyzer/tests/test_stanza_nlp_engine.py](presidio-analyzer/tests/test_stanza_nlp_engine.py)
- [presidio-analyzer/tests/test_stanza_recognizer.py](presidio-analyzer/tests/test_stanza_recognizer.py)
- [presidio-analyzer/tests/test_transformers_recognizer.py](presidio-analyzer/tests/test_transformers_recognizer.py)

</details>



The NLP Engine layer provides an abstraction for Natural Language Processing (NLP) tasks required by Presidio, such as tokenization, lemmatization, Part-of-Speech (POS) tagging, and Named Entity Recognition (NER) [presidio-analyzer/presidio_analyzer/nlp_engine/nlp_engine.py:1-10](). By decoupling the analyzer logic from specific NLP frameworks, Presidio supports multiple backends including spaCy, Stanza, HuggingFace Transformers, Slim spaCy, and a No-Op engine [presidio-analyzer/presidio_analyzer/nlp_engine/nlp_engine_provider.py:21-37]().

Sources: [presidio-analyzer/presidio_analyzer/nlp_engine/nlp_engine.py:1-10](), [presidio-analyzer/presidio_analyzer/nlp_engine/nlp_engine_provider.py:21-37]()

## NlpEngine Abstraction

The `NlpEngine` is an abstract base class that defines the interface for all NLP backend implementations [presidio-analyzer/presidio_analyzer/nlp_engine/nlp_engine.py:12-15](). It is responsible for loading models, processing text into structured artifacts, and providing language-specific utilities like stop-word detection [presidio-analyzer/presidio_analyzer/nlp_engine/spacy_nlp_engine.py:19-26]().

### Key Data Structures

#### NlpArtifacts
The result of any text processing is encapsulated in an `NlpArtifacts` object. This structure serves as the bridge between the "Natural Language Space" (raw text) and the "Code Entity Space" (structured data used by recognizers) [presidio-analyzer/presidio_analyzer/nlp_engine/nlp_artifacts.py:1-10]().

| Attribute | Description |
| :--- | :--- |
| `entities` | List of NER entities detected by the underlying model. |
| `tokens` | List of token strings. |
| `lemmas` | List of lemmatized versions of the tokens. |
| `tokens_indices` | The start indices of each token in the original text. |
| `keywords` | Extracted keywords for context-based scoring. |

Sources: [presidio-analyzer/presidio_analyzer/nlp_engine/nlp_artifacts.py:5-25]()

#### NerModelConfiguration
This class manages how raw model labels are mapped to Presidio's internal PII entities using Pydantic validation [presidio-analyzer/presidio_analyzer/nlp_engine/ner_model_configuration.py:33-49](). It includes:
*   `model_to_presidio_entity_mapping`: A dictionary mapping model-specific labels (e.g., `PER`) to Presidio entities (e.g., `PERSON`) [presidio-analyzer/presidio_analyzer/nlp_engine/ner_model_configuration.py:66-69]().
*   `labels_to_ignore`: Labels that should be filtered out from the final results [presidio-analyzer/presidio_analyzer/nlp_engine/ner_model_configuration.py:51-53]().
*   `low_confidence_score_multiplier`: Used to penalize scores for entities known to have lower accuracy [presidio-analyzer/presidio_analyzer/nlp_engine/ner_model_configuration.py:74-76]().
*   `aggregation_strategy`: Defines how to aggregate sub-word tokens into full words (e.g., `max`, `simple`) [presidio-analyzer/presidio_analyzer/nlp_engine/ner_model_configuration.py:80-90]().

Sources: [presidio-analyzer/presidio_analyzer/nlp_engine/ner_model_configuration.py:33-49](), [presidio-analyzer/presidio_analyzer/nlp_engine/ner_model_configuration.py:66-76](), [presidio-analyzer/presidio_analyzer/nlp_engine/ner_model_configuration.py:80-90]()

## NLP Engine Provider and Factory

The `NlpEngineProvider` acts as a factory to instantiate the correct engine based on a configuration dictionary or YAML file [presidio-analyzer/presidio_analyzer/nlp_engine/nlp_engine_provider.py:21-37](). It supports `spacy`, `stanza`, `transformers`, `slim`, and `no_op` engine types [presidio-analyzer/presidio_analyzer/nlp_engine/nlp_engine_provider.py:45-52]().

### Engine Initialization Flow

The diagram below illustrates how the `NlpEngineProvider` translates a configuration into a concrete engine instance.

**NlpEngine Initialization Logic**
```mermaid
graph TD
    A["NlpEngineProvider(conf_file)"] --> B["Read YAML"]
    B --> C["ConfigurationValidator.validate_nlp_configuration"]
    C --> D{"nlp_engine_name"}
    D -- "spacy" --> E["SpacyNlpEngine"]
    D -- "transformers" --> F["TransformersNlpEngine"]
    D -- "stanza" --> G["StanzaNlpEngine"]
    D -- "slim" --> H["SlimSpacyNlpEngine"]
    D -- "no_op" --> NO["NoOpNlpEngine"]
    E & F & G & H & NO --> I["engine.load()"]
    I --> J["_enable_gpu() via device_detector"]
    J --> K["Return NlpEngine Instance"]
```
Sources: [presidio-analyzer/presidio_analyzer/nlp_engine/nlp_engine_provider.py:95-133](), [presidio-analyzer/presidio_analyzer/nlp_engine/spacy_nlp_engine.py:65-75]()

## Concrete Implementations

### SpacyNlpEngine
The default engine. It uses spaCy pipelines for all NLP tasks [presidio-analyzer/presidio_analyzer/nlp_engine/spacy_nlp_engine.py:19-26](). It supports batch processing via `nlp.pipe` for performance optimization, allowing parallel processing of multiple texts [presidio-analyzer/presidio_analyzer/nlp_engine/spacy_nlp_engine.py:127-150]().

Sources: [presidio-analyzer/presidio_analyzer/nlp_engine/spacy_nlp_engine.py:19-26](), [presidio-analyzer/presidio_analyzer/nlp_engine/spacy_nlp_engine.py:127-150]()

### TransformersNlpEngine
Integrates HuggingFace Transformers models for high-accuracy NER while utilizing spaCy for supporting tasks like tokenization and lemmatization [presidio-analyzer/presidio_analyzer/nlp_engine/transformers_nlp_engine.py:22-54](). It loads models using the `transformers` pipeline and adds an `hf_token_pipe` to the spaCy pipeline [presidio-analyzer/presidio_analyzer/nlp_engine/transformers_nlp_engine.py:73-101]().

Sources: [presidio-analyzer/presidio_analyzer/nlp_engine/transformers_nlp_engine.py:22-54](), [presidio-analyzer/presidio_analyzer/nlp_engine/transformers_nlp_engine.py:73-101]()

### StanzaNlpEngine
Uses the Stanza library (Stanford NLP) for tokenization, lemmatization, POS tagging, and NER, offering high accuracy for non-English languages [presidio-analyzer/presidio_analyzer/nlp_engine/__init__.py:1-12]().

Sources: [presidio-analyzer/presidio_analyzer/nlp_engine/__init__.py:1-12]()

### SlimSpacyNlpEngine
A lightweight version of the spaCy engine that bypasses heavy NER components, focusing only on tokenization and lemmatization. This is useful when PII detection relies solely on pattern-based recognizers [presidio-analyzer/presidio_analyzer/nlp_engine/nlp_engine_provider.py:110-114]().

Sources: [presidio-analyzer/presidio_analyzer/nlp_engine/nlp_engine_provider.py:110-114]()

### NoOpNlpEngine
A no-operation engine that performs no tokenization or NER, returning empty artifacts. Useful when purely rule-based matching without linguistic features is desired [presidio-analyzer/presidio_analyzer/nlp_engine/nlp_engine_provider.py:108-109]().

Sources: [presidio-analyzer/presidio_analyzer/nlp_engine/nlp_engine_provider.py:108-109]()

### DeviceDetector
A utility class used across engines to detect if a GPU (CUDA) is available [presidio-analyzer/presidio_analyzer/nlp_engine/device_detector.py:1-10](). It ensures that if a GPU is present, the underlying libraries (spaCy via `spacy.require_gpu()` or Transformers via device ID) are configured to use it [presidio-analyzer/presidio_analyzer/nlp_engine/spacy_nlp_engine.py:54-64]().

Sources: [presidio-analyzer/presidio_analyzer/nlp_engine/device_detector.py:1-10](), [presidio-analyzer/presidio_analyzer/nlp_engine/spacy_nlp_engine.py:54-64]()

## Data Flow: Text to Artifacts

This diagram shows the relationship between system entities and the flow of data from raw text to the artifacts used by recognizers, bridging the Natural Language Space to the Code Entity Space.

**Text Processing Sequence**
```mermaid
sequenceDiagram
    participant AE as "AnalyzerEngine"
    participant NE as "SpacyNlpEngine"
    participant DD as "device_detector"
    participant SP as "spaCy Language Model"

    AE->>NE: "process_text(text, language)"
    NE->>DD: "get_device()"
    DD-->>NE: "cuda"
    NE->>SP: "self.nlp[language](text)"
    SP-->>NE: "Doc / Model Output"
    NE->>NE: "_doc_to_nlp_artifact(doc)"
    Note over NE: "Map labels via NerModelConfiguration"
    NE-->>AE: "NlpArtifacts"
```
Sources: [presidio-analyzer/presidio_analyzer/nlp_engine/spacy_nlp_engine.py:54-64](), [presidio-analyzer/presidio_analyzer/nlp_engine/spacy_nlp_engine.py:119-125](), [presidio-analyzer/presidio_analyzer/nlp_engine/device_detector.py:1-10]()

## Model Installation

Presidio provides a utility script, `install_nlp_models.py`, to download models defined in configuration files [presidio-analyzer/install_nlp_models.py:1-4](). This is typically executed during Docker image builds to ensure models are available at runtime [presidio-analyzer/install_nlp_models.py:134-181]().

| Engine | Installation Method |
| :--- | :--- |
| `spacy` | `spacy_download(model_name)` [presidio-analyzer/install_nlp_models.py:89-90]() |
| `stanza` | `stanza.download(model_name)` [presidio-analyzer/install_nlp_models.py:91-95]() |
| `transformers` | `snapshot_download` + `AutoModelForTokenClassification` [presidio-analyzer/install_nlp_models.py:96-100]() |
| `slim` | `spacy_download(model_name)` [presidio-analyzer/install_nlp_models.py:89-90]() |

Sources: [presidio-analyzer/install_nlp_models.py:1-4](), [presidio-analyzer/install_nlp_models.py:88-104](), [presidio-analyzer/install_nlp_models.py:134-181]()

---

# Page: Analyzer Configuration and Deployment

# Analyzer Configuration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/analyzer/analyzer_engine_provider.md](docs/analyzer/analyzer_engine_provider.md)
- [docs/analyzer/recognizer_registry_provider.md](docs/analyzer/recognizer_registry_provider.md)
- [docs/api/analyzer_python.md](docs/api/analyzer_python.md)
- [docs/api/anonymizer_python.md](docs/api/anonymizer_python.md)
- [docs/tutorial/08_no_code.md](docs/tutorial/08_no_code.md)
- [presidio-analyzer/.dockerignore](presidio-analyzer/.dockerignore)
- [presidio-analyzer/Dockerfile](presidio-analyzer/Dockerfile)
- [presidio-analyzer/Dockerfile.dev](presidio-analyzer/Dockerfile.dev)
- [presidio-analyzer/Dockerfile.stanza](presidio-analyzer/Dockerfile.stanza)
- [presidio-analyzer/Dockerfile.transformers](presidio-analyzer/Dockerfile.transformers)
- [presidio-analyzer/Dockerfile.windows](presidio-analyzer/Dockerfile.windows)
- [presidio-analyzer/presidio_analyzer/conf/no_op.yaml](presidio-analyzer/presidio_analyzer/conf/no_op.yaml)
- [presidio-analyzer/presidio_analyzer/context_aware_enhancers/__init__.py](presidio-analyzer/presidio_analyzer/context_aware_enhancers/__init__.py)
- [presidio-analyzer/presidio_analyzer/input_validation/__init__.py](presidio-analyzer/presidio_analyzer/input_validation/__init__.py)
- [presidio-analyzer/presidio_analyzer/input_validation/language_validation.py](presidio-analyzer/presidio_analyzer/input_validation/language_validation.py)
- [presidio-analyzer/presidio_analyzer/input_validation/schemas.py](presidio-analyzer/presidio_analyzer/input_validation/schemas.py)
- [presidio-analyzer/presidio_analyzer/input_validation/yaml_recognizer_models.py](presidio-analyzer/presidio_analyzer/input_validation/yaml_recognizer_models.py)
- [presidio-analyzer/presidio_analyzer/nlp_engine/no_op_nlp_engine.py](presidio-analyzer/presidio_analyzer/nlp_engine/no_op_nlp_engine.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/ner/huggingface_ner_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/ner/huggingface_ner_recognizer.py)
- [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry_provider.py](presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry_provider.py)
- [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizers_loader_utils.py](presidio-analyzer/presidio_analyzer/recognizer_registry/recognizers_loader_utils.py)
- [presidio-analyzer/tests/conf/test_analyzer_engine.yaml](presidio-analyzer/tests/conf/test_analyzer_engine.yaml)
- [presidio-analyzer/tests/test_configuration_validator.py](presidio-analyzer/tests/test_configuration_validator.py)
- [presidio-analyzer/tests/test_huggingface_ner_recognizer.py](presidio-analyzer/tests/test_huggingface_ner_recognizer.py)
- [presidio-analyzer/tests/test_no_op_nlp_engine.py](presidio-analyzer/tests/test_no_op_nlp_engine.py)
- [presidio-analyzer/tests/test_recognizer_registry_provider.py](presidio-analyzer/tests/test_recognizer_registry_provider.py)
- [presidio-analyzer/tests/test_yaml_recognizer_models.py](presidio-analyzer/tests/test_yaml_recognizer_models.py)
- [presidio-anonymizer/.dockerignore](presidio-anonymizer/.dockerignore)
- [presidio-image-redactor/.dockerignore](presidio-image-redactor/.dockerignore)

</details>



The Presidio Analyzer is designed for high configurability through YAML-based definitions and flexible deployment options. The `AnalyzerEngineProvider` acts as the central factory for orchestrating the initialization of the `AnalyzerEngine`, `NlpEngine`, and `RecognizerRegistry` from these configuration files.

## AnalyzerEngineProvider

The `AnalyzerEngineProvider` class is a utility designed to load and initialize the Presidio Analyzer from YAML configuration files `[presidio-analyzer/presidio_analyzer/analyzer_engine_provider.py:15-103]()`. It supports three loading strategies:
1.  **Single File:** A unified configuration containing `nlp_configuration`, `recognizer_registry`, and general analyzer settings `[docs/analyzer/analyzer_engine_provider.md:6-81]()`.
2.  **Multiple Files:** Separate files for the Analyzer, NLP Engine, and Recognizer Registry `[docs/analyzer/analyzer_engine_provider.md:82-125]()`.
3.  **Default Configuration:** If no paths are provided, it loads default YAML files bundled with the package `[presidio-analyzer/presidio_analyzer/analyzer_engine_provider.py:49-56]()`.

### Configuration Priority and Validation
The provider implements a priority logic where inline sections in the main analyzer configuration file take precedence over external per-section files `[presidio-analyzer/presidio_analyzer/analyzer_engine_provider.py:112-117]()`. All configurations are validated against schemas via the `ConfigurationValidator` `[presidio-analyzer/presidio_analyzer/analyzer_engine_provider.py:76-77]()`. Validation for specific recognizer fields is handled by Pydantic models in `yaml_recognizer_models.py` `[presidio-analyzer/presidio_analyzer/input_validation/yaml_recognizer_models.py:34-88]()`.

### Initialization Flow
The following diagram illustrates how `AnalyzerEngineProvider` maps configuration files to internal engine entities.

**Diagram: Configuration to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (YAML)"
        A["analyzer_engine_conf_file"]
        B["nlp_engine_conf_file"]
        C["recognizer_registry_conf_file"]
    end

    subgraph "Code Entity Space"
        P["AnalyzerEngineProvider"]
        AE["AnalyzerEngine"]
        NLP["NlpEngine"]
        REG["RecognizerRegistry"]
        RECO["EntityRecognizer / PatternRecognizer"]
        VAL["ConfigurationValidator"]
    end

    A --> P
    B --> P
    C --> P
    
    P -- "validate_recognizer_registry_configuration" --> VAL
    P -- "calls _load_nlp_engine()" --> NLP
    P -- "calls _load_recognizer_registry()" --> REG
    REG -- "instantiates" --> RECO
    P -- "returns create_engine()" --> AE
    AE --> NLP
    AE --> REG
```
**Sources:** `[presidio-analyzer/presidio_analyzer/analyzer_engine_provider.py:81-103]()`, `[docs/analyzer/analyzer_engine_provider.md:82-107]()`, `[presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry_provider.py:56-64]()`

## YAML Configuration Files and Pydantic Validation Schemas

Presidio uses three primary YAML structures to define its behavior, validated at load time by Pydantic schemas.

### 1. default_analyzer.yaml
Defines high-level engine settings:
*   `supported_languages`: A list of ISO 639-1 language codes the engine will process `[presidio-analyzer/presidio_analyzer/analyzer_engine_provider.py:89]()`.
*   `default_score_threshold`: The minimum confidence score (0.0 to 1.0) required for a detection to be returned `[presidio-analyzer/presidio_analyzer/analyzer_engine_provider.py:90]()`.

### 2. NLP Configuration (default.yaml / transformers.yaml)
Specifies the NLP backend (spaCy, Stanza, or Transformers) and the specific models to load for each language `[docs/analyzer/analyzer_engine_provider.md:31-56]()`. It also allows mapping third-party model labels to Presidio entities via `model_to_presidio_entity_mapping` `[docs/tutorial/08_no_code.md:152-175]()`.

### 3. default_recognizers.yaml and Validation Schemas
Defines the PII detection logic. It supports two types of entries:
*   **Predefined:** References existing Python classes (e.g., `CreditCardRecognizer`). You can enable/disable these or override their `context` words `[docs/analyzer/analyzer_engine_provider.md:152-182]()`.
*   **Custom:** Defines new `PatternRecognizer` instances directly in YAML using regex, scores, and context `[docs/analyzer/analyzer_engine_provider.md:191-202]()`. `RecognizerListLoader` handles the instantiation of these types `[presidio-analyzer/presidio_analyzer/recognizer_registry/recognizers_loader_utils.py:72-97]()`.

The `yaml_recognizer_models.py` module defines core validation models such as `BaseRecognizerConfig`, `LanguageContextConfig`, and `TextChunkerConfig` to ensure correctness of structure, regular expression flags, and language codes `[presidio-analyzer/presidio_analyzer/input_validation/yaml_recognizer_models.py:14-152]()`.

**Sources:** `[docs/analyzer/analyzer_engine_provider.md:26-69]()`, `[docs/tutorial/08_no_code.md:51-122]()`, `[presidio-analyzer/presidio_analyzer/input_validation/yaml_recognizer_models.py:14-164]()`, `[presidio-analyzer/presidio_analyzer/recognizer_registry/recognizers_loader_utils.py:143-162]()`

## Docker Deployment Variants

The Presidio Analyzer provides multiple Dockerfile variants to optimize for different NLP backends and environments. Modern variants utilize `uv` or `poetry` for dependency management and include health checks `[presidio-analyzer/Dockerfile:34-35]()` `[presidio-analyzer/Dockerfile.transformers:25]()`.

| Variant | Base Image | Purpose | Key Feature |
| :--- | :--- | :--- | :--- |
| **Standard** | `python:3.12-slim` | General use with spaCy | Uses `uv` for fast dependency sync and installs default models `[presidio-analyzer/Dockerfile:1-54]()`. |
| **Transformers** | `python:3.12-slim` | High-accuracy NER | Installs `transformers` extras and HuggingFace models via `poetry` `[presidio-analyzer/Dockerfile.transformers:1-44]()`. |
| **Stanza** | `python:3.12-slim` | Multi-language NER | Configures `STANZA_RESOURCES_DIR` for non-root access `[presidio-analyzer/Dockerfile.stanza:35-51]()`. |
| **Windows** | `windowsservercore` | Windows environments | Uses `waitress-serve` and installs VC++ Redistributable `[presidio-analyzer/Dockerfile.windows:1-45]()`. |
| **Dev** | `python:3.12-slim` | Development/Testing | Includes `build-essential` for compiling dependencies `[presidio-analyzer/Dockerfile.dev:1-20]()`. |

### Environment Variables
Common environment variables used across Docker variants:
*   `ANALYZER_CONF_FILE`: Path to the analyzer engine config `[presidio-analyzer/Dockerfile:10]()`.
*   `NLP_CONF_FILE`: Path to the NLP engine config `[presidio-analyzer/Dockerfile:12]()`.
*   `RECOGNIZER_REGISTRY_CONF_FILE`: Path to the recognizer registry config `[presidio-analyzer/Dockerfile:11]()`.
*   `PORT`: The port the REST API listens on (default: 3000) `[presidio-analyzer/Dockerfile:14]()`.
*   `WORKERS`: Number of gunicorn workers `[presidio-analyzer/Dockerfile:15]()`.

**Sources:** `[presidio-analyzer/Dockerfile:1-54]()`, `[presidio-analyzer/Dockerfile.transformers:1-44]()`, `[presidio-analyzer/Dockerfile.stanza:1-51]()`, `[presidio-analyzer/Dockerfile.windows:1-45]()`

## Model Installation

Models are not bundled in the Docker image layers to keep them slim. Instead, the `install_nlp_models.py` script is executed during the image build process `[presidio-analyzer/Dockerfile:40-42]()`.

### install_nlp_models.py
This script parses the `NLP_CONF_FILE` or the `nlp_configuration` section of the `ANALYZER_CONF_FILE` to identify which models need to be downloaded `[presidio-analyzer/Dockerfile:40-42]()`.
*   For **spaCy**, it triggers model downloads via `spacy`.
*   For **Stanza**, it triggers `stanza.download()` `[presidio-analyzer/Dockerfile.stanza:37-39]()`.
*   For **Transformers**, it pre-caches models from HuggingFace `[presidio-analyzer/Dockerfile.transformers:30-32]()`.

**Diagram: Model Installation Data Flow**
```mermaid
graph LR
    subgraph "Build Phase (Dockerfile)"
        DF["CMD: python install_nlp_models.py"]
        CONF["NLP_CONF_FILE"]
        INS["install_nlp_models.py"]
    end
    
    subgraph "Natural Language Resource Space"
        SP["spaCy (en_core_web_lg, etc.)"]
        HF["HuggingFace (HuggingFaceNerRecognizer models)"]
        ST["Stanza (stanza_resources)"]
    end

    DF -- "calls" --> INS
    CONF -- "parameters" --> INS
    INS -- "spacy.download()" --> SP
    INS -- "transformers/snapshot_download" --> HF
    INS -- "stanza.download()" --> ST
```
**Sources:** `[presidio-analyzer/Dockerfile:38-42]()`, `[presidio-analyzer/Dockerfile.stanza:37-39]()`, `[presidio-analyzer/tests/test_analyzer_engine_provider.py:12]()`

---

# Page: Presidio Anonymizer

# Presidio Anonymizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/anonymizer/adding_operators.md](docs/anonymizer/adding_operators.md)
- [docs/anonymizer/index.md](docs/anonymizer/index.md)
- [docs/api-docs/api-docs.yml](docs/api-docs/api-docs.yml)
- [docs/samples/python/presidio_notebook.ipynb](docs/samples/python/presidio_notebook.ipynb)
- [presidio-anonymizer/README.md](presidio-anonymizer/README.md)
- [presidio-anonymizer/app.py](presidio-anonymizer/app.py)
- [presidio-anonymizer/presidio_anonymizer/__init__.py](presidio-anonymizer/presidio_anonymizer/__init__.py)
- [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py](presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py)
- [presidio-anonymizer/presidio_anonymizer/batch_deanonymize_engine.py](presidio-anonymizer/presidio_anonymizer/batch_deanonymize_engine.py)
- [presidio-anonymizer/presidio_anonymizer/entities/__init__.py](presidio-anonymizer/presidio_anonymizer/entities/__init__.py)
- [presidio-anonymizer/presidio_anonymizer/entities/conflict_resolution_strategy.py](presidio-anonymizer/presidio_anonymizer/entities/conflict_resolution_strategy.py)
- [presidio-anonymizer/presidio_anonymizer/operators/hash.py](presidio-anonymizer/presidio_anonymizer/operators/hash.py)
- [presidio-anonymizer/tests/operators/test_hash.py](presidio-anonymizer/tests/operators/test_hash.py)
- [presidio-anonymizer/tests/test_anonymizer_engine.py](presidio-anonymizer/tests/test_anonymizer_engine.py)
- [presidio-anonymizer/tests/test_batch_deanonymize_engine.py](presidio-anonymizer/tests/test_batch_deanonymize_engine.py)
- [presidio-anonymizer/tests/test_conflict_resolution_strategy.py](presidio-anonymizer/tests/test_conflict_resolution_strategy.py)
- [presidio-anonymizer/tests/test_readme.py](presidio-anonymizer/tests/test_readme.py)

</details>



The `presidio-anonymizer` package serves as the PII transformation engine within the Presidio ecosystem [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:1-27](). It takes detection results from the `presidio-analyzer` and applies various privacy-enhancing transformations to text. Designed as a stateless service, it supports both irreversible anonymization (e.g., redaction, hashing, masking) and reversible deanonymization (e.g., encryption and decryption) [docs/anonymizer/index.md:3-17]().

### System Overview

The package provides two primary orchestration engines alongside batch processors:
1.  **`AnonymizerEngine`**: Transforms original PII into anonymized text based on specified operator configurations [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:21-38]().
2.  **`DeanonymizeEngine`**: Reverses transformations (such as decryption) to restore original PII values [presidio-anonymizer/presidio_anonymizer/deanonymize_engine.py:8-23]().
3.  **Batch Engines**: `BatchAnonymizerEngine` and `BatchDeanonymizeEngine` enable processing collections of text strings or structured dictionaries [presidio-anonymizer/presidio_anonymizer/__init__.py:5-8]().

### Natural Language to Code Mapping (Anonymization)

The following diagram bridges natural language anonymization intents to concrete code entities and execution steps within `presidio-anonymizer`.

**Anonymization Request Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
    A["\"My name is James Bond\""] -- "PII Detection" --> B["PERSON at (11, 21)"]
    C["\"Redact all names\""] -- "Policy" --> D["OperatorConfig('redact')"]
    end

    subgraph "Code Entity Space (presidio-anonymizer)"
    E["AnonymizerEngine.anonymize()"]
    F["[RecognizerResult(entity_type='PERSON', start=11, end=21)]"]
    G["{'PERSON': OperatorConfig(operator_name='redact')}"]
    H["EngineResult"]
    TRB["TextReplaceBuilder"]
    
    E --> F
    E --> G
    F --> I["ConflictResolutionStrategy"]
    G --> J["OperatorsFactory"]
    I --> K["_operate()"]
    J --> K
    K --> TRB
    TRB --> H
    end

    A --> E
    B --> F
    D --> G
    H -- "Output" --> L["\"My name is <PERSON>\""]
```
Sources: [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:29-38](), [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:108-113]()

### Core Components

#### AnonymizerEngine and Pipeline
The `AnonymizerEngine` manages the full lifecycle of text transformation [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:21-38](). It sorts analyzer results [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:91-93](), resolves overlapping entities using a `ConflictResolutionStrategy` [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:95-97](), merges adjacent entities separated by whitespace [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:99-102](), and applies operators via `_operate()` [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:108-113]().

For deep technical details, conflict resolution strategies, and whitespace merging, see [AnonymizerEngine and Anonymization Pipeline](#3.1).

Sources: [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:21-114]()

#### Anonymization Operators
Operators are functional units performing actual text manipulation [docs/anonymizer/adding_operators.md:1-9](). The `OperatorsFactory` dynamically loads built-in operators, which include:
*   **Irreversible**: `Redact`, `Hash`, `Mask`, `Replace` [presidio-anonymizer/README.md:26-44]().
*   **Reversible**: `Encrypt` [presidio-anonymizer/README.md:46-46]().
*   **Specialized**: `AHDS Surrogate` (for medical PHI) and `Custom` (lambda functions) [presidio-anonymizer/README.md:47-56]().

For implementation guides, parameter schemas, and custom operator registration, see [Anonymization Operators](#3.2).

Sources: [presidio-anonymizer/README.md:22-58]()

#### DeanonymizeEngine
The `DeanonymizeEngine` restores original text from encrypted or reversibly anonymized input using operators like `Decrypt` and `DeanonymizeKeep` [presidio-anonymizer/presidio_anonymizer/deanonymize_engine.py:8-23](). It consumes metadata (`OperatorResult`) containing start and end indices of anonymized spans.

For workflows, batch deanonymization, and REST endpoints, see [DeanonymizeEngine](#3.3).

Sources: [presidio-anonymizer/presidio_anonymizer/deanonymize_engine.py:8-30]()

### Natural Language to Code Mapping (Deanonymization)

The following diagram bridges natural language restoration intents to concrete code entities in `DeanonymizeEngine`.

**Deanonymization Request Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
    A["\"My name is S184CMt9Drj7QaKQ...\""] -- "Decrypt Request" --> B["Encrypted Entity at (11, 55)"]
    C["\"Restore original text\""] -- "Policy" --> D["OperatorConfig('decrypt', {'key': '...'})"]
    end

    subgraph "Code Entity Space (presidio-anonymizer)"
    E["DeanonymizeEngine.deanonymize()"]
    F["[OperatorResult(entity_type='PERSON', start=11, end=55)]"]
    G["{'PERSON': OperatorConfig(operator_name='decrypt')}"]
    H["EngineResult"]
    
    E --> F
    E --> G
    F --> I["OperatorsFactory"]
    G --> I
    I --> J["Decrypt.operate()"]
    J --> H
    end

    A --> E
    B --> F
    D --> G
    H -- "Output" --> L["\"My name is James Bond\""]
```
Sources: [presidio-anonymizer/presidio_anonymizer/deanonymize_engine.py:8-23](), [presidio-anonymizer/app.py:70-87]()

### REST API Integration
The `presidio-anonymizer` package exposes HTTP endpoints via a Flask application defined in `app.py` [presidio-anonymizer/app.py:30-41]().

**API to Engine Mapping**
```mermaid
graph LR
    subgraph "REST API (app.py)"
    R1["POST /anonymize"]
    R2["POST /deanonymize"]
    R3["GET /anonymizers"]
    R4["GET /deanonymizers"]
    end

    subgraph "Internal Engines"
    AE["AnonymizerEngine"]
    DE["DeanonymizeEngine"]
    AEC["AppEntitiesConvertor"]
    end

    R1 --> AEC
    R2 --> AEC
    AEC --> AE
    AEC --> DE
    R3 --> AE
    R4 --> DE
```
Sources: [presidio-anonymizer/app.py:48-97]()

### Supported Transformations

| Operator | Type | Description |
| :--- | :--- | :--- |
| `redact` | Irreversible | Removes the PII entirely [presidio-anonymizer/README.md:31-32](). |
| `replace` | Irreversible | Replaces PII with a fixed value or entity type [presidio-anonymizer/README.md:26-29](). |
| `mask` | Irreversible | Masks a subset of characters with a masking character [presidio-anonymizer/README.md:38-44](). |
| `hash` | Irreversible | Hashes PII using SHA256 or SHA512 [presidio-anonymizer/README.md:33-37](). |
| `encrypt` | Reversible | Encrypts PII using AES (128, 192, or 256 bits) [presidio-anonymizer/README.md:46-64](). |
| `decrypt` | Reversible | Decrypts previously encrypted PII [presidio-anonymizer/README.md:129-133](). |
| `custom` | Logic-based | Executes a custom lambda function on the PII string [presidio-anonymizer/README.md:47-49](). |
| `surrogate_ahds`| Specialized | Generates realistic medical surrogates via AHDS [presidio-anonymizer/README.md:50-56](). |
| `keep` | Neutral | Preserves the original PII value [presidio-anonymizer/tests/test_anonymizer_engine.py:20-20](). |

Sources: [presidio-anonymizer/README.md:22-68](), [presidio-anonymizer/tests/test_anonymizer_engine.py:18-26]()

---

# Page: AnonymizerEngine and Anonymization Pipeline

# AnonymizerEngine and Anonymization Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/samples/python/process_csv_file.py](docs/samples/python/process_csv_file.py)
- [e2e-tests/tests/test_api_anonymizer.py](e2e-tests/tests/test_api_anonymizer.py)
- [e2e-tests/tests/test_api_e2e_integration_flows.py](e2e-tests/tests/test_api_e2e_integration_flows.py)
- [presidio-anonymizer/app.py](presidio-anonymizer/app.py)
- [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py](presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py)
- [presidio-anonymizer/presidio_anonymizer/batch_anonymizer_engine.py](presidio-anonymizer/presidio_anonymizer/batch_anonymizer_engine.py)
- [presidio-anonymizer/presidio_anonymizer/core/engine_base.py](presidio-anonymizer/presidio_anonymizer/core/engine_base.py)
- [presidio-anonymizer/presidio_anonymizer/core/text_replace_builder.py](presidio-anonymizer/presidio_anonymizer/core/text_replace_builder.py)
- [presidio-anonymizer/presidio_anonymizer/entities/__init__.py](presidio-anonymizer/presidio_anonymizer/entities/__init__.py)
- [presidio-anonymizer/presidio_anonymizer/entities/conflict_resolution_strategy.py](presidio-anonymizer/presidio_anonymizer/entities/conflict_resolution_strategy.py)
- [presidio-anonymizer/presidio_anonymizer/entities/engine/dict_recognizer_result.py](presidio-anonymizer/presidio_anonymizer/entities/engine/dict_recognizer_result.py)
- [presidio-anonymizer/presidio_anonymizer/entities/engine/pii_entity.py](presidio-anonymizer/presidio_anonymizer/entities/engine/pii_entity.py)
- [presidio-anonymizer/presidio_anonymizer/entities/engine/result/operator_result.py](presidio-anonymizer/presidio_anonymizer/entities/engine/result/operator_result.py)
- [presidio-anonymizer/tests/integration/test_anonymize_engine.py](presidio-anonymizer/tests/integration/test_anonymize_engine.py)
- [presidio-anonymizer/tests/test_anonymizer_engine.py](presidio-anonymizer/tests/test_anonymizer_engine.py)
- [presidio-anonymizer/tests/test_batch_anonymizer_engine.py](presidio-anonymizer/tests/test_batch_anonymizer_engine.py)
- [presidio-anonymizer/tests/test_conflict_resolution_strategy.py](presidio-anonymizer/tests/test_conflict_resolution_strategy.py)
- [presidio-anonymizer/tests/test_pii_entity.py](presidio-anonymizer/tests/test_pii_entity.py)
- [presidio-anonymizer/tests/test_recognizer_result.py](presidio-anonymizer/tests/test_recognizer_result.py)
- [presidio-anonymizer/tests/test_text_replace_builder.py](presidio-anonymizer/tests/test_text_replace_builder.py)

</details>



The `AnonymizerEngine` is the core orchestration component of the `presidio-anonymizer` package [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:21-27](). It manages the transformation of PII entities identified by the Analyzer into anonymized text. The engine handles complex text manipulation tasks including conflict resolution for overlapping entities, whitespace-aware merging, and the execution of various anonymization operators [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:29-113]().

## Anonymization Lifecycle

The anonymization process follows a structured pipeline to ensure that transformations are applied consistently, even when detection results are ambiguous or overlapping [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:87-113]().

### 1. Input Preparation and Sorting
The engine first creates a copy of the `RecognizerResult` list to avoid side effects on the input data [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:87-89](). Results are sorted by their `start` and `end` indices because downstream processors like whitespace merging expect input to be sorted by start and end to work correctly [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:91-93]().

### 2. Conflict Resolution
Conflicts occur when multiple PII entities overlap in the text. The engine applies a `ConflictResolutionStrategy` to resolve these [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:34-36]().

*   **MERGE_SIMILAR_OR_CONTAINED**: This is the default strategy. It resolves conflicts between similar or contained entities by merging identical or overlapping bounds [presidio-anonymizer/presidio_anonymizer/entities/conflict_resolution_strategy.py:11-12](), [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:146-151]().
*   **REMOVE_INTERSECTIONS**: Effectively resolves both intersection conflicts among entities and default strategy conflicts. When two results overlap, the lower-scored one is trimmed to the part outside the higher-scored one (on equal scores, the one that starts first keeps the overlap). Results trimmed to nothing are dropped [presidio-anonymizer/presidio_anonymizer/entities/conflict_resolution_strategy.py:13-17](), [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:157-172]().

### 3. Whitespace Merging
If `merge_entities_with_spaces` is enabled (default: `True`), the engine calls `_merge_entities_with_spaces_between` to merge consecutive entities of the same type if they are separated only by whitespace [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:37-37](), [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:99-102](). This prevents fragmented outputs like `<PERSON> <PERSON>` when a single name was split during analysis.

### 4. Operator Execution
The engine iterates through the resolved entities and applies the requested `Operator` via `_operate` [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:108-113](), [presidio-anonymizer/presidio_anonymizer/core/engine_base.py:24-31](). If no specific operator is defined for an entity type in the `operators` dictionary, it falls back to a default operator via `__check_or_add_default_operator` [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:106-106]().

Sources: [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:21-113](), [presidio-anonymizer/presidio_anonymizer/core/engine_base.py:24-82](), [presidio-anonymizer/presidio_anonymizer/entities/conflict_resolution_strategy.py:6-22]().

### Pipeline Data Flow

The following diagram illustrates the transition from the "Natural Language Space" (raw text and analysis results) to the "Code Entity Space" where the `AnonymizerEngine` operates.

**Anonymization Data Flow Diagram**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
    RawText[""My name is James Bond""]
    AnalysisResults[""RecognizerResult(PERSON, 11, 15)<br/>RecognizerResult(PERSON, 17, 27)""]
    end

    subgraph "Code_Entity_Space"
    AnonymizerEngine[""AnonymizerEngine.anonymize()""]
    ConflictRes["""_remove_conflicts_and_get_text_manipulation_data()"""]
    SpaceMerge["""_merge_entities_with_spaces_between()"""]
    OpBase["""EngineBase._operate()"""]
    OpFactory["""OperatorsFactory.create_operator_class()"""]
    TextBuilder["""TextReplaceBuilder.replace_text_get_insertion_index()"""]
    
    AnonymizerEngine --> ConflictRes
    ConflictRes --> SpaceMerge
    SpaceMerge --> OpBase
    OpBase --> OpFactory
    OpBase --> TextBuilder
    end

    RawText -.-> AnonymizerEngine
    AnalysisResults -.-> AnonymizerEngine
    TextBuilder --> Result[""EngineResult (Anonymized Text)""]
```
Sources: [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:21-113](), [presidio-anonymizer/presidio_anonymizer/core/engine_base.py:24-82]().

## Key Classes and Implementation

### AnonymizerEngine
The main entry point for anonymization. It inherits from `EngineBase` and provides the `anonymize` method [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:21-38]().

| Method | Description |
| :--- | :--- |
| `anonymize(...)` | Orchestrates the full pipeline: sorting, conflict resolution, whitespace merging, and operator application [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:29-86](). |
| `add_anonymizer(cls)` | Dynamically registers a new custom operator class to the `OperatorsFactory` [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:115-122](). |
| `_remove_conflicts...` | Iterates the list to create a sorted unique results list based on indices and scores [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:133-145](). |

### BatchAnonymizerEngine
For processing collections of data, `BatchAnonymizerEngine` provides wrapper methods that utilize `AnonymizerEngine` internally [presidio-anonymizer/presidio_anonymizer/batch_anonymizer_engine.py:8-17]().

*   `anonymize_list`: Iterates over a list of strings and their corresponding analysis results to produce an anonymized list [presidio-anonymizer/presidio_anonymizer/batch_anonymizer_engine.py:19-46]().
*   `anonymize_dict`: Recursively traverses a dictionary, anonymizing string values or lists of strings based on `DictRecognizerResult` inputs [presidio-anonymizer/presidio_anonymizer/batch_anonymizer_engine.py:48-84]().

### TextReplaceBuilder
A utility class used during the `_operate` phase to construct the final string. It performs replacements from the **end of the string to the beginning** [presidio-anonymizer/presidio_anonymizer/core/text_replace_builder.py:47-49](). This ensures that character offsets for pending entities (which are earlier in the text) remain valid even as the string length changes due to anonymization [presidio-anonymizer/presidio_anonymizer/core/text_replace_builder.py:16-16]().

### EngineResult
The final output of the engine, containing the anonymized `text` and a list of `OperatorResult` objects detailing the transformations [presidio-anonymizer/presidio_anonymizer/entities/__init__.py:8-9]().

**Implementation Mapping**

```mermaid
classDiagram
    class AnonymizerEngine {
        +anonymize(text, analyzer_results, operators) EngineResult
        +add_anonymizer(anonymizer_cls)
        -_remove_conflicts_and_get_text_manipulation_data()
        -_merge_entities_with_spaces_between()
    }
    class EngineBase {
        #_operate(text, pii_entities, operators_metadata, operator_type) EngineResult
        -__operate_on_text()
    }
    class TextReplaceBuilder {
        +output_text: str
        +get_text_in_position(start, end)
        +replace_text_get_insertion_index(replacement, start, end)
    }
    class EngineResult {
        +text: str
        +items: List[OperatorResult]
        +normalize_item_indexes()
    }

    AnonymizerEngine --|> EngineBase : inherits
    EngineBase ..> TextReplaceBuilder : uses
    EngineBase --> EngineResult : produces
```
Sources: [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:21-38](), [presidio-anonymizer/presidio_anonymizer/core/engine_base.py:17-31](), [presidio-anonymizer/presidio_anonymizer/entities/__init__.py:8-9]().

## REST API Endpoints

The `presidio-anonymizer` package exposes a Flask-based REST API in `app.py` to allow remote anonymization services [presidio-anonymizer/app.py:30-41]().

### `POST /anonymize`
The primary endpoint for anonymizing text based on analyzer results [presidio-anonymizer/app.py:48-48]().

*   **Request Body**: A JSON object containing `text`, `analyzer_results` (list of entities), and `anonymizers` (optional operator configurations) [presidio-anonymizer/app.py:50-66]().
*   **Processing**: Uses `AppEntitiesConvertor` to transform JSON input into internal engine entities before calling `AnonymizerEngine.anonymize` [presidio-anonymizer/app.py:54-67]().
*   **Response**: An `EngineResult` serialized to JSON via `.to_json()` [presidio-anonymizer/app.py:68-68]().

### `GET /anonymizers`
Returns a list of all currently supported anonymizer operator names [presidio-anonymizer/app.py:89-92]().

### `POST /deanonymize`
Used for reversible anonymization. It accepts text and `deanonymizers` configurations to restore the original PII using the `DeanonymizeEngine` [presidio-anonymizer/app.py:70-87]().

Sources: [presidio-anonymizer/app.py:30-98](), [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:29-86](), [presidio-anonymizer/presidio_anonymizer/batch_anonymizer_engine.py:8-84]().

---

# Page: Anonymization Operators

# Anonymization Operators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTICE](NOTICE)
- [docs/samples/python/example_custom_lambda_anonymizer.py](docs/samples/python/example_custom_lambda_anonymizer.py)
- [presidio-analyzer/Pipfile](presidio-analyzer/Pipfile)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/ahds_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/third_party/ahds_recognizer.py)
- [presidio-analyzer/tests/test_ahds_recognizer_credential_selection.py](presidio-analyzer/tests/test_ahds_recognizer_credential_selection.py)
- [presidio-anonymizer/presidio_anonymizer/deanonymize_engine.py](presidio-anonymizer/presidio_anonymizer/deanonymize_engine.py)
- [presidio-anonymizer/presidio_anonymizer/entities/engine/operator_config.py](presidio-anonymizer/presidio_anonymizer/entities/engine/operator_config.py)
- [presidio-anonymizer/presidio_anonymizer/entities/invalid_exception.py](presidio-anonymizer/presidio_anonymizer/entities/invalid_exception.py)
- [presidio-anonymizer/presidio_anonymizer/operators/__init__.py](presidio-anonymizer/presidio_anonymizer/operators/__init__.py)
- [presidio-anonymizer/presidio_anonymizer/operators/aes_cipher.py](presidio-anonymizer/presidio_anonymizer/operators/aes_cipher.py)
- [presidio-anonymizer/presidio_anonymizer/operators/ahds_surrogate.py](presidio-anonymizer/presidio_anonymizer/operators/ahds_surrogate.py)
- [presidio-anonymizer/presidio_anonymizer/operators/custom.py](presidio-anonymizer/presidio_anonymizer/operators/custom.py)
- [presidio-anonymizer/presidio_anonymizer/operators/decrypt.py](presidio-anonymizer/presidio_anonymizer/operators/decrypt.py)
- [presidio-anonymizer/presidio_anonymizer/operators/encrypt.py](presidio-anonymizer/presidio_anonymizer/operators/encrypt.py)
- [presidio-anonymizer/presidio_anonymizer/operators/keep.py](presidio-anonymizer/presidio_anonymizer/operators/keep.py)
- [presidio-anonymizer/presidio_anonymizer/operators/operators_factory.py](presidio-anonymizer/presidio_anonymizer/operators/operators_factory.py)
- [presidio-anonymizer/presidio_anonymizer/operators/redact.py](presidio-anonymizer/presidio_anonymizer/operators/redact.py)
- [presidio-anonymizer/presidio_anonymizer/services/app_entities_convertor.py](presidio-anonymizer/presidio_anonymizer/services/app_entities_convertor.py)
- [presidio-anonymizer/tests/integration/test_deanonymize_engine.py](presidio-anonymizer/tests/integration/test_deanonymize_engine.py)
- [presidio-anonymizer/tests/operators/test_custom.py](presidio-anonymizer/tests/operators/test_custom.py)
- [presidio-anonymizer/tests/operators/test_decrypt.py](presidio-anonymizer/tests/operators/test_decrypt.py)
- [presidio-anonymizer/tests/operators/test_encrypt.py](presidio-anonymizer/tests/operators/test_encrypt.py)
- [presidio-anonymizer/tests/operators/test_keep.py](presidio-anonymizer/tests/operators/test_keep.py)
- [presidio-anonymizer/tests/operators/test_operators_factory.py](presidio-anonymizer/tests/operators/test_operators_factory.py)
- [presidio-anonymizer/tests/operators/test_redact.py](presidio-anonymizer/tests/operators/test_redact.py)
- [presidio-anonymizer/tests/services/test_aes_cypher.py](presidio-anonymizer/tests/services/test_aes_cypher.py)
- [presidio-anonymizer/tests/test_ahds_surrogate.py](presidio-anonymizer/tests/test_ahds_surrogate.py)
- [presidio-anonymizer/tests/test_ahds_surrogate_credential_selection.py](presidio-anonymizer/tests/test_ahds_surrogate_credential_selection.py)
- [presidio-anonymizer/tests/test_app_entities_convertor.py](presidio-anonymizer/tests/test_app_entities_convertor.py)
- [presidio-cli/presidio_cli/__init__.py](presidio-cli/presidio_cli/__init__.py)

</details>



## Purpose and Scope
This page documents the anonymization and deanonymization operators within the `presidio-anonymizer` package. Anonymization operators are functional components responsible for transforming Personally Identifiable Information (PII) entities into protected, non-identifiable, or encrypted formats based on user configuration and entity types [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:11-30](). Scope includes built-in operators (`Redact`, `Replace`, `Mask`, `Hash`, `Encrypt`/`Decrypt`, `Keep`, `Custom`, `AHDSSurrogate`), the `AESCipher` cryptographic service, the `OperatorsFactory` plugin system, and guidance on implementing custom operators.

Sources: [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:11-30]()

## Operator Architecture and Lifecycle
All operators inherit from the abstract base class `Operator` [presidio-anonymizer/presidio_anonymizer/operators/operator.py:12-39](), which defines the required interface for text transformation and validation. The `OperatorType` enum categorizes operators into `Anonymize`, `Deanonymize`, and `All` [presidio-anonymizer/presidio_anonymizer/operators/operator.py:6-10]().

### Data Flow: Natural Language to Code Entity Space
The following diagram illustrates the transformation pipeline from unstructured text to code entities and operator execution.

**PII Transformation Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'My email is example@test.com'"] -- "AnalyzerEngine.analyze()" --> B["RecognizerResult(entity_type='EMAIL', start=12, end=28)"]
    end

    subgraph "Code Entity Space"
        B --> C["AnonymizerEngine.anonymize()"]
        C --> D["OperatorsFactory.create_operator_class()"]
        D --> E["Operator.operate(text, params)"]
        
        subgraph "Concrete Implementations"
            E -.-> F["Redact.operate()"]
            E -.-> G["Replace.operate()"]
            E -.-> H["Encrypt.operate()"]
            E -.-> I["Custom.operate()"]
        end
    end
    
    F --> J["'My email is <REDACTED>'"]
    G --> K["'My email is <EMAIL>'"]
```
Sources: [presidio-anonymizer/presidio_anonymizer/operators/operators_factory.py:1-68](), [presidio-anonymizer/presidio_anonymizer/operators/operator.py:12-39](), [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:38-60]()

### Key Methods
*   `operate(text, params)`: Executes the core transformation logic, taking a PII string and a configuration dictionary [presidio-anonymizer/presidio_anonymizer/operators/operator.py:18-26]().
*   `validate(params)`: Validates configuration parameters prior to execution [presidio-anonymizer/presidio_anonymizer/operators/operator.py:28-35]().

Sources: [presidio-anonymizer/presidio_anonymizer/operators/operator.py:6-39]()

## Built-in Anonymization Operators
Presidio provides a set of built-in operators available through `OperatorsFactory` [presidio-anonymizer/presidio_anonymizer/operators/operators_factory.py:1-68]().

| Operator | Name in Config | Description | Implementation Class |
| :--- | :--- | :--- | :--- |
| **Redact** | `redact` | Removes the PII text entirely. | `Redact` [presidio-anonymizer/presidio_anonymizer/operators/redact.py:9-25]() |
| **Replace** | `replace` | Replaces PII with a fixed value or the entity name (e.g., `<PHONE_NUMBER>`). | `Replace` [presidio-anonymizer/presidio_anonymizer/operators/replace.py:9-32]() |
| **Mask** | `mask` | Replaces characters with a mask (e.g., `*`) while retaining a specified number of characters. | `Mask` [presidio-anonymizer/presidio_anonymizer/operators/mask.py:9-70]() |
| **Hash** | `hash` | Replaces PII with a hashed version using SHA256 or SHA512. | `Hash` [presidio-anonymizer/presidio_anonymizer/operators/hash.py:10-58]() |
| **Encrypt** | `encrypt` | Encrypts PII using AES encryption. Reversible via `Decrypt`. | `Encrypt` [presidio-anonymizer/presidio_anonymizer/operators/encrypt.py:9-58]() |
| **Keep** | `keep` | Leaves PII unmodified; useful for tracking entities without altering text. | `Keep` [presidio-anonymizer/presidio_anonymizer/operators/keep.py:25-38]() |
| **Custom** | `custom` | Executes a user-provided lambda function on the PII text. | `Custom` [presidio-anonymizer/presidio_anonymizer/operators/custom.py:9-47]() |
| **AHDS Surrogate** | `surrogate_ahds` | Uses Azure Health Data Services to generate realistic surrogates. | `AHDSSurrogate` [presidio-anonymizer/presidio_anonymizer/operators/ahds_surrogate.py:43-210]() |

Sources: [presidio-anonymizer/presidio_anonymizer/operators/__init__.py:1-43](), [presidio-anonymizer/presidio_anonymizer/operators/operators_factory.py:1-68]()

## Cryptographic Operators (Encrypt/Decrypt)
The `Encrypt` operator leverages the `AESCipher` utility class [presidio-anonymizer/presidio_anonymizer/operators/aes_cipher.py:1-57]() for symmetric encryption. It mandates a 128, 192, or 256-bit key [presidio-anonymizer/presidio_anonymizer/operators/encrypt.py:38-50]().
*   **Encryption**: `Encrypt.operate` outputs a base64-encoded ciphertext string [presidio-anonymizer/presidio_anonymizer/operators/encrypt.py:14-27]().
*   **Decryption**: The `DeanonymizeEngine` uses the `Decrypt` operator with the matching key to reverse the encryption [presidio-anonymizer/presidio_anonymizer/operators/decrypt.py:9-45](), [presidio-anonymizer/tests/integration/test_deanonymize_engine.py:15-32]().

Sources: [presidio-anonymizer/presidio_anonymizer/operators/aes_cipher.py:1-57](), [presidio-anonymizer/presidio_anonymizer/operators/encrypt.py:9-58](), [presidio-anonymizer/presidio_anonymizer/operators/decrypt.py:9-45]()

## Custom Lambda Operator and Stateful Lambda Validation
The `Custom` operator enables arbitrary string manipulation via user-supplied callables [presidio-anonymizer/presidio_anonymizer/operators/custom.py:9-47]().
*   **Implementation**: Retrieves the callable from `params["lambda"]` and executes it on the text [presidio-anonymizer/presidio_anonymizer/operators/custom.py:18-24]().
*   **Validation Fix**: To prevent side effects in stateful lambdas (such as token counters or token-to-value maps), `validate()` checks only that the parameter is callable without executing it with dummy data [presidio-anonymizer/presidio_anonymizer/operators/custom.py:26-40](), [presidio-anonymizer/tests/operators/test_custom.py:31-52](). Return type enforcement occurs during `operate()` [presidio-anonymizer/presidio_anonymizer/operators/custom.py:21-24]().

Sources: [presidio-anonymizer/presidio_anonymizer/operators/custom.py:1-47](), [presidio-anonymizer/tests/operators/test_custom.py:1-80]()

## Azure Health Data Services (AHDS) Surrogate
The `AHDSSurrogate` operator integrates with Azure Health Data Services de-identification to produce realistic synthetic replacements for PHI/PII [presidio-anonymizer/presidio_anonymizer/operators/ahds_surrogate.py:43-50]().
*   **Entity Mapping**: Maintains an `ENTITY_TYPE_MAPPING` dictionary to translate Presidio entity types (e.g., `PERSON`, `PHONE_NUMBER`, `US_SSN`) into AHDS categories like `PATIENT`, `PHONE`, or `SOCIAL_SECURITY` [presidio-anonymizer/presidio_anonymizer/operators/ahds_surrogate.py:52-185]().
*   **Client Integration**: Utilizes `DeidentificationClient` from the `azure-health-deidentification` SDK [presidio-anonymizer/presidio_anonymizer/operators/ahds_surrogate.py:7-15](), [presidio-anonymizer/presidio_anonymizer/operators/ahds_surrogate.py:74-118]().
*   **Requirements**: Requires the `presidio-anonymizer[ahds]` installation extra [presidio-anonymizer/presidio_anonymizer/operators/__init__.py:16-21]().

Sources: [presidio-anonymizer/presidio_anonymizer/operators/ahds_surrogate.py:1-210](), [presidio-anonymizer/presidio_anonymizer/operators/__init__.py:1-43]()

## OperatorsFactory Plugin System
The `OperatorsFactory` manages operator registration and instantiation [presidio-anonymizer/presidio_anonymizer/operators/operators_factory.py:1-68]().

**Operator Resolution and Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Input Text with PII"] --> AN1["AnalyzerEngine.analyze()"]
        AN1 --> RR1["List[RecognizerResult]"]
    end

    subgraph "Code Entity Space"
        RR1 --> AE2["AnonymizerEngine.anonymize()"]
        AE2 --> OF2["OperatorsFactory.create_operator_class()"]
        OF2 --> OP2["OperatorConfig lookup"]
        OP2 --> CL2["Custom / Encrypt / Redact / AHDSSurrogate"]
        CL2 --> RES2["OperatorResult / AnonymizerResult"]
    end
```
Sources: [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:38-60](), [presidio-anonymizer/presidio_anonymizer/operators/operators_factory.py:1-68]()

**Operator Registration Architecture**
```mermaid
classDiagram
    class OperatorsFactory {
        -anonymizers: Dict[str, Type[Operator]]
        -deanonymizers: Dict[str, Type[Operator]]
        +get_anonymizers() List[str]
        +get_deanonymizers() List[str]
        +create_operator_class(name, type) Operator
        +add_anonymize_operator(cls)
        +add_deanonymize_operator(cls)
    }
    class Operator {
        <<abstract>>
        +operate(text, params) str
        +validate(params) None
        +operator_name() str
        +operator_type() OperatorType
    }
    OperatorsFactory ..> Operator : creates
    Operator <|-- Redact
    Operator <|-- Encrypt
    Operator <|-- Custom
    Operator <|-- AHDSSurrogate
    Operator <|-- Decrypt
```
Sources: [presidio-anonymizer/presidio_anonymizer/operators/operators_factory.py:1-68](), [presidio-anonymizer/presidio_anonymizer/operators/operator.py:12-39](), [presidio-anonymizer/tests/operators/test_operators_factory.py:7-32]()

### Adding Custom Operators
Users can add custom operators dynamically:
1. Create a class inheriting from `Operator` [presidio-anonymizer/presidio_anonymizer/operators/operator.py:12-39]().
2. Implement `operate`, `validate`, `operator_name`, and `operator_type`.
3. Register via `OperatorsFactory.add_anonymize_operator(NewOperator)` or `OperatorsFactory.add_deanonymize_operator(NewOperator)` [presidio-anonymizer/presidio_anonymizer/operators/operators_factory.py:47-59](), [presidio-anonymizer/tests/operators/test_operators_factory.py:76-94]().

Sources: [presidio-anonymizer/presidio_anonymizer/operators/operators_factory.py:1-68](), [presidio-anonymizer/tests/operators/test_operators_factory.py:76-130]()

---

# Page: DeanonymizeEngine

# DeanonymizeEngine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [presidio-anonymizer/README.md](presidio-anonymizer/README.md)
- [presidio-anonymizer/presidio_anonymizer/__init__.py](presidio-anonymizer/presidio_anonymizer/__init__.py)
- [presidio-anonymizer/presidio_anonymizer/batch_deanonymize_engine.py](presidio-anonymizer/presidio_anonymizer/batch_deanonymize_engine.py)
- [presidio-anonymizer/presidio_anonymizer/deanonymize_engine.py](presidio-anonymizer/presidio_anonymizer/deanonymize_engine.py)
- [presidio-anonymizer/presidio_anonymizer/entities/engine/operator_config.py](presidio-anonymizer/presidio_anonymizer/entities/engine/operator_config.py)
- [presidio-anonymizer/presidio_anonymizer/entities/invalid_exception.py](presidio-anonymizer/presidio_anonymizer/entities/invalid_exception.py)
- [presidio-anonymizer/presidio_anonymizer/operators/__init__.py](presidio-anonymizer/presidio_anonymizer/operators/__init__.py)
- [presidio-anonymizer/presidio_anonymizer/operators/decrypt.py](presidio-anonymizer/presidio_anonymizer/operators/decrypt.py)
- [presidio-anonymizer/presidio_anonymizer/operators/encrypt.py](presidio-anonymizer/presidio_anonymizer/operators/encrypt.py)
- [presidio-anonymizer/presidio_anonymizer/operators/hash.py](presidio-anonymizer/presidio_anonymizer/operators/hash.py)
- [presidio-anonymizer/presidio_anonymizer/operators/keep.py](presidio-anonymizer/presidio_anonymizer/operators/keep.py)
- [presidio-anonymizer/presidio_anonymizer/operators/operators_factory.py](presidio-anonymizer/presidio_anonymizer/operators/operators_factory.py)
- [presidio-anonymizer/presidio_anonymizer/operators/redact.py](presidio-anonymizer/presidio_anonymizer/operators/redact.py)
- [presidio-anonymizer/tests/integration/test_deanonymize_engine.py](presidio-anonymizer/tests/integration/test_deanonymize_engine.py)
- [presidio-anonymizer/tests/operators/test_decrypt.py](presidio-anonymizer/tests/operators/test_decrypt.py)
- [presidio-anonymizer/tests/operators/test_encrypt.py](presidio-anonymizer/tests/operators/test_encrypt.py)
- [presidio-anonymizer/tests/operators/test_hash.py](presidio-anonymizer/tests/operators/test_hash.py)
- [presidio-anonymizer/tests/operators/test_keep.py](presidio-anonymizer/tests/operators/test_keep.py)
- [presidio-anonymizer/tests/operators/test_operators_factory.py](presidio-anonymizer/tests/operators/test_operators_factory.py)
- [presidio-anonymizer/tests/operators/test_redact.py](presidio-anonymizer/tests/operators/test_redact.py)
- [presidio-anonymizer/tests/test_batch_deanonymize_engine.py](presidio-anonymizer/tests/test_batch_deanonymize_engine.py)
- [presidio-anonymizer/tests/test_readme.py](presidio-anonymizer/tests/test_readme.py)

</details>



The `DeanonymizeEngine` is a specialized component within the `presidio-anonymizer` package designed to reverse transformations applied to PII entities [presidio-anonymizer/README.md:17-20](). While the `AnonymizerEngine`'s focus is on masking or removing sensitive data, the `DeanonymizeEngine` provides a structured workflow to restore original values, primarily through cryptographic decryption or keeping specific tracked entities [presidio-anonymizer/README.md:125-135]().

Sources: [presidio-anonymizer/README.md:17-20](), [presidio-anonymizer/README.md:125-135]()

## Core Workflow

The deanonymization process is the inverse of the anonymization pipeline. It requires the anonymized text and the metadata (list of `OperatorResult` items) produced during the initial anonymization step [presidio-anonymizer/tests/integration/test_deanonymize_engine.py:15-32]().

### Data Flow: Anonymize to Deanonymize

The following diagram illustrates the transition from Natural Language Space (original PII) to the Anonymized Space and back using `AnonymizerEngine` and `DeanonymizeEngine`.

Title: PII Restoration Pipeline
```mermaid
graph TD
    subgraph "Natural Language_Space"
        A["Original Text: 'My name is Chloë'"]
    end

    subgraph "Code Entity Space: Anonymizer"
        B["AnonymizerEngine.anonymize()"]
        C["'encrypt' Operator"]
        D["EngineResult (Anonymized)"]
    end

    subgraph "Code Entity Space: Deanonymizer"
        E["DeanonymizeEngine.deanonymize()"]
        F["'decrypt' Operator"]
        G["EngineResult (Restored)"]
    end

    A --> B
    B --> C
    C --> D
    D -- "text + items (OperatorResult)" --> E
    E --> F
    F --> G
    G --> A
```
Sources: [presidio-anonymizer/README.md:150-180](), [presidio-anonymizer/tests/integration/test_deanonymize_engine.py:62-91]()

## Implementation Details

The `DeanonymizeEngine` orchestrates the restoration process by mapping entity types to specific "Deanonymize" operators. It utilizes a registry of available operators managed by the `OperatorsFactory` [presidio-anonymizer/presidio_anonymizer/operators/operators_factory.py:31-39]().

### Key Functions

*   **`deanonymize(text, entities, operators)`**: The primary entry point. It takes the anonymized string, a list of `OperatorResult` entities, and a dictionary of `OperatorConfig` [presidio-anonymizer/tests/integration/test_deanonymize_engine.py:15-25]().
*   **`get_deanonymizers()`**: Returns a list of all registered deanonymization operator names [presidio-anonymizer/tests/integration/test_deanonymize_engine.py:93-99]().
*   **`add_deanonymizer(anonymizer_cls)`**: Allows for runtime extension of the engine by adding custom deanonymization operators [presidio-anonymizer/tests/integration/test_deanonymize_engine.py:102-109]().
*   **`remove_deanonymizer(anonymizer_cls)`**: Removes a specific deanonymization operator from the factory [presidio-anonymizer/tests/integration/test_deanonymize_engine.py:133-138]().

### Deanonymization Operators

The engine supports the following built-in restoration methods:

| Operator | Class Name | Description |
| :--- | :--- | :--- |
| **decrypt** | `Decrypt` | Uses AES (Rijndael) to decrypt strings previously encrypted by the `Encrypt` operator [presidio-anonymizer/presidio_anonymizer/operators/__init__.py:9](). |
| **deanonymize_keep** | `DeanonymizeKeep` | A no-op operator that returns the text as-is. Used when an entity was "kept" during anonymization but needs to be tracked [presidio-anonymizer/presidio_anonymizer/operators/__init__.py:6](). |

Sources: [presidio-anonymizer/presidio_anonymizer/operators/__init__.py:6-40](), [presidio-anonymizer/presidio_anonymizer/operators/operators_factory.py:27-32]()

## Cryptographic Operations

The most common use case for `DeanonymizeEngine` is reversing AES encryption. The `Decrypt` operator utilizes `AESCipher` and requires a cryptographic key of 128, 192, or 256 bits [presidio-anonymizer/README.md:129-134]().

Title: Decryption Logic Flow
```mermaid
sequenceDiagram
    participant Client
    participant DE as "DeanonymizeEngine"
    participant OP as "Decrypt:Operator"
    participant AES as "AESCipher"

    Client->>DE: deanonymize(text, entities, operators)
    DE->>OP: operate(text, params={"key": crypto_key})
    OP->>AES: decrypt(key, text)
    AES-->>OP: original_text
    OP-->>DE: OperatorResult
    DE-->>Client: EngineResult(restored_text)
```
Sources: [presidio-anonymizer/presidio_anonymizer/operators/encrypt.py:9-51](), [presidio-anonymizer/tests/integration/test_deanonymize_engine.py:15-32]()

## Batch Processing

For handling multiple texts or complex data structures, Presidio provides the `BatchDeanonymizeEngine` [presidio-anonymizer/presidio_anonymizer/__init__.py:7]().

*   **`deanonymize_list(texts, entities_list, operators)`**: Processes a list of strings and a corresponding list of `OperatorResult` lists [presidio-anonymizer/tests/test_readme.py:46-64]().
*   **`deanonymize_dict(analyzer_results, operators)`**: Recursively traverses a dictionary or collections to deanonymize values while preserving the original structure [presidio-anonymizer/presidio_anonymizer/__init__.py:7]().

Sources: [presidio-anonymizer/presidio_anonymizer/__init__.py:7](), [presidio-anonymizer/tests/test_readme.py:46-64]()

## REST API Integration

The `DeanonymizeEngine` is exposed via the `/deanonymize` HTTP endpoint in the REST service layer [presidio-anonymizer/README.md:125-135](). The request expects the output structure of a previous anonymization call, including `text`, `entities`, and `deanonymizers` configuration.

### Code Example
```python
from presidio_anonymizer import DeanonymizeEngine
from presidio_anonymizer.entities import OperatorConfig, OperatorResult

engine = DeanonymizeEngine()

# Example: Reversing an encrypted 'PERSON' entity
result = engine.deanonymize(
    text="My name is S184CMt9Drj7QaKQ21JTrpYzghnboTF9pn/neN8JME0=",
    entities=[
        OperatorResult(start=11, end=55, entity_type="PERSON"),
    ],
    operators={"DEFAULT": OperatorConfig("decrypt", {"key": "WmZq4t7w!z%C&F)J"})}
)

print(result.text) # Output: My name is Chloë
```
Sources: [presidio-anonymizer/README.md:173-180](), [presidio-anonymizer/tests/integration/test_deanonymize_engine.py:15-32]()

## Error Handling

The engine validates that only `Deanonymize` type operators are used. If a user attempts to call an anonymization-only operator (like `encrypt`) within a deanonymization context, the `OperatorsFactory` raises an `InvalidParamError` [presidio-anonymizer/tests/operators/test_operators_factory.py:57-61](). It also validates cryptographic key lengths (128, 192, or 256 bits) during validation passes [presidio-anonymizer/tests/integration/test_deanonymize_engine.py:47-59]().

Sources: [presidio-anonymizer/tests/operators/test_operators_factory.py:57-61](), [presidio-anonymizer/tests/integration/test_deanonymize_engine.py:47-59]()

---

# Page: Presidio Image Redactor

# Presidio Image Redactor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/presidio-analyzer-transformers/devcontainer.json](.devcontainer/presidio-analyzer-transformers/devcontainer.json)
- [.devcontainer/presidio-analyzer/devcontainer.json](.devcontainer/presidio-analyzer/devcontainer.json)
- [.devcontainer/presidio-anonymizer/devcontainer.json](.devcontainer/presidio-anonymizer/devcontainer.json)
- [.devcontainer/presidio-image-redactor/devcontainer.json](.devcontainer/presidio-image-redactor/devcontainer.json)
- [docs/image-redactor/index.md](docs/image-redactor/index.md)
- [presidio-analyzer/install_dependencies.sh](presidio-analyzer/install_dependencies.sh)
- [presidio-image-redactor/Dockerfile](presidio-image-redactor/Dockerfile)
- [presidio-image-redactor/Dockerfile.dev](presidio-image-redactor/Dockerfile.dev)
- [presidio-image-redactor/presidio_image_redactor/__init__.py](presidio-image-redactor/presidio_image_redactor/__init__.py)
- [presidio-image-redactor/presidio_image_redactor/document_intelligence_ocr.py](presidio-image-redactor/presidio_image_redactor/document_intelligence_ocr.py)
- [presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py](presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py)
- [presidio-image-redactor/presidio_image_redactor/image_redactor_engine.py](presidio-image-redactor/presidio_image_redactor/image_redactor_engine.py)
- [presidio-image-redactor/presidio_image_redactor/ocr.py](presidio-image-redactor/presidio_image_redactor/ocr.py)
- [presidio-image-redactor/presidio_image_redactor/tesseract_ocr.py](presidio-image-redactor/presidio_image_redactor/tesseract_ocr.py)
- [presidio-image-redactor/tests/conftest.py](presidio-image-redactor/tests/conftest.py)
- [presidio-image-redactor/tests/engine_test_utils.py](presidio-image-redactor/tests/engine_test_utils.py)
- [presidio-image-redactor/tests/integration/methods.py](presidio-image-redactor/tests/integration/methods.py)
- [presidio-image-redactor/tests/integration/test_image_analyzer_engine_integration.py](presidio-image-redactor/tests/integration/test_image_analyzer_engine_integration.py)
- [presidio-image-redactor/tests/integration/test_image_redactor_engine.py](presidio-image-redactor/tests/integration/test_image_redactor_engine.py)
- [presidio-image-redactor/tests/test_document_intelligence_ocr.py](presidio-image-redactor/tests/test_document_intelligence_ocr.py)
- [presidio-image-redactor/tests/test_image_analyzer_engine.py](presidio-image-redactor/tests/test_image_analyzer_engine.py)

</details>



The `presidio-image-redactor` package provides capabilities for detecting and redacting Personally Identifiable Information (PII) within images. It utilizes Optical Character Recognition (OCR) to extract text, identifies sensitive entities using the Presidio `AnalyzerEngine`, and maps those entities back to image coordinates for visual redaction.

---

### High-Level Architecture

The image redaction process follows a pipeline where images are preprocessed, analyzed for text via OCR, and then masked. The system bridges the gap between visual pixel data ("Image Space") and natural language processing ("Code Entity Space").

**Image Redaction Data Flow**

```mermaid
graph TD
    subgraph "ImageSpace"
        Input["InputImage(PIL/Numpy)"]
        Output["RedactedImage"]
    end

    subgraph "presidio-image-redactor(CodeSpace)"
        IP["ImagePreprocessor"]
        OCR["OCRBackend(Tesseract/Azure)"]
        IAE["ImageAnalyzerEngine.analyze()"]
        IRE["ImageRedactorEngine.redact()"]
    end

    subgraph "presidio-analyzer"
        AE["AnalyzerEngine.analyze()"]
    end

    Input --> IP
    IP --> OCR
    OCR -- "OCRDict(Text+Bboxes)" --> IAE
    IAE -- "TextString" --> AE
    AE -- "List[RecognizerResult]" --> IAE
    IAE -- "List[ImageRecognizerResult]" --> IRE
    IRE -- "Draw.rectangle()" --> Output
```

**Sources:**
- [presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py:43-84]()
- [presidio-image-redactor/presidio_image_redactor/image_redactor_engine.py:28-81]()
- [presidio-image-redactor/presidio_image_redactor/image_processing_engine.py:16-41]()

---

### Core Components

The package is built around specialized engines that handle the transition from image pixels to text analysis and back to bounding boxes.

| Component | Responsibility |
| :--- | :--- |
| `ImageAnalyzerEngine` | Orchestrates OCR and the `AnalyzerEngine` to find PII in images. [presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py:15-41]() |
| `ImageRedactorEngine` | High-level API to perform both detection and visual redaction (masking) on images. [presidio-image-redactor/presidio_image_redactor/image_redactor_engine.py:11-27]() |
| `OCR` (Abstract) | Interface for text extraction backends. [presidio-image-redactor/presidio_image_redactor/ocr.py:4-16]() |
| `TesseractOCR` | Default OCR implementation using Tesseract. [presidio-image-redactor/presidio_image_redactor/tesseract_ocr.py:6-18]() |
| `DocumentIntelligenceOCR` | Cloud-based OCR using Azure AI Document Intelligence. [presidio-image-redactor/presidio_image_redactor/document_intelligence_ocr.py:21-52]() |
| `ImagePreprocessor` | Handles image scaling and enhancement (e.g., Bilateral Filter, Adaptive Threshold) to improve OCR accuracy. [presidio-image-redactor/presidio_image_redactor/image_processing_engine.py:16-41]() |

**Code Entity Mapping**

```mermaid
classDiagram
    class ImageRedactorEngine {
        +redact(image, fill)
        +redact_and_return_bbox(image, fill)
        -bbox_processor BboxProcessor
    }
    class ImageAnalyzerEngine {
        +analyze(image, ocr_kwargs)
        +map_analyzer_results_to_bounding_boxes()
        -ocr OCR
    }
    class OCR {
        <<abstract>>
        +perform_ocr(image)
        +get_text_from_ocr_dict(ocr_dict)
    }
    class TesseractOCR {
        +perform_ocr(image)
    }
    class DocumentIntelligenceOCR {
        +perform_ocr(image)
        -client DocumentAnalysisClient
    }

    ImageRedactorEngine --> ImageAnalyzerEngine : uses
    ImageAnalyzerEngine --> OCR : uses
    OCR <|-- TesseractOCR
    OCR <|-- DocumentIntelligenceOCR
```

**Sources:**
- [presidio-image-redactor/presidio_image_redactor/__init__.py:6-21]()
- [presidio-image-redactor/presidio_image_redactor/image_redactor_engine.py:11-27]()
- [presidio-image-redactor/presidio_image_redactor/document_intelligence_ocr.py:21-75]()

---

### Standard Image Redaction

Standard image redaction focuses on common image formats (PNG, JPEG, etc.). The `ImageAnalyzerEngine` extracts text and identifies PII locations as `ImageRecognizerResult` objects, which include coordinate properties like `left`, `top`, `width`, and `height`.

The engine supports:
*   **OCR Confidence Thresholding**: Filtering out low-confidence text detections using `threshold_ocr_result` before PII analysis. [presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py:87-109]()
*   **Ad-hoc Recognizers**: Passing custom `PatternRecognizer` objects specifically for a single image request to the `redact` or `redact_and_return_bbox` methods. [presidio-image-redactor/presidio_image_redactor/image_redactor_engine.py:28-48]()
*   **Allow Lists**: Excluding specific words from being redacted even if they are detected as PII by mapping results to bounding boxes only if not in the allow list. [presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py:133-150]()
*   **REST API**: A Flask-based server provides a `/redact` endpoint for remote image processing. [presidio-image-redactor/docs/image-redactor/index.md:94-116]()

For a detailed walkthrough of standard image processing, bounding box handling, and the REST API, see [Standard Image Redaction](#4.1).

**Sources:**
- [presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py:43-84]()
- [presidio-image-redactor/presidio_image_redactor/image_redactor_engine.py:83-115]()
- [presidio-image-redactor/presidio_image_redactor/entities.py:1-20]()

---

### DICOM Image Redaction

Presidio provides specialized support for medical imaging through the `DicomImageRedactorEngine`. Unlike standard images, DICOM files contain both pixel data and extensive metadata (Tags) which often contain PHI.

Key features of the DICOM pipeline:
*   **Metadata Integration**: The engine is designed to redact text PII present as pixels in DICOM images, though it is recommended to redact pixels before scrubbing metadata. [presidio-image-redactor/docs/image-redactor/index.md:11-17]()
*   **Pixel Data Redaction**: Specifically targets text PII present as pixels in medical scans using `redact` or `redact_from_file` methods. [presidio-image-redactor/docs/image-redactor/index.md:120-150]()
*   **Verification**: The `DicomImagePiiVerifyEngine` allows for comparing redaction results against ground truth for clinical validation. [presidio-image-redactor/presidio_image_redactor/__init__.py:15-15]()

For details on the DICOM pipeline, metadata-augmented detection, and medical evaluation metrics, see [DICOM Image Redaction](#4.2).

**Sources:**
- [presidio-image-redactor/presidio_image_redactor/__init__.py:14-15]()
- [presidio-image-redactor/docs/image-redactor/index.md:120-150]()

---

### Deployment and Requirements

The image redactor requires an OCR engine to function.

*   **Tesseract OCR**: The default engine. Requires Tesseract (tested with v5.2.0) to be installed on the host or container. [presidio-image-redactor/docs/image-redactor/index.md:22-26]()
*   **Azure Document Intelligence**: An alternative cloud-based OCR that requires an Azure subscription and `DOCUMENT_INTELLIGENCE_ENDPOINT` environment variables. [presidio-image-redactor/presidio_image_redactor/document_intelligence_ocr.py:59-72]()
*   **Docker**: A pre-built container is available at `ghcr.io/data-privacy-stack/presidio-image-redactor`. [presidio-image-redactor/docs/image-redactor/index.md:47-52]()

**Sources:**
- [presidio-image-redactor/docs/image-redactor/index.md:152-185]()
- [presidio-image-redactor/presidio_image_redactor/tesseract_ocr.py:6-18]()

---

# Page: Standard Image Redaction

# Standard Image Redaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/image-redactor/index.md](docs/image-redactor/index.md)
- [e2e-tests/common/constants.py](e2e-tests/common/constants.py)
- [e2e-tests/common/methods.py](e2e-tests/common/methods.py)
- [e2e-tests/resources/original_image.png](e2e-tests/resources/original_image.png)
- [e2e-tests/resources/purple_redact.png](e2e-tests/resources/purple_redact.png)
- [presidio-image-redactor/app.py](presidio-image-redactor/app.py)
- [presidio-image-redactor/presidio_image_redactor/__init__.py](presidio-image-redactor/presidio_image_redactor/__init__.py)
- [presidio-image-redactor/presidio_image_redactor/bbox.py](presidio-image-redactor/presidio_image_redactor/bbox.py)
- [presidio-image-redactor/presidio_image_redactor/document_intelligence_ocr.py](presidio-image-redactor/presidio_image_redactor/document_intelligence_ocr.py)
- [presidio-image-redactor/presidio_image_redactor/entities/__init__.py](presidio-image-redactor/presidio_image_redactor/entities/__init__.py)
- [presidio-image-redactor/presidio_image_redactor/entities/api_request_convertor.py](presidio-image-redactor/presidio_image_redactor/entities/api_request_convertor.py)
- [presidio-image-redactor/presidio_image_redactor/entities/invalid_exception.py](presidio-image-redactor/presidio_image_redactor/entities/invalid_exception.py)
- [presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py](presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py)
- [presidio-image-redactor/presidio_image_redactor/image_processing_engine.py](presidio-image-redactor/presidio_image_redactor/image_processing_engine.py)
- [presidio-image-redactor/presidio_image_redactor/image_redactor_engine.py](presidio-image-redactor/presidio_image_redactor/image_redactor_engine.py)
- [presidio-image-redactor/presidio_image_redactor/ocr.py](presidio-image-redactor/presidio_image_redactor/ocr.py)
- [presidio-image-redactor/presidio_image_redactor/tesseract_ocr.py](presidio-image-redactor/presidio_image_redactor/tesseract_ocr.py)
- [presidio-image-redactor/tests/conftest.py](presidio-image-redactor/tests/conftest.py)
- [presidio-image-redactor/tests/engine_test_utils.py](presidio-image-redactor/tests/engine_test_utils.py)
- [presidio-image-redactor/tests/integration/methods.py](presidio-image-redactor/tests/integration/methods.py)
- [presidio-image-redactor/tests/integration/test_image_analyzer_engine_integration.py](presidio-image-redactor/tests/integration/test_image_analyzer_engine_integration.py)
- [presidio-image-redactor/tests/integration/test_image_processing_engine.py](presidio-image-redactor/tests/integration/test_image_processing_engine.py)
- [presidio-image-redactor/tests/integration/test_image_redactor_engine.py](presidio-image-redactor/tests/integration/test_image_redactor_engine.py)
- [presidio-image-redactor/tests/test_api_request_convertor.py](presidio-image-redactor/tests/test_api_request_convertor.py)
- [presidio-image-redactor/tests/test_bbox.py](presidio-image-redactor/tests/test_bbox.py)
- [presidio-image-redactor/tests/test_document_intelligence_ocr.py](presidio-image-redactor/tests/test_document_intelligence_ocr.py)
- [presidio-image-redactor/tests/test_image_analyzer_engine.py](presidio-image-redactor/tests/test_image_analyzer_engine.py)

</details>



The `presidio-image-redactor` package provides a specialized pipeline for detecting and redacting Personally Identifiable Information (PII) within standard images (e.g., PNG, JPEG). It leverages Optical Character Recognition (OCR) to extract text, uses the `presidio-analyzer` package to identify sensitive text entities, and applies visual redaction by drawing bounding boxes over the identified areas.

## Architecture and Data Flow

The redaction process follows a linear pipeline from raw image input to a redacted visual output. The `ImageRedactorEngine` orchestrates high-level operations, while the `ImageAnalyzerEngine` manages the transition from image pixels to text entities mapped to bounding box coordinates.

### Image Redaction Pipeline
The following diagram illustrates the data flow from an input image through preprocessing, OCR, text analysis, and bounding box mapping to the final redacted image output.

**Title: Image Redaction Logic Flow**
```mermaid
graph TD
    subgraph "InputSpace"
        IMG["PIL.Image / ndarray"]
    end

    subgraph "presidio_image_redactor.ImageAnalyzerEngine.analyze()"
        PRE["ImagePreprocessor.preprocess_image()"]
        OCR_OP["OCR.perform_ocr()"]
        BBOX_MAP["map_analyzer_results_to_bounding_boxes()"]
    end

    subgraph "NaturalLanguageSpace"
        ANA["presidio_analyzer.AnalyzerEngine.analyze()"]
    end

    subgraph "RedactionSpace"
        REDACT["ImageRedactorEngine.redact()"]
        DRAW["PIL.ImageDraw.rectangle()"]
    end

    IMG --> PRE
    PRE --> OCR_OP
    OCR_OP -- "ocr_dict (text + coords)" --> ANA
    ANA -- "List[RecognizerResult]" --> BBOX_MAP
    BBOX_MAP -- "List[ImageRecognizerResult]" --> REDACT
    REDACT --> DRAW
    DRAW --> OUTPUT["Redacted PIL.Image"]
```
**Sources:** [presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py:43-84](), [presidio-image-redactor/presidio_image_redactor/image_redactor_engine.py:58-81]()

---

## Key Components

### 1. ImageRedactorEngine
The `ImageRedactorEngine` class serves as the primary entry point for standard image redaction [presidio-image-redactor/presidio_image_redactor/image_redactor_engine.py:11-15](). It coordinates with an `ImageAnalyzerEngine` and uses `BboxProcessor` [presidio-image-redactor/presidio_image_redactor/image_redactor_engine.py:26]().

*   **`redact()`**: Duplicates the input image, invokes analysis, draws redaction fills over bounding boxes, and returns the redacted `PIL.Image` [presidio-image-redactor/presidio_image_redactor/image_redactor_engine.py:83-115]().
*   **`redact_and_return_bbox()`**: Performs redaction and returns both the redacted image and a list of `ImageRecognizerResult` bounding box objects [presidio-image-redactor/presidio_image_redactor/image_redactor_engine.py:28-81]().
*   **Ad-hoc Recognizers**: Supports validating and passing `ad_hoc_recognizers` (lists of `PatternRecognizer`) for custom pattern detection during the redaction call [presidio-image-redactor/presidio_image_redactor/image_redactor_engine.py:33-70,117-147]().

### 2. ImageAnalyzerEngine
The `ImageAnalyzerEngine` class bridges computer vision and text NLP analysis [presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py:15-23]().

*   **`analyze()`**: Executes preprocessing, runs OCR, filters space boxes and low-confidence results, invokes `AnalyzerEngine.analyze()`, and maps character spans to bounding boxes [presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py:43-84]().
*   **`threshold_ocr_result()`**: Filters out OCR detections falling below a specified confidence threshold (0 to 100) [presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py:87-109]().
*   **`remove_space_boxes()`**: Removes OCR bounding boxes corresponding to empty strings or whitespace [presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py:112-130]().
*   **`map_analyzer_results_to_bounding_boxes()`**: Aligns analyzer character offsets with OCR word tokens to produce `ImageRecognizerResult` instances [presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py:133-192]().

### 3. OCR Backends
Presidio supports multiple OCR implementations via the `OCR` abstract base class:

| Backend | Class Name | Description |
| :--- | :--- | :--- |
| **Tesseract** | `TesseractOCR` | Default open-source OCR engine. Requires Tesseract v5.2.0+ binaries installed on the host system [docs/image-redactor/index.md:22-26](). |
| **Azure AI Document Intelligence** | `DocumentIntelligenceOCR` | Cloud-based OCR engine using Azure AI Document Intelligence SDK. Supports prebuilt models like `prebuilt-document`, `prebuilt-read`, and `prebuilt-layout` [presidio-image-redactor/presidio_image_redactor/document_intelligence_ocr.py:21-52](). |

### 4. ImagePiiVerifyEngine
The `ImagePiiVerifyEngine` class enables visualization of detected PII entities without redacting them [presidio-image-redactor/presidio_image_redactor/image_pii_verify_engine.py](). It overlays colored bounding boxes and labels onto the image using `matplotlib`, assisting in debugging and validation.

### 5. Image Preprocessing
The `ImagePreprocessor` class and related enhancers (`ContrastSegmentedImageEnhancer`, `BilateralFilter`, `SegmentedAdaptiveThreshold`, `ImageRescaling`) prepare images prior to OCR execution, optimizing text clarity and adjusting scale factors [presidio-image-redactor/presidio_image_redactor/__init__.py:16-21]().

**Sources:** [presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py:15-130](), [presidio-image-redactor/presidio_image_redactor/image_redactor_engine.py:11-147](), [presidio-image-redactor/presidio_image_redactor/document_intelligence_ocr.py:21-52]()

---

## Bounding Box Handling (`bbox.py`)

Spatial metadata is encapsulated by `ImageRecognizerResult`, which extends `RecognizerResult` with spatial dimensions (`left`, `top`, `width`, `height`) [presidio-image-redactor/presidio_image_redactor/entities/image_recognizer_result.py]().

**Title: Code Entity Mapping: From Text Results to Image Bboxes**
```mermaid
classDiagram
    class RecognizerResult {
        +entity_type: str
        +start: int
        +end: int
        +score: float
    }

    class ImageRecognizerResult {
        +left: int
        +top: int
        +width: int
        +height: int
    }
    
    RecognizerResult <|-- ImageRecognizerResult : Extends
    
    class ImageAnalyzerEngine {
        +map_analyzer_results_to_bounding_boxes()
        +threshold_ocr_result()
        +remove_space_boxes()
    }

    ImageAnalyzerEngine ..> ImageRecognizerResult : Creates
```
**Sources:** [presidio-image-redactor/presidio_image_redactor/entities/image_recognizer_result.py](), [presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py:133-183]()

### Handling Multi-word Entities
When the analyzer detects a multi-word entity (e.g., a person's full name spanning multiple words), `map_analyzer_results_to_bounding_boxes()` iterates through the OCR word tokens. If a token overlaps with the character span of the recognized entity, a bounding box is generated for that specific word [presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py:158-182]().

**Sources:** [presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py:133-192](), [presidio-image-redactor/presidio_image_redactor/bbox.py]()

---

## REST API

The image redactor service is exposed via a Flask REST API defined in `app.py` [presidio-image-redactor/app.py:8-41]().

### Endpoints

*   **`GET /health`**: Returns a liveness confirmation string `"Presidio Image Redactor service is up"` [presidio-image-redactor/app.py:42-45]().
*   **`POST /redact`**: Accepts image payloads and returns redacted binary image streams.
    *   **Input Formats**: Supports `multipart/form-data` with an `"image"` file or JSON payloads containing a base64-encoded `"image"` string [presidio-image-redactor/app.py:47-67]().
    *   **Parameters**: Accepts `color_fill` (parsed via `color_fill_string_to_value`) and `analyzer_entities` to restrict redaction targets [presidio-image-redactor/app.py:50-57]().

**Sources:** [presidio-image-redactor/app.py:32-90](), [presidio-image-redactor/presidio_image_redactor/entities/api_request_convertor.py:12-16]()

---

# Page: DICOM Image Redaction

# DICOM Image Redaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/image-redactor/evaluating_dicom_redaction.md](docs/image-redactor/evaluating_dicom_redaction.md)
- [docs/samples/python/Anonymizing known values.ipynb](docs/samples/python/Anonymizing known values.ipynb)
- [docs/samples/python/encrypt_decrypt.ipynb](docs/samples/python/encrypt_decrypt.ipynb)
- [docs/samples/python/example_dicom_image_redactor.ipynb](docs/samples/python/example_dicom_image_redactor.ipynb)
- [docs/samples/python/example_dicom_redactor_evaluation.ipynb](docs/samples/python/example_dicom_redactor_evaluation.ipynb)
- [docs/samples/python/example_pdf_annotation.ipynb](docs/samples/python/example_pdf_annotation.ipynb)
- [docs/samples/python/image_redaction_allow_list_approach.ipynb](docs/samples/python/image_redaction_allow_list_approach.ipynb)
- [docs/samples/python/sample_data/sample.pdf](docs/samples/python/sample_data/sample.pdf)
- [docs/tutorial/09_ad_hoc.md](docs/tutorial/09_ad_hoc.md)
- [presidio-image-redactor/Evaluation_Approach.md](presidio-image-redactor/Evaluation_Approach.md)
- [presidio-image-redactor/presidio_image_redactor/dicom_image_pii_verify_engine.py](presidio-image-redactor/presidio_image_redactor/dicom_image_pii_verify_engine.py)
- [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py](presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py)
- [presidio-image-redactor/presidio_image_redactor/image_pii_verify_engine.py](presidio-image-redactor/presidio_image_redactor/image_pii_verify_engine.py)
- [presidio-image-redactor/tests/integration/resources/0_ORIGINAL_redacted.dcm](presidio-image-redactor/tests/integration/resources/0_ORIGINAL_redacted.dcm)
- [presidio-image-redactor/tests/integration/resources/dicom_pii_verify_integration.json](presidio-image-redactor/tests/integration/resources/dicom_pii_verify_integration.json)
- [presidio-image-redactor/tests/integration/test_dicom_image_pii_verify_engine_integration.py](presidio-image-redactor/tests/integration/test_dicom_image_pii_verify_engine_integration.py)
- [presidio-image-redactor/tests/integration/test_dicom_image_redactor_engine_integration.py](presidio-image-redactor/tests/integration/test_dicom_image_redactor_engine_integration.py)
- [presidio-image-redactor/tests/test_dicom_image_pii_verify_engine.py](presidio-image-redactor/tests/test_dicom_image_pii_verify_engine.py)
- [presidio-image-redactor/tests/test_dicom_image_redactor_engine.py](presidio-image-redactor/tests/test_dicom_image_redactor_engine.py)
- [presidio-image-redactor/tests/test_phi_list.py](presidio-image-redactor/tests/test_phi_list.py)

</details>



The DICOM (Digital Imaging and Communications in Medicine) Image Redaction subsystem provides specialized engines for identifying and obscuring Protected Health Information (PHI) both in the pixel data (burnt-in text) and metadata of medical images. It extends the standard image redaction capabilities to handle the complexities of the DICOM format, including varied bit-depths, VOI LUT (Value of Interest Look-Up Table) transformations, and compression.

## DicomImageRedactorEngine

The `DicomImageRedactorEngine` is the primary class for performing OCR-based PII detection and bounding box redaction on DICOM files [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:23-24](). It inherits from `ImageRedactorEngine` and implements a pipeline specifically tuned for medical imaging data.

### Pixel Data Preparation Pipeline
Before OCR can be performed, the raw DICOM pixel data must be normalized into a format compatible with standard vision libraries (PIL/Tesseract).

1.  **Greyscale Check**: The engine determines if the instance is greyscale or color (RGB) using `_check_if_greyscale` [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:71]().
2.  **VOI LUT Rescaling**: Raw DICOM pixels often exceed 8-bit depth (e.g., 12-bit or 16-bit). The `_rescale_dcm_pixel_array` method applies VOI LUT transformations to map these values into an 8-bit (0-255) range using `apply_voi_lut` [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:72](), [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:14]().
3.  **PIL Conversion**: The rescaled array is converted to a PIL Image object (mode "L" for greyscale, "RGB" for color) [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:73-78]().
4.  **Padding**: Padding is added to the image boundaries via `_add_padding` to improve OCR accuracy for text near the edges [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:79]().

### Metadata-Augmented PHI Detection
A key feature of the DICOM engine is its ability to use DICOM metadata to improve detection accuracy. When `use_metadata=True`, the engine extracts values from sensitive DICOM tags and creates ad-hoc recognizers to find these specific strings in the image pixels [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:32]().

The `_make_phi_list` method flattens and dedupes metadata (handling `MultiValue` fields) to generate a search list for the `ImageAnalyzerEngine` [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:261-285](). This process includes handling name components and patient identifiers specifically through `_process_names` [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:287-316]().

Title: "DICOM Metadata to PHI Detection Flow"
```mermaid
graph TD
    subgraph "DICOM Dataset (pydicom.dataset.FileDataset)"
        DS["FileDataset"]
        MD["Metadata Tags (0010,0010), etc."]
        PX["PixelData"]
    end

    subgraph "DicomImageRedactorEngine"
        PREP["_rescale_dcm_pixel_array"]
        PLIST["_make_phi_list"]
        PNAMES["_process_names"]
        AH["Ad-hoc PatternRecognizer"]
        GET_RES["_get_analyzer_results"]
    end

    DS --> MD
    DS --> PX
    PX --> PREP
    MD --> PLIST
    PLIST --> PNAMES
    PNAMES --> AH
    AH --> GET_RES
    PREP --> GET_RES
    GET_RES --> "AnalyzerResults"
```
Sources: [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:69-90](), [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:261-316]()

### Redaction Execution
The engine supports multiple redaction methods:
*   `redact()`: Returns a new DICOM dataset with obscured pixels [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:101-110]().
*   `redact_and_return_bbox()`: Returns the redacted dataset along with the list of coordinates used for redaction [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:26-36]().
*   `redact_from_file()` / `redact_from_directory()`: Batch processing utilities for filesystem-based workflows [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:141-154](), [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:194-205]().

Sources: [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:23-154]()

## DicomImagePiiVerifyEngine

The `DicomImagePiiVerifyEngine` handles verification and evaluation for DICOM de-identification [presidio-image-redactor/presidio_image_redactor/dicom_image_pii_verify_engine.py:19-20](). It provides tools to visualize detected PHI and calculate accuracy metrics.

### Verification and Evaluation Flow
Title: "DICOM Verification and Evaluation Logic"
```mermaid
graph LR
    DICOM["pydicom.dataset.FileDataset"] --> VERIFY["verify_dicom_instance()"]
    VERIFY --> VIS["Visual Annotation (PIL.Image.Image)"]
    VERIFY --> RES["analyzer_bboxes"]
    
    RES --> EVAL["eval_dicom_instance()"]
    GT["Ground Truth (JSON)"] --> EVAL
    
    EVAL --> METRICS["Precision / Recall"]
```
Sources: [presidio-image-redactor/presidio_image_redactor/dicom_image_pii_verify_engine.py:47-57](), [presidio-image-redactor/presidio_image_redactor/dicom_image_pii_verify_engine.py:137-148]()

### Key Functions
*   **`verify_dicom_instance`**: Performs detection and returns a PIL image with annotated bounding boxes, allowing developers to visually inspect what the engine "sees" [presidio-image-redactor/presidio_image_redactor/dicom_image_pii_verify_engine.py:47-75]().
*   **`eval_dicom_instance`**: Compares engine results against a ground truth dictionary. It uses a `tolerance` parameter (default 50 pixels) to determine if a detected box sufficiently matches a ground truth box [presidio-image-redactor/presidio_image_redactor/dicom_image_pii_verify_engine.py:137-165]().

Sources: [presidio-image-redactor/presidio_image_redactor/dicom_image_pii_verify_engine.py:19-165]()

## Ground Truth and Metrics

### Ground Truth Format
Evaluation requires a JSON file where keys are DICOM filenames and values are lists of PHI entities with their coordinates and labels [docs/image-redactor/evaluating_dicom_redaction.md:21-23]().

| Field | Description |
| :--- | :--- |
| `label` | The text value of the PHI (e.g., "DOE^JOHN") |
| `left` | X-coordinate of the top-left corner |
| `top` | Y-coordinate of the top-left corner |
| `width` | Width of the bounding box |
| `height` | Height of the bounding box |

Sources: [docs/image-redactor/evaluating_dicom_redaction.md:23-66]()

### Evaluation Metrics
The system calculates standard performance metrics via `calculate_precision` and `calculate_recall`:
*   **Precision**: The ratio of correctly detected PHI to the total number of detections (TP / (TP + FP)).
*   **Recall**: The ratio of correctly detected PHI to the total number of actual PHI in the ground truth (TP / (TP + FN)).

Sources: [presidio-image-redactor/presidio_image_redactor/dicom_image_pii_verify_engine.py:137-188]()

## Technical Implementation Details

### VOI LUT and Compression
Medical images often use non-linear scaling. The engine uses `pydicom.pixel_data_handlers.util.apply_voi_lut` to ensure that the visual representation used for OCR matches the intended display of the medical professional [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:14](). 

If the DICOM file is compressed (e.g., JPEG2000), the engine relies on `pydicom`'s `pixel_array` property to handle decompression automatically before rescaling [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:72]().

### Redaction "Fill" Strategies
When obscuring pixels, the engine supports two strategies via the `fill` parameter:
*   **`contrast`**: Automatically determines a background color that contrasts with the surrounding area [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:29]().
*   **`background`**: Uses the most common pixel value in a cropped portion of the image (determined by `crop_ratio`) as the fill color [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:31]().

Sources: [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:26-36](), [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:380-395](), [presidio-image-redactor/presidio_image_redactor/dicom_image_pii_verify_engine.py:83-91]()

---

# Page: Presidio Structured

# Presidio Structured

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/samples/python/csv_sample_data/test_structured.csv](docs/samples/python/csv_sample_data/test_structured.csv)
- [docs/samples/python/sample_data/test_structured.json](docs/samples/python/sample_data/test_structured.json)
- [docs/samples/python/sample_data/test_structured_complex.json](docs/samples/python/sample_data/test_structured_complex.json)
- [docs/structured/index.md](docs/structured/index.md)
- [presidio-image-redactor/README.md](presidio-image-redactor/README.md)
- [presidio-structured/README.md](presidio-structured/README.md)
- [presidio-structured/presidio_structured/analysis_builder.py](presidio-structured/presidio_structured/analysis_builder.py)
- [presidio-structured/presidio_structured/data/data_processors.py](presidio-structured/presidio_structured/data/data_processors.py)
- [presidio-structured/presidio_structured/data/data_reader.py](presidio-structured/presidio_structured/data/data_reader.py)
- [presidio-structured/presidio_structured/structured_engine.py](presidio-structured/presidio_structured/structured_engine.py)
- [presidio-structured/tests/conftest.py](presidio-structured/tests/conftest.py)
- [presidio-structured/tests/data/test_data_transformers.py](presidio-structured/tests/data/test_data_transformers.py)
- [presidio-structured/tests/test_analysis_builder.py](presidio-structured/tests/test_analysis_builder.py)
- [presidio-structured/tests/test_data_reader.py](presidio-structured/tests/test_data_reader.py)

</details>



The `presidio-structured` package is a framework designed to identify and protect sensitive data in structured formats, such as Pandas DataFrames and JSON dictionaries [docs/structured/index.md:5-7](). It extends the core capabilities of Presidio by leveraging `presidio-analyzer` to detect PII in columns or keys and `presidio-anonymizer` to apply de-identification techniques to the identified fields [docs/structured/index.md:8-11]().

### Core Architecture

The system operates by mapping structural identifiers (column names in tables or keys in JSON) to PII entity types. This mapping is encapsulated in a `StructuredAnalysis` configuration [presidio-structured/presidio_structured/config.py:1-12](). The `StructuredEngine` orchestrates the flow by using a `DataProcessor` to apply anonymization operators across the dataset based on this mapping [presidio-structured/presidio_structured/structured_engine.py:32-49]().

#### Structured System Flow
The following diagram illustrates how structured data moves from detection to anonymization, bridging the gap between data structures and code entities.

```mermaid
graph TD
    subgraph "Natural Language & Data Space"
        InputData["Pandas DataFrame / JSON"]
        AnalysisResults["PII Entity Types (e.g., 'PERSON', 'EMAIL')"]
    end

    subgraph "Code Entity Space"
        AB["AnalysisBuilder (Abstract)"]
        PAB["PandasAnalysisBuilder"]
        JAB["JsonAnalysisBuilder"]
        SE["StructuredEngine"]
        DP["DataProcessorBase (Abstract)"]
        PDP["PandasDataProcessor"]
        JDP["JsonDataProcessor"]
        SA["StructuredAnalysis (Config)"]
    end

    InputData --> PAB
    InputData --> JAB
    PAB -- "generate_analysis()" --> SA
    JAB -- "generate_analysis()" --> SA
    SA -- "entity_mapping" --> SE
    SE -- "operate()" --> DP
    DP --> PDP
    DP --> JDP
    PDP -- "anonymize" --> OutputData["Anonymized Data"]
    JDP -- "anonymize" --> OutputData
```
Sources: [presidio-structured/presidio_structured/analysis_builder.py:22-165](), [presidio-structured/presidio_structured/structured_engine.py:16-49](), [presidio-structured/presidio_structured/data/data_processors.py:12-132]()

### Key Components

| Component | Class | Responsibility |
| :--- | :--- | :--- |
| **Engine** | `StructuredEngine` | Main entry point for anonymizing structured data. [presidio-structured/presidio_structured/structured_engine.py:16-17]() |
| **Analysis Builder** | `AnalysisBuilder` | Automatically detects PII in data samples to create field-to-entity mappings. [presidio-structured/presidio_structured/analysis_builder.py:22-23]() |
| **Data Processor** | `DataProcessorBase` | Handles the iteration logic for different data formats (Pandas, JSON). [presidio-structured/presidio_structured/data/data_processors.py:12-13]() |
| **Data Readers** | `CsvReader`, `JsonReader` | Helper wrappers for loading files into DataFrames or dictionaries. [presidio-structured/presidio_structured/data/data_reader.py:11-109]() |
| **Configuration** | `StructuredAnalysis` | Stores the mapping of keys/columns to PII entity types. [presidio-structured/presidio_structured/config.py:5-6]() |

Sources: [presidio-structured/presidio_structured/structured_engine.py:16-17](), [presidio-structured/presidio_structured/analysis_builder.py:22-23](), [presidio-structured/presidio_structured/data/data_processors.py:12-13](), [presidio-structured/presidio_structured/data/data_reader.py:11-109](), [presidio-structured/presidio_structured/config.py:5-6]()

### Data Readers and Processing Flow

To ingest raw data files prior to analysis and anonymization, `presidio-structured` provides reader classes (`CsvReader` and `JsonReader`) that standardize file loading [presidio-structured/presidio_structured/data/data_reader.py:11-109](). 

The following diagram bridges raw file ingestion and data sample spaces to the analysis and processing code entities:

```mermaid
graph TD
    subgraph "Natural Language & Data Space"
        RawFiles["Raw CSV / JSON Files"]
        SampleRows["Sample Rows / Dictionaries"]
    end

    subgraph "Code Entity Space"
        CR["CsvReader"]
        JR["JsonReader"]
        PAB["PandasAnalysisBuilder"]
        JAB["JsonAnalysisBuilder"]
        SE["StructuredEngine"]
        PDP["PandasDataProcessor"]
        JDP["JsonDataProcessor"]
    end

    RawFiles --> CR
    RawFiles --> JR
    CR --> SampleRows
    JR --> SampleRows
    SampleRows --> PAB
    SampleRows --> JAB
    PAB --> SE
    JAB --> SE
    SE --> PDP
    SE --> JDP
```
Sources: [presidio-structured/presidio_structured/data/data_reader.py:11-109](), [presidio-structured/presidio_structured/analysis_builder.py:22-165](), [presidio-structured/presidio_structured/structured_engine.py:16-49]()

### Data Processors and Anonymization

The `StructuredEngine` relies on specialized `DataProcessor` implementations to handle format-specific logic. By default, it uses the `PandasDataProcessor` [presidio-structured/presidio_structured/structured_engine.py:25-26]().

*   **PandasDataProcessor**: Iterates through DataFrame rows and applies operators to specific columns [presidio-structured/presidio_structured/data/data_processors.py:104-129]().
*   **JsonDataProcessor**: Supports arbitrary nesting of dictionaries and lists, using dot-notation (e.g., `user.address.city`) to target keys [presidio-structured/presidio_structured/data/data_processors.py:132-192]().

For details on operator application and processor internals, see [StructuredEngine and Data Processors](#5.1).

### Schema Generation

Generating a `StructuredAnalysis` manually can be tedious for large schemas. The `AnalysisBuilder` classes automate this by analyzing a sample of the data using `BatchAnalyzerEngine` [presidio-structured/presidio_structured/analysis_builder.py:47-49]().

The `PandasAnalysisBuilder` provides multiple strategies for deciding which PII entity type represents a column, such as `most_common` (default), `highest_confidence`, or a `mixed` strategy [presidio-structured/presidio_structured/analysis_builder.py:165-188]().

For details on batch processing and strategy configurations, see [AnalysisBuilder and Schema Generation](#5.2).

### Component Interaction Detail
This diagram shows how `StructuredEngine` utilizes the `OperatorsFactory` from the `presidio-anonymizer` package to transform values.

```mermaid
sequenceDiagram
    participant User
    participant SE as StructuredEngine
    participant DP as DataProcessor
    participant OF as OperatorsFactory (Anonymizer)

    User->>SE: anonymize(data, structured_analysis, operators)
    SE->>DP: operate(data, structured_analysis, operators)
    loop For each Key in StructuredAnalysis
        DP->>OF: create_operator_class(operator_name, OperatorType.Anonymize)
        OF-->>DP: Operator Instance
        DP->>DP: _create_operator_callable()
    end
    DP->>DP: _process(data, mapping)
    DP-->>SE: Anonymized Data
    SE-->>User: Return Result
```
Sources: [presidio-structured/presidio_structured/structured_engine.py:32-49](), [presidio-structured/presidio_structured/data/data_processors.py:60-87]()

---
## Child Pages
- [StructuredEngine and Data Processors](#5.1) — Explains `StructuredEngine.anonymize()`, `PandasDataProcessor`, `JsonDataProcessor`, `StructuredAnalysis` configuration, and how field-level operator configs are applied to tabular data.
- [AnalysisBuilder and Schema Generation](#5.2) — Covers the `AnalysisBuilder` abstract class and its concrete implementations for automatically generating `StructuredAnalysis` configurations from sample data, including batch processing patterns.

---

# Page: StructuredEngine and Data Processors

# StructuredEngine and Data Processors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/samples/python/csv_sample_data/test_structured.csv](docs/samples/python/csv_sample_data/test_structured.csv)
- [docs/samples/python/sample_data/test_structured.json](docs/samples/python/sample_data/test_structured.json)
- [docs/samples/python/sample_data/test_structured_complex.json](docs/samples/python/sample_data/test_structured_complex.json)
- [docs/structured/index.md](docs/structured/index.md)
- [presidio-image-redactor/README.md](presidio-image-redactor/README.md)
- [presidio-structured/README.md](presidio-structured/README.md)
- [presidio-structured/presidio_structured/analysis_builder.py](presidio-structured/presidio_structured/analysis_builder.py)
- [presidio-structured/presidio_structured/data/data_processors.py](presidio-structured/presidio_structured/data/data_processors.py)
- [presidio-structured/presidio_structured/data/data_reader.py](presidio-structured/presidio_structured/data/data_reader.py)
- [presidio-structured/presidio_structured/structured_engine.py](presidio-structured/presidio_structured/structured_engine.py)
- [presidio-structured/tests/conftest.py](presidio-structured/tests/conftest.py)
- [presidio-structured/tests/data/test_data_transformers.py](presidio-structured/tests/data/test_data_transformers.py)
- [presidio-structured/tests/test_analysis_builder.py](presidio-structured/tests/test_analysis_builder.py)
- [presidio-structured/tests/test_data_reader.py](presidio-structured/tests/test_data_reader.py)

</details>



The `presidio-structured` package provides a flexible and customizable framework for identifying and protecting sensitive data within structured formats like Pandas DataFrames and semi-structured formats like JSON. It acts as an orchestration layer that leverages `presidio-analyzer` for detection and `presidio-anonymizer` for transformation, specifically designed to handle tabular and hierarchical data structures.

Sources: `[docs/structured/index.md:1-11]`, `[presidio-structured/README.md:1-5]`

## StructuredEngine Orchestration

The `StructuredEngine` is the primary entry point for anonymizing structured data. It coordinates the data flow between a `DataProcessor` and the provided `StructuredAnalysis` configuration.

### Implementation and Initialization
The engine is initialized with a specific `DataProcessorBase` implementation. If none is provided, it defaults to the `PandasDataProcessor`.

*   **File:** `presidio-structured/presidio_structured/structured_engine.py`
*   **Key Function:** `anonymize(data, structured_analysis, operators)` `[presidio-structured/presidio_structured/structured_engine.py:32-49]`
*   **Default Behavior:** If no operators are provided, it injects a "replace" operator as the default strategy. `[presidio-structured/presidio_structured/structured_engine.py:51-68]`

### Data Flow Diagram: Structured Anonymization
This diagram illustrates how the `StructuredEngine` bridges the input data with the anonymization logic.

Title: Structured Anonymization Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        INPUT_DATA["Input Data (DataFrame/Dict)"]
        CONF["StructuredAnalysis (Mapping)"]
        OPS["OperatorConfig (Rules)"]
    end

    subgraph "Code Entity Space (presidio-structured)"
        ENGINE["StructuredEngine.anonymize()"]
        DP["DataProcessorBase._generate_operator_mapping()"]
        PROC["Concrete Processor (Pandas/Json)._process()"]
    end

    subgraph "Code Entity Space (presidio-anonymizer)"
        FACTORY["OperatorsFactory"]
        OP_CLASS["AnonymizeOperator Class"]
    end

    INPUT_DATA --> ENGINE
    CONF --> ENGINE
    OPS --> ENGINE
    ENGINE --> DP
    DP --> FACTORY
    FACTORY --> OP_CLASS
    OP_CLASS --> PROC
    PROC --> OUTPUT["Anonymized Data"]
```
Sources: `[presidio-structured/presidio_structured/structured_engine.py:16-49]`, `[presidio-structured/presidio_structured/data/data_processors.py:12-36]`, `[presidio-structured/presidio_structured/data/data_processors.py:60-87]`

---

## Data Processors

Data Processors are responsible for the actual iteration and transformation of the data. They inherit from `DataProcessorBase` and implement the `_process` method.

### PandasDataProcessor
Used for tabular data stored in `pandas.DataFrame` objects. It iterates through the DataFrame columns identified in the `StructuredAnalysis` and applies operators row-by-row.

*   **Implementation:** `[presidio-structured/presidio_structured/data/data_processors.py:104-129]`
*   **Mechanism:** It iterates over the items in the specified column `data[key].items()` and updates values using `data.at[index, key]`. `[presidio-structured/presidio_structured/data/data_processors.py:123-127]`

### JsonDataProcessor
Used for hierarchical dictionary structures. It supports arbitrary nesting and can handle lists of objects.

*   **Implementation:** `[presidio-structured/presidio_structured/data/data_processors.py:131-192]`
*   **Path Handling:** Uses recursive helpers `_get_nested_value` and `_set_nested_value` to navigate dot-notation paths (e.g., `user.address.city`). `[presidio-structured/presidio_structured/data/data_processors.py:135-185]`
*   **List Support:** The processor handles lists by iterating through items and applying the path logic to each element. `[presidio-structured/presidio_structured/data/data_processors.py:144-151]`, `[presidio-structured/presidio_structured/data/data_processors.py:168-178]`

### Operator Mapping Logic
The base class implements `_generate_operator_mapping`, which transforms the `StructuredAnalysis` (entity types) and `OperatorConfig` (transformation rules) into a dictionary of Python callables.

1.  It looks up the entity type for a specific key/column. `[presidio-structured/presidio_structured/data/data_processors.py:73-75]`
2.  It retrieves the corresponding `OperatorConfig` or falls back to `DEFAULT`. `[presidio-structured/presidio_structured/data/data_processors.py:75-75]`
3.  It uses the `presidio_anonymizer.operators.OperatorsFactory` to instantiate the correct operator class for `OperatorType.Anonymize`. `[presidio-structured/presidio_structured/data/data_processors.py:79-81]`
4.  It returns a callable that invokes the operator's `operate` method via `_create_operator_callable`. `[presidio-structured/presidio_structured/data/data_processors.py:82-87]`

Sources: `[presidio-structured/presidio_structured/data/data_processors.py:60-87]`, `[presidio-structured/presidio_structured/data/data_processors.py:104-129]`, `[presidio-structured/presidio_structured/data/data_processors.py:131-192]`

---

## Data Readers

To facilitate loading structured data from files into Pandas DataFrames or Python dictionaries with consistent encoding and option handling, `presidio-structured` provides reader classes inheriting from `ReaderBase`.

### Reader Classes
*   **`CsvReader`**: Wraps `pandas.read_csv` with support for custom file encodings (e.g., `cp1252`, `utf-8`) and additional pandas keyword arguments. `[presidio-structured/presidio_structured/data/data_reader.py:29-66]`
*   **`JsonReader`**: Wraps `json.load` to load hierarchical JSON data files into Python dictionaries with configurable encoding. `[presidio-structured/presidio_structured/data/data_reader.py:69-110]`

```python
from presidio_structured import CsvReader, JsonReader

# Read CSV into a DataFrame using a specific encoding
csv_reader = CsvReader(encoding="cp1252")
df = csv_reader.read("path/to/people.csv")

# Read JSON into a dictionary
json_reader = JsonReader(encoding="utf-8")
data = json_reader.read("path/to/person.json")
```

Sources: `[presidio-structured/presidio_structured/data/data_reader.py:11-110]`

---

## StructuredAnalysis Configuration

The `StructuredAnalysis` object contains the `entity_mapping`, which defines which PII entity type belongs to which structural key (column name or JSON path).

### Field-Level Operator Application
Operators are applied based on the entity type mapped to the field. If multiple fields share the same entity type (e.g., "Home Phone" and "Work Phone" both mapped to `PHONE_NUMBER`), they will use the same operator configuration unless specified otherwise.

| Component | Role | Code Reference |
| :--- | :--- | :--- |
| **entity_mapping** | Maps key (str) to Entity Type (str) | `[presidio-structured/presidio_structured/config.py:1-15]` |
| **operators** | Maps Entity Type (str) to `OperatorConfig` | `[presidio-structured/presidio_structured/structured_engine.py:36-36]` |
| **Selection Strategy** | Determines the entity type for a column during analysis | `[docs/structured/index.md:113-132]` |

### Tabular Selection Strategies
When using `PandasAnalysisBuilder` to generate a `StructuredAnalysis`, three strategies determine the mapping for a column:
1.  **Most Common (default):** The entity detected most frequently in the column. `[docs/structured/index.md:115-115]`, `[presidio-structured/presidio_structured/analysis_builder.py:175-175]`
2.  **Highest Confidence:** The entity with the highest single confidence score in the column. `[docs/structured/index.md:116-116]`, `[presidio-structured/presidio_structured/analysis_builder.py:175-175]`
3.  **Mixed:** Uses Highest Confidence if it exceeds a `mixed_strategy_threshold`, otherwise defaults to Most Common. `[docs/structured/index.md:117-117]`, `[presidio-structured/presidio_structured/analysis_builder.py:176-176]`

Sources: `[docs/structured/index.md:113-132]`, `[presidio-structured/presidio_structured/analysis_builder.py:165-189]`, `[presidio-structured/presidio_structured/config.py:1-15]`, `[presidio-structured/presidio_structured/structured_engine.py:36-36]`

---

## System Integration Diagram

This diagram shows the relationship between the Structured package entities and the core Presidio components.

Title: Structured Subsystem Class Relationships
```mermaid
classDiagram
    class StructuredEngine {
        +anonymize(data, analysis, operators)
    }
    class DataProcessorBase {
        <<abstract>>
        +operate(data, analysis, operators)
        #_generate_operator_mapping()
    }
    class PandasDataProcessor {
        #_process(dataframe, mapping)
    }
    class JsonDataProcessor {
        #_process(dict, mapping)
    }
    class ReaderBase {
        <<abstract>>
        +read(path, kwargs)
    }
    class CsvReader {
        +read(path, kwargs)
    }
    class JsonReader {
        +read(path, kwargs)
    }
    class StructuredAnalysis {
        +entity_mapping: Dict[str, str]
    }
    class AnalysisBuilder {
        <<abstract>>
        +generate_analysis(data)
    }
    class OperatorsFactory {
        +create_operator_class(name, type)
    }

    StructuredEngine --> DataProcessorBase : uses
    DataProcessorBase <|-- PandasDataProcessor
    DataProcessorBase <|-- JsonDataProcessor
    ReaderBase <|-- CsvReader
    ReaderBase <|-- JsonReader
    StructuredEngine ..> StructuredAnalysis : consumes
    AnalysisBuilder ..> StructuredAnalysis : produces
    DataProcessorBase ..> OperatorsFactory : requests operators via _generate_operator_mapping
```
Sources: `[presidio-structured/presidio_structured/structured_engine.py:16-29]`, `[presidio-structured/presidio_structured/data/data_processors.py:12-104]`, `[presidio-structured/presidio_structured/analysis_builder.py:22-57]`, `[presidio-structured/presidio_structured/data/data_processors.py:72-81]`, `[presidio-structured/presidio_structured/data/data_reader.py:11-110]`

---

# Page: AnalysisBuilder and Schema Generation

# AnalysisBuilder and Schema Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/samples/python/csv_sample_data/test_structured.csv](docs/samples/python/csv_sample_data/test_structured.csv)
- [docs/samples/python/sample_data/test_structured.json](docs/samples/python/sample_data/test_structured.json)
- [docs/samples/python/sample_data/test_structured_complex.json](docs/samples/python/sample_data/test_structured_complex.json)
- [docs/structured/index.md](docs/structured/index.md)
- [presidio-analyzer/presidio_analyzer/batch_analyzer_engine.py](presidio-analyzer/presidio_analyzer/batch_analyzer_engine.py)
- [presidio-analyzer/presidio_analyzer/nlp_engine/nlp_engine.py](presidio-analyzer/presidio_analyzer/nlp_engine/nlp_engine.py)
- [presidio-analyzer/presidio_analyzer/nlp_engine/spacy_nlp_engine.py](presidio-analyzer/presidio_analyzer/nlp_engine/spacy_nlp_engine.py)
- [presidio-analyzer/presidio_analyzer/nlp_engine/stanza_nlp_engine.py](presidio-analyzer/presidio_analyzer/nlp_engine/stanza_nlp_engine.py)
- [presidio-analyzer/presidio_analyzer/nlp_engine/transformers_nlp_engine.py](presidio-analyzer/presidio_analyzer/nlp_engine/transformers_nlp_engine.py)
- [presidio-analyzer/presidio_analyzer/remote_recognizer.py](presidio-analyzer/presidio_analyzer/remote_recognizer.py)
- [presidio-analyzer/tests/test_batch_analyzer_engine.py](presidio-analyzer/tests/test_batch_analyzer_engine.py)
- [presidio-analyzer/tests/test_spacy_nlp_engine.py](presidio-analyzer/tests/test_spacy_nlp_engine.py)
- [presidio-analyzer/tests/test_stanza_nlp_engine.py](presidio-analyzer/tests/test_stanza_nlp_engine.py)
- [presidio-image-redactor/README.md](presidio-image-redactor/README.md)
- [presidio-structured/README.md](presidio-structured/README.md)
- [presidio-structured/presidio_structured/analysis_builder.py](presidio-structured/presidio_structured/analysis_builder.py)
- [presidio-structured/presidio_structured/data/data_processors.py](presidio-structured/presidio_structured/data/data_processors.py)
- [presidio-structured/presidio_structured/structured_engine.py](presidio-structured/presidio_structured/structured_engine.py)
- [presidio-structured/tests/conftest.py](presidio-structured/tests/conftest.py)
- [presidio-structured/tests/data/test_data_transformers.py](presidio-structured/tests/data/test_data_transformers.py)
- [presidio-structured/tests/test_analysis_builder.py](presidio-structured/tests/test_analysis_builder.py)

</details>



The `AnalysisBuilder` is a core component of the `presidio-structured` package designed to automate the discovery of PII entities within structured and semi-structured datasets. It abstracts the complexity of scanning tabular data (e.g., DataFrames) or hierarchical data (e.g., JSON) and produces a `StructuredAnalysis` configuration. This configuration maps specific fields or columns to PII entity types, which can then be used by the `StructuredEngine` for anonymization.

## Purpose and Scope

The primary goal of `AnalysisBuilder` is to eliminate the need for manual mapping of PII entities in large datasets. It uses the `presidio-analyzer` package to sample data and determine the most likely entity type for each field [presidio-structured/presidio_structured/analysis_builder.py:22-23](). It supports:
*   **JSON Data**: Navigating nested dictionaries and lists to identify sensitive keys [presidio-structured/presidio_structured/analysis_builder.py:89-91](). Note that nesting objects in lists is currently not supported for automatic generation in `JsonAnalysisBuilder` [docs/structured/index.md:97-98]().
*   **Tabular Data**: Analyzing Pandas DataFrames using various statistical strategies to decide column-level entity types [presidio-structured/presidio_structured/analysis_builder.py:165-168]().
*   **Batch Processing**: Utilizing `BatchAnalyzerEngine` for efficient multi-processor analysis [presidio-structured/presidio_structured/analysis_builder.py:47-49]().

Sources: `[presidio-structured/presidio_structured/analysis_builder.py:22-91]()`, `[docs/structured/index.md:97-98]()`

## Class Hierarchy and Implementation

The framework is built on an abstract base class with specialized implementations for different data formats.

### AnalysisBuilder (Abstract Base)
Defined in `[presidio-structured/presidio_structured/analysis_builder.py:22-31]()`, this class initializes the `AnalyzerEngine` and `BatchAnalyzerEngine`. It handles shared logic such as score thresholding.

*   **Key Attributes**:
    *   `analyzer`: The underlying `AnalyzerEngine` used for detection [presidio-structured/presidio_structured/analysis_builder.py:42-46]().
    *   `batch_analyzer`: A `BatchAnalyzerEngine` instance for handling collections of data [presidio-structured/presidio_structured/analysis_builder.py:47]().
    *   `n_process`: Number of parallel processes for analysis [presidio-structured/presidio_structured/analysis_builder.py:48]().
    *   `batch_size`: Size of batches for the analyzer [presidio-structured/presidio_structured/analysis_builder.py:49]().

### JsonAnalysisBuilder
Concrete implementation for JSON/Dictionary data [presidio-structured/presidio_structured/analysis_builder.py:89](). It recursively traverses nested structures.
*   **Method**: `generate_analysis(data: Dict, ...)` [presidio-structured/presidio_structured/analysis_builder.py:92-96]().
*   **Logic**: It calls `batch_analyzer.analyze_dict` and maps the results into a flat key notation (e.g., `address.city`) [presidio-structured/presidio_structured/analysis_builder.py:104-109]().

### PandasAnalysisBuilder
Concrete implementation for tabular data stored in Pandas DataFrames [presidio-structured/presidio_structured/analysis_builder.py:165]().
*   **Method**: `generate_analysis(df: DataFrame, n: int, ...)` [presidio-structured/presidio_structured/analysis_builder.py:170-177]().
*   **Sampling**: It allows taking `n` samples from the DataFrame to speed up analysis [presidio-structured/presidio_structured/analysis_builder.py:190-192]().

Sources: `[presidio-structured/presidio_structured/analysis_builder.py:22-192]()`, `[docs/structured/index.md:31-102]()`

---

## Data Flow: From Sample Data to Schema Configuration

The following diagram illustrates how the `AnalysisBuilder` interacts with the `presidio-analyzer` components to generate a mapping.

### Analysis Generation Sequence
```mermaid
sequenceDiagram
    participant User
    participant Builder as "PandasAnalysisBuilder"
    participant Batch as "BatchAnalyzerEngine"
    participant Analyzer as "AnalyzerEngine"

    User->>Builder: "generate_analysis(df, n=100)"
    Builder->>Builder: "Sample n rows from df"
    Builder->>Batch: "analyze_iterator(df_samples)"
    loop "For each cell in sample"
        Batch->>Analyzer: "analyze(text)"
        Analyzer-->>Batch: "List[RecognizerResult]"
    end
    Batch-->>Builder: "Iterator[List[DictAnalyzerResult]]"
    Builder->>Builder: "Apply Selection Strategy (e.g., most_common)"
    Builder-->>User: "StructuredAnalysis (Mapping)"
```
Sources: `[presidio-structured/presidio_structured/analysis_builder.py:104-109]()`, `[presidio-structured/presidio_structured/analysis_builder.py:170-189]()`

---

## Entity Selection Strategies

When analyzing tabular data, different rows in the same column might yield different PII entities. `PandasAnalysisBuilder` provides three strategies to resolve these conflicts [presidio-structured/presidio_structured/analysis_builder.py:168]():

| Strategy | Description | Implementation Reference |
| :--- | :--- | :--- |
| `most_common` | Selects the entity type that appeared most frequently across the sampled rows for that column. | `[presidio-structured/presidio_structured/analysis_builder.py:255-263]()` |
| `highest_confidence` | Selects the entity type with the single highest confidence score found in any row of the column. | `[presidio-structured/presidio_structured/analysis_builder.py:245-253]()` |
| `mixed` | A hybrid approach using a threshold (`mixed_strategy_threshold`) to balance frequency and confidence. | `[presidio-structured/presidio_structured/analysis_builder.py:265-283]()` |

Sources: `[presidio-structured/presidio_structured/analysis_builder.py:168-283]()`, `[presidio-structured/tests/test_analysis_builder.py:35-66]()`, `[docs/structured/index.md:113-132]()`

---

## Natural Language to Code Entity Mapping

This diagram bridges the gap between high-level data formats and the specific code entities responsible for processing them.

### System Entity Map
```mermaid
graph TD
    subgraph "Natural Language / Data Space"
        JSON["JSON_Dict_Object"]
        DF["Pandas_DataFrame"]
        TAB["Tabular_Data"]
    end

    subgraph "presidio-structured Code Space"
        JAB["JsonAnalysisBuilder"]
        PAB["PandasAnalysisBuilder"]
        AB["AnalysisBuilder_Base"]
        SA["StructuredAnalysis_Config"]
        SE["StructuredEngine"]
    end

    subgraph "presidio-analyzer Engine Space"
        BAE["BatchAnalyzerEngine"]
        AE["AnalyzerEngine"]
    end

    JSON --> JAB
    DF --> PAB
    TAB --> PAB
    JAB --> AB
    PAB --> AB
    
    AB --> BAE
    BAE --> AE
    
    JAB --> SA
    PAB --> SA
    SA --> SE
```
Sources: `[presidio-structured/presidio_structured/analysis_builder.py:22-189]()`, `[presidio-structured/tests/test_analysis_builder.py:13-28]()`, `[docs/structured/index.md:31-64]()`

### Detailed Class Integration Map
```mermaid
graph LR
    subgraph "Data Processors and Builders"
        DP["PandasDataProcessor"]
        JP["JsonDataProcessor"]
        PAB2["PandasAnalysisBuilder.generate_analysis"]
        JAB2["JsonAnalysisBuilder.generate_analysis"]
    end

    subgraph "Core Analyzers"
        BAE2["BatchAnalyzerEngine.analyze_dict"]
        AE2["AnalyzerEngine.analyze"]
    end

    PAB2 --> BAE2
    JAB2 --> BAE2
    BAE2 --> AE2
    DP --> PAB2
    JP --> JAB2
```
Sources: `[presidio-structured/presidio_structured/analysis_builder.py:89-110]`, `[presidio-structured/presidio_structured/analysis_builder.py:165-180]`

---

## Batch Processing and Performance

`AnalysisBuilder` is optimized for large-scale structured data through two main parameters:

1.  **`n_process`**: Determines the number of worker processes used by `BatchAnalyzerEngine`. Setting this > 1 enables parallel analysis of rows or dictionary keys [presidio-structured/presidio_structured/analysis_builder.py:29-31]().
2.  **`batch_size`**: Controls how many items are sent to each worker at once, reducing IPC (Inter-Process Communication) overhead [presidio-structured/presidio_structured/analysis_builder.py:30-31]().

Example usage for high-performance analysis:
```python
from presidio_structured import PandasAnalysisBuilder

builder = PandasAnalysisBuilder(n_process=4, batch_size=100)
# Analyzes 500 rows using 4 parallel processes
analysis = builder.generate_analysis(large_df, n=500)
```

Sources: `[presidio-structured/presidio_structured/analysis_builder.py:25-50]()`, `[presidio-structured/tests/test_analysis_builder.py:115-125]()`

---

# Page: Presidio CLI

# Presidio CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [presidio-cli/README.md](presidio-cli/README.md)
- [presidio-cli/presidio_cli/analyzer.py](presidio-cli/presidio_cli/analyzer.py)
- [presidio-cli/presidio_cli/cli.py](presidio-cli/presidio_cli/cli.py)
- [presidio-cli/presidio_cli/config.py](presidio-cli/presidio_cli/config.py)
- [presidio-cli/tests/test_analyzer.py](presidio-cli/tests/test_analyzer.py)
- [presidio-cli/tests/test_cli.py](presidio-cli/tests/test_cli.py)
- [presidio-cli/tests/test_config.py](presidio-cli/tests/test_config.py)

</details>



The Presidio CLI (`presidio-cli`) is a command-line interface tool designed to analyze text files, directories, and standard input for PII (Personally Identifiable Information) entities using the Presidio Analyzer engine [presidio-cli/README.md:8-9](). It integrates PII detection into terminal workflows, CI/CD pipelines, and automated scripts without requiring a full REST API deployment.

As a parent page, this document provides a high-level overview of the CLI architecture, configuration model, and output formatting. For detailed invocation patterns, YAML schemas, and internals, see [CLI Usage and Configuration](#6.1) and [CLI Internals](#6.2).

## Architecture and Design

The CLI acts as a lightweight wrapper around the Python SDK, translating command-line flags and configuration files into parameters consumed by `AnalyzerEngine` [presidio-cli/presidio_cli/config.py:24](). It recursively scans paths using pathspec-based ignore rules, splits files into line-by-line buffers, and evaluates text against configured PII entities and confidence thresholds [presidio-cli/presidio_cli/cli.py:181-199](), [presidio-cli/presidio_cli/config.py:136-138]().

### CLI Component Mapping

The following diagram bridges natural language configuration and execution concepts to their concrete code entities within the `presidio-cli` package.

**CLI Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        ["'presidio' executable"] -- "invokes" --> ["cli.run()"]
        ["'.presidiocli' YAML"] -- "defines" --> ["PresidioCLIConfig"]
        ["Output Format Flag (-f)"] -- "selects" --> ["Format class"]
    end

    subgraph "Code Entity Space"
        ["cli.run()"] --> ["presidio_cli/cli.py"]
        ["PresidioCLIConfig"] --> ["presidio_cli/config.py"]
        ["Format class"] --> ["presidio_cli/cli.py"]
        ["analyze()"] --> ["presidio_cli/analyzer.py"]
    end

    ["cli.run()"] --> ["analyze()"]
    ["PresidioCLIConfig"] -.-> ["cli.run()"]
```
Sources: [presidio-cli/presidio_cli/cli.py:186-187](), [presidio-cli/README.md:59-61](), [presidio-cli/presidio_cli/__init__.py:11-11]()

## Configuration and Execution

Configuration files (typically named `.presidiocli` or passed via `-c` / `-d`) define target languages, entity lists, file ignore patterns, allow-lists, and score thresholds [presidio-cli/README.md:63-74](). The `PresidioCLIConfig` class parses these YAML inputs, validates requested entities against the analyzer's supported types, and handles configuration inheritance (`extends`) [presidio-cli/presidio_cli/config.py:83-154]().

For detailed configuration schemas, validation logic, and runtime threshold overrides, see [CLI Usage and Configuration](#6.1).

Sources: [presidio-cli/README.md:63-94](), [presidio-cli/presidio_cli/config.py:15-33]()

## Output Formatting and Internals

The CLI processes findings through the `Format` class, which supports multiple rendering modes (`standard`, `colored`, `parsable`, `github`, and `auto`) to format `PIIProblem` objects [presidio-cli/presidio_cli/cli.py:16-86](). The `auto` mode intelligently detects GitHub Actions runner environments or terminal color capabilities [presidio-cli/presidio_cli/cli.py:144-149]().

For details on the underlying `cli.py` entry point, `PIIProblem` severity mapping, and output serializers, see [CLI Internals](#6.2).

Sources: [presidio-cli/presidio_cli/cli.py:16-88](), [presidio-cli/presidio_cli/cli.py:126-178]()

## Data Flow Architecture

The end-to-end execution flow involves loading configuration, resolving target files, analyzing text line-by-line, and rendering formatted findings with appropriate exit codes.

**CLI Execution Flow**
```mermaid
sequenceDiagram
    participant User as "User Terminal"
    participant CLI as "cli.py:run()"
    participant Config as "PresidioCLIConfig"
    participant Analyzer as "analyzer.py:_analyze()"
    participant Formatter as "Format Class"

    User->>CLI: presidio [path] -f [format]
    CLI->>Config: Load YAML / .presidiocli
    CLI->>CLI: find_files_recursively()
    loop For each text file
        CLI->>Analyzer: Call analyze(text, entities, language)
        Analyzer-->>CLI: Return Generator[PIIProblem]
        CLI->>Formatter: show_problems()
        Formatter-->>User: Print formatted output
    end
```
Sources: [presidio-cli/presidio_cli/cli.py:181-203](), [presidio-cli/presidio_cli/analyzer.py:68-90](), [presidio-cli/presidio_cli/config.py:18-32]()

---

# Page: CLI Usage and Configuration

# CLI Usage and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [presidio-analyzer/pyproject.toml](presidio-analyzer/pyproject.toml)
- [presidio-analyzer/uv.lock](presidio-analyzer/uv.lock)
- [presidio-anonymizer/pyproject.toml](presidio-anonymizer/pyproject.toml)
- [presidio-anonymizer/uv.lock](presidio-anonymizer/uv.lock)
- [presidio-cli/README.md](presidio-cli/README.md)
- [presidio-cli/presidio_cli/analyzer.py](presidio-cli/presidio_cli/analyzer.py)
- [presidio-cli/presidio_cli/cli.py](presidio-cli/presidio_cli/cli.py)
- [presidio-cli/presidio_cli/config.py](presidio-cli/presidio_cli/config.py)
- [presidio-cli/pyproject.toml](presidio-cli/pyproject.toml)
- [presidio-cli/tests/test_analyzer.py](presidio-cli/tests/test_analyzer.py)
- [presidio-cli/tests/test_cli.py](presidio-cli/tests/test_cli.py)
- [presidio-cli/tests/test_config.py](presidio-cli/tests/test_config.py)
- [presidio-cli/uv.lock](presidio-cli/uv.lock)
- [presidio-image-redactor/pyproject.toml](presidio-image-redactor/pyproject.toml)
- [presidio-image-redactor/uv.lock](presidio-image-redactor/uv.lock)
- [presidio-structured/pyproject.toml](presidio-structured/pyproject.toml)
- [presidio-structured/uv.lock](presidio-structured/uv.lock)
- [presidio/pyproject.toml](presidio/pyproject.toml)

</details>



The purpose of this page is to cover the command-line interface (CLI) invocation patterns, the `PresidioCLIConfig` YAML configuration format, the `PIIProblem` output structure, score thresholding logic, and how the CLI interacts with custom `presidio-analyzer` settings.

## CLI Invocation Patterns

The Presidio CLI is a command-line interface designed to execute PII detection using the `presidio-analyzer` engine without requiring custom Python scripts [presidio-cli/README.md:9-9](). It is invoked via the `presidio` executable, which maps directly to the `run` function in `presidio_cli.cli` [presidio-cli/pyproject.toml:34-34]().

### Basic Invocation Commands

| Pattern | Description | Sources |
| :--- | :--- | :--- |
| `presidio .` | Scans the current directory using the default configuration (`.presidiocli`) | [presidio-cli/README.md:111-112]() |
| `presidio -c my_conf.yaml tests/` | Scans a directory using a specific YAML configuration file | [presidio-cli/README.md:114-115]() |
| `presidio -d "entities: [PERSON]" file.txt` | Passes configuration directly as an inline YAML string parameter | [presidio-cli/README.md:137-143]() |
| `cat file.txt | presidio -` | Reads and analyzes text directly from standard input | [presidio-cli/README.md:200]() |
| `presidio --threshold 0.85 .` | Overrides the detection sensitivity threshold for a single run | [presidio-cli/README.md:126-126]() |

### Data Flow and Execution Architecture

The entry point `run()` processes arguments via `click`, initializes the `PresidioCLIConfig`, recursively discovers files through `find_files_recursively()`, and passes paths and text chunks to the `analyze()` function wrapper [presidio-cli/presidio_cli/cli.py:12-13](), [presidio-cli/presidio_cli/cli.py:181-203]().

**CLI Execution Flow**
```mermaid
graph TD
    A["CLIInvocation(cli.py:run)"] --> B{"SourceType"}
    B -- "Files/Dirs" --> C["find_files_recursively()"]
    B -- "Stdin" --> D["Readsys.stdin"]
    C --> E["PresidioCLIConfig(LoadYAML)"]
    D --> E
    E --> F["analyze() function"]
    F --> G["AnalyzerEngine(presidio-analyzer)"]
    G --> H["PIIProblem List"]
    H --> I["show_problems()"]
    I --> J["Format Class (Output)"]
```
Sources: [presidio-cli/presidio_cli/cli.py:12-13](), [presidio-cli/presidio_cli/cli.py:181-203]().

## PresidioCLIConfig YAML Format

By default, the CLI looks for a `.presidiocli` file in the working directory [presidio-cli/README.md:61-61](). This configuration file controls the analyzer parameters, target language, and exclusion rules.

### Configuration Parameters
- `language`: Expected ISO 639-1 language code for PII detection (default: `en`) [presidio-cli/README.md:65-65]().
- `entities`: List of PII entity types to recognize, mapping to the `entities` argument in `presidio-analyzer` [presidio-cli/README.md:67-67]().
- `ignore`: Multi-line string of glob patterns for files, folders, or directories to exclude [presidio-cli/README.md:69-70]().
- `allow`: List of specific tokens that should be ignored or excluded from PII flagging [presidio-cli/README.md:71-71]().
- `threshold`: Numeric float between `0.0` and `1.0` representing the minimum score required to report a finding [presidio-cli/README.md:73-73]().

### Example Configuration File
```yaml
---
language: en
ignore: |
  .git
  *.cfg
entities:
  - PERSON
  - CREDIT_CARD
  - EMAIL_ADDRESS
allow:
  - "allowed token 1"
threshold: 0.8
```
Sources: [presidio-cli/README.md:79-94]().

## PIIProblem Output Structure

Discovered findings are encapsulated inside the `PIIProblem` data class [presidio-cli/presidio_cli/cli.py:12-12](). The CLI formats these objects using static methods on the `Format` class [presidio-cli/presidio_cli/cli.py:16-17]().

### Output Modes
- `standard`: Human-readable text format with line, column, score, and entity type [presidio-cli/README.md:155-164]().
- `colored`: Standard output format enhanced with ANSI color codes (red for errors, yellow for warnings) [presidio-cli/README.md:178-178]().
- `parsable`: JSON-serialized representation of the underlying `recognizer_result` [presidio-cli/README.md:180-188]().
- `github`: GitHub Actions workflow commands generating annotations (`::warning` or `::error`) [presidio-cli/README.md:166-175]().
- `auto`: Default mode that dynamically selects `github` if running inside a GitHub Actions runner, or `colored` otherwise [presidio-cli/README.md:190-193]().

### Natural Language to Code Entity Mapping

The diagram below illustrates how raw text input flows through the detection pipeline into structured `PIIProblem` code entities and formatting handlers.

**Detection Result Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        T["'Contact David at 555-0123'"]
    end
    
    subgraph "Code Entity Space"
        R["RecognizerResult (presidio-analyzer)"]
        P["PIIProblem (cli.py)"]
        F["Format (cli.py)"]
    end
    
    T -- "analyze()" --> R
    R -- "wraps into" --> P
    P -- "line: 1, col: 8" --> F
    P -- "score: 0.85" --> F
    P -- "type: PERSON" --> F
```
Sources: [presidio-cli/presidio_cli/cli.py:12-87]().

## Score Thresholds and Custom Configs

### Threshold Precedence
The CLI resolves the active `threshold` value following a strict precedence order (from highest to lowest priority) [presidio-cli/README.md:129-129]():
1. Command-line flag: `--threshold <float>` [presidio-cli/README.md:123-126]()
2. In-memory YAML configuration string passed via `-d` [presidio-cli/README.md:131-147]()
3. Custom configuration file specified via `-c <file>` [presidio-cli/README.md:114-115]()
4. Local workspace file `.presidiocli` [presidio-cli/README.md:61-61]()

The `threshold_value` function parses command-line arguments and validates that the threshold is a float bound between `0.0` and `1.0` [presidio-cli/presidio_cli/cli.py:99-111]().

### Custom Analyzer Configuration Hierarchy

To customize underlying spaCy NLP models or recognizers, language models must be installed independently in the environment (e.g., via `python -m spacy download en_core_web_lg`) before executing the CLI [presidio-cli/README.md:51-57]().

**Analyzer Configuration Hierarchy**
```mermaid
graph TD
    subgraph "CLI Layer"
        C1[".presidiocli"]
        C2["--config-file"]
        C3["--threshold flag"]
    end
    subgraph "Analyzer Engine Logic"
        AE["AnalyzerEngine"]
        RR["RecognizerRegistry"]
    end
    C1 -. "Overrides" .-> AE
    C2 -. "Overrides" .-> AE
    C3 -- "Post-load override" --> AE
    AE --> RR
```
Sources: [presidio-cli/README.md:51-129](), [presidio-cli/presidio_cli/cli.py:12-13]().

---

# Page: CLI Internals

# CLI Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/samples/python/example_custom_lambda_anonymizer.py](docs/samples/python/example_custom_lambda_anonymizer.py)
- [presidio-anonymizer/presidio_anonymizer/operators/custom.py](presidio-anonymizer/presidio_anonymizer/operators/custom.py)
- [presidio-anonymizer/presidio_anonymizer/services/app_entities_convertor.py](presidio-anonymizer/presidio_anonymizer/services/app_entities_convertor.py)
- [presidio-anonymizer/tests/operators/test_custom.py](presidio-anonymizer/tests/operators/test_custom.py)
- [presidio-anonymizer/tests/test_app_entities_convertor.py](presidio-anonymizer/tests/test_app_entities_convertor.py)
- [presidio-cli/README.md](presidio-cli/README.md)
- [presidio-cli/presidio_cli/__init__.py](presidio-cli/presidio_cli/__init__.py)
- [presidio-cli/presidio_cli/analyzer.py](presidio-cli/presidio_cli/analyzer.py)
- [presidio-cli/presidio_cli/cli.py](presidio-cli/presidio_cli/cli.py)
- [presidio-cli/presidio_cli/config.py](presidio-cli/presidio_cli/config.py)
- [presidio-cli/tests/test_analyzer.py](presidio-cli/tests/test_analyzer.py)
- [presidio-cli/tests/test_cli.py](presidio-cli/tests/test_cli.py)
- [presidio-cli/tests/test_config.py](presidio-cli/tests/test_config.py)

</details>



This page explains the internal architecture and implementation details of the Presidio command-line interface (`presidio-cli`). It details the `cli.py` entry point, output formatting modes provided by the `Format` class, the text analysis orchestration loop in `analyzer.py`, configuration validation via `PresidioCLIConfigError`, and how the CLI wraps the underlying `presidio-analyzer` Python SDK.

## Purpose and Scope

The `presidio-cli` package serves as a lightweight command-line wrapper around the `presidio-analyzer` package. Its primary responsibility is scanning local files, directories, or standard input streams for PII entities, applying configuration rules (such as thresholds, allow-lists, and path filters), and formatting the findings into actionable reports or CI/CD workflow annotations.

Sources: [presidio-cli/presidio_cli/cli.py:1-203](), [presidio-cli/presidio_cli/config.py:1-155](), [presidio-cli/presidio_cli/analyzer.py:1-111]()

## Architecture and Execution Flow

The CLI execution cycle is driven by the `run()` function, which coordinates argument parsing, file discovery, configuration resolution, and analysis dispatch.

### CLI to SDK Mapping and Architecture

The following diagram illustrates how user-facing commands bridge the natural language and filesystem space to concrete code entities across `presidio-cli` and `presidio-analyzer`.

**CLI to SDK Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        USER_CMD["presidio . -c config.yaml"]
        FS["Filesystem / STDIN"]
    end

    subgraph "CLI Entity Space"
        CLI_RUN["cli.py: run()"]
        CONFIG["config.py: PresidioCLIConfig"]
        FORMAT["cli.py: Format"]
        CLI_ANALYZE["analyzer.py: analyze()"]
        PII_PROB["analyzer.py: PIIProblem"]
    end

    subgraph "Code Entity Space"
        SDK_ENGINE["AnalyzerEngine"]
        SDK_RESULT["RecognizerResult"]
    end

    USER_CMD --> CLI_RUN
    CLI_RUN --> CONFIG
    CLI_RUN --> CLI_ANALYZE
    FS --> CLI_ANALYZE
    CONFIG --> CLI_ANALYZE
    CLI_ANALYZE --> SDK_ENGINE
    SDK_ENGINE --> SDK_RESULT
    SDK_RESULT --> PII_PROB
    PII_PROB --> CLI_ANALYZE
    CLI_ANALYZE --> FORMAT
    FORMAT --> USER_CMD
```
Sources: [presidio-cli/presidio_cli/cli.py:16-88](), [presidio-cli/presidio_cli/cli.py:202-310](), [presidio-cli/presidio_cli/analyzer.py:48-90](), [presidio-cli/presidio_cli/config.py:15-33]()

## The `cli.py` Entry Point and Execution Loop

The entry point for the executable `presidio` command is defined in `presidio_cli/cli.py` [presidio-cli/presidio_cli/cli.py:202-310](). It sets up an argument parser handling options such as configuration files (`-c`), configuration data strings (`-d`), output formats (`-f`), threshold overrides (`--threshold`), and warning filtering (`--no-warnings`).

### File Discovery and Text Filtering
Files and directories passed to the CLI are traversed recursively using `find_files_recursively()`, which filters out binary files and path patterns matching the `ignore` configuration specification:

```mermaid
sequenceDiagram
    participant CLI as cli.py:run()
    participant FS as cli.py:find_files_recursively()
    participant CFG as config.py:PresidioCLIConfig
    participant AL as analyzer.py:analyze()
    participant SDK as presidio_analyzer:AnalyzerEngine

    CLI->>FS: find_files_recursively(items, conf)
    loop For each item/file
        FS->>CFG: is_file_ignored(filepath)
        CFG-->>FS: bool
        FS->>CFG: is_text_file(filepath)
        CFG-->>FS: bool
        FS-->>CLI: yield filepath
    end
    loop For each yielded file
        CLI->>AL: analyze(input, conf, filepath)
        AL->>SDK: analyze(text, entities, language, allow_list)
        SDK-->>AL: List[RecognizerResult]
        AL-->>CLI: Generator[PIIProblem]
    end
```
Sources: [presidio-cli/presidio_cli/cli.py:181-200](), [presidio-cli/presidio_cli/config.py:34-64](), [presidio-cli/presidio_cli/analyzer.py:92-111]()

## Format Class Output Modes

The `Format` class [presidio-cli/presidio_cli/cli.py:16-87]() provides static methods to format `PIIProblem` instances into different text representations depending on the selected output mode.

| Mode | Class Method | Description |
| :--- | :--- | :--- |
| `parsable` | `Format.parsable()` | Serializes the underlying `RecognizerResult` dictionary as JSON [presidio-cli/presidio_cli/cli.py:20-27](). |
| `standard` | `Format.standard()` | Formats findings as plain text with line/column coordinates, score, and entity type [presidio-cli/presidio_cli/cli.py:30-44](). |
| `colored` | `Format.standard_color()` | Enhances standard output with ANSI escape sequences (dim coordinates, red scores for errors where score equals 1.0, yellow for warnings) [presidio-cli/presidio_cli/cli.py:47-64](). |
| `github` | `Format.github()` | Formats findings as GitHub Actions workflow commands (`::warning` or `::error`) with escaped properties and data [presidio-cli/presidio_cli/cli.py:67-86](). |
| `auto` | `show_problems()` logic | Automatically switches to `github` if `GITHUB_ACTIONS` and `GITHUB_WORKFLOW` environment variables are present, or `colored` if `supports_color()` evaluates to true [presidio-cli/presidio_cli/cli.py:114-149](). |

Sources: [presidio-cli/presidio_cli/cli.py:16-87](), [presidio-cli/presidio_cli/cli.py:114-149]()

## The `analyze()` Function and Text Processing

Text analysis is handled by `presidio_cli/analyzer.py` [presidio-cli/presidio_cli/analyzer.py:1-111](). 

* `line_generator()`: Breaks input buffers into individual `Line` objects [presidio-cli/presidio_cli/analyzer.py:28-46]() maintaining line numbers and buffer slices [presidio-cli/presidio_cli/analyzer.py:8-26]().
* `PIIProblem`: Wraps `RecognizerResult` objects, calculating line-relative column positions (`recognizer_result["start"] + 1`), severity levels (`level = "error" if score >= 1.0 else "warning"`), and binding explanation metadata [presidio-cli/presidio_cli/analyzer.py:48-66]().
* `_analyze()`: Iterates over generated lines, calls `AnalyzerEngine.analyze()` with configured language, entities, and allow-lists, and filters results against the score threshold [presidio-cli/presidio_cli/analyzer.py:68-90]().
* `analyze()`: Acts as the main entry point dispatcher, verifying whether input files are ignored or reading from streams/strings [presidio-cli/presidio_cli/analyzer.py:92-111]().

Sources: [presidio-cli/presidio_cli/analyzer.py:1-111]()

## Configuration Handling and `PresidioCLIConfigError`

Configuration management is implemented in `presidio_cli/config.py` via the `PresidioCLIConfig` class [presidio-cli/presidio_cli/config.py:15-155]().

### Configuration Validation and Error Handling
When parsing YAML configuration data or files, syntax errors, non-dictionary structures, invalid thresholds, or unsupported entity types trigger `PresidioCLIConfigError` exceptions [presidio-cli/presidio_cli/config.py:9-12]().

```mermaid
graph TD
    subgraph "Configuration Input"
        YAML_RAW["YAML String / File"]
    end

    subgraph "presidio_cli/config.py"
        INIT["PresidioCLIConfig.__init__()"]
        PARSE["PresidioCLIConfig.parse()"]
        YAML_LOAD["yaml.safe_load()"]
        VALIDATE["PresidioCLIConfig.validate()"]
        EXTEND["PresidioCLIConfig.extend()"]
    end

    subgraph "Exception Boundary"
        CONFIG_ERR["PresidioCLIConfigError"]
    end

    subgraph "presidio-analyzer"
        ANALYZER_ENGINE["AnalyzerEngine"]
    end

    YAML_RAW --> INIT
    INIT --> PARSE
    PARSE --> YAML_LOAD
    YAML_LOAD -.->|Malformed YAML / Not Dict| CONFIG_ERR
    PARSE --> VALIDATE
    VALIDATE --> ANALYZER_ENGINE
    ANALYZER_ENGINE -.->|Unsupported Entity| CONFIG_ERR
    PARSE --> EXTEND
    EXTEND --> VALIDATE
```
Sources: [presidio-cli/presidio_cli/config.py:9-154]()

* **Threshold Validation**: Ensures threshold values parsed from YAML or overrides are valid floats between `0.0` and `1.0`, rejecting booleans and out-of-range numbers [presidio-cli/presidio_cli/config.py:102-118]().
* **Entity Validation**: Validates all requested `entities` against `AnalyzerEngine.get_supported_entities()`, raising `PresidioCLIConfigError` if an unknown entity identifier is provided [presidio-cli/presidio_cli/config.py:147-154]().
* **Extensibility**: Supports configuration inheritance via `extends` pointing to built-in or custom configuration files [presidio-cli/presidio_cli/config.py:123-130](), merging entity lists, ignore patterns, and language settings [presidio-cli/presidio_cli/config.py:65-82]().

Sources: [presidio-cli/presidio_cli/config.py:1-173]()

---

# Page: Deployment and Infrastructure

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

# Page: Docker and Docker Compose

# Docker and Docker Compose

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/presidio-analyzer-transformers/devcontainer.json](.devcontainer/presidio-analyzer-transformers/devcontainer.json)
- [.devcontainer/presidio-analyzer/devcontainer.json](.devcontainer/presidio-analyzer/devcontainer.json)
- [.devcontainer/presidio-anonymizer/devcontainer.json](.devcontainer/presidio-anonymizer/devcontainer.json)
- [.devcontainer/presidio-image-redactor/devcontainer.json](.devcontainer/presidio-image-redactor/devcontainer.json)
- [docker-compose.yml](docker-compose.yml)
- [docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/src/api/Dockerfile](docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/src/api/Dockerfile)
- [docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/src/client_app/Dockerfile](docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/src/client_app/Dockerfile)
- [docs/samples/docker/litellm.md](docs/samples/docker/litellm.md)
- [presidio-analyzer/.dockerignore](presidio-analyzer/.dockerignore)
- [presidio-analyzer/Dockerfile](presidio-analyzer/Dockerfile)
- [presidio-analyzer/Dockerfile.dev](presidio-analyzer/Dockerfile.dev)
- [presidio-analyzer/Dockerfile.stanza](presidio-analyzer/Dockerfile.stanza)
- [presidio-analyzer/Dockerfile.transformers](presidio-analyzer/Dockerfile.transformers)
- [presidio-analyzer/Dockerfile.windows](presidio-analyzer/Dockerfile.windows)
- [presidio-analyzer/install_dependencies.sh](presidio-analyzer/install_dependencies.sh)
- [presidio-anonymizer/.dockerignore](presidio-anonymizer/.dockerignore)
- [presidio-anonymizer/Dockerfile](presidio-anonymizer/Dockerfile)
- [presidio-anonymizer/Dockerfile.dev](presidio-anonymizer/Dockerfile.dev)
- [presidio-anonymizer/Dockerfile.windows](presidio-anonymizer/Dockerfile.windows)
- [presidio-image-redactor/.dockerignore](presidio-image-redactor/.dockerignore)
- [presidio-image-redactor/Dockerfile](presidio-image-redactor/Dockerfile)
- [presidio-image-redactor/Dockerfile.dev](presidio-image-redactor/Dockerfile.dev)

</details>



Presidio is designed with a microservices architecture, utilizing Docker containers to package its core components—Analyzer, Anonymizer, and Image Redactor—into independent, scalable units. This modularity allows users to deploy specific PII protection capabilities as needed, whether as a full pipeline or individual REST services.

## Multi-Service Orchestration

The `docker-compose.yml` file defines a multi-service setup that allows for local development and testing of the entire Presidio stack. It orchestrates the communication between core services and external dependencies like `ollama` for LLM-based detection [docker-compose.yml:1-16]().

### System Topology and Data Flow

The following diagram illustrates how the services defined in `docker-compose.yml` interact and how they map to the underlying code entities.

**Service Orchestration and Entry Points**
```mermaid
graph TD
    subgraph "External Clients"
        "User/App"
    end

    subgraph "Docker Compose Mesh"
        "presidio-analyzer"["presidio-analyzer (Port 5002:5001)"]
        "presidio-anonymizer"["presidio-anonymizer (Port 5001:5001)"]
        "presidio-image-redactor"["presidio-image-redactor (Port 5003:5001)"]
        "ollama"["ollama (Port 11434)"]
    end

    "User/App" -- "POST /analyze" --> "presidio-analyzer"
    "User/App" -- "POST /anonymize" --> "presidio-anonymizer"
    "User/App" -- "POST /redact" --> "presidio-image-redactor"

    "presidio-analyzer" -- "OLLAMA_HOST" --> "ollama"
    
    style "presidio-analyzer" stroke-dasharray: 5 5
    style "presidio-anonymizer" stroke-dasharray: 5 5
```
Sources: [docker-compose.yml:1-75]()

### Configuration in Compose
- **Environment Variables**: Port mapping is standardized to `5001` internally across services, with external host mappings to `5001` (Anonymizer), `5002` (Analyzer), and `5003` (Image Redactor) [docker-compose.yml:25-67]().
- **Health Checks**: The `ollama` service includes a health check `ollama list` to ensure the model backend is ready before dependent services start [docker-compose.yml:10-15]().
- **Dependency Management**: `presidio-analyzer` uses `depends_on` with a `service_healthy` condition to wait for the `ollama` infrastructure [docker-compose.yml:47-49]().

## Service Dockerfiles

Each package contains a `Dockerfile` optimized for its specific runtime requirements. Modern builds utilize `uv` for high-speed dependency resolution and follow a pattern of creating a non-root user named `presidio` (UID 1001) for security [presidio-analyzer/Dockerfile:46-49](), [presidio-anonymizer/Dockerfile:23-26]().

### Base Image and Tooling
The services generally use `python-slim` images to minimize attack surface and image size.
- **Analyzer**: Built on `python:3.12-slim` [presidio-analyzer/Dockerfile:1]().
- **Anonymizer**: Built on `python:3.14-slim` [presidio-anonymizer/Dockerfile:1]().
- **Image Redactor**: Built on `python:3.13.13-slim` and requires additional system dependencies for OCR and image processing, including `tesseract-ocr`, `ffmpeg`, and `libsm6` [presidio-image-redactor/Dockerfile:1-26]().

### Variants and Specialized Builds

Presidio provides several Dockerfile variants to support different NLP engines and operating systems.

| Variant | File | Purpose | Key Feature |
| :--- | :--- | :--- | :--- |
| **Standard** | `Dockerfile` | Default production build. | Uses `uv sync` and installs models via `install_nlp_models.py` [presidio-analyzer/Dockerfile:34-42](). |
| **Transformers** | `Dockerfile.transformers` | High-accuracy NER. | Installs `transformers` extras and downloads HF models [presidio-analyzer/Dockerfile.transformers:25-32](). |
| **Stanza** | `Dockerfile.stanza` | Multilingual NER. | Configures `STANZA_RESOURCES_DIR` for non-root access [presidio-analyzer/Dockerfile.stanza:35-39](). |
| **Windows** | `Dockerfile.windows` | Windows Server Core. | Installs VC++ Redistributable and uses `waitress-serve` [presidio-analyzer/Dockerfile.windows:15-45](). |
| **Dev** | `Dockerfile.dev` | Development/CI. | Includes `build-essential` for compiling extensions [presidio-analyzer/Dockerfile.dev:17-18](). |

Sources: [presidio-analyzer/Dockerfile.transformers:1-44](), [presidio-analyzer/Dockerfile.stanza:1-51](), [presidio-analyzer/Dockerfile.windows:1-45]()

### Model Installation Logic
The Analyzer and Image Redactor Dockerfiles utilize `install_nlp_models.py` during the build phase. This script parses configuration files (e.g., `default.yaml` or `transformers.yaml`) to pre-download necessary models into the image layer [presidio-analyzer/Dockerfile:37-42](), [presidio-analyzer/Dockerfile.transformers:27-32]().

## Implementation Details

### Health Check Patterns
Standardized health checks are implemented across all service variants to support container orchestration.

- **Linux (Curl)**: `curl -f http://localhost:${PORT}/health || exit 1` [presidio-analyzer/Dockerfile:52-53]().
- **Windows (PowerShell)**: `Invoke-WebRequest -Uri http://localhost:$env:PORT/health` [presidio-analyzer/Dockerfile.windows:43-44]().
- **Ollama**: `ollama list` [docker-compose.yml:11]().

### Code-to-Container Mapping

The following diagram bridges the "Natural Language Space" (the Docker concepts) to the "Code Entity Space" (the Python scripts and configuration files used during the build).

**Docker Build and Runtime Entity Mapping**
```mermaid
graph LR
    subgraph "Build Phase"
        "Dockerfile" -- "RUN" --> "install_nlp_models.py"
        "install_nlp_models.py" -- "reads" --> "NLP_CONF_FILE"
        "NLP_CONF_FILE" -- "specifies" --> "Models (e.g. en_core_web_lg)"
    end

    subgraph "Runtime Phase"
        "entrypoint.sh" -- "exec" --> "app.py"
        "app.py" -- "initializes" --> "AnalyzerEngine"
        "AnalyzerEngine" -- "uses" --> "RECOGNIZER_REGISTRY_CONF_FILE"
    end

    "Dockerfile" -- "ENV" --> "ANALYZER_CONF_FILE"
    "Dockerfile" -- "ENV" --> "NLP_CONF_FILE"
    "Dockerfile" -- "ENV" --> "RECOGNIZER_REGISTRY_CONF_FILE"
```
Sources: [presidio-analyzer/Dockerfile:10-12](), [presidio-analyzer/Dockerfile:54](), [presidio-analyzer/Dockerfile:40-42](), [presidio-analyzer/Dockerfile.transformers:3-5]()

## Devcontainer Configurations

To streamline the developer experience, Presidio includes `.devcontainer` configurations. These environments are pre-configured with the necessary system libraries and Python tooling.

- **Analyzer**: Uses `Dockerfile.dev` to include `build-essential` [presidio-analyzer/Dockerfile.dev:1-20]().
- **Image Redactor**: Automatically installs `tesseract-ocr` and `ffmpeg` binaries so the environment is ready for testing `ImageRedactorEngine` immediately [presidio-image-redactor/Dockerfile.dev:8-14]().
- **Anonymizer**: Basic Python environment with `poetry` for dependency management [presidio-anonymizer/Dockerfile.dev:1-7]().

Sources: [presidio-analyzer/Dockerfile.dev:1-20](), [presidio-image-redactor/Dockerfile.dev:1-16](), [presidio-anonymizer/Dockerfile.dev:1-7]()

---

# Page: Kubernetes and Cloud Deployments

# Kubernetes and Cloud Deployments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/build_release.md](docs/build_release.md)
- [docs/getting_started/getting_started_images.md](docs/getting_started/getting_started_images.md)
- [docs/getting_started/getting_started_text.md](docs/getting_started/getting_started_text.md)
- [docs/samples/deployments/app-service/index.md](docs/samples/deployments/app-service/index.md)
- [docs/samples/deployments/app-service/presidio-app-service.json](docs/samples/deployments/app-service/presidio-app-service.json)
- [docs/samples/deployments/app-service/presidio-services.json](docs/samples/deployments/app-service/presidio-services.json)
- [docs/samples/deployments/app-service/values.json](docs/samples/deployments/app-service/values.json)
- [docs/samples/deployments/data-factory/index.md](docs/samples/deployments/data-factory/index.md)
- [docs/samples/deployments/data-factory/presidio-data-factory-template-gallery-http.md](docs/samples/deployments/data-factory/presidio-data-factory-template-gallery-http.md)
- [docs/samples/deployments/data-factory/presidio-data-factory.md](docs/samples/deployments/data-factory/presidio-data-factory.md)
- [docs/samples/deployments/index.md](docs/samples/deployments/index.md)
- [docs/samples/deployments/k8s/charts/presidio/values.yaml](docs/samples/deployments/k8s/charts/presidio/values.yaml)
- [docs/samples/deployments/k8s/deployment/deploy-presidio.sh](docs/samples/deployments/k8s/deployment/deploy-presidio.sh)
- [docs/samples/deployments/k8s/index.md](docs/samples/deployments/k8s/index.md)
- [docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/docs/sample_for_presidio_pr/anonymization_toolkit_sample.md](docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/docs/sample_for_presidio_pr/anonymization_toolkit_sample.md)
- [docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/index.md](docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/index.md)
- [docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/src/client_app/requirements.txt](docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/src/client_app/requirements.txt)
- [docs/samples/deployments/spark/index.md](docs/samples/deployments/spark/index.md)
- [e2e-tests/pytest.ini](e2e-tests/pytest.ini)
- [e2e-tests/requirements.txt](e2e-tests/requirements.txt)
- [presidio-analyzer/deploytoazure.json](presidio-analyzer/deploytoazure.json)
- [presidio-anonymizer/deploytoazure.json](presidio-anonymizer/deploytoazure.json)

</details>



This page documents production deployment configurations for Presidio across Kubernetes, Azure App Service, Azure Data Factory, Apache Spark, and cloud middleware integrations.

---

## 1. Kubernetes Orchestration

Presidio packages (`presidio-analyzer`, `presidio-anonymizer`, and `presidio-image-redactor`) deploy as stateless microservices on Kubernetes clusters. Orchestration is managed via a dedicated Helm chart located in `docs/samples/deployments/k8s/charts/presidio` [docs/samples/deployments/k8s/index.md:37-66]().

### Helm Configuration and Resource Management
The default Helm values configure CPU and memory requests/limits. Because `presidio-analyzer` executes deep learning models (such as spaCy, Stanza, or Hugging Face transformers), it demands higher resource allocations than `presidio-anonymizer`. Local emulation is supported via KIND (Kubernetes IN Docker) [docs/samples/deployments/k8s/index.md:10-22]().

| Service | Helm Chart Target | Internal Port | Default Image Registry |
| :--- | :--- | :--- | :--- |
| `presidio-analyzer` | Kubernetes Service | `8080` | `ghcr.io/data-privacy-stack/presidio-analyzer` |
| `presidio-anonymizer` | Kubernetes Service | `8080` | `ghcr.io/data-privacy-stack/presidio-anonymizer` |
| `presidio-image-redactor` | Kubernetes Service | `8080` | `ghcr.io/data-privacy-stack/presidio-image-redactor` |

### Kubernetes Service Topology Diagram
This diagram maps external ingress traffic to internal Kubernetes services and their corresponding container execution contexts.

Title: Kubernetes Service Topology
```mermaid
graph TD
    subgraph "Kubernetes_Cluster"
        ingress["IngressController"] -->|"HTTP /analyzer"| svc_analyzer["Service presidio-analyzer"]
        ingress -->|"HTTP /anonymizer"| svc_anonymizer["Service presidio-anonymizer"]
        ingress -->|"HTTP /image"| svc_image["Service presidio-image-redactor"]

        subgraph "Analyzer_Pods"
            svc_analyzer -->|"Port 8080"| pod_analyzer["Container presidio-analyzer"]
        end

        subgraph "Anonymizer_Pods"
            svc_anonymizer -->|"Port 8080"| pod_anonymizer["Container presidio-anonymizer"]
        end

        subgraph "Image_Redactor_Pods"
            svc_image -->|"Port 8080"| pod_image["Container presidio-image-redactor"]
        end
    end
```

**Sources:**
- [docs/samples/deployments/k8s/index.md:1-84]()
- [docs/samples/deployments/k8s/charts/presidio/values.yaml:1-50]()

---

## 2. Azure App Service Deployments

Infrastructure-as-Code (IaC) ARM templates provision Presidio containers on Azure App Service for Linux [docs/samples/deployments/app-service/index.md:1-4](). 

### ARM Template Hierarchy
1. **`presidio-services.json`**: Master template defining resource groups, App Service Plans, and Web Apps for all three services. Supports `singleAppServicePlan` toggling [docs/samples/deployments/app-service/presidio-services.json:57-63]().
2. **Wrapper Templates**: `presidio-analyzer/deploytoazure.json` and `presidio-anonymizer/deploytoazure.json` invoke the master template with parameters filtering for single-service deployments [presidio-analyzer/deploytoazure.json:44-75](), [presidio-anonymizer/deploytoazure.json:44-75]().

### Configuration Parameters
- **SKU Allocation**: Defaults to `P2V2` for `presidio-analyzer` and `P1V2` for `presidio-anonymizer` [docs/samples/deployments/app-service/presidio-services.json:72-87]().
- **Network Security**: Configures `ipRestriction` rules to limit inbound API exposure [docs/samples/deployments/app-service/presidio-services.json:145-151]().
- **Container Registry**: Pulls official builds from GitHub Container Registry (`ghcr.io`) or private registries via `dockerRegistryUrl`, `dockerRegistryUser`, and `dockerRegistryPassword` [docs/samples/deployments/app-service/presidio-services.json:103-144]().

**Sources:**
- [docs/samples/deployments/app-service/presidio-services.json:1-162]()
- [docs/samples/deployments/app-service/index.md:1-93]()
- [presidio-analyzer/deploytoazure.json:1-76]()
- [presidio-anonymizer/deploytoazure.json:1-76]()

---

## 3. Azure Data Factory (ADF) Pipelines

Azure Data Factory integrates Presidio for batch ETL/ELT data anonymization across large enterprise stores [docs/samples/deployments/data-factory/presidio-data-factory.md:1-6]().

### Integration Patterns
1. **HTTP/REST Web Activity Pattern**: ADF pipeline activities (`PresidioAnalyze`, `PresidioAnonymize`) iterate over JSON objects using a `For-Each` loop, querying App Service endpoints [docs/samples/deployments/data-factory/presidio-data-factory.md:42-53]().
2. **Databricks Spark Pattern**: For high-throughput datasets, ADF orchestrates a Databricks cluster running Python notebooks with `presidio-analyzer` and `presidio-anonymizer` embedded as distributed PySpark packages [docs/samples/deployments/spark/index.md:1-49]().

**Sources:**
- [docs/samples/deployments/data-factory/presidio-data-factory.md:1-95]()
- [docs/samples/deployments/spark/index.md:1-161]()

---

## 4. OpenAI Anonymization and Deanonymization Best Practices

The OpenAI deployment sample establishes a middleware architecture where text undergoes analysis, pseudonymization, and token replacement before reaching external LLM APIs, then reverses the transformation on model output.

### Reversible Pseudonymization Workflow
Session-level consistency is maintained by assigning deterministic token identifiers (e.g., `<PERSON_0>`) to matching PII entities via `OperatorConfig` [docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/index.md:101-109]().

### Middleware Data Flow and Code Entity Mapping
This diagram links the runtime execution steps to Python classes and methods within the engine modules.

Title: OpenAI Middleware Pipeline Data Flow
```mermaid
sequenceDiagram
    participant Client as "ClientApp"
    participant MW as "MiddlewareOrchestrator"
    participant AE as "AnalyzerEngine.analyze()"
    participant ANE as "AnonymizerEngine.anonymize()"
    participant LLM as "OpenAIClient"
    participant DAE as "DeanonymizeEngine.deanonymize()"

    Client->>MW: "Send prompt containing PII"
    MW->>AE: analyze(text, language="en")
    AE-->>MW: List[RecognizerResult]
    MW->>ANE: anonymize(text, analyzer_results, operators)
    Note over ANE: Transforms PII into consistent placeholders
    ANE-->>MW: EngineResult (anonymized_text)
    MW->>LLM: ChatCompletion.create(anonymized_text)
    LLM-->>MW: Completion response with placeholders
    MW->>DAE: deanonymize(text, text_metadata, operators)
    Note over DAE: Restores original PII entities
    DAE-->>MW: Restored text
    MW-->>Client: Final response
```

### Implementation Details
- **Broadcast Execution**: In Spark environments, `AnalyzerEngine` and `AnonymizerEngine` instances are broadcasted across cluster nodes via `sc.broadcast()` [docs/samples/deployments/spark/index.md:18-20]().
- **Pandas UDF Integration**: The function `anonymize_text` wraps engine calls inside a `pandas_udf` to parallelize data frame transformations [docs/samples/deployments/spark/index.md:23-42]().
- **State Management**: Session dictionaries track `entity_mappings` across conversational turns [docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/index.md:168-176]().

**Sources:**
- [docs/samples/deployments/spark/index.md:1-49]()
- [docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/index.md:1-176]()

---

# Page: Spark, Fabric, and Telemetry

# Spark, Fabric, and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/samples/deployments/data-factory/index.md](docs/samples/deployments/data-factory/index.md)
- [docs/samples/deployments/data-factory/presidio-data-factory-template-gallery-http.md](docs/samples/deployments/data-factory/presidio-data-factory-template-gallery-http.md)
- [docs/samples/deployments/data-factory/presidio-data-factory.md](docs/samples/deployments/data-factory/presidio-data-factory.md)
- [docs/samples/deployments/index.md](docs/samples/deployments/index.md)
- [docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/src/api/requirements.txt](docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/src/api/requirements.txt)
- [docs/samples/deployments/redacting-telemetry/app/Dockerfile](docs/samples/deployments/redacting-telemetry/app/Dockerfile)
- [docs/samples/deployments/redacting-telemetry/app/main.py](docs/samples/deployments/redacting-telemetry/app/main.py)
- [docs/samples/deployments/redacting-telemetry/app/presidio_client.py](docs/samples/deployments/redacting-telemetry/app/presidio_client.py)
- [docs/samples/deployments/redacting-telemetry/app/requirements.txt](docs/samples/deployments/redacting-telemetry/app/requirements.txt)
- [docs/samples/deployments/redacting-telemetry/grafana/provisioning/dashboards/dashboards.yml](docs/samples/deployments/redacting-telemetry/grafana/provisioning/dashboards/dashboards.yml)
- [docs/samples/deployments/redacting-telemetry/grafana/provisioning/dashboards/pii-dashboard.json](docs/samples/deployments/redacting-telemetry/grafana/provisioning/dashboards/pii-dashboard.json)
- [docs/samples/deployments/redacting-telemetry/grafana/provisioning/datasources/datasources.yml](docs/samples/deployments/redacting-telemetry/grafana/provisioning/datasources/datasources.yml)
- [docs/samples/deployments/redacting-telemetry/otel-collector-config.yaml](docs/samples/deployments/redacting-telemetry/otel-collector-config.yaml)
- [docs/samples/deployments/redacting-telemetry/tempo-config.yaml](docs/samples/deployments/redacting-telemetry/tempo-config.yaml)
- [docs/samples/deployments/spark/index.md](docs/samples/deployments/spark/index.md)
- [docs/samples/fabric/artifacts/presidio_and_spark.ipynb](docs/samples/fabric/artifacts/presidio_and_spark.ipynb)
- [docs/samples/fabric/data/fabric_sample_data.csv](docs/samples/fabric/data/fabric_sample_data.csv)
- [docs/samples/fabric/env_setup.md](docs/samples/fabric/env_setup.md)
- [docs/samples/fabric/images/anon_results.png](docs/samples/fabric/images/anon_results.png)
- [docs/samples/fabric/images/custom_env_1.png](docs/samples/fabric/images/custom_env_1.png)
- [docs/samples/fabric/images/custom_env_2.png](docs/samples/fabric/images/custom_env_2.png)
- [docs/samples/fabric/images/custom_env_4.png](docs/samples/fabric/images/custom_env_4.png)
- [docs/samples/fabric/images/delta_table.png](docs/samples/fabric/images/delta_table.png)
- [docs/samples/fabric/images/env_to_notebook.png](docs/samples/fabric/images/env_to_notebook.png)
- [docs/samples/fabric/images/large_model.png](docs/samples/fabric/images/large_model.png)
- [docs/samples/fabric/images/pii_summary.png](docs/samples/fabric/images/pii_summary.png)

</details>



This page details the deployment and integration patterns for running Presidio in distributed data processing environments and observability pipelines. It covers the orchestration of `presidio-analyzer` and `presidio-anonymizer` within Apache Spark (including Azure Databricks), Microsoft Fabric, and OpenTelemetry-based telemetry redaction workflows.

---

## Presidio on Apache Spark

Presidio integrates with Apache Spark by utilizing **Pandas User Defined Functions (UDFs)** to distribute PII detection and redaction across cluster nodes. This approach allows for parallel processing of large datasets stored in formats like Parquet, Delta, or CSV [docs/samples/deployments/spark/index.md:9-11]().

### Distributed Execution Flow

The integration relies on broadcasting the `AnalyzerEngine` and `AnonymizerEngine` instances to all worker nodes to avoid the overhead of re-initializing models for every row.

1. **Engine Initialization**: Engines are created on the driver node [docs/samples/deployments/spark/index.md:15-16]().
2. **Broadcasting**: The Spark context (`sc`) broadcasts the engine objects to workers [docs/samples/deployments/spark/index.md:19-20]().
3. **Pandas UDF**: A function decorated with `pandas_udf` wraps the logic, calling `analyzer.analyze()` and `anonymizer.anonymize()` on a `pd.Series` [docs/samples/deployments/spark/index.md:23-42]().
4. **Transformation**: The UDF is applied to a specific DataFrame column using `.withColumn()` [docs/samples/deployments/spark/index.md:45-47]().

### Spark Implementation Diagram

The following diagram bridges natural language concepts with code entities by illustrating the relationship between the Spark Driver, Worker nodes, and the Presidio engine entities.

**Spark Distributed Redaction Architecture**
```mermaid
graph TD
    subgraph "SparkDriverNode"
        [AnalyzerEngine] --> [Broadcast_Analyzer]
        [AnonymizerEngine] --> [Broadcast_Anonymizer]
    end

    subgraph "SparkWorkerNode_N"
        [Broadcast_Analyzer] -- "Value Access" --> [anonymize_text]
        [Broadcast_Anonymizer] -- "Value Access" --> [anonymize_text]
        [anonymize_text] --> [pandas_udf]
        [pandas_udf] -- "calls" --> [AnalyzerEngine.analyze]
        [pandas_udf] -- "calls" --> [AnonymizerEngine.anonymize]
    end

    [input_df] -- "Partitioned" --> [SparkWorkerNode_N]
    [pandas_udf] -- "Column Result" --> [anonymized_df]
```
Sources: [docs/samples/deployments/spark/index.md:13-49]()

### Cluster Configuration and Startup

To run Presidio on Spark clusters (such as Azure Databricks), dependencies must be installed during cluster initialization.

* **startup.sh**: An init script is used to install `presidio-analyzer`, `presidio-anonymizer`, and the required NLP models (e.g., `en_core_web_lg`) on all nodes [docs/samples/deployments/spark/index.md:113-117]().
* **Environment Variables**: Clusters require specific variables like `STORAGE_ACCOUNT_NAME`, `STORAGE_CONTAINER_NAME`, and `STORAGE_MOUNT_NAME` to facilitate data access [docs/samples/deployments/spark/index.md:130-135]().

### Azure Data Factory (ADF) Orchestration
Presidio can be integrated into ADF pipelines via two main options:
1. **HTTP REST Endpoint**: Calling Presidio hosted on Azure App Service or Kubernetes [docs/samples/deployments/data-factory/presidio-data-factory.md:16-18](). This is suitable for smaller sets (up to 5000 files, ~200KB each) [docs/samples/deployments/data-factory/presidio-data-factory-template-gallery-http.md:5-7]().
2. **Azure Databricks**: Running Presidio as a native Python package in PySpark for large-scale datasets [docs/samples/deployments/data-factory/presidio-data-factory.md:55-57]().

Sources: [docs/samples/deployments/spark/index.md:107-135](), [docs/samples/deployments/data-factory/presidio-data-factory.md:1-57](), [docs/samples/deployments/data-factory/presidio-data-factory-template-gallery-http.md:1-7]()

---

## Microsoft Fabric Integration

Microsoft Fabric integration focuses on creating custom environments to manage the heavy dependencies of Presidio, particularly large spaCy models like `en_core_web_lg`.

### Environment Setup

Fabric environments manage Python libraries and Spark pool configurations [docs/samples/fabric/env_setup.md:8-12]().

1. **Public Libraries**: Essential packages include `presidio-analyzer`, `presidio-anonymizer`, and `spacy` [docs/samples/fabric/env_setup.md:19-22]().
2. **Version Compatibility**: To avoid conflicts with Fabric utilities like `mssparkutils`, specific versions are recommended: `presidio-analyzer==2.2.357`, `presidio-anonymizer==2.2.357`, and `spacy==3.8.4` [docs/samples/fabric/env_setup.md:24-29]().
3. **Large Model Handling**: Models exceeding 300MB (like `en_core_web_lg`) cannot be added via the standard UI. They are uploaded as `.whl` files to a **Lakehouse** and installed within the notebook session using `%pip install` [docs/samples/fabric/env_setup.md:37-42](), [docs/samples/fabric/env_setup.md:60-63]().

### Notebook Workflow

In a Fabric notebook, the user selects the custom environment and an attached Spark pool [docs/samples/fabric/env_setup.md:54-58](). The logic follows the standard Spark UDF pattern to process data residing in the Lakehouse, typically reading from and writing to Delta tables or CSV files [docs/samples/fabric/env_setup.md:5-6]().

Sources: [docs/samples/fabric/env_setup.md:1-63]()

---

## Telemetry Redaction

The telemetry redaction sample demonstrates a **client-side PII masking** pattern where sensitive data is intercepted and redacted via `presidio_client.py` before being exported to observability backends like Grafana, Loki, or Tempo.

### Telemetry Data Flow

The system uses a pattern where an application calls Presidio services via HTTP REST endpoints before dispatching logs or traces to an OpenTelemetry Collector.

**Telemetry Redaction Pipeline**
```mermaid
graph LR
    subgraph "ApplicationSpace"
        [main.py] -- "logs string" --> [presidio_client.py]
        [presidio_client.py] -- "POST /analyze" --> [analyze_text]
        [presidio_client.py] -- "POST /anonymize" --> [anonymize_text]
        [presidio_client.py] -- "Masked String" --> [FastAPI]
    end

    subgraph "ObservabilitySpace"
        [FastAPI] -- "OTLP/gRPC" --> [otel_collector]
        [otel_collector] -- "logs" --> [loki]
        [otel_collector] -- "traces" --> [tempo]
        [loki] --> [Grafana_Dashboard]
        [tempo] --> [Grafana_Dashboard]
    end
```
Sources: [docs/samples/deployments/redacting-telemetry/app/requirements.txt:4-6](), [docs/samples/deployments/redacting-telemetry/grafana/provisioning/datasources/datasources.yml:3-28](), [docs/samples/deployments/redacting-telemetry/app/presidio_client.py:15-71]()

### Implementation Details

* **Service Stack**: The observability backend is provisioned with Loki for logs and Tempo for traces [docs/samples/deployments/redacting-telemetry/grafana/provisioning/datasources/datasources.yml:3-19]().
* **Application Setup**: The application is built using `FastAPI` and `uvicorn`, requiring `opentelemetry-api` and `opentelemetry-sdk` to generate telemetry data [docs/samples/deployments/redacting-telemetry/app/requirements.txt:1-6]().
* **Containerization**: The application is deployed via a `Dockerfile` based on `python:3.11-slim`, copying `main.py` and `presidio_client.py` for execution [docs/samples/deployments/redacting-telemetry/app/Dockerfile:1-10]().

Sources: [docs/samples/deployments/redacting-telemetry/app/requirements.txt:1-6](), [docs/samples/deployments/redacting-telemetry/app/Dockerfile:1-10](), [docs/samples/deployments/redacting-telemetry/grafana/provisioning/datasources/datasources.yml:1-28](), [docs/samples/deployments/redacting-telemetry/app/presidio_client.py:1-71]()

---

# Page: CI/CD, Testing, and Security

# CI/CD, Testing, and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/defender-for-devops.yml](.github/workflows/defender-for-devops.yml)
- [.github/workflows/label-external.yml](.github/workflows/label-external.yml)
- [.github/workflows/release-docs.yml](.github/workflows/release-docs.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [docs/presidio_V2.md](docs/presidio_V2.md)
- [docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/.devcontainer/post-create.sh](docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/.devcontainer/post-create.sh)
- [docs/samples/docker/index.md](docs/samples/docker/index.md)
- [docs/tutorial/01_deny_list.md](docs/tutorial/01_deny_list.md)
- [docs/tutorial/13_allow_list.md](docs/tutorial/13_allow_list.md)

</details>



This page provides a high-level overview of the automated quality assurance and security infrastructure for the Presidio project. The pipeline is designed to ensure that every change to the PII detection and anonymization engines meets strict accuracy, security, and compatibility standards across multiple Python versions and deployment environments.

---

## Automated Workflows

Presidio utilizes GitHub Actions to orchestrate its CI/CD processes. The pipeline is divided into continuous integration (triggered on PRs and pushes to `main`) and formal release workflows.

### Continuous Integration (CI)
The CI pipeline focuses on rapid feedback for developers. It executes linting using `ruff` [.github/workflows/ci.yml:21-40](), performs dependency reviews for security vulnerabilities in pull requests [.github/workflows/ci.yml:41-60](), and runs a comprehensive test matrix. This matrix ensures compatibility across Python versions 3.10 through 3.14 for all core packages: `presidio-analyzer`, `presidio-anonymizer`, `presidio-image-redactor`, `presidio-cli`, and `presidio-structured` [.github/workflows/ci.yml:61-91](). The CI environment uses `uv` for high-performance dependency management and caching [.github/workflows/ci.yml:113-130]().

### Release Process
The release workflow is a managed process that handles artifact distribution. It uses **Trusted Publishing** to securely upload wheels and source distributions to PyPI [.github/workflows/release.yml:70-115](). Simultaneously, it builds multi-platform Docker images (supporting `linux/amd64` and `linux/arm64`) for the main services, generating Software Bill of Materials (SBOM) and provenance attestations for every container [.github/workflows/release.yml:116-171]().

For details, see [CI/CD Workflows](#8.1).

---

## Testing Strategy

Presidio maintains a rigorous testing strategy to prevent regressions in PII detection accuracy and transformation logic. The project enforces a **90% code coverage threshold** [.github/workflows/ci.yml:93]().

### Test Levels
*   **Unit Tests**: Located within each package directory (e.g., `presidio-analyzer/tests`), focusing on individual recognizers and operators.
*   **Integration Tests**: Validate the interaction between components, such as the `AnalyzerEngine` communicating with the `RecognizerRegistry`.
*   **End-to-End (E2E) Tests**: Validates the entire stack, often running against live Docker containers to ensure REST API endpoints and multi-service flows work as expected.

### PII Accuracy Validation
Because Presidio deals with sensitive data, testing includes specialized validation for every recognizer. For example, the `presidio-image-redactor` tests include system-level dependencies like `tesseract-ocr` to validate OCR-based detection [.github/workflows/ci.yml:131-136]().

For details, see [Testing Strategy](#8.2).

---

## Security and Code Quality

Security is a primary pillar of the Presidio development lifecycle. The project integrates several automated scanning tools to detect vulnerabilities in code, dependencies, and infrastructure templates.

### Security Scanning Pipeline

**Security Scanning Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["PythonSourceCode"]
        B["IaCTemplates"]
        C["PackageManifests"]
    end

    subgraph "CodeEntitySpace"
        D["CodeQLAdvanced"]
        E["CheckovIaC"]
        F["TrivyVulnerability"]
        G["DependencyReviewAction"]
    end

    subgraph "QualityGates"
        H["UploadSarifAction"]
        I["GitHubActionsPRChecks"]
    end

    A --> D
    B --> E
    C --> G
    A & B & C --> F
    D & E & F --> H
    H & G --> I
```
Sources: [.github/workflows/defender-for-devops.yml:47-60](), [.github/workflows/codeql-analysis.yml:67-101](), [.github/workflows/ci.yml:41-60]()

### Tooling Stack
*   **Microsoft Defender for DevOps (MSDO)**: Integrates `checkov` for Infrastructure-as-Code scanning and `trivy` for container/dependency vulnerability scanning [.github/workflows/defender-for-devops.yml:47-56]().
*   **CodeQL**: Performs semantic analysis to find potential security vulnerabilities like injection flaws or insecure data handling [.github/workflows/codeql-analysis.yml:98-101]().
*   **Dependabot**: Monitors dependencies for security updates with a cooldown to mitigate zero-day injection attacks.

For details, see [Security Scanning and Code Quality](#8.3).

---

## Workflow to Code Entity Mapping

The CI/CD system interacts directly with specific code entities to build and validate the project. The diagram below maps CI jobs to the underlying package structures they manage.

**CI Job to Package Mapping**
```mermaid
graph LR
    subgraph "GitHubActionsWorkflows"
        J1["ci.yml_TestMatrix"]
        J2["release.yml_PyPIPublish"]
        J3["release.yml_DockerBuild"]
    end

    subgraph "CodeEntitySpace"
        P1["presidio-analyzer"]
        P2["presidio-anonymizer"]
        P3["presidio-image-redactor"]
        P4["presidio-structured"]
        P5["presidio-cli"]
    end

    J1 --> P1
    J1 --> P2
    J1 --> P3
    J1 --> P4
    J1 --> P5

    J2 --> P1
    J2 --> P2
    J2 --> P3
    J2 --> P4

    J3 --> P1
    J3 --> P2
    J3 --> P3
```
Sources: [.github/workflows/ci.yml:71-91](), [.github/workflows/release.yml:78-89](), [.github/workflows/release.yml:127]()

---

## Additional Resources
*   **Release Management**: See how versions are extracted from `pyproject.toml` files during the build process [.github/workflows/release.yml:31-46]().
*   **PR Automation**: External contributors are automatically labeled to facilitate maintainer review [.github/workflows/label-external.yml:13-70]().
*   **Contributing and Code of Conduct**: Review contribution guidelines in `CONTRIBUTING.md` and code of conduct policies in `CODE_OF_CONDUCT.md`.

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [.github/ISSUE_TEMPLATE/general-questions.md](.github/ISSUE_TEMPLATE/general-questions.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/defender-for-devops.yml](.github/workflows/defender-for-devops.yml)
- [.github/workflows/label-areas.yml](.github/workflows/label-areas.yml)
- [.github/workflows/label-external.yml](.github/workflows/label-external.yml)
- [.github/workflows/release-docs.yml](.github/workflows/release-docs.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [docs/build_release.md](docs/build_release.md)
- [docs/getting_started/getting_started_images.md](docs/getting_started/getting_started_images.md)
- [docs/getting_started/getting_started_text.md](docs/getting_started/getting_started_text.md)
- [docs/samples/deployments/app-service/index.md](docs/samples/deployments/app-service/index.md)
- [docs/samples/deployments/k8s/charts/presidio/values.yaml](docs/samples/deployments/k8s/charts/presidio/values.yaml)
- [docs/samples/deployments/k8s/deployment/deploy-presidio.sh](docs/samples/deployments/k8s/deployment/deploy-presidio.sh)
- [docs/samples/deployments/k8s/index.md](docs/samples/deployments/k8s/index.md)
- [docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/.devcontainer/post-create.sh](docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/.devcontainer/post-create.sh)

</details>



The purpose of this page is to detail the automated CI/CD pipeline, testing strategies, container packaging, security scanning, and release mechanisms defined in the Presidio codebase via GitHub Actions workflows and configuration files.

## Continuous Integration (CI) Workflow

The primary CI workflow is defined in `.github/workflows/ci.yml` and executes on every pull request and push to the `main` branch [.github/workflows/ci.yml:1-7](). It enforces strict code styling, dependency safety, and cross-version Python testing.

### Linting and Dependency Review
*   **Linting**: The `lint` job runs on `ubuntu-slim` and uses `ruff` to validate code formatting and catch static errors [.github/workflows/ci.yml:21-40](). It relies on pinned requirements in `.github/pipelines/requirements-ruff.txt` [.github/workflows/ci.yml:36-36]().
*   **Dependency Review**: On pull requests, the `dependency-review-action` scans dependency additions for vulnerabilities and license compliance, checking against permitted licenses such as MIT, Apache-2.0, and BSD-3-Clause [.github/workflows/ci.yml:41-60]().

### Matrix Testing Strategy and `uv` Execution
The `test` job operates across a matrix of Python versions (`3.10`, `3.11`, `3.12`, `3.13`, `3.14`) and all primary component packages [.github/workflows/ci.yml:68-91](). It uses `uv` for ultra-fast dependency synchronization and caching [.github/workflows/ci.yml:113-144]().

| Component Name | Package Path | Package Extras | spaCy Models |
| :--- | :--- | :--- | :--- |
| `Analyzer` | `presidio-analyzer` | `--all-extras` | `en_core_web_lg en_core_web_sm` |
| `Anonymizer` | `presidio-anonymizer` | (none) | (none) |
| `Image Redactor` | `presidio-image-redactor` | (none) | `en_core_web_lg` |
| `CLI` | `presidio-cli` | (none) | (none) |
| `Structured` | `presidio-structured` | (none) | (none) |

**Sources:** [.github/workflows/ci.yml:68-91]().

### Test Execution and Coverage Verification
For component packages like `presidio-image-redactor`, system dependencies such as `tesseract-ocr` are provisioned via `apt-get` [.github/workflows/ci.yml:131-136](). Tests are executed using `pytest` with coverage collection targeted at the package namespace [.github/workflows/ci.yml:172-176](). A mandatory coverage threshold of 90% is enforced, and `diff-cover` validates that pull request modifications satisfy this threshold against the base branch [.github/workflows/ci.yml:93-93](), [.github/workflows/ci.yml:178-185]().

Diagram: CI Pipeline Bridging Natural Language to Code Entities (.github/workflows/ci.yml)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    Trigger["GitHub Push / PR Event"]
    LintStage["Linting and Style Checks"]
    TestMatrix["Matrix Testing across Python 3.10-3.14"]
    CoverageCheck["Coverage and Diff-Cover Validation"]
    end

    subgraph "CodeEntitySpace"
    CIYAML[".github/workflows/ci.yml"] --> LintJob["job:lint (ruff check)"]
    CIYAML --> TestJob["job:test (pytest --cov)"]
    TestJob --> UVSync["uv sync --locked"]
    TestJob --> PyTestRun["pytest --cov=$PACKAGE_NAME"]
    PyTestRun --> DiffCover["diff-cover coverage.xml"]
    end

    Trigger --> CIYAML
    LintJob --> LintStage
    TestJob --> TestMatrix
    DiffCover --> CoverageCheck
```
**Sources:** [.github/workflows/ci.yml:1-185]().

---

## Release Workflow

The release workflow is defined in `.github/workflows/release.yml` and is manually dispatched via `workflow_dispatch` on the `main` branch [.github/workflows/release.yml:1-5](), [.github/workflows/release.yml:20-24](). It orchestrates GitHub Releases, PyPI publishing, and multi-architecture Docker image builds.

### Version Extraction
The `get-version` job parses version numbers directly from package configuration files (`presidio-analyzer/pyproject.toml` and `presidio-image-redactor/pyproject.toml`) to ensure downstream consistency [.github/workflows/release.yml:13-46]().

### PyPI Trusted Publishing via OIDC
The `publish-to-pypi` job publishes `presidio`, `presidio-analyzer`, `presidio-anonymizer`, `presidio-image-redactor`, and `presidio-structured` to PyPI [.github/workflows/release.yml:70-89](). It leverages GitHub's OIDC provider (`id-token: write`) for secure trusted publishing, removing the need for static API tokens [.github/workflows/release.yml:74-75](). Packages are built using Python's standard `build` module and uploaded via `pypa/gh-action-pypi-publish` [.github/workflows/release.yml:101-115]().

### Multi-Platform Docker Builds and Attestations
The `build-and-push-containers` job builds container images for `presidio-anonymizer`, `presidio-analyzer`, and `presidio-image-redactor` across `linux/amd64` and `linux/arm64` architectures [.github/workflows/release.yml:116-134]().
*   **Buildx & Caching**: Docker Buildx uses registry caching to accelerate multi-platform builds [.github/workflows/release.yml:147-161]().
*   **Attestations**: Container artifacts are built with integrated Software Bill of Materials (`sbom`) and `provenance` attestations (`mode=max`) [.github/workflows/release.yml:164-165]().
*   **Manifests**: The `create-container-manifests` job aggregates architecture-specific images into unified multi-platform image manifests on `ghcr.io` [.github/workflows/release.yml:172-190]().

Diagram: Release Pipeline Bridging Natural Language to Code Entities (.github/workflows/release.yml)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    ManualTrigger["Manual Workflow Dispatch"]
    VersionParsing["Extract Versions from TOML"]
    PyPIPublish["Publish Wheels to PyPI via OIDC"]
    ContainerBuild["Build Multi-Platform Containers & SBOMs"]
    end

    subgraph "CodeEntitySpace"
    ReleaseYAML[".github/workflows/release.yml"] --> GetVersion["job:get-version"]
    GetVersion --> PyProjectAnalyzer["presidio-analyzer/pyproject.toml"]
    GetVersion --> PyProjectImage["presidio-image-redactor/pyproject.toml"]
    ReleaseYAML --> PublishPyPI["job:publish-to-pypi (pypa/gh-action-pypi-publish)"]
    ReleaseYAML --> BuildContainers["job:build-and-push-containers (docker buildx)"]
    BuildContainers --> ManifestJob["job:create-container-manifests"]
    end

    ManualTrigger --> ReleaseYAML
    VersionParsing --> GetVersion
    PyPIPublish --> PublishPyPI
    ContainerBuild --> BuildContainers
```
**Sources:** [.github/workflows/release.yml:1-205]().

---

## Documentation Release Workflow

The documentation site is built and published via `.github/workflows/release-docs.yml` [ .github/workflows/release-docs.yml:1-16]().

### Build Pipeline and Preprocessing
1.  **Environment Setup**: Installs documentation requirements from `docs/requirements-docs.txt` on Python 3.12 [ .github/workflows/release-docs.yml:29-37]().
2.  **Script Execution**: Executes `python scripts/zensical_build.py build`. This pre-processor converts Jupyter notebooks into Markdown format prior to building with Zensical (the theme/build engine) [ .github/workflows/release-docs.yml:47]().
3.  **Deployment**: Commits and pushes the generated static site in `site/` to the `gh-pages` branch using a worktree checkout [ .github/workflows/release-docs.yml:58-82]().

**Sources:** [ .github/workflows/release-docs.yml:1-82](), [ scripts/zensical_build.py:1-46]().

---

## Security Scanning and Repository Automation

Presidio incorporates multiple automated scanning and triage mechanisms to maintain software supply chain integrity:

*   **CodeQL Analysis**: Static application security testing (SAAST) runs on a weekly schedule and on pull requests via `.github/workflows/codeql-analysis.yml`, scanning the Python codebase and uploading SARIF results [ .github/workflows/codeql-analysis.yml:12-102]().
*   **Microsoft Defender for DevOps (MSDO)**: Integrated via `.github/workflows/defender-for-devops.yml`, MSDO executes `checkov` (Infrastructure as Code scanning), `templateanalyzer`, and `trivy` (container vulnerability scanning), uploading results to the GitHub Security tab [ .github/workflows/defender-for-devops.yml:47-61]().
*   **Dependabot Configuration**: Defined in `.github/dependabot.yml`, Dependabot monitors `pip`, `docker`, and `github-actions` dependencies weekly [.github/dependabot.yml:1-215](). It enforces a 7-day cooldown period for updates, restricts version updates to patch levels via `versioning-strategy: increase`, and groups updates using multi-ecosystem-groups to mitigate notification fatigue [.github/dependabot.yml:1-215]().
*   **External Contributor Labeling**: Automated pull request labeling via `.github/workflows/label-external.yml` checks contributor permissions and applies an `external` label to pull requests submitted by non-collaborators [.github/workflows/label-external.yml:1-70]().

**Sources:** [.github/workflows/codeql-analysis.yml:1-101](), [.github/workflows/defender-for-devops.yml:1-60](), [.github/dependabot.yml:1-215](), [.github/workflows/label-external.yml:1-70]().

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e-tests/README.md](e2e-tests/README.md)
- [e2e-tests/common/constants.py](e2e-tests/common/constants.py)
- [e2e-tests/common/methods.py](e2e-tests/common/methods.py)
- [e2e-tests/resources/original_image.png](e2e-tests/resources/original_image.png)
- [e2e-tests/resources/purple_redact.png](e2e-tests/resources/purple_redact.png)
- [e2e-tests/tests/test_api_analyzer.py](e2e-tests/tests/test_api_analyzer.py)
- [e2e-tests/tests/test_api_anonymizer.py](e2e-tests/tests/test_api_anonymizer.py)
- [e2e-tests/tests/test_api_e2e_integration_flows.py](e2e-tests/tests/test_api_e2e_integration_flows.py)
- [presidio-analyzer/presidio_analyzer/analysis_explanation.py](presidio-analyzer/presidio_analyzer/analysis_explanation.py)
- [presidio-analyzer/presidio_analyzer/context_aware_enhancers/context_aware_enhancer.py](presidio-analyzer/presidio_analyzer/context_aware_enhancers/context_aware_enhancer.py)
- [presidio-analyzer/presidio_analyzer/context_aware_enhancers/lemma_context_aware_enhancer.py](presidio-analyzer/presidio_analyzer/context_aware_enhancers/lemma_context_aware_enhancer.py)
- [presidio-analyzer/presidio_analyzer/entity_recognizer.py](presidio-analyzer/presidio_analyzer/entity_recognizer.py)
- [presidio-analyzer/presidio_analyzer/pattern.py](presidio-analyzer/presidio_analyzer/pattern.py)
- [presidio-analyzer/presidio_analyzer/pattern_recognizer.py](presidio-analyzer/presidio_analyzer/pattern_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/us_health_insurance_member_id_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/us_health_insurance_member_id_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/us_healthcare_admin_recognizers.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/us/us_healthcare_admin_recognizers.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/credit_card_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/credit_card_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/phone_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/phone_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/nlp_engine_recognizers/spacy_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/nlp_engine_recognizers/spacy_recognizer.py)
- [presidio-analyzer/presidio_analyzer/recognizer_registry/__init__.py](presidio-analyzer/presidio_analyzer/recognizer_registry/__init__.py)
- [presidio-analyzer/presidio_analyzer/recognizer_result.py](presidio-analyzer/presidio_analyzer/recognizer_result.py)
- [presidio-analyzer/tests/__init__.py](presidio-analyzer/tests/__init__.py)
- [presidio-analyzer/tests/assertions.py](presidio-analyzer/tests/assertions.py)
- [presidio-analyzer/tests/mocks/__init__.py](presidio-analyzer/tests/mocks/__init__.py)
- [presidio-analyzer/tests/mocks/nlp_engine_mock.py](presidio-analyzer/tests/mocks/nlp_engine_mock.py)
- [presidio-analyzer/tests/test_app.py](presidio-analyzer/tests/test_app.py)
- [presidio-analyzer/tests/test_assertions.py](presidio-analyzer/tests/test_assertions.py)
- [presidio-analyzer/tests/test_entity_recognizer.py](presidio-analyzer/tests/test_entity_recognizer.py)
- [presidio-analyzer/tests/test_lemma_context_aware_enhancer.py](presidio-analyzer/tests/test_lemma_context_aware_enhancer.py)
- [presidio-analyzer/tests/test_pattern.py](presidio-analyzer/tests/test_pattern.py)
- [presidio-analyzer/tests/test_pattern_recognizer.py](presidio-analyzer/tests/test_pattern_recognizer.py)
- [presidio-analyzer/tests/test_phone_recognizer.py](presidio-analyzer/tests/test_phone_recognizer.py)
- [presidio-analyzer/tests/test_spacy_recognizer.py](presidio-analyzer/tests/test_spacy_recognizer.py)
- [presidio-analyzer/tests/test_tr_phone_number_recognizer.py](presidio-analyzer/tests/test_tr_phone_number_recognizer.py)
- [presidio-analyzer/tests/test_us_health_insurance_member_id_recognizer.py](presidio-analyzer/tests/test_us_health_insurance_member_id_recognizer.py)
- [presidio-analyzer/tests/test_us_healthcare_admin_recognizers.py](presidio-analyzer/tests/test_us_healthcare_admin_recognizers.py)
- [presidio-anonymizer/presidio_anonymizer/core/engine_base.py](presidio-anonymizer/presidio_anonymizer/core/engine_base.py)
- [presidio-anonymizer/presidio_anonymizer/entities/engine/pii_entity.py](presidio-anonymizer/presidio_anonymizer/entities/engine/pii_entity.py)
- [presidio-anonymizer/presidio_anonymizer/entities/engine/result/operator_result.py](presidio-anonymizer/presidio_anonymizer/entities/engine/result/operator_result.py)
- [presidio-anonymizer/tests/integration/test_anonymize_engine.py](presidio-anonymizer/tests/integration/test_anonymize_engine.py)
- [presidio-anonymizer/tests/test_pii_entity.py](presidio-anonymizer/tests/test_pii_entity.py)
- [presidio-image-redactor/app.py](presidio-image-redactor/app.py)
- [presidio-image-redactor/presidio_image_redactor/entities/__init__.py](presidio-image-redactor/presidio_image_redactor/entities/__init__.py)
- [presidio-image-redactor/presidio_image_redactor/entities/api_request_convertor.py](presidio-image-redactor/presidio_image_redactor/entities/api_request_convertor.py)
- [presidio-image-redactor/presidio_image_redactor/entities/invalid_exception.py](presidio-image-redactor/presidio_image_redactor/entities/invalid_exception.py)
- [presidio-image-redactor/tests/test_api_request_convertor.py](presidio-image-redactor/tests/test_api_request_convertor.py)

</details>



Presidio employs a multi-tiered testing strategy to ensure the reliability of its PII detection, anonymization, and redacting pipelines. This architecture encompasses unit tests for individual package components, test fixtures/mocks, integration tests for cross-component workflows, and End-to-End (E2E) tests that validate the system against live Dockerized REST API services. 

The codebase maintains a strict **90% code coverage requirement** enforced via automated CI pipelines [.github/workflows/ci.yml:93-94]().

---

## Unit and Integration Testing Structure per Package

Each package within the Presidio monorepo maintains a dedicated `tests` directory separating localized unit testing from broader integration tests.

### Presidio Analyzer Unit Testing
The `presidio-analyzer` package verifies detection accuracy, rule parsing, regex timeout handling, and context enhancement.
*   **Recognizer Testing**: Individual recognizers like `PhoneRecognizer` and `PatternRecognizer` are tested under parameter variations (e.g., region codes, leniency settings) [presidio-analyzer/tests/test_phone_recognizer.py:37-92](), [presidio-analyzer/tests/test_pattern_recognizer.py:37-69]().
*   **Result Deduplication**: `EntityRecognizer.remove_duplicates()` is validated across overlapping entity spans and score priority [presidio-analyzer/tests/test_entity_recognizer.py:26-59]().

**Analyzer Unit Testing Bridge**
```mermaid
graph TD
    subgraph "Natural Language Test Space"
        TEST_PHONE["test_when_all_phones_then_succeed"]
        TEST_PATTERN["test_when_deny_list_then_keywords_found"]
    end

    subgraph "Code Entity Space"
        PR["PhoneRecognizer"]
        PTR["PatternRecognizer"]
        ER["RecognizerResult"]
        AE["EntityRecognizer"]
    end

    TEST_PHONE -->|"calls .analyze()"| PR
    TEST_PATTERN -->|"calls .analyze()"| PTR
    PR --"inherits"--> AE
    PTR --"inherits"--> AE
    PR -->|"yields"| ER
    PTR -->|"yields"| ER
```
Sources: [presidio-analyzer/tests/test_phone_recognizer.py:37-51](), [presidio-analyzer/tests/test_pattern_recognizer.py:37-53](), [presidio-analyzer/presidio_analyzer/entity_recognizer.py:15-21](), [presidio-analyzer/presidio_analyzer/pattern_recognizer.py:24-78]().

---

### Presidio Anonymizer Integration Testing
The `presidio-anonymizer` package tests focus on text transformation operations, conflict resolution between intersecting entity spans, and cryptographic operators.
*   **Conflict Resolution**: Integration tests check how `AnonymizerEngine` resolves overlapping bounding ranges (e.g., `FULL_NAME` intersecting with `LAST_NAME`) [presidio-anonymizer/tests/integration/test_anonymize_engine.py:117-140]().
*   **Operator Enforcement**: Validates correct execution of `mask`, `replace`, `redact`, and custom lambda operators [presidio-anonymizer/tests/integration/test_anonymize_engine.py:50-72]().

**Anonymizer Integration Flow**
```mermaid
graph TD
    subgraph "Test Suite Space"
        TEST_ANON["test_given_name_and_phone_number_then_we_anonymize_correctly"]
    end

    subgraph "Code Entity Space"
        AE["AnonymizerEngine"]
        EB["EngineBase"]
        RR["RecognizerResult"]
        OC["OperatorConfig"]
    end

    TEST_ANON -->|"passes"| RR
    TEST_ANON -->|"configures"| OC
    TEST_ANON -->|"invokes .anonymize()"| AE
    AE --"subclasses"--> EB
```
Sources: [presidio-anonymizer/tests/integration/test_anonymize_engine.py:50-72](), [presidio-anonymizer/presidio_anonymizer/core/engine_base.py:17-22]().

---

## Test Fixtures, Mocks, and Assertion Helpers

To keep test suites deterministic and isolated from heavy external model downloads, Presidio utilizes shared fixtures and assertion utilities:
*   **NLP Mocks**: `SpacyNlpEngine` and mock tokenization artifacts (`NlpArtifacts`) simulate parser output without requiring full spaCy model initialization [presidio-analyzer/tests/test_spacy_recognizer.py:22-36]().
*   **Assertion Helpers**: Functions like `assert_result`, `assert_result_with_textual_explanation`, and `assert_result_within_score_range` provide robust validation of start/end spans, entity types, and confidence scores [presidio-analyzer/tests/test_phone_recognizer.py:49-50](), [presidio-analyzer/tests/test_spacy_recognizer.py:83-85]().

Sources: [presidio-analyzer/tests/test_phone_recognizer.py:37-51](), [presidio-analyzer/tests/test_spacy_recognizer.py:22-36]().

---

## End-to-End (E2E) Tests and Docker Integration

The `e2e-tests` directory houses integration and E2E test scripts targeting live API containers running in Docker Compose environments.

### Running E2E Tests
E2E tests validate complete network integration, REST payloads, and cross-service payloads:
*   `test_api_analyzer.py`: Validates analyzer REST endpoints (`/analyze`) [e2e-tests/tests/test_api_analyzer.py]().
*   `test_api_anonymizer.py`: Validates anonymizer REST endpoints (`/anonymize`) [e2e-tests/tests/test_api_anonymizer.py]().
*   `test_api_e2e_integration_flows.py`: Tests composite workflows where analyzer outputs feed directly into the anonymizer API [e2e-tests/tests/test_api_e2e_integration_flows.py:25-59]().
*   `ImageRedactorEngine` E2E validation: Tests multipart image payload redacting through `/redact` [presidio-image-redactor/app.py:47-67](), [e2e-tests/common/methods.py:50-60]().

**E2E Service Flow**
```mermaid
graph LR
    subgraph "E2E Test Suite"
        FLOW["test_api_e2e_integration_flows.py"]
        METHODS["common/methods.py"]
    end

    subgraph "Live REST Services"
        AS["Analyzer API (/analyze)"]
        NS["Anonymizer API (/anonymize)"]
        IS["Image Redactor API (/redact)"]
    end

    FLOW -->|"calls analyze()"| METHODS
    METHODS -->|"POST JSON"| AS
    AS -->|"returns"| RR_LIST["List[RecognizerResult]"]
    RR_LIST --> FLOW
    FLOW -->|"calls anonymize()"| METHODS
    METHODS -->|"POST JSON"| NS
    NS -->|"returns"| ER_JSON["EngineResult JSON"]
    METHODS -->|"POST Multipart"| IS
    IS -->|"returns"| IMG["Image Byte Array"]
```
Sources: [e2e-tests/tests/test_api_e2e_integration_flows.py:10-59](), [e2e-tests/common/methods.py:22-67](), [presidio-image-redactor/app.py:47-67]().

---

## Coverage and Quality Gates

Presidio enforces strict quality gates through GitHub Actions:
1.  **Matrix Testing**: Unit tests execute across Python versions 3.10 through 3.14 on every pull request [.github/workflows/ci.yml:69-70]().
2.  **90% Code Coverage Requirement**: Pull requests must maintain or exceed the 90% coverage bar enforced via `diff-cover` [.github/workflows/ci.yml:93-94]().
3.  **Security Scans**: Infrastructure and dependency vulnerability scanning runs via Microsoft Defender for DevOps [.github/workflows/defender-for-devops.yml:47-55]().

Sources: [.github/workflows/ci.yml:69-94](), [.github/workflows/defender-for-devops.yml:47-55]().

---

# Page: Security Scanning and Code Quality

# Security Scanning and Code Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/instructions/recognizers.instructions.md](.github/instructions/recognizers.instructions.md)
- [.github/instructions/yaml-config.instructions.md](.github/instructions/yaml-config.instructions.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/defender-for-devops.yml](.github/workflows/defender-for-devops.yml)
- [.github/workflows/label-external.yml](.github/workflows/label-external.yml)
- [.github/workflows/release-docs.yml](.github/workflows/release-docs.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)
- [docs/presidio_V2.md](docs/presidio_V2.md)
- [docs/samples/deployments/data-factory/index.md](docs/samples/deployments/data-factory/index.md)
- [docs/samples/deployments/data-factory/presidio-data-factory-template-gallery-http.md](docs/samples/deployments/data-factory/presidio-data-factory-template-gallery-http.md)
- [docs/samples/deployments/data-factory/presidio-data-factory.md](docs/samples/deployments/data-factory/presidio-data-factory.md)
- [docs/samples/deployments/index.md](docs/samples/deployments/index.md)
- [docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/.devcontainer/post-create.sh](docs/samples/deployments/openai-anonymaztion-and-deanonymaztion-best-practices/.devcontainer/post-create.sh)
- [docs/samples/deployments/spark/index.md](docs/samples/deployments/spark/index.md)
- [docs/samples/docker/index.md](docs/samples/docker/index.md)
- [docs/tutorial/01_deny_list.md](docs/tutorial/01_deny_list.md)
- [docs/tutorial/13_allow_list.md](docs/tutorial/13_allow_list.md)

</details>



This section documents the automated security scanning, code quality enforcement, supply chain protection, and governance mechanisms integrated into the Presidio codebase. Presidio employs a multi-layered security and quality architecture combining static analysis, Infrastructure as Code (IaC) scanning, vulnerability detection, dependency review, pre-commit validation, and developer guidelines to ensure safety for a privacy-focused library.

---

## Microsoft Defender for DevOps (MSDO)

Presidio utilizes the **Microsoft Security DevOps (MSDO)** action to orchestrate several security tools within a single GitHub Actions workflow. MSDO is a command-line application that integrates static analysis tools into the development cycle, specifically configured to run on the `windows-latest` runner `[.github/workflows/defender-for-devops.yml:6-13](), [.github/workflows/defender-for-devops.yml:34]()`.

### Workflow Implementation and Trigger
The MSDO workflow is triggered on every push to the `main` branch, every pull request targeting `main`, and on a weekly schedule `[.github/workflows/defender-for-devops.yml:21-27]()`. It sets up .NET versions `5.0.x` and `6.0.x` to support the underlying tool runner environment `[.github/workflows/defender-for-devops.yml:42-46]()`.

### Integrated Scanning Tools
The `microsoft/security-devops-action` executes the following scanners `[.github/workflows/defender-for-devops.yml:55]()`:
*   **Checkov**: Scans Infrastructure as Code (IaC) files (e.g., ARM templates, Dockerfiles) for security misconfigurations. It skips the `docs` directory via the `GDN_CHECKOV_SKIPPATH` environment variable `[.github/workflows/defender-for-devops.yml:51]()`.
*   **Template Analyzer**: Analyzes Azure Resource Manager (ARM) templates for best practices and security vulnerabilities `[.github/workflows/defender-for-devops.yml:55]()`.
*   **Trivy**: Scans container images and package dependencies for known vulnerabilities `[.github/workflows/defender-for-devops.yml:55]()`.

> **Note:** `Bandit` was previously included but temporarily removed due to tool-specific bugs preventing CI execution `[.github/workflows/defender-for-devops.yml:53-54]()`.

### MSDO Data Flow and Code Entities

The following diagram illustrates how MSDO aggregates results from static analysis tools and uploads SARIF reports to the GitHub Security interface.

**Diagram: MSDO Tool Aggregation and SARIF Upload Workflow**
```mermaid
graph TD
    Trigger["GitHubWorkflowEvent"] --> MSDORunner["MSDORunnerWindows"]
    subgraph "MSDORunnerWindows"
        MSDORunner --> Checkout["actions/checkout@de0fac2e4500dabe0009e67214ff5f5447ce83dd"]
        Checkout --> SetupDotnet["actions/setup-dotnet@c2fa09f4bde5ebb9d1777cf28262a3eb3db3ced7"]
        SetupDotnet --> MSDOAction["microsoft/security-devops-action@08976cb623803b1b36d7112d4ff9f59eae704de0"]
        subgraph "InternalScanners"
            MSDOAction --> Checkov["CheckovIaCScanner"]
            MSDOAction --> TemplateAnalyzer["TemplateAnalyzerARM"]
            MSDOAction --> Trivy["TrivyVulnerabilityScanner"]
        end
        Checkov --> SarifOutput["sarifFile"]
        TemplateAnalyzer --> SarifOutput
        Trivy --> SarifOutput
    end
    SarifOutput --> UploadAction["github/codeql-action/upload-sarif@95e58e9a2cdfd71adc6e0353d5c52f41a045d225"]
    UploadAction --> GitHubSecurity["GitHubSecurityTab"]
```
Sources: `[.github/workflows/defender-for-devops.yml:21-60]()`

---

## CodeQL Analysis

Presidio uses **CodeQL Advanced** for semantic code analysis across the Python codebase to discover security vulnerabilities, data flow issues, and coding errors `[.github/workflows/codeql-analysis.yml:12-20]()`.

### Configuration and Execution
*   **Language Support**: Configured for `python` with a `build-mode` set to `none` (as Python is an interpreted language) `[.github/workflows/codeql-analysis.yml:46-47]()`.
*   **Path Exclusions**: The analysis explicitly ignores `docs/**` to focus analysis purely on source code and operational logic `[.github/workflows/codeql-analysis.yml:80-81]()`.
*   **Permissions**: Requires `security-events: write` permissions to report findings to the repository security dashboard `[.github/workflows/codeql-analysis.yml:31-33]()`.

Sources: `[.github/workflows/codeql-analysis.yml:12-101]()`

---

## Dependency Review and Supply Chain Security

To protect the software supply chain against vulnerable dependencies and malicious packages, Presidio integrates automated checks in CI and release workflows.

*   **Dependency Review**: On pull requests, `actions/dependency-review-action` scans dependency additions for vulnerabilities and license compliance `[.github/workflows/ci.yml:41-55]()`. It fails on `low` or higher severity vulnerabilities and restricts allowed licenses to MIT, Apache-2.0, BSD-3-Clause, 0BSD, and compatible combinations `[.github/workflows/ci.yml:57-58]()`.
*   **Artifact Provenance and SBOM**: During container release building, `docker buildx build` generates `sbom` and `provenance` attestations (`--attest type=sbom`, `--attest type=provenance,mode=max`) for images published to the GitHub Container Registry `[.github/workflows/release.yml:164-165]()`.

Sources: `[.github/workflows/ci.yml:41-60]()`, `[.github/workflows/release.yml:164-165]()`

---

## Code Quality, Linting, and Pre-commit Hooks

Presidio enforces rigorous code formatting and quality checks via `Ruff`, local pre-commit hooks, and test coverage thresholds.

### Ruff Linting and Formatting
*   **CI Enforcement**: The `lint` job in the CI workflow installs `ruff` and executes `ruff check` on every PR and push `[.github/workflows/ci.yml:21-40]()`.
*   **Pre-commit Integration**: Local development is safeguarded by `.pre-commit-config.yaml`, which configures `astral-sh/ruff-pre-commit` to run `ruff` with `--fix` and `ruff-format` automatically before commits `.pre-commit-config.yaml:1-7`.

### Test Coverage Requirements
*   **Threshold**: Pull requests require at least **90% test coverage** on changed lines (`COVERAGE_THRESHOLD: 90`) `[.github/workflows/ci.yml:93](), [.CONTRIBUTING.md:39-41]()`.
*   **Diff-Cover Validation**: The CI `test` job runs `pytest` with coverage collection (`--cov=$PACKAGE_NAME`) and validates differential coverage using `diff-cover` against the base branch `[.github/workflows/ci.yml:172-184]()`.

### Quality Enforcement Data Flow and Code Entities

The following diagram illustrates how linting, testing, and coverage tools interact across the repository packages.

**Diagram: Quality Enforcement and Coverage Pipeline**
```mermaid
graph LR
    subgraph "CIPipeline"
        RuffCheck["ruff check"] --> PytestRun["pytest --cov=PackageName"]
        PytestRun --> DiffCover["diff-cover coverage.xml"]
        DiffCover --> CheckThreshold["Coverage >= 90%"]
    end
    subgraph "CodeEntities"
        Analyzer["presidio-analyzer"]
        Anonymizer["presidio-anonymizer"]
        ImageRedactor["presidio-image-redactor"]
        CLI["presidio-cli"]
        Structured["presidio-structured"]
    end
    PytestRun -.-> Analyzer
    PytestRun -.-> Anonymizer
    PytestRun -.-> ImageRedactor
    PytestRun -.-> CLI
    PytestRun -.-> Structured
    CheckThreshold --> Success["CISuccess"]
```
Sources: `[.github/workflows/ci.yml:21-40](), [.github/workflows/ci.yml:71-91](), [.github/workflows/ci.yml:172-184]()`

---

## AI Agent Instructions and Development Guidelines

Presidio maintains strict guidelines for AI coding assistants and human developers in `.github/copilot-instructions.md`, ensuring that code contributions respect data privacy, backward compatibility, and stateless design principles `[.github/copilot-instructions.md:1-32]`.

*   **Core Philosophy**: Accuracy first (minimizing false positives and false negatives), security by default (never log PII values), library backward compatibility, stateless module design, and cross-component awareness `[.github/copilot-instructions.md:15-32]`.
*   **Security Rules**: Flag PII leakage in logs or exceptions, avoid weak or reversible anonymization (e.g., un-salted deterministic hashing), prevent regex backtracking vulnerabilities, and validate user-provided regex patterns `[.github/copilot-instructions.md:82-95]()`.
*   **Path-Scoped Instructions**: Specific domain rules are enforced via auxiliary files such as `.github/instructions/recognizers.instructions.md` and `.github/instructions/yaml-config.instructions.md` `[.github/copilot-instructions.md:10-14]`.

Sources: `[.github/copilot-instructions.md:1-170]()`

---

## Contribution and Code of Conduct Policies

Governance, legal representation, and external contribution handling are defined across root repository policies.

*   **Code of Conduct**: Presidio adopts the Contributor Covenant Code of Conduct (`CODE_OF_CONDUCT.md`), requiring all participants to uphold community standards and report issues to `presidio@dataprivacystack.org` `[CONTRIBUTING.md:7-10]()`.
*   **Contribution Rights**: Contributors represent that they have legal rights to submit code under the project's MIT license (`LICENSE`) and confirm contributions contain no proprietary data `[CONTRIBUTING.md:19-21]()`.
*   **External PR Labeling**: The `.github/workflows/label-external.yml` workflow automatically identifies pull requests from external contributors (users without `admin`, `maintain`, or `write` permissions) and labels them with `external` to signal the need for heightened security review `[.github/workflows/label-external.yml:1-70]()`.

Sources: `[CONTRIBUTING.md:1-100](), [.github/workflows/label-external.yml:1-70]()`

---

## Vulnerability Reporting

Presidio maintains a formal security policy (`SECURITY.md`) for responsible vulnerability disclosure.
*   **Private Reporting**: Security researchers and users are instructed to use GitHub's **Private Vulnerability Reporting** feature rather than opening public issues `[SECURITY.md:7-16]()`.
*   **Response Process**: Acknowledgments are provided within 48 hours, followed by investigation via private GitHub Advisory threads and coordinated public disclosure `[SECURITY.md:20-22]()`.

Sources: `[SECURITY.md:1-22]()`

---

# Page: Documentation Infrastructure

# Documentation Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.gitignore](.gitignore)
- [docs/NOTICE](docs/NOTICE)
- [docs/api.md](docs/api.md)
- [docs/assets/before-after.png](docs/assets/before-after.png)
- [docs/assets/findings.png](docs/assets/findings.png)
- [docs/assets/ocr-example.png](docs/assets/ocr-example.png)
- [docs/community.md](docs/community.md)
- [docs/evaluation/index.md](docs/evaluation/index.md)
- [docs/requirements-docs.txt](docs/requirements-docs.txt)
- [docs/samples/index.md](docs/samples/index.md)
- [docs/samples/python/batch_processing.ipynb](docs/samples/python/batch_processing.ipynb)
- [docs/samples/python/customizing_presidio_analyzer.ipynb](docs/samples/python/customizing_presidio_analyzer.ipynb)
- [docs/samples/python/getting_entity_values.ipynb](docs/samples/python/getting_entity_values.ipynb)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [mkdocs.yml](mkdocs.yml)
- [overrides/main.html](overrides/main.html)
- [scripts/zensical_build.py](scripts/zensical_build.py)

</details>



The Presidio documentation infrastructure provides a robust and integrated publishing pipeline designed to serve both high-level users and core developers. It bridges static Markdown guides, executable Jupyter notebooks, auto-generated Python API references, and interactive REST documentation into a cohesive site built with **Zensical** (the successor to Material for MkDocs) [docs/requirements-docs.txt:1-13](), `scripts/zensical_build.py:1-46]().

## Build and Deployment Pipeline

The documentation site is compiled through a multi-stage pre-processing pipeline managed by `scripts/zensical_build.py`. Because the Zensical rendering engine does not natively execute external MkDocs plugins, Presidio employs a pre-processor to convert Jupyter notebooks (`*.ipynb`) into standard Markdown files (`*.md`) before building [scripts/zensical_build.py:1-18]().

### The Zensical Build Process
The build pipeline performs the following staging steps:
1. **Staging Mirror**: Mirrors the `docs/` directory into a temporary `.zensical-build/` staging directory [scripts/zensical_build.py:64-68]().
2. **Notebook Conversion**: Scans `mkdocs.yml` for referenced Jupyter notebooks and invokes `nbconvert` to translate them into Markdown pages [scripts/zensical_build.py:92-159]().
3. **Link Rewriting**: Rewrites internal links pointing to `.ipynb` files to reference `.md` destinations so that users browse rendered pages rather than downloading raw source files [scripts/zensical_build.py:165-183]().
4. **Config Generation**: Emits a generated `zensical.yml` configuration targeting the staged tree [scripts/zensical_build.py:61-62]().

### Documentation Build Architecture
The diagram below illustrates the flow from source assets through the pre-processing stage to the final deployment target.

```mermaid
graph TD
    subgraph "Natural Language Space"
        MK["mkdocs.yml"]
        MD_DOCS["docs/*.md"]
        NB_SAMPLES["docs/samples/*.ipynb"]
    end

    subgraph "Code Entity Space (scripts/zensical_build.py)"
        STAGE[".zensical-build/docs/"]
        NBCONV["nbconvert"]
        REWRITE["Link Rewriter"]
    end

    subgraph "Deployment Target"
        ZEN["Zensical Build Engine"]
        GHP["GitHub Pages"]
    end

    MK -->|Defines Nav| STAGE
    MD_DOCS -->|Mirror| STAGE
    NB_SAMPLES -->|Input| NBCONV
    NBCONV -->|Markdown Output| STAGE
    STAGE --> REWRITE
    REWRITE --> ZEN
    ZEN --> GHP
```
**Sources:** `scripts/zensical_build.py:60-183()`, `mkdocs.yml:1-125()`

---

## Python API Reference Generation

Presidio generates technical Python API references automatically from module docstrings using `mkdocstrings-python` [docs/requirements-docs.txt:15-15](). This guarantees that documentation for core packages remains strictly synchronized with the underlying codebase implementation.

The API reference covers the primary Presidio modules:
* **Presidio Analyzer Python API**: Documented under `api/analyzer_python.md` [mkdocs.yml:76-76]().
* **Presidio Anonymizer Python API**: Documented under `api/anonymizer_python.md` [mkdocs.yml:77-77]().
* **Presidio Image Redactor Python API**: Documented under `api/image_redactor_python.md` [mkdocs.yml:78-78]().
* **Presidio Structured Python API**: Documented under `api/structured_python.md` [mkdocs.yml:79-79]().

---

## Tutorials and Sample Notebooks

Presidio provides an extensive collection of tutorials and sample notebooks covering text de-identification, custom recognizers, image redacting, and batch processing [docs/samples/index.md:1-46](). Because these samples originate as Jupyter notebooks, a custom UI override (`overrides/main.html`) injects download actions allowing users to retrieve the raw notebooks directly from the rendered site [overrides/main.html:136-141]().

For a complete index and walkthrough of the learning curriculum, see [Tutorials and Sample Notebooks](#9.1).

---

## REST API Reference

In addition to the Python SDK documentation, Presidio provides an interactive OpenAPI-driven REST API reference [mkdocs.yml:80-80](). The specification is defined in `api-docs.yml` and rendered using ReDoc via an HTML wrapper at `docs/api-docs/api-docs.html` [mkdocs.yml:80-80]().

For endpoint details, request/response schemas, and integration guides, see [REST API Reference](#9.2).

---

## Visual Identity and Theme Architecture

The documentation styling is governed by custom CSS overrides (`docs/stylesheets/extra.css`) and layout templates (`overrides/main.html`). The visual identity utilizes *Plus Jakarta Sans* for headers and *Inter* for body text, centered around a violet and navy brand palette [docs/stylesheets/extra.css:8-35](). Additionally, Microsoft Clarity tracking and consent banner logic are integrated directly into the base template headers [overrides/main.html:9-132]().

### Documentation Concept Mapping
The following diagram maps high-level documentation domains to their corresponding code entities and configuration files.

```mermaid
graph LR
    subgraph "Natural Language Space"
        TUT["Tutorials & Guides"]
        API_REF["Python API Reference"]
        REST_API["REST Documentation"]
    end

    subgraph "Code Entity Space"
        NAV_CONF["mkdocs.yml:nav"]
        DOCSTRINGS["mkdocstrings-python"]
        REDOC_HTML["docs/api-docs/api-docs.html"]
        NB_FILES["docs/samples/*.ipynb"]
    end

    TUT --> NAV_CONF
    TUT --> NB_FILES
    API_REF --> DOCSTRINGS
    REST_API --> REDOC_HTML
```
**Sources:** `mkdocs.yml:1-125()`, `docs/requirements-docs.txt:1-24()`, `docs/samples/index.md:1-47()`

---
**Sources:**
* [scripts/zensical_build.py:1-183]()
* [mkdocs.yml:1-125]()
* [docs/requirements-docs.txt:1-24]()
* [overrides/main.html:1-144]()
* [docs/stylesheets/extra.css:1-128]()
* [docs/samples/index.md:1-46]()

---

# Page: Tutorials and Sample Notebooks

# Tutorials and Sample Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/analyzer/decision_process.md](docs/analyzer/decision_process.md)
- [docs/recipes/CONTRIBUTING.md](docs/recipes/CONTRIBUTING.md)
- [docs/recipes/index.md](docs/recipes/index.md)
- [docs/recipes/template.md](docs/recipes/template.md)
- [docs/samples/index.md](docs/samples/index.md)
- [docs/samples/python/Anonymizing known values.ipynb](docs/samples/python/Anonymizing known values.ipynb)
- [docs/samples/python/ahds/index.md](docs/samples/python/ahds/index.md)
- [docs/samples/python/batch_processing.ipynb](docs/samples/python/batch_processing.ipynb)
- [docs/samples/python/customizing_presidio_analyzer.ipynb](docs/samples/python/customizing_presidio_analyzer.ipynb)
- [docs/samples/python/encrypt_decrypt.ipynb](docs/samples/python/encrypt_decrypt.ipynb)
- [docs/samples/python/example_dicom_image_redactor.ipynb](docs/samples/python/example_dicom_image_redactor.ipynb)
- [docs/samples/python/example_dicom_redactor_evaluation.ipynb](docs/samples/python/example_dicom_redactor_evaluation.ipynb)
- [docs/samples/python/example_pdf_annotation.ipynb](docs/samples/python/example_pdf_annotation.ipynb)
- [docs/samples/python/getting_entity_values.ipynb](docs/samples/python/getting_entity_values.ipynb)
- [docs/samples/python/image_redaction_allow_list_approach.ipynb](docs/samples/python/image_redaction_allow_list_approach.ipynb)
- [docs/samples/python/integrating_with_external_services.ipynb](docs/samples/python/integrating_with_external_services.ipynb)
- [docs/samples/python/plot_custom_bboxes.ipynb](docs/samples/python/plot_custom_bboxes.ipynb)
- [docs/samples/python/sample_data/sample.pdf](docs/samples/python/sample_data/sample.pdf)
- [docs/samples/python/streamlit/flair_recognizer.py](docs/samples/python/streamlit/flair_recognizer.py)
- [docs/samples/python/streamlit/index.md](docs/samples/python/streamlit/index.md)
- [docs/samples/python/streamlit/openai_fake_data_generator.py](docs/samples/python/streamlit/openai_fake_data_generator.py)
- [docs/samples/python/streamlit/presidio_helpers.py](docs/samples/python/streamlit/presidio_helpers.py)
- [docs/samples/python/streamlit/presidio_nlp_engine_config.py](docs/samples/python/streamlit/presidio_nlp_engine_config.py)
- [docs/samples/python/streamlit/presidio_streamlit.py](docs/samples/python/streamlit/presidio_streamlit.py)
- [docs/samples/python/streamlit/requirements.txt](docs/samples/python/streamlit/requirements.txt)
- [docs/samples/python/synth_data_with_openai.ipynb](docs/samples/python/synth_data_with_openai.ipynb)
- [docs/samples/python/text_analytics/index.md](docs/samples/python/text_analytics/index.md)
- [docs/tutorial/00_getting_started.md](docs/tutorial/00_getting_started.md)
- [docs/tutorial/02_regex.md](docs/tutorial/02_regex.md)
- [docs/tutorial/03_rule_based.md](docs/tutorial/03_rule_based.md)
- [docs/tutorial/04_external_services.md](docs/tutorial/04_external_services.md)
- [docs/tutorial/05_languages.md](docs/tutorial/05_languages.md)
- [docs/tutorial/07_decision_process.md](docs/tutorial/07_decision_process.md)
- [docs/tutorial/09_ad_hoc.md](docs/tutorial/09_ad_hoc.md)
- [docs/tutorial/index.md](docs/tutorial/index.md)
- [mkdocs.yml](mkdocs.yml)

</details>



Presidio provides an extensive collection of tutorials, sample notebooks, recipes, and interactive applications designed to guide developers through PII protection workflows across text, structured data, images, and medical records. These resources bridge high-level privacy requirements with concrete Python SDK classes, configuration providers, and UI wrappers.

## 1. Tutorial Series Index

The tutorial series provides a step-by-step progression through the core capabilities of `presidio-analyzer` and `presidio-anonymizer`, demonstrating how to customize detection logic, integrate external models, and enforce transformation policies [mkdocs.yml:23-38]().

| Tutorial | Key Concepts | Implementation Detail & Code Entities |
| :--- | :--- | :--- |
| **Deny Lists** | `PatternRecognizer` | Using `deny_list` parameters to identify specific tokens as PII [docs/samples/python/customizing_presidio_analyzer.ipynb:104-142](). |
| **Regex** | `Pattern` | Defining custom regular expression `Pattern` objects with assigned confidence scores [docs/tutorial/02_regex.md:8-17](). |
| **Rule-based** | `EntityRecognizer` | Extending base recognizer classes for custom heuristic logic [docs/tutorial/03_rule_based.md:1-10](). |
| **External Services** | `RemoteRecognizer`, `AzureAILanguageRecognizer`, `AzureHealthDeidRecognizer` | Integrating third-party APIs or remote models like Flair and spaCy pipelines [docs/tutorial/04_external_services.md:1-17](), [docs/samples/python/ahds/index.md:41-65](). |
| **Languages** | `NlpEngine`, `NlpEngineProvider` | Configuring multi-language support (e.g., Spanish models via `es_core_news_md`) [docs/tutorial/05_languages.md:12-38](). |
| **Context Enhancement** | `ContextAwareEnhancer`, `LemmaContextAwareEnhancer` | Leveraging surrounding context tokens to boost detection confidence scores [docs/tutorial/06_context.md:5-5](). |
| **Decision Process** | `AnalysisExplanation`, `RecognizerResult` | Accessing the `analysis_explanation` property to inspect why PII was flagged [docs/tutorial/07_decision_process.md:1-10](). |
| **No-Code** | `AnalyzerEngineProvider` | Instantiating engines entirely from YAML configuration files without modifying source code [docs/tutorial/08_no_code.md:193-198](). |
| **Ad-Hoc Recognizers** | `AnalyzerEngine.analyze(ad_hoc_recognizers=...)` | Injecting temporary recognizers into a single `analyze()` invocation without registry modification. |
| **Simple Anonymization** | `AnonymizerEngine` | Performing basic text redaction and replacement using default operators [docs/tutorial/10_simple_anonymization.md:1-10](). |
| **Encryption/Decryption** | `Encrypt`, `Decrypt` Operators | Enforcing reversible anonymization using AES symmetric encryption [docs/samples/python/encrypt_decrypt.ipynb:1-10](). |
| **Allow Lists** | `allow_list` | Filtering out false positives or domain-specific trusted terms [docs/tutorial/13_allow_list.md:1-10](). |

Sources: `mkdocs.yml:23-38]`, `docs/tutorial/02_regex.md:8-17]`, `docs/tutorial/04_external_services.md:1-17]`, `docs/tutorial/05_languages.md:12-38]`, `docs/tutorial/06_context.md:5-5]`, `docs/tutorial/07_decision_process.md:1-10]`, `docs/tutorial/08_no_code.md:193-198]`, `docs/samples/python/customizing_presidio_analyzer.ipynb:104-142]`, `docs/samples/python/ahds/index.md:41-65]`.

---

## 2. Python Sample Notebooks and Recipes

The `docs/samples/python` directory contains specialized Jupyter notebooks and standalone scripts covering batch data processing, image/DICOM redaction, and generative AI integrations [docs/samples/index.md:3-45]().

- **Batch and Structured Data:** Utilizes `BatchAnalyzerEngine`, `BatchAnonymizerEngine`, and `StructuredEngine` to process Pandas DataFrames and JSON collections [docs/samples/python/batch_processing.ipynb:61-63](), [docs/samples/index.md:8]().
- **Reversible Anonymization:** Demonstrates encrypting identified entities via `presidio-anonymizer` operators and successfully reversing them [docs/samples/python/encrypt_decrypt.ipynb:1-10]().
- **Medical and Image Redaction:** Implements OCR-based redaction on standard images and DICOM medical records using `ImageRedactorEngine` and `DicomImageRedactorEngine` [docs/samples/python/image_redaction_allow_list_approach.ipynb:50-54](). Allow-lists are passed to restrict redaction exclusions [docs/samples/python/image_redaction_allow_list_approach.ipynb:15-18]().
- **PDF Annotation:** Showcases bounding box annotation and PII extraction from PDF documents [docs/samples/index.md:14]().

Sources: `docs/samples/index.md:3-45]`, `docs/samples/python/batch_processing.ipynb:61-63]`, `docs/samples/python/encrypt_decrypt.ipynb:1-10]`, `docs/samples/python/image_redaction_allow_list_approach.ipynb:15-54]`.

---

## 3. No-Code Configuration Flow and Engine Providers

The no-code tutorial pattern uses `AnalyzerEngineProvider` to bridge external configuration files with the Python execution environment [docs/analyzer/analyzer_engine_provider.md:3-18](). 

### Diagram: YAML Configuration to Engine Mapping

This diagram maps Natural Language / YAML configuration space to internal Presidio code entities during engine bootstrap.

Title: "YAML Configuration to Engine Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Y_NLP["yaml_nlp_configuration"]
        Y_REG["yaml_recognizer_registry"]
        Y_ANA["yaml_analyzer_config"]
    end

    subgraph "CodeEntitySpace"
        AEP["AnalyzerEngineProvider"]
        AE["AnalyzerEngine"]
        NE["SpacyNlpEngine / StanzaNlpEngine"]
        RR["RecognizerRegistry"]
        CR["PatternRecognizer / EntityRecognizer"]
    end

    Y_NLP --> AEP
    Y_REG --> AEP
    Y_ANA --> AEP
    AEP -- "create_engine()" --> AE
    AE -- "initializes" --> NE
    AE -- "initializes" --> RR
    RR -- "loads" --> CR
```

Sources: `docs/tutorial/08_no_code.md:193-198]`, `docs/analyzer/analyzer_engine_provider.md:3-18]`.

---

## 4. Streamlit Demo Application Architecture

The Streamlit reference application (`docs/samples/python/streamlit/presidio_streamlit.py`) provides an interactive web interface to test PII detection and transformation models [docs/samples/python/streamlit/presidio_streamlit.py:1-8](). It exposes sidebar controls for selecting underlying NER engines (spaCy, Flair, HuggingFace, Stanza, Azure AI Language) and anonymization operators (`redact`, `replace`, `synthesize`, `encrypt`, `hash`, `mask`) [docs/samples/python/streamlit/presidio_streamlit.py:54-118]().

### Diagram: Streamlit Frontend to Code Entity Space

This diagram links UI selections and natural language parameters to the underlying execution engines and remote third-party recognizers.

Title: "Streamlit UI to Presidio Code Entities"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UI_Model["st.sidebar.selectbox(NER model package)"]
        UI_Op["st.sidebar.selectbox(De-identification approach)"]
        UI_Text["st.text_input(Input text & prompts)"]
    end

    subgraph "CodeEntitySpace"
        Helpers["presidio_helpers.py"]
        Analyzer["AnalyzerEngine.analyze()"]
        Anonymizer["AnonymizerEngine.anonymize()"]
        AzureClient["AzureAILanguageRecognizer / AzureHealthDeidRecognizer"]
        OpenAIParams["OpenAIParams (Synth Generation)"]
    end

    UI_Model --> Helpers
    UI_Op --> Helpers
    UI_Text --> Analyzer
    Helpers --> Analyzer
    Helpers --> Anonymizer
    Analyzer --> AzureClient
    Anonymizer --> OpenAIParams
```

Sources: `docs/samples/python/streamlit/presidio_streamlit.py:54-118]`, `docs/samples/python/streamlit/presidio_helpers.py:1-21]`, `docs/samples/python/streamlit/requirements.txt:1-12]`.

---

# Page: REST API Reference

# REST API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/anonymizer/adding_operators.md](docs/anonymizer/adding_operators.md)
- [docs/anonymizer/index.md](docs/anonymizer/index.md)
- [docs/api-docs/api-docs.html](docs/api-docs/api-docs.html)
- [docs/api-docs/api-docs.yml](docs/api-docs/api-docs.yml)
- [docs/api-docs/logo.svg](docs/api-docs/logo.svg)
- [docs/api/analyzer_python.md](docs/api/analyzer_python.md)
- [docs/api/anonymizer_python.md](docs/api/anonymizer_python.md)
- [docs/assets/dps-icon.svg](docs/assets/dps-icon.svg)
- [docs/assets/inkey.svg](docs/assets/inkey.svg)
- [docs/samples/python/presidio_notebook.ipynb](docs/samples/python/presidio_notebook.ipynb)
- [presidio-analyzer/presidio_analyzer/context_aware_enhancers/__init__.py](presidio-analyzer/presidio_analyzer/context_aware_enhancers/__init__.py)
- [presidio-analyzer/presidio_analyzer/input_validation/__init__.py](presidio-analyzer/presidio_analyzer/input_validation/__init__.py)
- [presidio-analyzer/presidio_analyzer/input_validation/language_validation.py](presidio-analyzer/presidio_analyzer/input_validation/language_validation.py)

</details>



Presidio provides a RESTful interface for its core PII protection services. This interface allows for language-agnostic integration with the PII detection (Analyzer) and de-identification (Anonymizer) engines. The API follows OpenAPI 3.0 specifications and uses JSON for all request and response payloads [docs/api-docs/api-docs.yml:1-25]().

## OpenAPI Specification

The Presidio API is fully documented using an OpenAPI 3.0 specification file located at `docs/api-docs/api-docs.yml`. This file defines the available endpoints, request parameters, and data schemas for both the Analyzer and Anonymizer services [docs/api-docs/api-docs.yml:1-25]().

### Interactive Documentation
Presidio includes a Redoc-powered interactive API documentation page (`docs/api-docs/api-docs.html`). This page renders the `api-docs.yml` file into a searchable, user-friendly HTML interface [docs/api-docs/api-docs.html:17-22]().

**Key Features of the Interactive Docs:**
*   **Request/Response Schemas:** Visual representation of nested JSON objects like `RecognizerResultWithAnalysisExplanation` [docs/api-docs/api-docs.yml:49]().
*   **Try It Out:** Examples of `curl` commands and expected JSON responses for batch or single text analysis [docs/api-docs/api-docs.yml:58-99]().
*   **Theming:** The interface is customized with Presidio's brand colors (e.g., `#4f46e5` for primary actions) and typography using the "Plus Jakarta Sans" and "Inter" fonts [docs/api-docs/api-docs.html:25-65]().

Sources: [docs/api-docs/api-docs.yml:1-163](), [docs/api-docs/api-docs.html:1-71]()

---

## Analyzer REST API

The Analyzer service exposes endpoints to detect PII in text and query the engine's capabilities [docs/api-docs/api-docs.yml:21-22]().

### `/analyze` (POST)
The primary endpoint for PII detection. It recognizes entities in a given text and returns their types, locations, and confidence scores [docs/api-docs/api-docs.yml:34-35]().

#### Request Schema
The request body uses the `AnalyzeRequest` component [docs/api-docs/api-docs.yml:37]().
*   `text`: The string or array of strings to analyze [docs/api-docs/api-docs.yml:46-50]().
*   `language`: Two-letter ISO 639-1 language code (e.g., "en") [docs/api-docs/api-docs.yml:109-115]().
*   `entities`: (Optional) List of specific entity types to look for [docs/api-docs/api-docs.yml:135-159]().
*   `score_threshold`: (Optional) Minimum confidence score (0.0 to 1.0) for results [docs/api-docs/api-docs.yml:61-86]().
*   `return_decision_process`: (Optional) Boolean to include detailed explanations of why an entity was detected [docs/api-docs/api-docs.yml:62-66]().

#### Response Schema
Returns an array of results. If `return_decision_process` is true, it includes an `analysis_explanation` [docs/api-docs/api-docs.yml:45-55]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `entity_type` | string | The type of PII (e.g., "PERSON", "EMAIL_ADDRESS") [docs/api-docs/api-docs.yml:61]() |
| `start` | integer | Start index of the entity in the text [docs/api-docs/api-docs.yml:61]() |
| `end` | integer | End index of the entity in the text [docs/api-docs/api-docs.yml:61]() |
| `score` | float | Confidence score (0.0 - 1.0) [docs/api-docs/api-docs.yml:61]() |
| `analysis_explanation` | object | Detailed logic used by the recognizer, including `original_score` and `supportive_context_word` [docs/api-docs/api-docs.yml:62-75]() |

### Utility Endpoints
*   **`/recognizers` (GET):** Returns a list of all active recognizers (e.g., `EmailRecognizer`, `SpacyRecognizer`) for a specific language [docs/api-docs/api-docs.yml:101-133]().
*   **`/supportedentities` (GET):** Returns a list of all PII entity types (e.g., `CREDIT_CARD`, `IBAN_CODE`) the service is capable of detecting [docs/api-docs/api-docs.yml:135-163]().

### Data Flow: Analyzer REST Request
This diagram bridges the REST request to the internal Python classes.

Title: "Analyzer REST Data Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace(REST)"
        A["POST/analyze(JSONPayload)"] --> B["app.py(FlaskRoute)"]
    end

    subgraph "CodeEntitySpace"
        B --> C["presidio_analyzer.analyzer_request.AnalyzerRequest"]
        C --> D["presidio_analyzer.analyzer_engine.AnalyzerEngine.analyze()"]
        D --> E["presidio_analyzer.recognizer_registry.RecognizerRegistry"]
        D --> F["presidio_analyzer.nlp_engine.NlpEngine"]
        E --> G["presidio_analyzer.entity_recognizer.EntityRecognizer"]
        G --> H["presidio_analyzer.recognizer_result.RecognizerResult"]
        H --> I["presidio_analyzer.analysis_explanation.AnalysisExplanation"]
    end

    I --> J["JSONResponse"]
    H --> J
```
Sources: [docs/api-docs/api-docs.yml:28-163](), [docs/api/analyzer_python.md:5-66](), [docs/samples/python/presidio_notebook.ipynb:66-70]()

---

## Anonymizer REST API

The Anonymizer service provides endpoints to transform detected PII entities and revert reversible transformations like encryption [docs/anonymizer/index.md:11-16]().

### `/anonymize` (POST)
Applies de-identification operators to text based on provided analyzer results [docs/api-docs/api-docs.yml:165-171]().

#### Request Schema
*   `text`: The original text to de-identify [docs/anonymizer/index.md:39]().
*   `analyzer_results`: An array of results (typically from the `/analyze` endpoint) containing `start`, `end`, and `entity_type` [docs/anonymizer/index.md:40-43]().
*   `anonymizers`: A dictionary mapping entity types to `OperatorConfig` objects [docs/anonymizer/index.md:44]().

#### Operator Configuration
Each entry in the `anonymizers` dictionary specifies a `type` (e.g., "mask", "redact", "replace", "encrypt") and associated parameters [docs/anonymizer/index.md:101-108]().

| Operator | Parameter Example |
| :--- | :--- |
| **Replace** | `{"new_value": "ANONYMIZED"}` [docs/samples/python/presidio_notebook.ipynb:154-155]() |
| **Mask** | `{"chars_to_mask": 4, "masking_char": "*", "from_end": true}` [docs/anonymizer/index.md:102-107]() |
| **Encrypt** | `{"key": "WmZq4t7w!z%C&F)J"}` [docs/anonymizer/index.md:68]() |

### `/deanonymize` (POST)
Reverts transformations for reversible operators, such as decrypting previously encrypted text [docs/anonymizer/index.md:136-138]().

#### Request Schema
*   `text`: The anonymized text containing encrypted or placeholder values [docs/anonymizer/index.md:142]().
*   `anonymizer_results`: The items returned from a previous `/anonymize` call [docs/anonymizer/index.md:149-155]().
*   `deanonymizers`: A dictionary mapping entity types to "decrypt" configurations, including the required `key` [docs/anonymizer/index.md:143-148]().

### Data Flow: Anonymizer REST Request
This diagram maps the REST transformation request to the underlying engine logic.

Title: "Anonymizer REST Data Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace(REST)"
        A["POST/anonymize(JSONPayload)"] --> B["app.py(FlaskRoute)"]
    end

    subgraph "CodeEntitySpace"
        B --> C["presidio_anonymizer.anonymizer_engine.AnonymizerEngine.anonymize()"]
        C --> D["presidio_anonymizer.operators.OperatorsFactory"]
        D --> E["presidio_anonymizer.operators.Operator"]
        C --> F["presidio_anonymizer.entities.EngineResult"]
        F --> G["presidio_anonymizer.entities.OperatorResult"]
    end

    G --> H["JSONResponse"]
```
Sources: [docs/anonymizer/index.md:13-16, 94-156](), [docs/api/anonymizer_python.md:1-4](), [docs/anonymizer/adding_operators.md:14-20]()

---

## Deployment and Usage

### Running the REST Services
The services are typically deployed as Docker containers. By default, the Analyzer and Anonymizer engines can be run via python scripts or containers [docs/anonymizer/index.md:74-93]().

```sh
# Run Anonymizer container
docker run -p 5001:3000 presidio-anonymizer
```

### Configuration Validation
REST API requests for the Analyzer undergo strict validation using Pydantic-enabled classes [presidio-analyzer/presidio_analyzer/input_validation/__init__.py:1-4](). The `ConfigurationValidator` ensures that language codes, file paths, and score thresholds meet system requirements [presidio-analyzer/presidio_analyzer/input_validation/__init__.py:1-5]().

Sources: [docs/anonymizer/index.md:74-156](), [presidio-analyzer/presidio_analyzer/input_validation/__init__.py:1-25]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.MD](README.MD)
- [docs/design.md](docs/design.md)
- [docs/development.md](docs/development.md)
- [docs/faq.md](docs/faq.md)
- [docs/image-redactor/evaluating_dicom_redaction.md](docs/image-redactor/evaluating_dicom_redaction.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [docs/project_transition.md](docs/project_transition.md)
- [docs/supported_entities.md](docs/supported_entities.md)
- [presidio-analyzer/app.py](presidio-analyzer/app.py)
- [presidio-analyzer/presidio_analyzer/__init__.py](presidio-analyzer/presidio_analyzer/__init__.py)
- [presidio-analyzer/presidio_analyzer/analyzer_engine.py](presidio-analyzer/presidio_analyzer/analyzer_engine.py)
- [presidio-analyzer/presidio_analyzer/analyzer_request.py](presidio-analyzer/presidio_analyzer/analyzer_request.py)
- [presidio-analyzer/presidio_analyzer/conf/default_recognizers.yaml](presidio-analyzer/presidio_analyzer/conf/default_recognizers.yaml)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/__init__.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/__init__.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/ph_passport_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/ph_passport_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/ph_tin_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/ph_tin_recognizer.py)
- [presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/ph_umid_recognizer.py](presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific/philippines/ph_umid_recognizer.py)
- [presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py](presidio-analyzer/presidio_analyzer/recognizer_registry/recognizer_registry.py)
- [presidio-analyzer/tests/test_analyzer_engine.py](presidio-analyzer/tests/test_analyzer_engine.py)
- [presidio-analyzer/tests/test_ph_passport_recognizer.py](presidio-analyzer/tests/test_ph_passport_recognizer.py)
- [presidio-analyzer/tests/test_ph_umid_recognizer.py](presidio-analyzer/tests/test_ph_umid_recognizer.py)
- [presidio-analyzer/tests/test_recognizer_registry.py](presidio-analyzer/tests/test_recognizer_registry.py)
- [presidio-anonymizer/app.py](presidio-anonymizer/app.py)
- [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py](presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py)
- [presidio-anonymizer/presidio_anonymizer/entities/__init__.py](presidio-anonymizer/presidio_anonymizer/entities/__init__.py)
- [presidio-anonymizer/presidio_anonymizer/entities/conflict_resolution_strategy.py](presidio-anonymizer/presidio_anonymizer/entities/conflict_resolution_strategy.py)
- [presidio-anonymizer/tests/test_anonymizer_engine.py](presidio-anonymizer/tests/test_anonymizer_engine.py)
- [presidio-anonymizer/tests/test_conflict_resolution_strategy.py](presidio-anonymizer/tests/test_conflict_resolution_strategy.py)
- [presidio-image-redactor/Evaluation_Approach.md](presidio-image-redactor/Evaluation_Approach.md)
- [presidio-image-redactor/presidio_image_redactor/dicom_image_pii_verify_engine.py](presidio-image-redactor/presidio_image_redactor/dicom_image_pii_verify_engine.py)
- [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py](presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py)
- [presidio-image-redactor/presidio_image_redactor/image_pii_verify_engine.py](presidio-image-redactor/presidio_image_redactor/image_pii_verify_engine.py)
- [presidio-image-redactor/tests/integration/resources/0_ORIGINAL_redacted.dcm](presidio-image-redactor/tests/integration/resources/0_ORIGINAL_redacted.dcm)
- [presidio-image-redactor/tests/integration/resources/dicom_pii_verify_integration.json](presidio-image-redactor/tests/integration/resources/dicom_pii_verify_integration.json)
- [presidio-image-redactor/tests/integration/test_dicom_image_pii_verify_engine_integration.py](presidio-image-redactor/tests/integration/test_dicom_image_pii_verify_engine_integration.py)
- [presidio-image-redactor/tests/integration/test_dicom_image_redactor_engine_integration.py](presidio-image-redactor/tests/integration/test_dicom_image_redactor_engine_integration.py)
- [presidio-image-redactor/tests/test_dicom_image_pii_verify_engine.py](presidio-image-redactor/tests/test_dicom_image_pii_verify_engine.py)
- [presidio-image-redactor/tests/test_dicom_image_redactor_engine.py](presidio-image-redactor/tests/test_dicom_image_redactor_engine.py)
- [presidio-image-redactor/tests/test_phi_list.py](presidio-image-redactor/tests/test_phi_list.py)

</details>



This page provides technical definitions for codebase-specific terms, abbreviations, and architectural concepts used within the Presidio ecosystem. It serves as a reference for engineers to map domain concepts to specific code entities.

## Core Domain Concepts

### PII (Personally Identifiable Information)
In the context of Presidio, PII refers to any data that can be used to identify an individual. Presidio expands this to include **PHI** (Protected Health Information) specifically within the DICOM image redactor module [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:23-25]().

### Analysis vs. Anonymization
*   **Analysis**: The process of detecting and locating PII entities within a source (text, image, or structured data). Handled by the `presidio-analyzer` package via the `AnalyzerEngine` [presidio-analyzer/presidio_analyzer/analyzer_engine.py:35-37]().
*   **Anonymization**: The process of transforming detected PII into a non-identifying form (e.g., masking, redacting, encrypting). Handled by the `presidio-anonymizer` package via the `AnonymizerEngine` [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:21-27]().

### Data Flow: Natural Language to Code Entity
The following diagram illustrates how a user request for PII protection translates into specific class interactions within the codebase.

**Pipeline Mapping: Request to Execution**
```mermaid
graph TD
    subgraph "Natural Language Space"
    A["'My phone is 555-0100'"] -- "Identify PII" --> B["Analysis Request"]
    B -- "Protect PII" --> C["Anonymization Request"]
    end

    subgraph "Code Entity Space"
    B -.-> D["presidio_analyzer.AnalyzerEngine.analyze()"]
    D --> E["presidio_analyzer.RecognizerRegistry"]
    E --> F["presidio_analyzer.EntityRecognizer"]
    F --> G["presidio_analyzer.RecognizerResult"]
    
    C -.-> H["presidio_anonymizer.AnonymizerEngine.anonymize()"]
    G --> H
    H --> I["presidio_anonymizer.operators.Operator"]
    I --> J["presidio_anonymizer.entities.EngineResult"]
    end
```
Sources: [presidio-analyzer/presidio_analyzer/analyzer_engine.py:169-183](), [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:29-38]()

---

## Analyzer Components

### Recognizer
A unit of logic dedicated to detecting a specific PII entity type.
*   **`EntityRecognizer`**: The abstract base class for all recognizers [presidio-analyzer/presidio_analyzer/analyzer_engine.py:10-13]().
*   **`PatternRecognizer`**: A sub-class that uses regular expressions and deny-lists to find PII [presidio-analyzer/presidio_analyzer/analyzer_engine.py:15-15]().
*   **`Predefined Recognizer`**: Recognizers bundled with Presidio, such as `CreditCardRecognizer` [presidio-analyzer/presidio_analyzer/conf/default_recognizers.yaml:30-38]() or `UsSsnRecognizer` [presidio-analyzer/presidio_analyzer/predefined_recognizers/__init__.py:171-171]().
*   **`RemoteRecognizer`**: A recognizer that calls an external API (e.g., Azure AI Language) to detect entities.
*   **`UuidRecognizer`**: A generic recognizer for detecting UUIDs in 8-4-4-4-12 format [CHANGELOG.md:9-9]().

### NLP Engine
The underlying library used for tokenization, lemmatization, and Named Entity Recognition (NER).
*   **`NlpEngine`**: The abstraction layer allowing Presidio to swap between Spacy, Stanza, or Transformers [presidio-analyzer/presidio_analyzer/nlp_engine/__init__.py:1-5]().
*   **`NoOpNlpEngine`**: A specialized engine for configurations that do not require NLP artifacts, enabling standalone recognizers such as `HuggingFaceNerRecognizer` to run without a heavy model [CHANGELOG.md:12-12]().

### Recognizer Registry
The `RecognizerRegistry` manages the lifecycle of recognizers, including loading them from YAML configurations [presidio-analyzer/presidio_analyzer/conf/default_recognizers.yaml:15-25]() and filtering them by `supported_countries` [presidio-analyzer/presidio_analyzer/conf/default_recognizers.yaml:5-13]().

Sources: [presidio-analyzer/presidio_analyzer/analyzer_engine.py:35-66](), [presidio-analyzer/presidio_analyzer/conf/default_recognizers.yaml:15-38](), [CHANGELOG.md:9-14]()

---

## Anonymizer Components

### Operator
A transformation logic applied to a PII entity.
*   **`Redact`**: Removes the PII entirely.
*   **`Replace`**: Replaces the PII with a fixed value (default operator) [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:16-16]().
*   **`Mask`**: Replaces characters with a mask symbol (e.g., `*`).
*   **`Encrypt`**: Replaces PII with an encrypted string, reversible via `DeanonymizeEngine`.
*   **`Custom`**: Allows users to provide a lambda function for transformation [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:72-73]().

### Conflict Resolution
Strategies used when two detected PII entities overlap in the text.
*   **`MERGE_SIMILAR_OR_CONTAINED`**: The default strategy that merges overlapping entities of the same type or chooses the larger span [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:34-36]().

### Batch Processing
*   **`BatchAnalyzerEngine`**: Orchestrates analysis over lists of texts with multi-processing support [presidio-analyzer/app.py:85-105]().
*   **`BatchDeanonymizeEngine`**: Complements the anonymization suite by supporting reversible transformations over lists and nested dictionaries [CHANGELOG.md:44-44]().

Sources: [presidio-anonymizer/presidio_anonymizer/anonymizer_engine.py:21-38](), [presidio-analyzer/app.py:85-105](), [CHANGELOG.md:43-45]()

---

## Image Redaction Concepts

### OCR (Optical Character Recognition)
The process of extracting text from images. Presidio supports multiple backends including `TesseractOCR` and `DocumentIntelligenceOCR` [presidio-image-redactor/pyproject.toml:27-32]().

### DICOM Redaction Pipeline
Specific to medical imaging, this involves rescaling pixel data using VOI LUT and handling metadata-augmented PHI detection [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:14-14]().

**DICOM Redaction Flow**
```mermaid
graph LR
    subgraph "Input Processing"
    A["pydicom.dataset.FileDataset"] --> B["_rescale_dcm_pixel_array"]
    B --> C["PIL.Image (L or RGB)"]
    end

    subgraph "Detection"
    C --> D["_get_analyzer_results"]
    D --> E["ImageRecognizerResult"]
    end

    subgraph "Transformation"
    E --> F["bbox_processor.get_bboxes_from_analyzer_results"]
    F --> G["_add_redact_box"]
    G --> H["Redacted DICOM"]
    end
```
Sources: [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:26-99](), [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:71-79]()

---

## Technical Terms & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Correlation ID** | A unique identifier (GUID) used to track a single request across multiple microservices. | `correlation_id` in [presidio-analyzer/presidio_analyzer/analyzer_engine.py:174-174]() |
| **Score Threshold** | The minimum confidence score (0.0 to 1.0) required for a detection to be returned. | `score_threshold` in [presidio-analyzer/app.py:93-93]() |
| **Ad-hoc Recognizer** | A recognizer defined dynamically in a single API request rather than in the global configuration. | `ad_hoc_recognizers` in [presidio-analyzer/presidio_analyzer/analyzer_engine.py:177-177]() |
| **Allow List** | A list of terms that should never be flagged as PII, even if they match a recognizer's pattern. | `allow_list` in [presidio-analyzer/presidio_analyzer/analyzer_engine.py:179-179]() |
| **VOI LUT** | Value of Interest Look-Up Table; used in DICOM to rescale pixel intensity for display/OCR. | [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:14-14]() |
| **Checksum** | Validation logic (e.g., Luhn, Verhoeff, Mod-23) used to reduce false positives in pattern matching. | [CHANGELOG.md:10-10](), [CHANGELOG.md:27-27]() |
| **uv** | A fast Python package manager used for dependency installation and virtual environment management. | [docs/development.md:21-23]() |

Sources: [presidio-analyzer/app.py:68-105](), [presidio-analyzer/presidio_analyzer/analyzer_engine.py:169-183](), [presidio-image-redactor/presidio_image_redactor/dicom_image_redactor_engine.py:26-36](), [CHANGELOG.md:10-33](), [docs/development.md:21-48]()