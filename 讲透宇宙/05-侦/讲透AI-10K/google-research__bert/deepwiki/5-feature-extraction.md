<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/bert · page 5 Feature Extraction · fetched 2026-11-19 -->

# Feature Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [extract_features.py](extract_features.py)

</details>



## Purpose and Scope

This document details how to extract contextual token embeddings from pre-trained BERT models. Feature extraction provides a way to generate rich, context-aware token representations without fine-tuning the entire model, which is useful for downstream applications where:
- You want to use BERT as a feature generator rather than fine-tuning
- You have memory constraints that prevent full model fine-tuning
- You need fixed representations for tokens in context

For information about fine-tuning BERT for specific tasks, see [Fine-tuning BERT](#4).

Sources: [README.md:731-763](), [extract_features.py:15-16]()

## Overview of Feature Extraction

Feature extraction is an important usage workflow in the BERT system that allows you to leverage the power of BERT's contextual representations without task-specific fine-tuning.

```mermaid
flowchart LR
    A["Raw Text"] --> B["Tokenization"]
    B --> C["Convert to Features"]
    C --> D["BERT Model"]
    D --> E["Extract Hidden Layers"]
    E --> F["Output JSON"]
    
    subgraph "extract_features.py"
        B
        C
        D
        E
        F
    end
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
```

When running feature extraction, BERT processes the input text through its transformer encoder stack and outputs vector representations from specified layers. Unlike fine-tuning, where the model parameters are updated for a specific task, feature extraction simply uses the pre-trained model as-is to generate representations.

Sources: [README.md:731-740](), [extract_features.py:147-207]()

## Using the Feature Extraction Script

The primary tool for feature extraction is the `extract_features.py` script, which processes text input and produces token-level embeddings from the specified BERT model layers.

### Basic Usage

```
python extract_features.py \
  --input_file=/path/to/input.txt \
  --output_file=/path/to/output.jsonl \
  --vocab_file=$BERT_BASE_DIR/vocab.txt \
  --bert_config_file=$BERT_BASE_DIR/bert_config.json \
  --init_checkpoint=$BERT_BASE_DIR/bert_model.ckpt \
  --layers=-1,-2,-3,-4 \
  --max_seq_length=128 \
  --batch_size=8
```

This command extracts features from the last four layers of the BERT model for each token in the input text.

Sources: [README.md:739-757](), [extract_features.py:343-411]()

### Input Format

The input file should contain one sentence or sentence pair per line. For sentence pairs (such as for question answering or entailment tasks), separate the sentences with the `|||` delimiter:

```
Who was Jim Henson ? ||| Jim Henson was a puppeteer
```

For single sentences, simply place one per line without any delimiter.

Sources: [README.md:743-746](), [extract_features.py:319-340]()

## Feature Extraction Process

The feature extraction process involves several steps, from text input to obtaining the final embeddings.

```mermaid
flowchart TD
    A["Input Text"] --> B["read_examples()"]
    B --> C["InputExample Objects"]
    C --> D["convert_examples_to_features()"]
    D --> E["InputFeatures Objects"]
    E --> F["input_fn_builder()"]
    F --> G["TensorFlow Dataset"]
    G --> H["model_fn_builder()"]
    H --> I["BertModel"]
    I --> J["get_all_encoder_layers()"]
    J --> K["Selected Layer Outputs"]
    K --> L["JSON Output"]
    
    subgraph "Data Processing"
        B
        C
        D
        E
    end
    
    subgraph "Model Inference"
        F
        G
        H
        I
        J
        K
    end
    
    subgraph "Output Generation"
        L
    end
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
    style G fill:#f9f9f9,stroke:#333
    style H fill:#f9f9f9,stroke:#333
    style I fill:#f9f9f9,stroke:#333
    style J fill:#f9f9f9,stroke:#333
    style K fill:#f9f9f9,stroke:#333
    style L fill:#f9f9f9,stroke:#333
```

### 1. Input Processing

The script first reads the input text using `read_examples()` to create `InputExample` objects, which contain:
- A unique ID
- Text A (first sentence)
- Text B (optional second sentence)

```python
class InputExample(object):
  def __init__(self, unique_id, text_a, text_b):
    self.unique_id = unique_id
    self.text_a = text_a
    self.text_b = text_b
```

Sources: [extract_features.py:81-86](), [extract_features.py:319-340]()

### 2. Feature Conversion

The `convert_examples_to_features()` function transforms the examples into BERT-compatible features:
- Tokenizes text using the BERT tokenizer
- Adds special tokens ([CLS], [SEP])
- Truncates sequences to fit maximum length
- Generates input_ids, input_mask, and input_type_ids

```python
class InputFeatures(object):
  def __init__(self, unique_id, tokens, input_ids, input_mask, input_type_ids):
    self.unique_id = unique_id
    self.tokens = tokens
    self.input_ids = input_ids
    self.input_mask = input_mask
    self.input_type_ids = input_type_ids
```

Sources: [extract_features.py:89-97](), [extract_features.py:210-299]()

### 3. Model Inference

The script then:
- Builds a TensorFlow input function using `input_fn_builder()`
- Creates a BERT model using `model_fn_builder()`
- Runs inference to get hidden layer activations
- Extracts the specified layers (by default, the last 4 layers)

Sources: [extract_features.py:100-145](), [extract_features.py:147-207]()

### 4. Output Generation

Finally, the script formats the results into a JSON structure and writes to the output file.

Sources: [extract_features.py:387-410]()

## Output Structure

The output is a JSONL file (one JSON object per line) with the following structure:

```mermaid
classDiagram
    class OutputJSON {
        int linex_index
        Feature[] features
    }
    
    class Feature {
        string token
        Layer[] layers
    }
    
    class Layer {
        int index
        float[] values
    }
    
    OutputJSON "1" --> "*" Feature
    Feature "1" --> "*" Layer
```

Each line in the output file corresponds to one input line and contains:
- A `linex_index` (the unique ID of the input)
- A `features` array with entries for each token in the input

For each token, the output includes:
- The token text
- An array of layer data, each containing:
  - The layer index
  - An array of embedding values (the vector representation)

Here's an example of the output format:

```json
{
  "linex_index": 0,
  "features": [
    {
      "token": "[CLS]",
      "layers": [
        {"index": -1, "values": [0.123, 0.456, ...]},
        {"index": -2, "values": [0.234, 0.567, ...]}
      ]
    },
    {
      "token": "who",
      "layers": [
        {"index": -1, "values": [0.345, 0.678, ...]},
        {"index": -2, "values": [0.456, 0.789, ...]}
      ]
    }
    // ... and so on for each token
  ]
}
```

Sources: [extract_features.py:386-410](), [README.md:760-766]()

## Important Parameters

The `extract_features.py` script accepts several parameters to customize the feature extraction process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--input_file` | Path to input text file | (Required) |
| `--output_file` | Path to output JSON file | (Required) |
| `--layers` | Comma-separated list of layer indices to extract | `-1,-2,-3,-4` |
| `--max_seq_length` | Maximum sequence length | `128` |
| `--batch_size` | Batch size for predictions | `32` |
| `--vocab_file` | Path to BERT vocabulary file | (Required) |
| `--bert_config_file` | Path to BERT config file | (Required) |
| `--init_checkpoint` | Path to BERT model checkpoint | (Required) |
| `--do_lower_case` | Whether to lowercase input text | `True` |

The `--layers` parameter is particularly important as it determines which transformer layers are extracted. Layer indices are relative to the output end, with `-1` referring to the final hidden layer of the transformer.

Sources: [extract_features.py:30-78](), [README.md:754-757]()

## Practical Considerations

### Memory Usage

The output JSON files can be quite large, especially when extracting from multiple layers. By default, the output is about 15KB per input token. For long sequences or large datasets, carefully consider storage requirements.

### Alignment with Original Text

If you need to maintain alignment between original and tokenized words (for projecting labels), you should implement token mapping as shown in the Tokenization section of the README.

### Typical Use Cases

Common applications for BERT feature extraction include:
1. Creating input features for custom models
2. Analyzing token representations for linguistic research
3. Building visualization tools for contextual embeddings
4. Dimension reduction and clustering of word representations

Sources: [README.md:764-770](), [README.md:779-868]()

## Example Applications

Here are some ways BERT feature extraction can be used in downstream applications:

```mermaid
flowchart LR
    A["BERT Feature Extraction"] --> B["Word Sense Disambiguation"]
    A --> C["Named Entity Recognition"]
    A --> D["Text Clustering"]
    A --> E["Semantic Search"]
    A --> F["Custom NLP Pipelines"]
    
    B --> B1["Use embeddings to identify\nmeaning in context"]
    C --> C1["Use token embeddings as\nfeatures for NER models"]
    D --> D1["Cluster documents using\n[CLS] token embeddings"]
    E --> E1["Create semantic indexes\nfrom token embeddings"]
    F --> F1["Integrate with other\nNLP components"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
    style B1 fill:#f9f9f9,stroke:#333
    style C1 fill:#f9f9f9,stroke:#333
    style D1 fill:#f9f9f9,stroke:#333
    style E1 fill:#f9f9f9,stroke:#333
    style F1 fill:#f9f9f9,stroke:#333
```

Sources: [README.md:731-740]()

## Conclusion

Feature extraction is a powerful way to leverage BERT's pre-trained representations without task-specific fine-tuning. It provides a flexible middle ground between using static word embeddings (like Word2Vec or GloVe) and full model fine-tuning, allowing you to benefit from BERT's contextual awareness while maintaining computational efficiency.

Sources: [README.md:731-740](), [extract_features.py:15-16]()

---

