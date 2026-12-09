<!-- source: DeepWiki mcp.deepwiki.com · repo data-privacy-stack/presidio · extra page Generic and NER Recognizers · fetched 2026-11-28 -->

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

