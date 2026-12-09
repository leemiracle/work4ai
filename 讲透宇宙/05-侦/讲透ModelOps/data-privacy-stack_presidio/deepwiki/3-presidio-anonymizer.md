<!-- source: DeepWiki mcp.deepwiki.com · repo data-privacy-stack/presidio · page 3 Presidio Anonymizer · fetched 2026-11-28 -->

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

