<!-- source: DeepWiki mcp.deepwiki.com · repo data-privacy-stack/presidio · page 1 Presidio Overview · fetched 2026-11-28 -->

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

