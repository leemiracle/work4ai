<!-- source: DeepWiki mcp.deepwiki.com · repo google/langextract · page 6 Examples and Use Cases · fetched 2026-11-19 -->

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [docs/examples/longer_text_example.md](docs/examples/longer_text_example.md)
- [docs/examples/medication_examples.md](docs/examples/medication_examples.md)
- [examples/notebooks/romeo_juliet_extraction.ipynb](examples/notebooks/romeo_juliet_extraction.ipynb)

</details>



This document provides practical examples demonstrating LangExtract's capabilities across different extraction scenarios, document sizes, model providers, and domains. Each example illustrates specific configuration patterns and best practices for common use cases.

For detailed API reference of the functions and parameters used in these examples, see [API Reference](#5). For information on configuring specific model providers, see [Provider Guide](#4). For creating custom extraction workflows, see [Extraction Pipeline](#3.1).

## Overview of Example Scenarios

LangExtract supports a wide range of extraction scenarios through configuration of parameters in the `lx.extract()` function. The examples in this section demonstrate different combinations of:

- **Document scale**: Single paragraphs to full-length novels [docs/examples/longer_text_example.md:3-3]().
- **Model providers**: Cloud-based (Gemini, OpenAI) and local (Ollama).
- **Domain specificity**: General text to specialized medical/clinical content [docs/examples/medication_examples.md:3-3]().
- **Language support**: English and non-English text with appropriate tokenizers.
- **Processing strategies**: Sequential passes, parallel processing, and chunking.

```mermaid
graph TB
    subgraph "Example Categories"
        LONG["Long Documents<br/>(6.1)"]
        OLLAMA["Ollama Local LLMs<br/>(6.2)"]
        CLOUD["Cloud Providers<br/>(6.3)"]
        DOMAIN["Domain-Specific<br/>(6.4)"]
        ADVANCED["Advanced Config<br/>(6.5)"]
    end
    
    subgraph "Core Configuration Parameters"
        MODEL["model_id<br/>Provider selection"]
        SCALE["extraction_passes<br/>max_workers<br/>max_char_buffer"]
        FORMAT["fence_output<br/>use_schema_constraints"]
        TOKEN["tokenizer<br/>UnicodeTokenizer"]
        RESOLVER["resolver_params<br/>Alignment config"]
    end
    
    subgraph "Code Entities"
        EXTRACT["lx.extract()<br/>Main entry point"]
        EXDATA["ExampleData<br/>Few-shot examples"]
        ANNOTDOC["AnnotatedDocument<br/>Result structure"]
        VIZ["lx.visualize()<br/>HTML generation"]
        IO["lx.io.save_annotated_documents()"]
    end
    
    LONG --> SCALE
    LONG --> EXTRACT
    
    OLLAMA --> MODEL
    OLLAMA --> FORMAT
    
    CLOUD --> MODEL
    CLOUD --> FORMAT
    
    DOMAIN --> EXDATA
    DOMAIN --> EXTRACT
    DOMAIN --> TOKEN
    
    ADVANCED --> RESOLVER
    ADVANCED --> MODEL
    
    EXTRACT --> ANNOTDOC
    ANNOTDOC --> IO
    ANNOTDOC --> VIZ
```

**Sources:** [docs/examples/medication_examples.md:1-20](), [docs/examples/longer_text_example.md:1-10]()

## Configuration Pattern Matrix

Different example scenarios require different configuration patterns. This table summarizes the key parameters and their typical values across use cases:

| Use Case | `model_id` | `fence_output` | `use_schema_constraints` | `tokenizer` | Key Parameters |
|----------|-----------|----------------|-------------------------|-------------|----------------|
| Long Documents | `gemini-3.5-flash` | `False` | `True` | `RegexTokenizer` | `extraction_passes=3`, `max_workers=20`, `max_char_buffer=1000` [docs/examples/longer_text_example.md:71-73]() |
| Ollama Local | `gemma2:2b` | `False` | `False` | `RegexTokenizer` | `model_url="http://localhost:11434"` |
| Cloud Providers | `gemini-2.5-pro` / `gpt-4o` | `False` / `True` | `True` / `False` | `RegexTokenizer` | `api_key` required |
| Medical Text | `gemini-2.5-pro` | `False` | `True` | `RegexTokenizer` | Domain-specific `ExampleData` [docs/examples/medication_examples.md:33-52]() |
| Japanese Text | `gemini-3.5-flash` | `False` | `True` | `UnicodeTokenizer` | `tokenizer=UnicodeTokenizer()` |

**Sources:** [docs/examples/longer_text_example.md:66-74](), [docs/examples/medication_examples.md:46-52]()

## Extraction Pipeline Configuration Flow

The following diagram shows how configuration parameters flow through the extraction pipeline and affect different processing stages:

```mermaid
graph TB
    subgraph "Configuration Input"
        MODELID["model_id parameter"]
        APIKEY["api_key parameter<br/>or environment variable"]
        LMPARAMS["language_model_params dict"]
        EXTPARAMS["extraction_passes<br/>max_workers<br/>max_char_buffer"]
        TOKPARAM["tokenizer parameter"]
        RESPARAM["resolver_params dict"]
    end
    
    subgraph "Provider Resolution Stage"
        FACTORY["factory.create_model()"]
        ROUTER["router.resolve()"]
        PROVIDER["GeminiLanguageModel<br/>OpenAILanguageModel<br/>OllamaLanguageModel"]
    end
    
    subgraph "Prompt Generation Stage"
        PROMPT["prompting.create_prompt()"]
        EXAMPLES["ExampleData instances"]
        VALIDATION["prompt_validation.validate_prompt_alignment()"]
    end
    
    subgraph "Inference Stage"
        INFER["provider.infer()"]
        SCHEMA["get_schema_class()"]
        FENCED["fence_output flag"]
        BATCH["gemini_batch.BatchConfig"]
    end
    
    subgraph "Resolution Stage"
        TOKENIZE["tokenizer.tokenize()"]
        RESOLVE["Resolver.resolve()"]
    end
    
    subgraph "Output Stage"
        ANNOTATE["Annotator.annotate_text()"]
        EXTRACTION["Extraction instances"]
        ANNOTDOC["AnnotatedDocument"]
    end
    
    MODELID --> FACTORY
    APIKEY --> FACTORY
    LMPARAMS --> FACTORY
    FACTORY --> ROUTER
    ROUTER --> PROVIDER
    
    EXAMPLES --> PROMPT
    EXAMPLES --> VALIDATION
    PROMPT --> INFER
    
    PROVIDER --> INFER
    SCHEMA -.->|if use_schema_constraints=True| INFER
    FENCED -.->|if fence_output=True| INFER
    
    EXTPARAMS -.->|Controls chunking and parallelism| INFER
    LMPARAMS -.->|Configures BatchConfig| BATCH
    BATCH -.->|Triggers Batch API| INFER
    
    TOKPARAM --> TOKENIZE
    RESPARAM --> RESOLVE
    
    INFER --> RESOLVE
    TOKENIZE --> RESOLVE
    
    RESOLVE --> ANNOTATE
    ANNOTATE --> EXTRACTION
    EXTRACTION --> ANNOTDOC
```

## Long Documents <a id="6.1"></a>

Processing long documents requires configuration adjustments to handle document size efficiently while maintaining extraction quality. The Romeo and Juliet example (approx. 44,000 tokens) demonstrates optimal settings. For details, see [Long Documents](#6.1).

### Key Parameters for Scale
- `extraction_passes=3`: Improves recall by performing independent extraction runs and merging non-overlapping results [docs/examples/longer_text_example.md:71-71](), [docs/examples/longer_text_example.md:154-158]().
- `max_workers=20`: Enables parallel processing of document chunks for speed [docs/examples/longer_text_example.md:72-72]().
- `max_char_buffer=1000`: Uses smaller context windows to improve accuracy by reducing the "needle-in-a-haystack" effect [docs/examples/longer_text_example.md:73-73]().

**Sources:** [docs/examples/longer_text_example.md:66-74](), [docs/examples/longer_text_example.md:154-157]()

## Using Local LLMs with Ollama <a id="6.2"></a>

Local inference with Ollama eliminates API key requirements and enables offline operation. LangExtract includes a built-in `OllamaLanguageModel` provider. For details, see [Using Local LLMs with Ollama](#6.2).

### Configuration Requirements
- **Model ID**: Any model pulled to Ollama (e.g., `gemma2:2b`).
- **Model URL**: Typically `http://localhost:11434`.
- **Fencing**: Often requires `fence_output=False` depending on the local model's instruction following.

## Using Cloud Providers <a id="6.3"></a>

Cloud-based models like Google Gemini and OpenAI GPT-4 offer high reasoning capabilities. For details, see [Using Cloud Providers](#6.3).

- **Gemini**: Recommended default (`gemini-3.5-flash`). Supports `use_schema_constraints=True` for robust structured output.
- **Vertex AI Batch**: Large workloads can use the Vertex AI Batch API via `BatchConfig` to reduce costs.
- **OpenAI**: Often requires `fence_output=True` as the parser expects JSON/YAML within markdown code fences.

## Domain-Specific and Non-English Examples <a id="6.4"></a>

Domain-specific extraction requires carefully crafted `ExampleData` instances. The medication extraction example shows how to link entities (medications) to their attributes (dosage, frequency) using the `attributes` dictionary. For non-English text, appropriate tokenizers are crucial. For details, see [Domain-Specific and Non-English Examples](#6.4).

### Medical Text Example
```python
# Example of grouping attributes to a medication
lx.data.Extraction(
    extraction_class="medication",
    extraction_text="Aspirin",
    attributes={"medication_group": "Aspirin"}
),
lx.data.Extraction(
    extraction_class="dosage",
    extraction_text="100mg",
    attributes={"medication_group": "Aspirin"}
)
```
[docs/examples/medication_examples.md:125-134]()

**Sources:** [docs/examples/medication_examples.md:19-164]()

### Non-English Text Example
- **UnicodeTokenizer**: Used for character-level tokenization in CJK languages to ensure precise alignment.

## Advanced Configuration <a id="6.5"></a>

Advanced scenarios involve fine-tuning the `resolver_params` for alignment or configuring Vertex AI for batch processing. For details, see [Advanced Configuration](#6.5).

- **Resolver Tuning**: Adjusting fuzzy matching thresholds and search distances.
- **Vertex AI Batch**: Enabling `language_model_params={"vertexai": True, "batch": {"enabled": True, "enable_caching": True}}` for cost-effective large-scale processing with GCS-based caching.

---

