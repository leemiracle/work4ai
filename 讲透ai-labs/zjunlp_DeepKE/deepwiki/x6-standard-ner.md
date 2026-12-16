<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/DeepKE · extra page Standard NER · fetched 2026-11-19 -->

# Standard NER

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/ae/standard/README.md](example/ae/standard/README.md)
- [example/ae/standard/README_CN.md](example/ae/standard/README_CN.md)
- [example/ae/standard/conf/model/lm.yaml](example/ae/standard/conf/model/lm.yaml)
- [example/ner/standard/README.md](example/ner/standard/README.md)
- [example/ner/standard/README_CN.md](example/ner/standard/README_CN.md)
- [example/ner/standard/conf/config.yaml](example/ner/standard/conf/config.yaml)
- [example/ner/standard/conf/hydra/model/bert.yaml](example/ner/standard/conf/hydra/model/bert.yaml)
- [example/ner/standard/conf/hydra/model/lstmcrf.yaml](example/ner/standard/conf/hydra/model/lstmcrf.yaml)
- [example/ner/standard/conf/train.yaml](example/ner/standard/conf/train.yaml)
- [example/ner/standard/predict.py](example/ner/standard/predict.py)
- [example/ner/standard/run_lstmcrf.py](example/ner/standard/run_lstmcrf.py)
- [example/ner/standard/w2ner/README.md](example/ner/standard/w2ner/README.md)
- [example/ner/standard/w2ner/README_CN.md](example/ner/standard/w2ner/README_CN.md)
- [example/re/prepare-data/README.md](example/re/prepare-data/README.md)
- [example/re/prepare-data/README_CN.md](example/re/prepare-data/README_CN.md)
- [example/re/prepare-data/ds_label_data.py](example/re/prepare-data/ds_label_data.py)
- [example/re/standard/README.md](example/re/standard/README.md)
- [example/re/standard/README_CN.md](example/re/standard/README_CN.md)
- [example/re/standard/conf/model/lm.yaml](example/re/standard/conf/model/lm.yaml)
- [src/deepke/name_entity_re/standard/models/BiLSTM_CRF.py](src/deepke/name_entity_re/standard/models/BiLSTM_CRF.py)
- [src/deepke/name_entity_re/standard/models/InferBert.py](src/deepke/name_entity_re/standard/models/InferBert.py)
- [src/deepke/name_entity_re/standard/models/__init__.py](src/deepke/name_entity_re/standard/models/__init__.py)
- [src/deepke/name_entity_re/standard/tools/__init__.py](src/deepke/name_entity_re/standard/tools/__init__.py)
- [src/deepke/name_entity_re/standard/tools/dataset.py](src/deepke/name_entity_re/standard/tools/dataset.py)
- [src/deepke/name_entity_re/standard/tools/preprocess.py](src/deepke/name_entity_re/standard/tools/preprocess.py)

</details>



## Purpose and Scope

This document covers the Standard Named Entity Recognition (NER) module of DeepKE, which provides supervised learning approaches for entity extraction with full training data. This module allows users to recognize and classify named entities such as person names, locations, organizations, and other custom entity types from text.

For few-shot NER with limited labeled data, see [Few-Shot NER](#5.1.2).  
For multi-modal NER combining text and images, see [Multimodal NER](#5.1.3).

Sources: [example/ner/standard/README.md:7-12](), [example/ner/standard/README_CN.md:9-14]()

## Overview

Standard NER is a supervised sequence labeling approach that identifies and classifies entities in text. The module supports three model architectures: BERT, BiLSTM-CRF, and W2NER, each with different performance characteristics and trade-offs. The system handles data preprocessing, model training, evaluation, and prediction workflows through a unified interface.

```mermaid
flowchart TB
    subgraph "Standard NER Module"
        Input["Input Text"] --> Preprocessing["Preprocessing"]
        Preprocessing --> Training["Model Training"]
        Preprocessing --> Inference["Model Inference"]
        
        subgraph "Models"
            BERT["BERT Model"]
            BiLSTM_CRF["BiLSTM-CRF Model"]
            W2NER["W2NER Model"]
        end
        
        Training --> |"Selects"| BERT & BiLSTM_CRF & W2NER
        BERT & BiLSTM_CRF & W2NER --> Inference
        Inference --> Output["Recognized Named Entities"]
        
        subgraph "Configuration"
            ModelConfig["Model Config\n(bert.yaml/lstmcrf.yaml)"]
            TrainConfig["Training Config\n(train.yaml)"]
            PredictConfig["Prediction Config\n(predict.yaml)"]
        end
        
        ModelConfig --> Training
        TrainConfig --> Training
        PredictConfig --> Inference
    end
```

Sources: [example/ner/standard/README.md:7-22](), [example/ner/standard/README_CN.md:9-25]()

## Performance Comparison

The Standard NER module provides different models with varying performance characteristics:

| Model        | Precision | Recall | F1 Score | Inference Speed (People's Daily Dataset) |
|--------------|----------|--------|----------|-----------------------------------------|
| BERT         | 91.15    | 93.68  | 92.40    | 106s                                    |
| BiLSTM-CRF   | 92.11    | 88.56  | 90.29    | 39s                                     |
| W2NER        | 96.76    | 96.11  | 96.43    | -                                       |

Sources: [example/ner/standard/README.md:16-22](), [example/ner/standard/README_CN.md:18-25]()

## Supported Models

### BiLSTM-CRF

BiLSTM-CRF combines a bidirectional LSTM for feature extraction with a Conditional Random Field (CRF) layer for optimal sequence labeling. The model is lighter and faster than transformer-based approaches with acceptable performance for many use cases.

```mermaid
graph TD
    subgraph "BiLSTM-CRF Model"
        Embed["Word Embedding Layer"] --> LSTM["Bidirectional LSTM"]
        LSTM --> Linear["Linear Layer"]
        Linear --> CRF["Conditional Random Field"]
        CRF --> Output["Entity Labels"]
    end
```

Sources: [src/deepke/name_entity_re/standard/models/BiLSTM_CRF.py:4-39]()

### BERT

The BERT model fine-tunes a pre-trained BERT model with a token classification head for NER tasks. It leverages contextual word representations for improved entity recognition accuracy.

```mermaid
graph TD
    subgraph "BERT NER Model"
        Input["Input Text"] --> Tokenize["BERT Tokenizer"]
        Tokenize --> CLSToken["Add [CLS] Token"]
        CLSToken --> SEPToken["Add [SEP] Token"]
        SEPToken --> PretrainedBERT["Pre-trained BERT"]
        PretrainedBERT --> Dropout["Dropout Layer"]
        Dropout --> Classifier["Token Classification Head"]
        Classifier --> Labels["Entity Labels"]
    end
```

Sources: [src/deepke/name_entity_re/standard/models/InferBert.py:16-36]()

### W2NER

W2NER (Word-to-Word Named Entity Recognition) is a unified approach that models NER as word-word relation classification, handling various entity types including nested and discontinuous entities. It offers the highest performance metrics among the three models.

```mermaid
graph TD
    subgraph "W2NER Model"
        Inputs["Input Text"] --> Encoder["Text Encoder"]
        Encoder --> NNWRelation["Next-Neighboring-Word Relations"]
        Encoder --> THWRelation["Tail-Head-Word Relations"]
        NNWRelation & THWRelation --> EntityRecognizer["Entity Recognizer"]
        EntityRecognizer --> Entities["Recognized Entities"]
    end
```

Sources: [example/ner/standard/w2ner/README.md:9-20](), [example/ner/standard/w2ner/README_CN.md:9-19]()

## Data Processing Pipeline

The Standard NER module uses a sophisticated pipeline to process input data for both training and inference:

```mermaid
flowchart TB
    subgraph "NER Data Processing Pipeline"
        TextData["Raw Text Data"] --> TextParsing["Text Parsing"]
        TextParsing --> Tokenization["Tokenization"]
        Tokenization --> FeatureExtraction["Feature Extraction"]
        FeatureExtraction --> SequenceLabeling["Sequence Labeling (BIO/BIOES)"]
        
        subgraph "Data Formats"
            JSON["JSON Format"]
            TXT["TXT Format (word, label pairs)"]
            DOCX["DOCX Format"]
        end
        
        JSON & TXT & DOCX --> Processor["NerProcessor"]
        Processor --> DatasetCreation["Dataset Creation"]
        DatasetCreation --> ModelInputFeatures["Model Input Features"]
        
        SequenceLabeling --> Processor
        
        ModelInputFeatures --> |"For Training"| TrainingData["Training Data"]
        ModelInputFeatures --> |"For Evaluation"| ValidationData["Validation Data"]
        ModelInputFeatures --> |"For Testing"| TestData["Test Data"]
    end
```

Sources: [src/deepke/name_entity_re/standard/tools/preprocess.py:14-158](), [src/deepke/name_entity_re/standard/tools/dataset.py:1-97]()

## Configuration System

The configuration system uses Hydra to manage various settings for models, training, and prediction:

```mermaid
flowchart LR
    subgraph "Configuration System"
        ConfigYAML["config.yaml\n(Main Config)"] --> ModelConfig["Model Configs"]
        ConfigYAML --> TrainYAML["train.yaml\n(Training Parameters)"]
        ConfigYAML --> PredictYAML["predict.yaml\n(Prediction Settings)"]
        
        subgraph "Model Configs"
            BertYAML["bert.yaml\n(BERT Settings)"]
            LSTMCrfYAML["lstmcrf.yaml\n(BiLSTM-CRF Settings)"]
            W2NerYAML["model.yaml\n(W2NER Settings)"]
        end
        
        Hydra["Hydra Framework"] --> ConfigYAML
        
        BertYAML & LSTMCrfYAML & W2NerYAML --> |"Selected based on"| ModelType["Model Type Setting"]
        ModelType --> RunScript["Run Script\n(run_bert.py/run_lstmcrf.py/run.py)"]
    end
```

Sources: [example/ner/standard/conf/config.yaml:1-14](), [example/ner/standard/conf/train.yaml:1-26](), [example/ner/standard/conf/hydra/model/bert.yaml:1-10](), [example/ner/standard/conf/hydra/model/lstmcrf.yaml:1-8]()

## Training Workflow

The training workflow for Standard NER varies slightly depending on the model being used:

### BERT Training

```mermaid
flowchart TB
    subgraph "BERT NER Training Workflow"
        BertConfig["bert.yaml Configuration"] --> RunBert["run_bert.py"]
        TrainConfig["train.yaml Parameters"] --> RunBert
        RunBert --> PreprocessData["Preprocess Data"]
        PreprocessData --> InitializeModel["Initialize BERT Model"]
        InitializeModel --> TrainEpochs["Training Epochs Loop"]
        TrainEpochs --> |"Each Epoch"| ForwardPass["Forward Pass"]
        ForwardPass --> LossCalculation["Loss Calculation"]
        LossCalculation --> Backpropagation["Backpropagation"]
        Backpropagation --> OptimizationStep["Optimization Step"]
        OptimizationStep --> Evaluation["Evaluation on Dev Set"]
        Evaluation --> |"Best F1"| SaveModel["Save Best Model"]
        TrainEpochs --> |"End of Training"| FinalEvaluation["Final Evaluation"]
    end
```

Sources: [example/ner/standard/README.md:84-91](), [example/ner/standard/README_CN.md:87-94]()

### BiLSTM-CRF Training

```mermaid
flowchart TB
    subgraph "BiLSTM-CRF Training Workflow"
        LSTMCRFConfig["lstmcrf.yaml Configuration"] --> RunLSTMCRF["run_lstmcrf.py"]
        TrainConfig["train.yaml Parameters"] --> RunLSTMCRF
        RunLSTMCRF --> BuildCorpus["Build Corpus & Vocabulary"]
        BuildCorpus --> InitializeModel["Initialize BiLSTM-CRF Model"]
        InitializeModel --> InitCRFParams["Initialize CRF Parameters"]
        InitCRFParams --> TrainEpochs["Training Epochs Loop"]
        TrainEpochs --> |"Each Epoch"| ForwardPass["Model Forward Pass"]
        ForwardPass --> CRFLoss["CRF Loss Calculation"]
        CRFLoss --> Backpropagation["Backpropagation"]
        Backpropagation --> OptimizationStep["Optimization Step"]
        OptimizationStep --> LRScheduler["Learning Rate Scheduler"]
        LRScheduler --> Evaluation["Evaluation on Dev Set"]
        Evaluation --> |"Best F1"| SaveModel["Save Best Model"]
    end
```

Sources: [example/ner/standard/run_lstmcrf.py:27-163]()

## Inference Process

The inference process for NER models allows users to apply trained models to new text:

```mermaid
flowchart LR
    subgraph "NER Inference Pipeline"
        InputText["Input Text"] --> ModelSelection["Model Selection\n(BERT/BiLSTM-CRF)"]
        ModelSelection --> LoadModel["Load Trained Model"]
        
        subgraph "BERT Inference"
            BERTPreprocess["Tokenize & Special Tokens"]
            BERTForward["BERT Forward Pass"]
            BERTPostprocess["Extract Valid Predictions"]
        end
        
        subgraph "BiLSTM-CRF Inference"
            LSTMPreprocess["Convert Words to IDs"]
            LSTMForward["BiLSTM Forward Pass"]
            CRFDecode["CRF Decoding"]
        end
        
        LoadModel --> |"If BERT"| BERTPreprocess
        LoadModel --> |"If BiLSTM-CRF"| LSTMPreprocess
        
        BERTPreprocess --> BERTForward --> BERTPostprocess
        LSTMPreprocess --> LSTMForward --> CRFDecode
        
        BERTPostprocess --> EntityFilter["Filter Non-O Entities"]
        CRFDecode --> EntityFilter
        
        EntityFilter --> FormattedOutput["Formatted Entity Output\n(word, label) pairs"]
    end
```

Sources: [src/deepke/name_entity_re/standard/models/InferBert.py:38-191](), [example/ner/standard/predict.py:1-40]()

## Usage Examples

### Training a BERT NER Model

1. Prepare your data in the required format (JSON, DOCX, or TXT)
2. Configure model parameters in `conf/hydra/model/bert.yaml`
3. Set training parameters in `conf/train.yaml`
4. Run the training script:

```bash
python run_bert.py
```

Sources: [example/ner/standard/README.md:84-91]()

### Training a BiLSTM-CRF Model

1. Prepare your data in the required format
2. Configure model parameters in `conf/hydra/model/lstmcrf.yaml`
3. Set training parameters in `conf/train.yaml`
4. Run the training script:

```bash
python run_lstmcrf.py
```

Sources: [example/ner/standard/README.md:92-96]()

### Training a W2NER Model

1. Prepare your data in the required format
2. Configure parameters in `w2ner/model.yaml`
3. Run the training script:

```bash
cd w2ner
python run.py
```

Sources: [example/ner/standard/README.md:97-102]()

### Making Predictions

To use a trained model for prediction:

1. Ensure the model path is properly configured
2. For Chinese or English text, set the `lan` parameter in `config.yaml`
3. Run the prediction script:

```bash
python predict.py
```

Sources: [example/ner/standard/README.md:111-115]()

## Key Configuration Parameters

### BERT Model Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| bert_model | BERT model path or name | "bert-base-chinese" |
| do_lower_case | Whether to lowercase input text | True |
| max_seq_length | Maximum sequence length | 128 |
| learning_rate | Recommended learning rate | 2e-5 |
| num_train_epochs | Recommended training epochs | 10 |

Sources: [example/ner/standard/conf/hydra/model/bert.yaml:1-10](), [example/ner/standard/README.md:90-91]()

### BiLSTM-CRF Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| word_dim | Word embedding dimension | 128 |
| hidden_dim | LSTM hidden dimension | 384 |
| drop_out | Dropout probability | 0.5 |
| num_layers | Number of LSTM layers | 2 |
| bidirectional | Use bidirectional LSTM | True |
| model_vocab_path | Path to vocabulary file | "data_bilstm.pkl" |

Sources: [example/ner/standard/conf/hydra/model/lstmcrf.yaml:1-8]()

### Training Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| learning_rate | Learning rate | 1e-3 |
| train_batch_size | Batch size for training | 128 |
| eval_batch_size | Batch size for evaluation | 8 |
| num_train_epochs | Number of training epochs | 3 |
| use_gpu | Whether to use GPU | True |
| gpu_id | GPU ID to use | 0 |
| use_multi_gpu | Whether to use multiple GPUs | False |

Sources: [example/ner/standard/conf/train.yaml:1-26]()

## Automated Data Labeling

For users who only have text data and entity dictionaries without labeled training data, DeepKE provides an automated labeling tool to generate weakly supervised training data. This approach creates formatted training data for standard NER models.

Requirements:
- High-quality entity dictionaries
- Sufficient text data

More details can be found in the [prepare-data](#) section.

Sources: [example/ner/standard/README.md:117-130](), [example/ner/standard/README_CN.md:122-128]()

## Language Support

The Standard NER module supports both Chinese and English languages:

- Chinese is supported by default
- For English data, update the `lan` parameter in `config.yaml` to "en"
- English mode requires the `nltk` package with `punkt` tokenizer

Sources: [example/ner/standard/README.md:69-70](), [example/ner/standard/README_CN.md:76-77]()

---

