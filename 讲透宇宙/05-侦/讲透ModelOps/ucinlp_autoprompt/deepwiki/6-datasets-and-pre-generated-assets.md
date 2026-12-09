<!-- source: DeepWiki mcp.deepwiki.com · repo ucinlp/autoprompt · page 6 Datasets and Pre-generated Assets · fetched 2026-11-28 -->

# Datasets and Pre-generated Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/bert-mouth.png](app/assets/bert-mouth.png)
- [app/assets/sst2_dev.jsonl](app/assets/sst2_dev.jsonl)
- [app/assets/sst2_train.jsonl](app/assets/sst2_train.jsonl)
- [app/assets/template.png](app/assets/template.png)
- [prompts/fact_retrieval_bert_prompts.jsonl](prompts/fact_retrieval_bert_prompts.jsonl)
- [prompts/fact_retrieval_roberta_prompts.jsonl](prompts/fact_retrieval_roberta_prompts.jsonl)
- [prompts/relation_extraction_bert_prompts.jsonl](prompts/relation_extraction_bert_prompts.jsonl)
- [prompts/relation_extraction_roberta_prompts.jsonl](prompts/relation_extraction_roberta_prompts.jsonl)

</details>



This section documents the datasets, pre-generated prompt templates, and static assets included with the AutoPrompt system. These assets provide ready-to-use data for training and evaluation, as well as pre-optimized prompts for common tasks and models.

For information about the core data processing utilities that load and transform these assets, see [Data Processing Infrastructure](#3). For details about how these assets are used in the interactive demo, see [Interactive Demo Application](#2).

## Asset Structure Overview

The AutoPrompt repository includes several categories of assets organized across different directories:

```mermaid
graph TD
    subgraph "Asset Categories"
        SST2["SST-2 Dataset<br/>app/assets/*.jsonl"]
        PROMPTS["Pre-generated Prompts<br/>prompts/*.jsonl"] 
        IMAGES["Static Images<br/>app/assets/*.png"]
    end
    
    subgraph "Data Loading Pipeline"
        LOAD_TRIGGER["load_trigger_dataset()"]
        LOAD_CLASS["load_classification_dataset()"]
        TEMPLATE["TriggerTemplatizer"]
    end
    
    subgraph "Core System Integration"
        CREATE["create_trigger.py"]
        DEMO["Streamlit Demo<br/>app/run.py"]
        EVAL["Model Evaluation"]
    end
    
    SST2 --> LOAD_CLASS
    SST2 --> DEMO
    PROMPTS --> TEMPLATE
    PROMPTS --> EVAL
    IMAGES --> DEMO
    
    LOAD_CLASS --> CREATE
    LOAD_TRIGGER --> CREATE
    TEMPLATE --> CREATE
    
    style SST2 fill:#e8f5e8
    style PROMPTS fill:#fff3e0
    style IMAGES fill:#f3e5f5
```

Sources: [app/assets/sst2_train.jsonl:1-33](), [app/assets/sst2_dev.jsonl:1-33](), [prompts/fact_retrieval_bert_prompts.jsonl:1-42](), [prompts/fact_retrieval_roberta_prompts.jsonl:1-42]()

## SST-2 Sentiment Analysis Dataset

The Stanford Sentiment Treebank version 2 (SST-2) dataset is included for sentiment classification tasks. This binary classification dataset contains movie review sentences labeled as positive ("good") or negative ("bad").

### File Structure

| File | Purpose | Records | Format |
|------|---------|---------|---------|
| `app/assets/sst2_train.jsonl` | Training data | ~32 (truncated) | JSONL |
| `app/assets/sst2_dev.jsonl` | Development/validation data | ~32 (truncated) | JSONL |

### Data Schema

Each record follows this JSON structure:

```json
{
    "label": "good|bad",
    "idx": "unique_identifier", 
    "sentence": "text_content"
}
```

**Example records:**
```json
{"label": "bad", "idx": "61123", "sentence": "in its yearning for the days "}
{"label": "good", "idx": "23159", "sentence": "of riveting set pieces "}
{"label": "bad", "idx": "27987", "sentence": "( swimfan ) falls victim to sloppy plotting , an insultingly unbelievable final act and a villainess who is too crazy to be interesting . "}
```

### Integration with AutoPrompt

```mermaid
graph LR
    subgraph "SST-2 Data Files"
        TRAIN["sst2_train.jsonl<br/>Training Examples"]
        DEV["sst2_dev.jsonl<br/>Development Examples"]
    end
    
    subgraph "Data Processing"
        LOADER["load_classification_dataset()<br/>autoprompt/utils.py"]
        TEMPLATEIZER["TriggerTemplatizer<br/>Template Application"]
        COLLATOR["Collator<br/>Batch Processing"]
    end
    
    subgraph "Model Interface"
        TOKENIZER["HuggingFace Tokenizer<br/>Text → Token IDs"]
        MODEL["Language Model<br/>BERT/RoBERTa"]
        PREDICT["PredictWrapper<br/>Classification Output"]
    end
    
    TRAIN --> LOADER
    DEV --> LOADER
    LOADER --> TEMPLATEIZER
    TEMPLATEIZER --> COLLATOR
    COLLATOR --> TOKENIZER
    TOKENIZER --> MODEL
    MODEL --> PREDICT
```

The SST-2 data is loaded through the `load_classification_dataset()` function and processed with sentiment-specific label mappings like `{"0": ["worse"], "1": ["wonderful"]}` for prompt-based classification.

Sources: [app/assets/sst2_train.jsonl:1-33](), [app/assets/sst2_dev.jsonl:1-33]()

## Pre-generated Prompt Templates

The `prompts/` directory contains optimized prompt templates for different models and tasks, generated through previous AutoPrompt training runs. These provide starting points for common knowledge probing and relation extraction scenarios.

### Available Prompt Collections

| File | Model | Task | Relations |
|------|-------|------|-----------|
| `fact_retrieval_bert_prompts.jsonl` | BERT | Fact Retrieval | 41 relation types |
| `fact_retrieval_roberta_prompts.jsonl` | RoBERTa | Fact Retrieval | 41 relation types |
| `relation_extraction_bert_prompts.jsonl` | BERT | Relation Extraction | 39 relation types |
| `relation_extraction_roberta_prompts.jsonl` | RoBERTa | Relation Extraction | 39 relation types |

### Template Schema

Each prompt template follows this structure:

```json
{
    "relation": "wikidata_property_id",
    "template": "template_string_with_placeholders"
}
```

Templates use `[X]` and `[Y]` as entity placeholders, with optimized trigger tokens inserted at strategic positions.

### Example Templates

**BERT Fact Retrieval:**
```json
{"relation": "P1001", "template": "[X]vik nationwide disabilities policing within [Y]."}
{"relation": "P101", "template": "[X] probability earliest fame totaled studying [Y]."}
{"relation": "P103", "template": "[X]PA communerug speaks proper [Y]."}
```

**RoBERTa Relation Extraction:**
```json
{"relation": "P1001", "template": "[X] congratulated killers counterparts residing outage [Y] ."}
{"relation": "P101", "template": "[X]itations illustratingModern‐ risked [Y] ."}
{"relation": "P103", "template": "[X] website canceled learn languageposition [Y] ."}
```

### Relation Coverage

The templates cover common Wikidata relations including:

- **P17**: Country/territory relations
- **P19/P20**: Birth/death place
- **P27**: Nationality/citizenship  
- **P106**: Occupation
- **P136**: Genre classification
- **P159**: Headquarters location
- **P264**: Record label
- **P463**: Organization membership

### Template Loading and Usage

```mermaid
graph TD
    subgraph "Prompt Template Files"
        BERT_FACT["fact_retrieval_bert_prompts.jsonl"]
        ROBERTA_FACT["fact_retrieval_roberta_prompts.jsonl"] 
        BERT_REL["relation_extraction_bert_prompts.jsonl"]
        ROBERTA_REL["relation_extraction_roberta_prompts.jsonl"]
    end
    
    subgraph "Template Processing"
        LOAD["JSON Line Loading"]
        PARSE["Template Parsing<br/>[X], [Y] Placeholders"]
        SELECT["Relation Selection<br/>By Property ID"]
    end
    
    subgraph "AutoPrompt Integration"
        TEMPLATE_CLASS["TriggerTemplatizer<br/>Template Application"]
        REPLACE["replace_trigger_tokens()<br/>Token Substitution"]
        MODEL_INPUT["Model Input Generation"]
    end
    
    BERT_FACT --> LOAD
    ROBERTA_FACT --> LOAD  
    BERT_REL --> LOAD
    ROBERTA_REL --> LOAD
    
    LOAD --> PARSE
    PARSE --> SELECT
    SELECT --> TEMPLATE_CLASS
    TEMPLATE_CLASS --> REPLACE
    REPLACE --> MODEL_INPUT
```

These pre-generated templates can be used directly for evaluation or as initialization for new trigger optimization runs, providing substantial time savings over training from scratch.

Sources: [prompts/fact_retrieval_bert_prompts.jsonl:1-42](), [prompts/fact_retrieval_roberta_prompts.jsonl:1-42](), [prompts/relation_extraction_bert_prompts.jsonl:1-40](), [prompts/relation_extraction_roberta_prompts.jsonl:1-40]()

## Static Demo Assets  

The demo application includes visual assets for the user interface:

| File | Purpose | Usage |
|------|---------|-------|
| `app/assets/bert-mouth.png` | BERT model illustration | Streamlit interface |
| `app/assets/template.png` | Template visualization | UI documentation |

These PNG files provide visual context in the interactive demo interface, helping users understand the AutoPrompt process and model architecture.

Sources: [app/assets/bert-mouth.png:1-10](), [app/assets/template.png:1-10]()

## Data Format Integration

All dataset and prompt assets integrate with the core AutoPrompt data processing pipeline through standardized loaders and formatters:

```mermaid
graph LR
    subgraph "Asset Types"
        CLASSIFICATION["Classification Data<br/>SST-2 JSONL"]
        TEMPLATES["Template Data<br/>Prompt JSONL"] 
        IMAGES["Static Assets<br/>PNG Files"]
    end
    
    subgraph "Loading Functions"
        LOAD_CLASS["load_classification_dataset()"]
        LOAD_TRIGGER["load_trigger_dataset()"]
        STREAMLIT_LOAD["st.image()"]
    end
    
    subgraph "Processing Pipeline"
        UTILS["autoprompt/utils.py<br/>Data Utilities"]
        TEMPLATEIZER["TriggerTemplatizer<br/>Template Processing"]
        COLLATOR["Collator<br/>Batching"]
    end
    
    CLASSIFICATION --> LOAD_CLASS
    TEMPLATES --> LOAD_TRIGGER  
    IMAGES --> STREAMLIT_LOAD
    
    LOAD_CLASS --> UTILS
    LOAD_TRIGGER --> UTILS
    UTILS --> TEMPLATEIZER
    TEMPLATEIZER --> COLLATOR
```

The assets support both command-line usage through the core AutoPrompt algorithms and interactive usage through the Streamlit demo application, providing flexibility for different use cases and workflows.

Sources: [app/assets/sst2_train.jsonl:1-33](), [prompts/fact_retrieval_bert_prompts.jsonl:1-42](), [app/assets/bert-mouth.png:1-10]()

---

