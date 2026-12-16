<!-- source: DeepWiki mcp.deepwiki.com · repo FlagOpen/FlagEmbedding · page 5 Fine-tuning · fetched 2026-11-19 -->

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/__init__.py](FlagEmbedding/__init__.py)
- [FlagEmbedding/abc/finetune/embedder/AbsArguments.py](FlagEmbedding/abc/finetune/embedder/AbsArguments.py)
- [FlagEmbedding/abc/finetune/embedder/AbsDataset.py](FlagEmbedding/abc/finetune/embedder/AbsDataset.py)
- [FlagEmbedding/abc/finetune/embedder/AbsModeling.py](FlagEmbedding/abc/finetune/embedder/AbsModeling.py)
- [FlagEmbedding/abc/finetune/embedder/AbsRunner.py](FlagEmbedding/abc/finetune/embedder/AbsRunner.py)
- [FlagEmbedding/abc/finetune/embedder/AbsTrainer.py](FlagEmbedding/abc/finetune/embedder/AbsTrainer.py)
- [FlagEmbedding/abc/finetune/reranker/AbsDataset.py](FlagEmbedding/abc/finetune/reranker/AbsDataset.py)
- [FlagEmbedding/abc/finetune/reranker/AbsModeling.py](FlagEmbedding/abc/finetune/reranker/AbsModeling.py)
- [FlagEmbedding/abc/finetune/reranker/AbsRunner.py](FlagEmbedding/abc/finetune/reranker/AbsRunner.py)
- [FlagEmbedding/abc/finetune/reranker/AbsTrainer.py](FlagEmbedding/abc/finetune/reranker/AbsTrainer.py)
- [FlagEmbedding/finetune/embedder/decoder_only/base/arguments.py](FlagEmbedding/finetune/embedder/decoder_only/base/arguments.py)
- [FlagEmbedding/finetune/embedder/decoder_only/base/modeling.py](FlagEmbedding/finetune/embedder/decoder_only/base/modeling.py)

</details>



This page explains the fine-tuning system in the FlagEmbedding toolkit, which enables you to adapt pre-trained embedding and reranking models to specific domains, tasks, or datasets. For information about using pre-trained models for inference, see [Inference](#4), and for evaluating model performance, see [Evaluation](#6).

Fine-tuning allows you to improve model performance on domain-specific data or tailor general-purpose models to specific use cases. The FlagEmbedding toolkit supports fine-tuning for different types of models:

- Embedding models (both encoder-only and decoder-only architectures)
- Reranking models (cross-encoder architectures)

## System Architecture

The fine-tuning system is built around abstract base classes that define common interfaces, with specialized implementations for different model types.

```mermaid
flowchart TD
    subgraph "Abstract Base Classes"
        AbsEmbedderModel["AbsEmbedderModel"]
        AbsRerankerModel["AbsRerankerModel"]
        AbsEmbedderRunner["AbsEmbedderRunner"]
        AbsRerankerRunner["AbsRerankerRunner"]
    end

    subgraph "Embedder Implementations" 
        EncoderOnlyEmbedderRunner["EncoderOnlyEmbedderRunner"]
        EncoderOnlyEmbedderM3Runner["EncoderOnlyEmbedderM3Runner"]
        DecoderOnlyEmbedderRunner["DecoderOnlyEmbedderRunner"]
        DecoderOnlyEmbedderICLRunner["DecoderOnlyEmbedderICLRunner"]
    end

    subgraph "Reranker Implementations"
        EncoderOnlyRerankerRunner["EncoderOnlyRerankerRunner"]
        DecoderOnlyRerankerRunner["DecoderOnlyRerankerRunner"]
        DecoderOnlyLayerwiseRerankerRunner["DecoderOnlyLayerwiseRerankerRunner"]
    end

    AbsEmbedderRunner --> EncoderOnlyEmbedderRunner
    AbsEmbedderRunner --> EncoderOnlyEmbedderM3Runner
    AbsEmbedderRunner --> DecoderOnlyEmbedderRunner
    AbsEmbedderRunner --> DecoderOnlyEmbedderICLRunner

    AbsRerankerRunner --> EncoderOnlyRerankerRunner
    AbsRerankerRunner --> DecoderOnlyRerankerRunner
    AbsRerankerRunner --> DecoderOnlyLayerwiseRerankerRunner

    EncoderOnlyEmbedderRunner --> BiEncoderOnlyEmbedderModel["BiEncoderOnlyEmbedderModel"]
    EncoderOnlyEmbedderM3Runner --> EncoderOnlyEmbedderM3Model["EncoderOnlyEmbedderM3Model"]
    DecoderOnlyEmbedderRunner --> BiDecoderOnlyEmbedderModel["BiDecoderOnlyEmbedderModel"]
    DecoderOnlyEmbedderICLRunner --> BiDecoderOnlyEmbedderICLModel["BiDecoderOnlyEmbedderICLModel"]

    BiEncoderOnlyEmbedderModel --> AbsEmbedderModel
    EncoderOnlyEmbedderM3Model --> AbsEmbedderModel
    BiDecoderOnlyEmbedderModel --> AbsEmbedderModel
    BiDecoderOnlyEmbedderICLModel --> AbsEmbedderModel
```

Sources: 
- [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:27-108]()
- [FlagEmbedding/abc/finetune/reranker/AbsModeling.py:20-66]()
- [FlagEmbedding/abc/finetune/embedder/AbsRunner.py:24-76]()
- [FlagEmbedding/abc/finetune/reranker/AbsRunner.py:24-76]()

## Fine-tuning Process

The fine-tuning process follows these general steps:

```mermaid
flowchart LR
    DataPrep["Data Preparation"] --> ModelConfig["Model Configuration"]
    ModelConfig --> Train["Training"]
    Train --> ModelSave["Model Saving"]

    subgraph "Data Preparation"
        RawData["Raw Data"] --> DataFormat["Format Data"]
        DataFormat --> HardNeg["Hard Negative Mining"]
        HardNeg --> TeacherScores["Teacher Scores"]
    end

    subgraph "Training"
        BatchPrep["Batch Preparation"] --> ForwardPass["Forward Pass"]
        ForwardPass --> LossCalc["Loss Calculation"]
        LossCalc --> BackProp["Backpropagation"]
        BackProp --> ModelUpdate["Model Update"]
    end
```

Sources:
- [FlagEmbedding/abc/finetune/embedder/AbsRunner.py:142-151]()
- [FlagEmbedding/abc/finetune/reranker/AbsRunner.py:135-144]()

## Data Preparation

For a deep dive into preparing your training datasets, including mining hard negatives and generating teacher scores, see [Data Preparation](#5.1).

### Data Format

Training data is typically loaded via `AbsEmbedderTrainDataset` or `AbsRerankerTrainDataset`. It should be in JSON/JSONL format [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:40-52](). Each line contains a query, positive samples, and negative samples:

```json
{
  "query": "the query text",
  "pos": ["positive passage 1"],
  "neg": ["negative passage 1", "negative passage 2"],
  "pos_scores": [0.95],
  "neg_scores": [0.1, 0.2],
  "prompt": "optional prompt text"
}
```

- `query`: The query text.
- `pos`: List of positive passages [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:119-122]().
- `neg`: List of negative passages.
- `pos_scores`/`neg_scores`: Optional digit scores for knowledge distillation [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:133-141]().

Sources:
- [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:105-151]()
- [FlagEmbedding/abc/finetune/reranker/AbsDataset.py:127-177]()

## Fine-tuning Embedder Models

Detailed configurations for different embedder architectures (Encoder-only, M3, Decoder-only, ICL) are covered in [Embedder Fine-tuning](#5.2).

### Common Parameters

The system uses `AbsEmbedderDataArguments`, `AbsEmbedderModelArguments`, and `AbsEmbedderTrainingArguments` to manage configurations [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:8-144]().

- `train_group_size`: Number of passages per query in each batch (1 pos + N negs) [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:57]().
- `query_max_len`: Maximum length for queries [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:59]().
- `passage_max_len`: Maximum length for passages [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:66]().
- `negatives_cross_device`: Share negatives across GPUs [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:135]().
- `use_mrl`: Enables Matryoshka Representation Learning [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:142]().

Sources:
- [FlagEmbedding/abc/finetune/embedder/AbsArguments.py:8-144]()
- [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:41-70]()

## Fine-tuning Reranker Models

For details on fine-tuning cross-encoders, LLM-based rerankers, and layerwise optimization, see [Reranker Fine-tuning](#5.3).

Rerankers process query-passage pairs directly. The `AbsRerankerModel` computes scores using a cross-entropy loss against a target (usually index 0 for the positive sample) [FlagEmbedding/abc/finetune/reranker/AbsModeling.py:84-91]().

```mermaid
graph TD
    subgraph "Reranker Training Flow"
        Input["Query + Passage Pairs"] --> Model["AbsRerankerModel.encode"]
        Model --> Logits["ranker_logits"]
        Logits --> Loss["AbsRerankerModel.compute_loss"]
        Teacher["Teacher Scores"] -.-> Distill["KD Loss"]
        Loss --> FinalLoss["Total Loss"]
    end
```

Sources:
- [FlagEmbedding/abc/finetune/reranker/AbsModeling.py:68-111]()
- [FlagEmbedding/abc/finetune/reranker/AbsDataset.py:106-125]()

## Technical Implementation Details

### Embedding Model Architecture

The toolkit provides a hierarchy for different embedding strategies, all inheriting from `AbsEmbedderModel`.

```mermaid
classDiagram
    class AbsEmbedderModel {
        <<Abstract>>
        +encode(features)*
        +compute_loss(scores, target)*
        +compute_score(q_reps, p_reps)*
        +forward(query, passages, teacher_scores)
    }
    
    class BiDecoderOnlyEmbedderModel {
        +sentence_pooling_method: str
        +normalize_embeddings: bool
        +encode(features)
        +_sentence_embedding(last_hidden_state, attention_mask)
    }
    
    AbsEmbedderModel <|-- BiDecoderOnlyEmbedderModel
```

Sources:
- [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:27-108]()
- [FlagEmbedding/finetune/embedder/decoder_only/base/modeling.py:12-55]()

### Runner Architecture

The `AbsEmbedderRunner` and `AbsRerankerRunner` classes handle the boilerplate of initializing tokenizers, models, datasets, and the HuggingFace `Trainer` [FlagEmbedding/abc/finetune/embedder/AbsRunner.py:73-76]().

- `load_tokenizer_and_model()`: Loads the base architecture [FlagEmbedding/abc/finetune/embedder/AbsRunner.py:79]().
- `load_train_dataset()`: Handles standard or `same_dataset_within_batch` sampling [FlagEmbedding/abc/finetune/embedder/AbsRunner.py:96-118]().
- `load_trainer()`: Instantiates the specific `AbsEmbedderTrainer` [FlagEmbedding/abc/finetune/embedder/AbsRunner.py:88]().

Sources:
- [FlagEmbedding/abc/finetune/embedder/AbsRunner.py:24-151]()
- [FlagEmbedding/abc/finetune/reranker/AbsRunner.py:24-144]()

## Advanced Features

### Knowledge Distillation

Distillation is supported for both embedders and rerankers. It uses `kd_loss_type` (e.g., `kl_div`) to align student scores with teacher scores [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:157-164]().

- For Embedders: `AbsEmbedderModel.distill_loss` [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:279]().
- For Rerankers: `AbsRerankerModel.forward` computes KD loss if `teacher_scores` are provided [FlagEmbedding/abc/finetune/reranker/AbsModeling.py:88-91]().

### Parameter-Efficient Fine-tuning (PEFT)

For LLM-based models, LoRA is natively supported through `DecoderOnlyEmbedderModelArguments` [FlagEmbedding/finetune/embedder/decoder_only/base/arguments.py:19-38]().

- `use_lora`: Boolean to toggle PEFT [FlagEmbedding/finetune/embedder/decoder_only/base/arguments.py:19]().
- `target_modules`: Specific layers (e.g., `q_proj`, `v_proj`) to adapt [FlagEmbedding/finetune/embedder/decoder_only/base/arguments.py:35]().

Sources:
- [FlagEmbedding/finetune/embedder/decoder_only/base/arguments.py:12-77]()
- [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:48-50]()

---

