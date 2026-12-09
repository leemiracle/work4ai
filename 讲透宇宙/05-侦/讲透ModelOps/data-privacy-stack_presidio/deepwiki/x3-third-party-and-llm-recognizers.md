<!-- source: DeepWiki mcp.deepwiki.com · repo data-privacy-stack/presidio · extra page Third-Party and LLM Recognizers · fetched 2026-11-28 -->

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

