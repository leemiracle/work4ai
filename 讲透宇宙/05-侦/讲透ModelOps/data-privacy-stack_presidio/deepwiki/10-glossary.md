<!-- source: DeepWiki mcp.deepwiki.com · repo data-privacy-stack/presidio · page 10 Glossary · fetched 2026-11-28 -->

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