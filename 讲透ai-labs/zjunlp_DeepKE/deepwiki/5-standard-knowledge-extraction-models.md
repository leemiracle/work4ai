<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/DeepKE · page 5 Standard Knowledge Extraction Models · fetched 2026-11-19 -->

# Standard Knowledge Extraction Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_CNSCHEMA.md](README_CNSCHEMA.md)
- [README_CNSCHEMA_CN.md](README_CNSCHEMA_CN.md)
- [example/ae/standard/README.md](example/ae/standard/README.md)
- [example/ae/standard/README_CN.md](example/ae/standard/README_CN.md)
- [example/ae/standard/conf/model/lm.yaml](example/ae/standard/conf/model/lm.yaml)
- [example/ae/standard/predict.py](example/ae/standard/predict.py)
- [example/ae/standard/run.py](example/ae/standard/run.py)
- [example/ner/standard/README.md](example/ner/standard/README.md)
- [example/ner/standard/README_CN.md](example/ner/standard/README_CN.md)
- [example/ner/standard/run_bert.py](example/ner/standard/run_bert.py)
- [example/ner/standard/w2ner/README.md](example/ner/standard/w2ner/README.md)
- [example/ner/standard/w2ner/README_CN.md](example/ner/standard/w2ner/README_CN.md)
- [example/re/prepare-data/README.md](example/re/prepare-data/README.md)
- [example/re/prepare-data/README_CN.md](example/re/prepare-data/README_CN.md)
- [example/re/prepare-data/ds_label_data.py](example/re/prepare-data/ds_label_data.py)
- [example/re/standard/README.md](example/re/standard/README.md)
- [example/re/standard/README_CN.md](example/re/standard/README_CN.md)
- [example/re/standard/conf/config.yaml](example/re/standard/conf/config.yaml)
- [example/re/standard/conf/model/lm.yaml](example/re/standard/conf/model/lm.yaml)
- [example/re/standard/conf/train.yaml](example/re/standard/conf/train.yaml)
- [example/re/standard/predict.py](example/re/standard/predict.py)
- [example/re/standard/run.py](example/re/standard/run.py)
- [pics/architectures.png](pics/architectures.png)
- [pics/logo.png](pics/logo.png)
- [pics/logo_cnschema.png](pics/logo_cnschema.png)
- [pics/logo_zju_klab.png](pics/logo_zju_klab.png)
- [src/deepke/attribution_extraction/standard/tools/dataset.py](src/deepke/attribution_extraction/standard/tools/dataset.py)
- [src/deepke/attribution_extraction/standard/utils/nnUtils.py](src/deepke/attribution_extraction/standard/utils/nnUtils.py)
- [src/deepke/relation_extraction/standard/tools/dataset.py](src/deepke/relation_extraction/standard/tools/dataset.py)
- [src/deepke/relation_extraction/standard/utils/nnUtils.py](src/deepke/relation_extraction/standard/utils/nnUtils.py)

</details>



This page documents the traditional knowledge extraction models implemented in DeepKE for tasks including Named Entity Recognition (NER), Relation Extraction (RE), and Attribute Extraction (AE). These standard models are designed for scenarios with sufficient labeled data, as opposed to the few-shot learning approaches covered in other sections or the LLM-based approaches in [LLM-based Knowledge Extraction](#4).

## Model Overview

DeepKE's standard knowledge extraction modules provide multiple model architectures for each extraction task. These models range from traditional neural network approaches (CNN, RNN) to transformer-based architectures, allowing users to select the most appropriate model for their specific requirements.

```mermaid
flowchart LR
    subgraph "Standard Knowledge Extraction Models"
        NER["Named Entity Recognition"]
        RE["Relation Extraction"]
        AE["Attribute Extraction"]
    end
    
    subgraph "NER Models"
        BiLSTM-CRF
        BERT-NER["BERT for NER"]
        W2NER
    end
    
    subgraph "RE Models"
        CNN/PCNN
        BiLSTM-RE["BiLSTM for RE"]
        Transformer-RE["Transformer"]
        GCN["Graph Convolutional Network"]
        Capsule
        BERT-RE["BERT for RE"]
    end
    
    subgraph "AE Models"
        CNN-AE["CNN/PCNN"]
        BiLSTM-AE["BiLSTM"]
        Transformer-AE["Transformer"]
        GCN-AE["GCN"]
        Capsule-AE["Capsule"]
        BERT-AE["BERT"]
    end
    
    NER --- BiLSTM-CRF & BERT-NER & W2NER
    RE --- CNN/PCNN & BiLSTM-RE & Transformer-RE & GCN & Capsule & BERT-RE
    AE --- CNN-AE & BiLSTM-AE & Transformer-AE & GCN-AE & Capsule-AE & BERT-AE
```

Sources:
- [example/ner/standard/README.md](example/ner/standard/README.md)
- [example/re/standard/README.md](example/re/standard/README.md)
- [example/ae/standard/README.md](example/ae/standard/README.md)

## Common Architecture and Workflow

All standard knowledge extraction models in DeepKE follow a similar workflow despite their architectural differences:

```mermaid
flowchart LR
    subgraph "DeepKE Standard Extraction Pipeline"
        direction LR
        Data[("Raw Text Data")] --> Preprocess["Data Preprocessing"]
        Preprocess --> Features["Feature Representation"]
        Features --> Training["Model Training"]
        Features --> Inference["Model Inference"]
        Training --> Model[("Trained Model")]
        Model --> Inference
        Inference --> Extraction["Extraction Results"]
        
        subgraph "Model Architectures"
            Traditional["Traditional Neural Networks"]
            PLM["Pre-trained Language Models"]
        end
        
        Traditional -.- CNN & RNN & GCN & Capsule
        PLM -.- BERT
        
        Training --- Model_Selection["Model Selection"]
        Model_Selection --- Traditional & PLM
    end
    
    style Data fill:#f9f9f9,stroke:#333
    style Model fill:#f9f9f9,stroke:#333
```

Sources:
- [example/re/standard/run.py](example/re/standard/run.py)
- [example/ner/standard/run_bert.py](example/ner/standard/run_bert.py)
- [example/ae/standard/run.py](example/ae/standard/run.py)

### Key Components

1. **Data Preprocessing**: Converts raw text into formats suitable for model input, including tokenization and feature extraction
2. **Feature Representation**: Transforms preprocessed data into tensor representations
3. **Model Selection**: Allows users to choose from various architectures
4. **Training/Inference**: Trains models on labeled data or uses trained models for extraction
5. **Extraction Results**: Outputs structured information (entities, relations, or attributes)

## Named Entity Recognition (NER) Models

Named Entity Recognition identifies and classifies named entities (like persons, organizations, locations) in text. DeepKE provides three main architectures for standard NER:

### BiLSTM-CRF

The BiLSTM-CRF model combines bidirectional LSTM with Conditional Random Fields for sequence labeling. This architecture is particularly effective for capturing contextual information and enforcing valid tag sequences.

```mermaid
flowchart TD
    subgraph "BiLSTM-CRF Architecture"
        direction TB
        Input["Input Text"] --> Embedding["Word Embedding"]
        Embedding --> BiLSTM["Bidirectional LSTM"]
        BiLSTM --> CRF["Conditional Random Field"]
        CRF --> Output["Entity Tags"]
    end
```

Sources:
- [src/deepke/name_entity_re/standard/models/BiLSTM_CRF.py](src/deepke/name_entity_re/standard/models/BiLSTM_CRF.py)
- [example/ner/standard/README_CN.md](example/ner/standard/README_CN.md)

### BERT-based NER

The BERT-based NER model fine-tunes the pre-trained BERT model for token classification. It leverages the contextual representations from BERT and adds a classification layer for NER tagging.

```mermaid
flowchart TD
    subgraph "BERT-based NER Architecture"
        direction TB
        Input["Input Text"] --> Tokenizer["BERT Tokenizer"]
        Tokenizer --> BERT["BERT Encoder"]
        BERT --> Classification["Token Classification Layer"]
        Classification --> Output["Entity Tags"]
    end
```

Sources:
- [example/ner/standard/run_bert.py](example/ner/standard/run_bert.py)
- [src/deepke/name_entity_re/standard/models/InferBert.py](src/deepke/name_entity_re/standard/models/InferBert.py)

### W2NER

W2NER (Word-to-Word Named Entity Recognition) is a novel approach that models NER as word-word relation classification. It can handle flat, nested, and discontinuous entities simultaneously.

```mermaid
flowchart TD
    subgraph "W2NER Architecture"
        direction TB
        Input["Input Text"] --> Embedding["Word Embedding"]
        Embedding --> Encoder["Encoder Layer"]
        Encoder --> BiaffineLayer["Biaffine Layer"]
        BiaffineLayer --> RelationMatrix["Word-Word Relation Matrix"]
        RelationMatrix --> Decoder["Entity Decoder"]
        Decoder --> Entities["Extracted Entities"]
    end
```

Sources:
- [example/ner/standard/w2ner/README.md](example/ner/standard/w2ner/README.md)
- [example/ner/standard/w2ner/README_CN.md](example/ner/standard/w2ner/README_CN.md)

### Performance Comparison

| Model | Precision | Recall | F1 Score | Inference Speed (People's Daily) |
|-------|-----------|--------|----------|----------------------------------|
| BERT  | 91.15%    | 93.68% | 92.40%   | 106s                             |
| BiLSTM-CRF | 92.11% | 88.56% | 90.29% | 39s                             |
| W2NER | 96.76%    | 96.11% | 96.43%   | -                                |

Sources:
- [example/ner/standard/README.md](example/ner/standard/README.md)

## Relation Extraction (RE) Models

Relation Extraction identifies semantic relationships between entities in text. DeepKE supports several architectures for standard RE:

### CNN/PCNN

The CNN/PCNN model uses convolutional neural networks to capture local features for relation extraction. PCNN (Piecewise CNN) divides the sentence into three segments based on the positions of the two entities, applying pooling separately to better capture entity-specific information.

```mermaid
flowchart TD
    subgraph "CNN/PCNN Architecture"
        direction TB
        Input["Input Text + Entity Positions"] --> Embedding["Word Embedding + Position Embedding"]
        Embedding --> Convolution["Convolution Layers"]
        Convolution --> Pooling["(Piecewise) Max Pooling"]
        Pooling --> FC["Fully Connected Layers"]
        FC --> Output["Relation Classification"]
    end
```

Sources:
- [example/re/standard/predict.py:90-102](example/re/standard/predict.py:90-102)

### BiLSTM

The BiLSTM model uses bidirectional LSTM to capture sequential information for relation extraction, effectively modeling long-distance dependencies between entities.

```mermaid
flowchart TD
    subgraph "BiLSTM Architecture"
        direction TB
        Input["Input Text + Entity Positions"] --> Embedding["Word Embedding + Position Embedding"]
        Embedding --> BiLSTM["Bidirectional LSTM"]
        BiLSTM --> Attention["Attention Mechanism"]
        Attention --> FC["Fully Connected Layers"]
        FC --> Output["Relation Classification"]
    end
```

Sources:
- [example/re/standard/predict.py:90-102](example/re/standard/predict.py:90-102)

### GCN

The GCN model leverages Graph Convolutional Networks to model dependency parsing trees, capturing syntactic information for relation extraction.

```mermaid
flowchart TD
    subgraph "GCN Architecture"
        direction TB
        Input["Input Text + Entity Positions"] --> Embedding["Word Embedding + Position Embedding"]
        Embedding --> DependencyParsing["Dependency Parsing"]
        DependencyParsing --> AdjacencyMatrix["Adjacency Matrix"]
        AdjacencyMatrix --> GCNLayers["GCN Layers"]
        GCNLayers --> Pooling["Pooling"]
        Pooling --> FC["Fully Connected Layers"]
        FC --> Output["Relation Classification"]
    end
```

Sources:
- [example/re/standard/predict.py:90-102](example/re/standard/predict.py:90-102)
- [example/re/standard/README.md:73-74](example/re/standard/README.md:73-74)

### Transformer and Capsule

DeepKE also supports Transformer and Capsule networks for relation extraction:

- **Transformer** uses self-attention mechanisms to capture contextual relationships
- **Capsule Networks** model hierarchical relationships between features using dynamic routing

### Pre-trained Language Models (BERT)

The BERT-based RE model fine-tunes pre-trained language models for relation classification.

```mermaid
flowchart TD
    subgraph "BERT for Relation Extraction"
        direction TB
        Input["Input Text + Entity Markers"] --> Tokenizer["BERT Tokenizer"]
        Tokenizer --> BERT["BERT Encoder"]
        BERT --> Pooling["Pooled Representation"]
        Pooling --> FC["Fully Connected Layers"]
        FC --> Output["Relation Classification"]
    end
```

Sources:
- [example/re/standard/conf/model/lm.yaml](example/re/standard/conf/model/lm.yaml)
- [example/re/standard/predict.py:101-102](example/re/standard/predict.py:101-102)

## Attribute Extraction (AE) Models

Attribute Extraction identifies descriptive properties of entities. DeepKE supports similar model architectures for AE as it does for RE:

### Supported Architectures

- CNN/PCNN
- BiLSTM
- Transformer
- GCN
- Capsule
- Pre-trained Language Models (BERT)

The implementation of these models for attribute extraction follows a similar pattern to relation extraction, but with a focus on entity-attribute pairs rather than entity-entity relationships.

```mermaid
flowchart TD
    subgraph "Attribute Extraction Architecture"
        direction TB
        Input["Input Text + Entity Position + Attribute Value Position"] --> Embedding["Word & Position Embedding"]
        Embedding --> ModelEncoder["Model Encoder (CNN/RNN/Transformer/GCN/Capsule/BERT)"]
        ModelEncoder --> Representation["Contextual Representation"]
        Representation --> Classification["Attribute Classification"]
        Classification --> Output["Attribute Type"]
    end
```

Sources:
- [example/ae/standard/predict.py:90-97](example/ae/standard/predict.py:90-97)
- [example/ae/standard/run.py:35-42](example/ae/standard/run.py:35-42)

## Data Processing and Configuration

### Data Formats and Preprocessing

DeepKE supports various data formats including JSON, CSV, and TXT. The preprocessing pipeline includes:

1. Text tokenization
2. Entity/position marking
3. Feature extraction
4. Conversion to tensor format

For standard NER:
```
Text: "张冬梅，女，汉族，1968年2月生，河南淇县人"
Label: [('张', 'B-PER'), ('冬', 'I-PER'), ('梅', 'I-PER'), ('，', 'O'), ('女', 'O'), ('，', 'O'), ('汉', 'B-NATION'), ('族', 'I-NATION'), ...]
```

For standard RE:
```
{
  "sentence": "歌曲《人生长路》出自刘德华国语专辑《男人的爱》，由李泉作词作曲，2001年出行发版",
  "head": "男人的爱",
  "tail": "人生长路",
  "relation": "所属专辑"
}
```

Sources:
- [example/ner/standard/predict.py](example/ner/standard/predict.py)
- [example/re/standard/predict.py:45-78](example/re/standard/predict.py:45-78)
- [src/deepke/relation_extraction/standard/tools/dataset.py](src/deepke/relation_extraction/standard/tools/dataset.py)

### Configuration System

DeepKE uses Hydra for configuration management, allowing users to easily customize model parameters:

```mermaid
flowchart LR
    subgraph "Configuration System"
        direction LR
        ConfigFiles["Configuration Files (.yaml)"] --> Hydra["Hydra Configuration Manager"]
        Hydra --> ModelConfig["Model Configuration"]
        Hydra --> TrainingConfig["Training Configuration"]
        Hydra --> DataConfig["Data Processing Configuration"]
        
        ModelConfig --> ModelSelection["Model Selection & Parameters"]
        TrainingConfig --> TrainingParameters["Learning Rate, Batch Size, etc."]
        DataConfig --> DataParameters["Preprocessing Parameters"]
        
        ModelSelection & TrainingParameters & DataParameters --> Pipeline["DeepKE Pipeline"]
    end
```

Sources:
- [example/re/standard/conf/config.yaml](example/re/standard/conf/config.yaml)
- [example/re/standard/conf/train.yaml](example/re/standard/conf/train.yaml)
- [example/re/standard/conf/model/lm.yaml](example/re/standard/conf/model/lm.yaml)

### Key Configuration Parameters

**Model Configuration**:
- `model_name`: Model architecture to use (cnn, rnn, transformer, capsule, gcn, lm)
- `lm_file`: Path to pre-trained language model (for lm model)
- `hidden_size`: Hidden dimension size
- `dropout`: Dropout rate

**Training Configuration**:
- `batch_size`: Number of samples per batch
- `learning_rate`: Learning rate for optimization
- `epoch`: Number of training epochs
- `early_stopping_patience`: Patience for early stopping

**Data Configuration**:
- `chinese_split`: Whether to perform Chinese word segmentation
- `max_seq_length`: Maximum sequence length
- `pos_limit`: Position embedding limit

Sources:
- [example/re/standard/conf/train.yaml](example/re/standard/conf/train.yaml)
- [example/re/standard/conf/model/lm.yaml](example/re/standard/conf/model/lm.yaml)

## Usage Examples

### Training a Model

To train a standard model, users can run the corresponding script with their desired configuration:

For NER:
```bash
# Train BERT-based NER model
python run_bert.py

# Train BiLSTM-CRF model
python run_lstmcrf.py

# Train W2NER model
cd w2ner
python run.py
```

For RE/AE:
```bash
# Train relation/attribute extraction model
python run.py
```

The training process includes:
1. Data preprocessing
2. Model initialization
3. Training loop with validation
4. Early stopping based on validation performance
5. Model saving

Sources:
- [example/ner/standard/README.md:82-102](example/ner/standard/README.md:82-102)
- [example/re/standard/README.md:49-59](example/re/standard/README.md:49-59)
- [example/ae/standard/README.md:50-59](example/ae/standard/README.md:50-59)

### Inference with Trained Models

To perform inference with trained models:

```bash
# Predict with trained model
python predict.py
```

The prediction process includes:
1. Loading the trained model
2. Preprocessing input text
3. Model inference
4. Post-processing output to obtain structured information

For example, in relation extraction:
```
Input: "歌曲《人生长路》出自刘德华国语专辑《男人的爱》，由李泉作词作曲，2001年出行发版"
Entity Pair: "男人的爱" and "人生长路"
Output Relation: "所属专辑" (confidence: 0.99)
```

Sources:
- [example/re/standard/predict.py:79-170](example/re/standard/predict.py:79-170)
- [example/ner/standard/README.md:111-115](example/ner/standard/README.md:111-115)

## Chinese Knowledge Schema Support (cnSchema)

DeepKE provides pre-trained models for Chinese knowledge extraction (DeepKE-cnSchema), supporting 50 relation types and 28 entity types aligned with cnSchema. These pre-trained models allow for out-of-the-box knowledge extraction in Chinese without additional training.

### Supported Entity and Relation Types

**Entity Types**: Person, Location, Organization, Work, Event, etc.
**Relation Types**: Birth place, Nationality, Capital, Author, etc.

For specific entity and relation schemas, see the detailed documentation in README_CNSCHEMA.md.

Sources:
- [README_CNSCHEMA.md:145-196](README_CNSCHEMA.md:145-196)
- [README_CNSCHEMA_CN.md:145-198](README_CNSCHEMA_CN.md:145-198)

## Data Preparation and Labeling

For users with only raw text data and entity dictionaries but no labeled training data, DeepKE provides tools for automated data labeling:

1. **NER**: Dictionary-based entity labeling
2. **RE**: Distant supervision with relation triples

These tools help generate weakly supervised training data, which can be used to train standard models.

```mermaid
flowchart TD
    subgraph "Weak Supervision Data Preparation"
        RawText["Raw Text Data"] --> EntityRecognition["Dictionary-based Entity Recognition"]
        EntityRecognition --> EntityPairs["Entity Pairs Extraction"]
        EntityPairs --> DistantSupervision["Distant Supervision with Knowledge Base"]
        DistantSupervision --> LabeledData["Weakly Labeled Training Data"]
        LabeledData --> Training["Model Training"]
    end
```

Sources:
- [example/ner/standard/README.md:117-130](example/ner/standard/README.md:117-130)
- [example/re/prepare-data/README.md](example/re/prepare-data/README.md)
- [example/re/prepare-data/ds_label_data.py](example/re/prepare-data/ds_label_data.py)

## Conclusion

DeepKE's standard knowledge extraction models provide a comprehensive suite of approaches for named entity recognition, relation extraction, and attribute extraction tasks. These models range from traditional neural networks to transformer-based architectures, offering flexibility and performance for knowledge extraction in various scenarios.

The unified configuration system, standardized data flow, and consistent API design make it easy to experiment with different model architectures and hyperparameters. Additionally, pre-trained models for Chinese knowledge extraction provide off-the-shelf capabilities for users working with Chinese text.

For knowledge extraction in low-resource scenarios, see the few-shot learning modules, and for extraction from text and images, see the multimodal extraction modules.

---

