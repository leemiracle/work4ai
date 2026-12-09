<!-- source: DeepWiki mcp.deepwiki.com · repo protectai/llm-guard · extra page Input Scanners · fetched 2026-11-28 -->

# Input Scanners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/input_examples.json](benchmarks/input_examples.json)
- [benchmarks/output_examples.json](benchmarks/output_examples.json)
- [benchmarks/run.py](benchmarks/run.py)
- [docs/input_scanners/anonymize.md](docs/input_scanners/anonymize.md)
- [docs/input_scanners/prompt_injection.md](docs/input_scanners/prompt_injection.md)
- [docs/input_scanners/toxicity.md](docs/input_scanners/toxicity.md)
- [docs/output_scanners/sensitive.md](docs/output_scanners/sensitive.md)
- [docs/output_scanners/toxicity.md](docs/output_scanners/toxicity.md)
- [llm_guard/input_scanners/__init__.py](llm_guard/input_scanners/__init__.py)
- [llm_guard/input_scanners/anonymize.py](llm_guard/input_scanners/anonymize.py)
- [llm_guard/input_scanners/anonymize_helpers/__init__.py](llm_guard/input_scanners/anonymize_helpers/__init__.py)
- [llm_guard/input_scanners/anonymize_helpers/analyzer.py](llm_guard/input_scanners/anonymize_helpers/analyzer.py)
- [llm_guard/input_scanners/anonymize_helpers/ner_mapping.py](llm_guard/input_scanners/anonymize_helpers/ner_mapping.py)
- [llm_guard/input_scanners/prompt_injection.py](llm_guard/input_scanners/prompt_injection.py)
- [llm_guard/input_scanners/util.py](llm_guard/input_scanners/util.py)
- [llm_guard/output_scanners/__init__.py](llm_guard/output_scanners/__init__.py)
- [llm_guard/output_scanners/code.py](llm_guard/output_scanners/code.py)
- [llm_guard/output_scanners/sensitive.py](llm_guard/output_scanners/sensitive.py)
- [llm_guard/output_scanners/toxicity.py](llm_guard/output_scanners/toxicity.py)
- [llm_guard/output_scanners/util.py](llm_guard/output_scanners/util.py)
- [llm_guard/util.py](llm_guard/util.py)
- [tests/input_scanners/test_anonymize.py](tests/input_scanners/test_anonymize.py)
- [tests/input_scanners/test_prompt_injection.py](tests/input_scanners/test_prompt_injection.py)

</details>



Input Scanners are the first line of defense in LLM Guard, validating and sanitizing user prompts before they reach the language model. Each scanner implements a common `scan(prompt: str)` interface that returns a tuple of `(sanitized_prompt, is_valid, risk_score)`.

Sources: [llm_guard/input_scanners/__init__.py:1-40]()

## Overview

LLM Guard provides **15 input scanners** organized into three functional categories:

| Category | Scanners | Purpose |
|----------|----------|---------|
| **Security** | `Anonymize`, `PromptInjection`, `Secrets`, `InvisibleText` | Detect and mitigate security threats including PII exposure, injection attacks, credential leaks, and hidden text manipulation |
| **Quality** | `Gibberish`, `Toxicity`, `Sentiment`, `Language` | Filter low-quality content including nonsensical text, toxic language, negative sentiment, and unsupported languages |
| **Policy** | `BanTopics`, `BanCode`, `BanCompetitors`, `BanSubstrings`, `Code`, `Regex`, `TokenLimit` | Enforce organizational policies by blocking prohibited topics, code, competitors, substrings, or enforcing token limits |

Each scanner inherits from the base `Scanner` class defined in [llm_guard/input_scanners/base.py]() and returns three values:
- **sanitized_prompt** (str): The modified or original prompt text
- **is_valid** (bool): Whether the prompt passes validation (`True` = safe, `False` = blocked)
- **risk_score** (float): Confidence score from -1.0 (safe) to 1.0 (high risk)

**Input Scanner Processing Flow**

```mermaid
flowchart LR
    UserPrompt["User Prompt"] --> scan["scanner.scan(prompt)"]
    scan --> tuple["(sanitized_prompt, is_valid, risk_score)"]
    
    tuple --> validCheck{"is_valid?"}
    validCheck -->|"True"| toLLM["Forward to LLM"]
    validCheck -->|"False"| block["Block or Modify"]
    
    block --> riskScore["risk_score: 0.0 to 1.0"]
    toLLM --> riskScore2["risk_score: -1.0 to 0.0"]
```

Sources: [llm_guard/input_scanners/prompt_injection.py:169-195](), [llm_guard/input_scanners/anonymize.py:350-396](), [llm_guard/util.py:134-144]()

## Scanner Architecture

All input scanners inherit from the abstract `Scanner` class and implement the `scan(prompt: str)` method. This enables sequential composition in scanner pipelines where each scanner processes the sanitized output of the previous scanner.

**Scanner Class Hierarchy**

```mermaid
classDiagram
    class Scanner {
        <<abstract>>
        +scan(prompt: str) tuple[str, bool, float]
    }
    
    Scanner <|-- PromptInjection
    Scanner <|-- Anonymize
    Scanner <|-- Secrets
    Scanner <|-- Toxicity
    Scanner <|-- BanTopics
    Scanner <|-- BanCode
    Scanner <|-- Code
    Scanner <|-- Gibberish
    Scanner <|-- Language
    Scanner <|-- Sentiment
    Scanner <|-- BanCompetitors
    Scanner <|-- BanSubstrings
    Scanner <|-- InvisibleText
    Scanner <|-- Regex
    Scanner <|-- TokenLimit
    
    class PromptInjection {
        -_threshold: float
        -_model: Model
        -_pipeline: Pipeline
        -_match_type: MatchType
        +__init__(threshold, match_type, use_onnx)
        +scan(prompt) tuple
    }
    
    class Anonymize {
        -_vault: Vault
        -_entity_types: list
        -_analyzer: AnalyzerEngine
        -_threshold: float
        +__init__(vault, entity_types, recognizer_conf, use_onnx)
        +scan(prompt) tuple
    }
    
    class Toxicity {
        -_threshold: float
        -_match_type: MatchType
        -_pipeline: Pipeline
        +__init__(threshold, match_type, use_onnx)
        +scan(prompt) tuple
    }
```

Scanners can be instantiated dynamically using `get_scanner_by_name(scanner_name, scanner_config)` defined in [llm_guard/input_scanners/util.py:21-80]().

Sources: [llm_guard/input_scanners/__init__.py:1-40](), [llm_guard/input_scanners/util.py:21-80](), [llm_guard/input_scanners/base.py]()

## Complete Scanner Catalog

### Security Scanners

#### PromptInjection

Detects prompt injection attacks using the DeBERTa v3 transformer model. Supports five matching strategies via the `MatchType` enum: `FULL`, `SENTENCE`, `TRUNCATE_HEAD_TAIL`, `TRUNCATE_TOKEN_HEAD_TAIL`, and `CHUNKS`.

**PromptInjection.scan() Processing**

```mermaid
flowchart TD
    prompt["prompt: str"] --> getInputs["match_type.get_inputs(prompt)"]
    getInputs --> inputsList["inputs: list[str]"]
    
    inputsList --> pipeline["self._pipeline(inputs)"]
    pipeline --> results["results: list[dict]"]
    
    results --> loop["for result in results"]
    loop --> extractScore["injection_score = result['score'] if label=='INJECTION'"]
    extractScore --> thresholdCheck{"injection_score > self._threshold?"}
    
    thresholdCheck -->|"Yes"| returnInvalid["return (prompt, False, calculate_risk_score())"]
    thresholdCheck -->|"No"| continue["continue to next result"]
    continue --> loop
    
    loop --> returnValid["return (prompt, True, calculate_risk_score())"]
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `Model` | `V2_MODEL` | Pre-trained model configuration (V1, V2, or V2_SMALL) |
| `threshold` | `float` | `0.92` | Minimum score to flag as injection |
| `match_type` | `MatchType` | `MatchType.FULL` | Text splitting strategy |
| `use_onnx` | `bool` | `False` | Enable ONNX runtime optimization |

Available models: `V1_MODEL` (deberta-v3-base), `V2_MODEL` (deberta-v3-base-v2), `V2_SMALL_MODEL` (deberta-v3-small-v2) defined in [llm_guard/input_scanners/prompt_injection.py:25-71]().

Sources: [llm_guard/input_scanners/prompt_injection.py:74-195](), [tests/input_scanners/test_prompt_injection.py:6-495](), [docs/input_scanners/prompt_injection.md:1-98]()

#### Anonymize

Identifies and redacts personally identifiable information (PII) using NER models and regex patterns. Stores original values in a `Vault` instance for later deanonymization.

**Anonymize.scan() Entity Detection Flow**

```mermaid
flowchart TD
    prompt["prompt: str"] --> analyzer["self._analyzer.analyze(text, language, entities)"]
    analyzer --> results["analyzer_results: list[RecognizerResult]"]
    
    results --> conflicts["_remove_conflicts_and_get_text_manipulation_data()"]
    conflicts --> merge["_merge_entities_with_whitespace_between()"]
    merge --> merged["merged_results: list[RecognizerResult]"]
    
    merged --> anonymize["_anonymize(prompt, merged_results, vault, use_faker)"]
    anonymize --> sanitized["sanitized_prompt: str"]
    
    sanitized --> check{"prompt != sanitized_prompt?"}
    check -->|"Yes"| storeVault["vault.append((placeholder, value))"]
    storeVault --> returnInvalid["return (preamble + sanitized, False, risk_score)"]
    check -->|"No"| returnValid["return (prompt, True, -1.0)"]
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `vault` | `Vault` | Required | Storage for PII mappings |
| `entity_types` | `list[str]` | `DEFAULT_ENTITY_TYPES` | PII types to detect (see table below) |
| `recognizer_conf` | `NERConfig` | `DEBERTA_AI4PRIVACY_v2_CONF` | NER model configuration |
| `hidden_names` | `list[str]` | `[]` | Custom entities to redact as `[REDACTED_CUSTOM_N]` |
| `allowed_names` | `list[str]` | `None` | Entities to skip anonymization |
| `use_faker` | `bool` | `False` | Generate fake data instead of placeholders |
| `threshold` | `float` | `0.5` | Minimum confidence score |
| `use_onnx` | `bool` | `False` | Enable ONNX runtime |
| `language` | `str` | `"en"` | Language code (`"en"` or `"zh"`) |

**Default Entity Types** (from `DEFAULT_ENTITY_TYPES` in [llm_guard/input_scanners/anonymize.py:27-41]()):

| Entity Type | Example | Pattern Source |
|-------------|---------|----------------|
| `CREDIT_CARD` | `4111111111111111` | Regex + NER |
| `CRYPTO` | `1Lbcfr7sAHTD9CgdQo3HTMTkV8LK4ZnX71` | Regex |
| `EMAIL_ADDRESS` | `john@example.com` | Regex + NER |
| `IBAN_CODE` | `DE89370400440532013000` | Regex |
| `IP_ADDRESS` | `192.168.1.1` | Regex |
| `PERSON` | `John Doe` | NER |
| `PHONE_NUMBER` | `555-123-4567` | Regex + NER |
| `US_SSN` | `123-45-6789` | Regex + NER |
| `US_BANK_NUMBER` | Account numbers | Regex |
| `CREDIT_CARD_RE` | Credit cards (regex) | Regex |
| `UUID` | `550e8400-e29b-41d4-a716-446655440000` | Regex |
| `EMAIL_ADDRESS_RE` | Email (regex variant) | Regex |
| `US_SSN_RE` | SSN (regex variant) | Regex |

Available NER configs: `BERT_BASE_NER_CONF`, `BERT_LARGE_NER_CONF`, `BERT_ZH_NER_CONF`, `DEBERTA_AI4PRIVACY_v2_CONF`, `DISTILBERT_AI4PRIVACY_v2_CONF`, `DEBERTA_LAKSHYAKH93_CONF` defined in [llm_guard/input_scanners/anonymize_helpers/ner_mapping.py:18-362]().

Sources: [llm_guard/input_scanners/anonymize.py:46-396](), [llm_guard/input_scanners/anonymize_helpers/analyzer.py:110-160](), [tests/input_scanners/test_anonymize.py:29-244](), [docs/input_scanners/anonymize.md:1-137]()

#### Secrets

Detects exposed API keys, tokens, and credentials using the `detect-secrets` library. Supports 60+ secret types with three redaction modes: `REDACT_PARTIAL`, `REDACT_ALL`, and `REDACT_HASH`.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `redact_mode` | `str` | `REDACT_PARTIAL` | How to redact detected secrets |
| `plugins` | `list` | All available | Specific secret detection plugins to enable |

Common detected secrets: AWS keys, GitHub tokens, Azure credentials, Slack tokens, private keys, database connection strings.

Sources: [llm_guard/input_scanners/secrets.py](), [benchmarks/run.py:69-70]()

#### InvisibleText

Removes Unicode format control characters and zero-width characters that could be used for hidden prompt manipulation.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| None | - | - | No configuration parameters |

Detects characters in Unicode categories: `Cf` (format control), `Cc` (control), and specific zero-width characters.

Sources: [llm_guard/input_scanners/invisible_text.py](), [benchmarks/run.py:57-58]()

### Quality Scanners

#### Toxicity

Classifies prompts as toxic or non-toxic using `unitary/unbiased-toxic-roberta` transformer model. Supports sentence-level and full-text matching.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `Model` | Default toxicity model | HuggingFace model for classification |
| `threshold` | `float` | `0.7` | Minimum score to flag as toxic |
| `match_type` | `MatchType` | `MatchType.FULL` | `FULL` or `SENTENCE` |
| `use_onnx` | `bool` | `False` | Enable ONNX runtime |

Sources: [llm_guard/input_scanners/toxicity.py](), [benchmarks/run.py:78-79](), [docs/input_scanners/toxicity.md:1-66]()

#### Gibberish

Detects nonsensical or gibberish text using a classifier model to identify low-quality prompts.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `Model` | Default gibberish model | Classification model |
| `threshold` | `float` | `0.7` | Minimum score to flag as gibberish |
| `use_onnx` | `bool` | `False` | Enable ONNX runtime |

Sources: [llm_guard/input_scanners/gibberish.py](), [benchmarks/run.py:54-55]()

#### Sentiment

Analyzes prompt sentiment to filter negative or inappropriate emotional content.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `threshold` | `float` | `-0.5` | Maximum negative sentiment allowed |

Sources: [llm_guard/input_scanners/sentiment.py](), [benchmarks/run.py:72-73]()

#### Language

Validates that prompts are in supported languages using language detection models.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `valid_languages` | `list[str]` | Required | List of allowed language codes (e.g., `["en", "es"]`) |
| `model` | `Model` | Default language detector | Language detection model |
| `threshold` | `float` | `0.7` | Minimum confidence for language detection |
| `use_onnx` | `bool` | `False` | Enable ONNX runtime |

Sources: [llm_guard/input_scanners/language.py](), [benchmarks/run.py:60-61]()

### Policy Scanners

#### BanTopics

Blocks prompts containing prohibited topics using zero-shot classification models.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `topics` | `list[str]` | Required | Topics to ban (e.g., `["violence", "hate speech"]`) |
| `model` | `Model` | Default zero-shot model | DeBERTa or other zero-shot classifier |
| `threshold` | `float` | `0.75` | Minimum score to flag topic match |
| `use_onnx` | `bool` | `False` | Enable ONNX runtime |

Sources: [llm_guard/input_scanners/ban_topics.py](), [benchmarks/run.py:48-49]()

#### BanCode

Detects and blocks code snippets in specific programming languages.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `languages` | `list[str]` | All languages | Languages to detect |
| `is_blocked` | `bool` | `True` | Whether detected languages are blocked or allowed |
| `model` | `Model` | Default code detector | Programming language classifier |
| `threshold` | `float` | `0.5` | Minimum confidence for detection |
| `use_onnx` | `bool` | `False` | Enable ONNX runtime |

Sources: [llm_guard/input_scanners/ban_code.py](), [benchmarks/run.py:32-33]()

#### Code

Similar to `BanCode`, detects code in prompts. Can be configured to allow or block specific languages.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `languages` | `list[str]` | Required | Programming languages to match |
| `is_blocked` | `bool` | `True` | Block or allow mode |
| `threshold` | `float` | `0.5` | Detection confidence threshold |
| `use_onnx` | `bool` | `False` | Enable ONNX runtime |

Sources: [llm_guard/input_scanners/code.py](), [benchmarks/run.py:51-52]()

#### BanCompetitors

Detects mentions of competitor organizations using NER models.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `competitors` | `list[str]` | Required | List of competitor names |
| `threshold` | `float` | `0.5` | NER confidence threshold |
| `redact` | `bool` | `False` | Replace competitor names with `[REDACTED]` |
| `use_onnx` | `bool` | `False` | Enable ONNX runtime |

Sources: [llm_guard/input_scanners/ban_competitors.py](), [benchmarks/run.py:35-40]()

#### BanSubstrings

Blocks prompts containing specific substrings with word or string matching modes.

**BanSubstrings MatchType Processing**

```mermaid
flowchart TD
    prompt["prompt: str"] --> matchTypeCheck{"self._match_type"}
    
    matchTypeCheck -->|"MatchType.STR"| strMatch["Check substring anywhere:\nif substring in prompt.lower()"]
    matchTypeCheck -->|"MatchType.WORD"| wordBoundary["Check word boundaries:\nre.search(r'\\bword\\b', prompt)"]
    
    strMatch --> found{"Match found?"}
    wordBoundary --> found
    
    found -->|"Yes"| redactCheck{"self._redact?"}
    found -->|"No"| valid["return (prompt, True, -1.0)"]
    
    redactCheck -->|"True"| replace["prompt = prompt.replace(match, '[REDACTED]')"]
    redactCheck -->|"False"| noReplace["Keep original prompt"]
    
    replace --> invalid["return (prompt, False, 1.0)"]
    noReplace --> invalid
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `substrings` | `list[str]` | Required | Substrings to ban |
| `match_type` | `MatchType` | `MatchType.STR` | `STR` (substring) or `WORD` (whole word) |
| `case_sensitive` | `bool` | `False` | Enable case-sensitive matching |
| `redact` | `bool` | `False` | Replace matches with `[REDACTED]` |
| `contains_all` | `bool` | `False` | Require all substrings to match |

Predefined lists available: `PROMPT_STOP_SUBSTRINGS` contains common injection patterns.

Sources: [llm_guard/input_scanners/ban_substrings.py](), [benchmarks/run.py:42-46]()

#### Regex

Applies custom regex patterns for flexible content filtering.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `patterns` | `list[str]` | Required | Regex patterns to match |
| `is_blocked` | `bool` | `True` | Block matched patterns or require them |
| `match_type` | `MatchType` | `MatchType.SEARCH` | `SEARCH` or `FULLMATCH` |
| `redact` | `bool` | `False` | Replace matches with `[REDACTED]` |

Sources: [llm_guard/input_scanners/regex.py](), [benchmarks/run.py:66-67]()

#### TokenLimit

Enforces maximum token count limits on prompts to prevent excessive input length.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `limit` | `int` | Required | Maximum number of tokens allowed |
| `encoding_name` | `str` | `"cl100k_base"` | Tiktoken encoding to use |

Sources: [llm_guard/input_scanners/token_limit.py](), [benchmarks/run.py:75-76]()

#### EmotionDetection

Detects specific emotional tones in prompts (not shown in benchmarks but present in imports).

Sources: [llm_guard/input_scanners/emotion_detection.py](), [llm_guard/input_scanners/__init__.py:9]()

## Common Patterns and Integration

### Scanner Return Values

All scanners return a 3-tuple following the same contract. The `calculate_risk_score(score, threshold)` utility in [llm_guard/util.py:134-144]() normalizes scores to the range `[-1.0, 1.0]`:

- **Before threshold**: Negative risk scores indicate safety
- **After threshold**: Positive risk scores indicate danger

```python
# Risk score calculation (from util.py)
if score > threshold:
    risk_score = (score - threshold) / (1 - threshold)  # 0.0 to 1.0
else:
    risk_score = (score - threshold) / threshold  # -1.0 to 0.0
```

**Risk Score Interpretation**

```mermaid
flowchart LR
    safe["-1.0: Completely Safe"] --> belowThreshold["-0.5: Below Threshold"]
    belowThreshold --> nearThreshold["0.0: Near Threshold"]
    nearThreshold --> aboveThreshold["0.5: Above Threshold"]
    aboveThreshold --> dangerous["1.0: High Risk"]
```

Sources: [llm_guard/util.py:134-144]()

### Scanner Composition Patterns

Scanners can be chained in pipelines where each processes the sanitized output of the previous scanner. Two common patterns:

**Pattern 1: Sequential Processing**

```mermaid
flowchart LR
    RawPrompt["Raw Prompt"] --> S1["PromptInjection.scan()"]
    S1 --> S2["Anonymize.scan()"]
    S2 --> S3["Secrets.scan()"]
    S3 --> S4["BanTopics.scan()"]
    S4 --> Final["Final Sanitized Prompt"]
    
    S1 -.->|"is_valid=False"| Block1["Block"]
    S2 -.->|"is_valid=False"| Block2["Block"]
    S3 -.->|"is_valid=False"| Block3["Block"]
    S4 -.->|"is_valid=False"| Block4["Block"]
```

**Pattern 2: Dynamic Scanner Loading**

```mermaid
flowchart TD
    config["scanners.yml\nor Dict[str, Dict]"] --> loop["for name, cfg in config"]
    loop --> factory["get_scanner_by_name(name, cfg)"]
    factory --> instance["scanner: Scanner"]
    instance --> scanners["scanners: list[Scanner]"]
    
    scanners --> prompt["prompt: str"]
    prompt --> forLoop["for scanner in scanners"]
    forLoop --> scan["prompt, valid, score = scanner.scan(prompt)"]
    scan --> check{"valid?"}
    check -->|"False"| break["break early"]
    check -->|"True"| forLoop
```

Sources: [llm_guard/input_scanners/util.py:21-80](), [benchmarks/run.py:26-81]()

## Integrating Multiple Scanners

Input scanners can be chained together to create comprehensive protection layers. Each scanner processes the prompt sequentially, with the sanitized output of one scanner becoming the input to the next.

```mermaid
flowchart LR
    subgraph "Input Scanner Pipeline"
        direction LR
        Prompt([Raw Prompt]) --> Scanner1["Prompt Injection"]
        Scanner1 -->|"sanitized"| Scanner2["Anonymize"]
        Scanner2 -->|"sanitized"| Scanner3["Secrets"]
        Scanner3 -->|"sanitized"| Scanner4["Ban Substrings"]
        Scanner4 --> SanitizedPrompt([Final Sanitized Prompt])
        
        Scanner1 -->|"invalid"| Block1["Blocked/Modified"]
        Scanner2 -->|"invalid"| Block2["Blocked/Modified"]
        Scanner3 -->|"invalid"| Block3["Blocked/Modified"]
        Scanner4 -->|"invalid"| Block4["Blocked/Modified"]
    end
```

Example of chaining scanners:
```python
from llm_guard.input_scanners import PromptInjection, Anonymize, Secrets
from llm_guard.vault import Vault

# Initialize scanners
vault = Vault()
scanners = [
    PromptInjection(threshold=0.5),
    Anonymize(vault=vault),
    Secrets()
]

# Process prompt through scanner chain
prompt = "original user prompt"
valid = True
risk_score = -1.0

for scanner in scanners:
    prompt, scan_valid, scan_score = scanner.scan(prompt)
    valid = valid and scan_valid
    risk_score = max(risk_score, scan_score)
    
    # Optional early exit if prompt is invalid
    if not valid:
        break

# Now prompt contains the fully sanitized version
```

Sources: [llm_guard/util.py:132-142]()

## Common Utilities and Support Components

The input scanners are supported by several shared utilities and components:

1. **Vault** - Stores original values of anonymized entities for potential deanonymization later.
2. **TransformersHelpers** - Provides utilities for loading and using transformer models.
3. **Model** - Configuration class for model loading and parameters.
4. **Regex Patterns** - Predefined patterns for sensitive data detection.

```mermaid
flowchart TD
    subgraph "Scanner Support Components"
        direction TB
        
        subgraph "Models"
            Model["Model Configuration"] --> HF["HuggingFace Models"]
            Model --> OnnxRuntime["ONNX Runtime"]
        end
        
        subgraph "Vault"
            VaultStore["Entity Storage"] --> Anonymize
            VaultStore --> Deanonymize
        end
        
        subgraph "Utilities"
            RegexPatterns["Regex Pattern Library"]
            CalculateRisk["Risk Score Calculation"]
            TokenizationHelpers["Tokenization Utilities"]
        end
        
        InputScanners --> Model
        InputScanners --> VaultStore
        InputScanners --> RegexPatterns
        InputScanners --> CalculateRisk
        InputScanners --> TokenizationHelpers
    end
```

Sources: [llm_guard/util.py:132-143](), [llm_guard/input_scanners/anonymize_helpers/ner_mapping.py:1-362]()

## Conclusion

Input Scanners form a critical first line of defense in the LLM Guard security toolkit. By validating and sanitizing prompts before they reach the language model, these scanners help prevent security vulnerabilities, protect sensitive information, and ensure high-quality interactions.

The scanner framework's modular design allows for flexible configuration and composition, enabling developers to tailor their security measures to specific use cases and requirements.

For information about scanning LLM outputs, see [Output Scanners](#2.2), and for information about anonymization and deanonymization workflows, see [The Vault System](#2.3).

---

