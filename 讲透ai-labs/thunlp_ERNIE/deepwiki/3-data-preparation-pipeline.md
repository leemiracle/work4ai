<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/ERNIE · page 3 Data Preparation Pipeline · fetched 2026-11-19 -->

# Data Preparation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/create_instances.py](code/create_instances.py)
- [pretrain_data/extract.py](pretrain_data/extract.py)
- [pretrain_data/wiki_entity](pretrain_data/wiki_entity)
- [pretrain_data/wiki_token](pretrain_data/wiki_token)

</details>



The data preparation pipeline transforms raw Wikipedia dumps into training-ready instances for ERNIE pre-training. This system processes Wikipedia content to extract both textual information and entity knowledge, creating training data that integrates natural language understanding with structured knowledge from knowledge graphs.

For information about the core ERNIE model architecture that consumes this prepared data, see [Knowledge-Enhanced BERT Model](#2.1). For details about the actual pre-training process, see [Pre-training](#4.1).

## Overview

The data preparation pipeline consists of several sequential stages that transform Wikipedia content into binary training instances suitable for knowledge-enhanced pre-training:

**Wikipedia Processing Flow**
```mermaid
graph TD
    A["enwiki-latest-pages-articles.xml.bz2"] --> B["WikiExtractor.py"]
    B --> C["Clean HTML Documents"]
    C --> D["extract.py"]
    D --> E["pretrain_data/ann/ Annotated Files"]
    
    F["utils.py get_anchors"] --> G["all_anchors_name.json"]
    G --> H["create_anchor.py"]
    H --> I["anchor2id.txt"]
    
    E --> J["create_ids.py"]
    I --> J
    J --> K["pretrain_data/raw/ Token/Entity Files"]
    
    K --> L["create_instances.py"]
    M["kg_embed/entity2id.txt"] --> L
    L --> N["pretrain_data/data/ Binary Instances"]
    
    N --> O["merge.py"]
    O --> P["pretrain_data/merge/ Final Training Data"]
```

Sources: High-level system diagrams, [pretrain_data/extract.py](), [code/create_instances.py]()

## Wikipedia Content Extraction

The pipeline begins by processing Wikipedia dumps to extract clean textual content while preserving entity link information.

### WikiExtractor Processing

The `WikiExtractor.py` tool converts compressed Wikipedia XML dumps into clean HTML documents, removing MediaWiki markup while preserving article structure and hyperlinks.

### Entity Link Extraction

The `extract.py` script processes WikiExtractor output to extract entity information:

**Entity Extraction Process**
```mermaid
graph LR
    A["pretrain_data/output/ HTML Files"] --> B["extract.py"]
    B --> C["BeautifulSoup Parser"]
    C --> D["Extract Anchor Links"]
    D --> E["Format Entity Mappings"]
    E --> F["pretrain_data/ann/ Annotated Files"]
    
    G["HTML <a> tags"] --> H["anchor text + href"]
    H --> I["[_map_] separated pairs"]
    I --> J["[_end_] separated entries"]
```

The extraction process:
1. Parses HTML documents using BeautifulSoup
2. Extracts all `<a>` tags to identify entity mentions
3. Maps anchor text to Wikipedia URLs
4. Formats output with special separators for downstream processing

Sources: [pretrain_data/extract.py:27-43]()

## Entity ID Mapping

Entity mentions must be mapped to consistent knowledge graph identifiers for model training.

### Anchor to Entity Mapping

The system creates mappings between Wikipedia anchor text and Wikidata entity IDs:

| Component | Purpose | Output Format |
|-----------|---------|---------------|
| `get_anchors` function | Extract unique anchor texts | JSON list of anchor strings |
| `create_anchor.py` | Query MediaWiki API for entity IDs | `anchor_text \t entity_id` |
| `anchor2id.txt` | Final anchor-to-ID mappings | Tab-separated mapping file |

### Entity Embedding Integration

The pipeline integrates pre-computed entity embeddings from the knowledge graph:

- `kg_embed/entity2id.txt`: Maps entity names to integer IDs
- `kg_embed/entity2vec.vec`: 100-dimensional entity embeddings

Sources: [code/create_instances.py:50-59]()

## Training Instance Creation

The `create_instances.py` script generates training instances that combine masked language modeling with entity prediction tasks.

### Input Processing

**Training Instance Creation Flow**
```mermaid
graph TD
    A["input_file_token"] --> B["Token Sequences"]
    C["input_file_entity"] --> D["Entity ID Sequences"]
    E["kg_embed/entity2id.txt"] --> F["Entity Mapping Dict"]
    
    B --> G["create_training_instances"]
    D --> G
    F --> G
    
    G --> H["create_instances_from_document"]
    H --> I["Sequence Pair Creation"]
    I --> J["Masked LM Predictions"]
    J --> K["Binary Dataset Output"]
```

### Instance Generation Strategy

The system creates training instances using several key techniques:

**Sequence Pair Construction**: Each training instance consists of two text segments (A and B) following BERT's approach, with 50% probability of using random next sentence for Next Sentence Prediction (NSP) task.

**Entity Processing**: Entity sequences are aligned with token sequences, with special handling:
- Unknown entities marked as `-1`
- Consecutive identical entities deduplicated (e.g., `Q123 Q123 Q123` becomes `d[Q123] -1 -1`)
- Entity masks generated to identify valid entity positions

**Masked Language Modeling**: Tokens are masked with 15% probability using the standard BERT masking strategy:
- 80% replaced with `[MASK]` token (ID 103)
- 10% kept unchanged
- 10% replaced with random vocabulary token

Sources: [code/create_instances.py:44-99](), [code/create_instances.py:211-248]()

### Output Format

Training instances are serialized as concatenated integer tensors:

```
[input_ids] + [input_mask] + [segment_ids] + [masked_lm_labels] + [entity] + [entity_mask] + [next_sentence_label]
```

Each instance contains:
- `input_ids`: Tokenized input with `[CLS]`, `[SEP]` tokens
- `input_mask`: Attention mask for valid positions
- `segment_ids`: Segment labels (0 for segment A, 1 for segment B)
- `masked_lm_labels`: Labels for masked positions (-1 for unmasked)
- `entity`: Entity ID sequence aligned with tokens
- `entity_mask`: Binary mask for valid entity positions
- `next_sentence_label`: Binary NSP label

**Training Instance Structure**
```mermaid
graph LR
    A["[CLS]"] --> B["Segment A Tokens"]
    B --> C["[SEP]"]
    C --> D["Segment B Tokens"]
    D --> E["[SEP]"]
    
    F["Entity -1"] --> G["Segment A Entities"]
    G --> H["Entity -1"]
    H --> I["Segment B Entities"]
    I --> J["Entity -1"]
    
    style A fill:#f9f9f9
    style C fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#e8f5e8
    style H fill:#e8f5e8
    style J fill:#e8f5e8
```

Sources: [code/create_instances.py:175-204]()

## Data Quality Control

The pipeline implements several quality control mechanisms:

### Entity Density Filtering

Training instances must contain at least 5 valid entities to ensure sufficient knowledge integration:

```python
if len([x for x in entity if x > -1]) >= 5:
    ds.add_item(torch.IntTensor(...))
```

### Sequence Length Management

The system handles variable sequence lengths through:
- Target sequence length sampling (with `short_seq_prob` for shorter sequences)
- Truncation of overly long sequence pairs
- Padding to `max_seq_length` for batch processing

### Entity Alignment Validation

Entity sequences are validated to ensure proper alignment with token sequences, with assertion checks throughout the processing pipeline.

Sources: [code/create_instances.py:203-204](), [code/create_instances.py:252-266]()

## Output Dataset Format

The final output uses the `indexed_dataset` format for efficient loading during training:

| File Extension | Content |
|----------------|---------|
| `.bin` | Binary tensor data |
| `.idx` | Index mapping for efficient random access |

This format enables memory-mapped dataset loading during training, supporting efficient batch sampling for large-scale pre-training.

Sources: [code/create_instances.py:48](), [code/create_instances.py:276](), [code/create_instances.py:100]()

---

