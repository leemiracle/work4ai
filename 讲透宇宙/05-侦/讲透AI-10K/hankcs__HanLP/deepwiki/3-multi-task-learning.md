<!-- source: DeepWiki mcp.deepwiki.com · repo hankcs/HanLP · page 3 Multi-Task Learning · fetched 2026-11-19 -->

# Multi-Task Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/hanlp/pretrained/amr.md](docs/api/hanlp/pretrained/amr.md)
- [docs/api/hanlp/pretrained/constituency.md](docs/api/hanlp/pretrained/constituency.md)
- [docs/conf.py](docs/conf.py)
- [hanlp/common/dataset.py](hanlp/common/dataset.py)
- [hanlp/components/mtl/multi_task_learning.py](hanlp/components/mtl/multi_task_learning.py)
- [hanlp/components/mtl/tasks/srl/bio_srl.py](hanlp/components/mtl/tasks/srl/bio_srl.py)
- [hanlp/components/mtl/tasks/tok/tag_tok.py](hanlp/components/mtl/tasks/tok/tag_tok.py)
- [hanlp/components/parsers/constituency/crf_constituency_parser.py](hanlp/components/parsers/constituency/crf_constituency_parser.py)
- [hanlp/components/srl/span_bio/span_bio.py](hanlp/components/srl/span_bio/span_bio.py)
- [hanlp/components/srl/span_rank/span_rank.py](hanlp/components/srl/span_rank/span_rank.py)
- [hanlp/components/srl/span_rank/span_ranking_srl_model.py](hanlp/components/srl/span_rank/span_ranking_srl_model.py)
- [hanlp/components/tokenizers/transformer.py](hanlp/components/tokenizers/transformer.py)
- [hanlp/datasets/tokenization/loaders/txt.py](hanlp/datasets/tokenization/loaders/txt.py)
- [hanlp/layers/embeddings/contextual_word_embedding.py](hanlp/layers/embeddings/contextual_word_embedding.py)
- [hanlp/layers/transformers/encoder.py](hanlp/layers/transformers/encoder.py)
- [hanlp/layers/transformers/loader_tf.py](hanlp/layers/transformers/loader_tf.py)
- [hanlp/layers/transformers/pt_imports.py](hanlp/layers/transformers/pt_imports.py)
- [hanlp/layers/transformers/relative_transformer.py](hanlp/layers/transformers/relative_transformer.py)
- [hanlp/layers/transformers/resource.py](hanlp/layers/transformers/resource.py)
- [hanlp/layers/transformers/tf_imports.py](hanlp/layers/transformers/tf_imports.py)
- [hanlp/layers/transformers/utils.py](hanlp/layers/transformers/utils.py)
- [hanlp/metrics/accuracy.py](hanlp/metrics/accuracy.py)
- [hanlp/metrics/chunking/chunking_f1_tf.py](hanlp/metrics/chunking/chunking_f1_tf.py)
- [hanlp/pretrained/dep.py](hanlp/pretrained/dep.py)
- [hanlp/pretrained/mtl.py](hanlp/pretrained/mtl.py)
- [hanlp/transform/transformer_tokenizer.py](hanlp/transform/transformer_tokenizer.py)
- [hanlp/version.py](hanlp/version.py)
- [plugins/hanlp_demo/hanlp_demo/en/demo_tok.py](plugins/hanlp_demo/hanlp_demo/en/demo_tok.py)
- [plugins/hanlp_demo/hanlp_demo/zh/demo_pos_dict.py](plugins/hanlp_demo/hanlp_demo/zh/demo_pos_dict.py)
- [plugins/hanlp_demo/hanlp_demo/zh/train_sota_bert_pku.py](plugins/hanlp_demo/hanlp_demo/zh/train_sota_bert_pku.py)
- [tests/test_mtl.py](tests/test_mtl.py)

</details>



This page documents HanLP's Multi-Task Learning (MTL) framework, which enables multiple NLP tasks to share the same contextual encoder while using task-specific decoders. For specific information about individual tasks like tokenization, part-of-speech tagging, or dependency parsing, see [Core Architecture](#2) and [Transformer-Based Components](#4).

## Introduction

The Multi-Task Learning component in HanLP allows for sharing a pre-trained transformer (like BERT, ELECTRA, XLM-R) across multiple NLP tasks. This approach has several benefits:

1. **Parameter Efficiency**: All tasks share the same encoder weights, reducing the overall model size compared to having separate models for each task.
2. **Knowledge Transfer**: Information learned for one task can benefit other related tasks.
3. **Single Pipeline**: Perform multiple analyses with a single model, reducing computational overhead and simplifying deployment.
4. **Improved Performance**: Cross-task knowledge sharing often leads to higher accuracy compared to single-task models.

The framework supports a variety of NLP tasks including tokenization, part-of-speech tagging, named entity recognition, dependency parsing, semantic dependency parsing, semantic role labeling, and constituency parsing.

Sources: [hanlp/components/mtl/multi_task_learning.py:93-113](). [hanlp/pretrained/mtl.py:1-45]().

## System Architecture

```mermaid
flowchart TD
    subgraph "MultiTaskLearning Framework"
        MTL["MultiTaskLearning Class"]
        MTModel["MultiTaskModel"]
        TaskInterface["Task Interface"]
        MTDataLoader["MultiTaskDataLoader"]
        
        MTL --> MTModel
        MTL --> MTDataLoader
        MTL --> TaskInterface
        
        MTModel --> Encoder["Shared Encoder\n(Transformer)"]
        MTModel --> ScalarMixes["Layer Attention\n(ScalarMix)"]
        MTModel --> Decoders["Task-specific Decoders"]
        
        MTDataLoader --> Sampling["Task Sampling Strategy"]
        
        TaskInterface --> TaskImplementations["Task Implementations\n(tok, pos, ner, srl, dep, sdp, con)"]
    end
    
    subgraph "External Components"
        DataSources["Data Sources"]
        Tokenizers["Transformer Tokenizers"]
        PretrainedModels["Pretrained Transformers"]
    end
    
    DataSources --> MTDataLoader
    Tokenizers --> TaskInterface
    PretrainedModels --> Encoder
```

The MTL architecture consists of several key components working together to enable efficient multi-task learning.

Sources: [hanlp/components/mtl/multi_task_learning.py:38-57](), [hanlp/components/mtl/multi_task_learning.py:93-113]().

### MultiTaskModel

The `MultiTaskModel` class serves as the core neural network architecture combining a shared encoder with task-specific decoders:

```mermaid
classDiagram
    class MultiTaskModel {
        +encoder: ContextualWordEmbeddingModule
        +scalar_mixes: ModuleDict
        +decoders: ModuleDict
        +use_raw_hidden_states: dict
        +forward()
    }
    
    class ContextualWordEmbeddingModule {
        +transformer: PreTrainedModel
        +average_subwords: bool
        +forward()
    }
    
    class TaskDecoder {
        <<interface>>
        +forward()
    }
    
    MultiTaskModel *-- ContextualWordEmbeddingModule: contains
    MultiTaskModel *-- "n" TaskDecoder: contains
    ContextualWordEmbeddingModule *-- PreTrainedModel: wraps
```

The `MultiTaskModel` houses:

1. **Shared Encoder**: A transformer-based contextual encoder that processes input text and produces contextualized representations
2. **Scalar Mixes**: Optional layer attention mechanisms that allow each task to focus on different transformer layers
3. **Task-specific Decoders**: A collection of decoders, each specialized for a particular NLP task

Each task can specify which layers of the transformer to use through scalar mixing, allowing different tasks to leverage different aspects of the encoder's representations.

Sources: [hanlp/components/mtl/multi_task_learning.py:38-57](), [hanlp/components/mtl/multi_task_learning.py:438-457]().

### MultiTaskDataLoader

The `MultiTaskDataLoader` manages the data flow for multiple tasks:

```mermaid
flowchart TD
    MTDataLoader["MultiTaskDataLoader"]
    TaskLoaders["Task-specific DataLoaders"]
    MTDataLoader --> TaskLoaders
    
    subgraph "Sampling Strategy"
        Sizes["Task Sizes"]
        Temp["Temperature τ"]
        Weights["Sampling Weights"]
        
        Sizes --> Weights
        Temp --> Weights
    end
    
    Weights --> MTDataLoader
    
    subgraph "Iterator Behavior"
        TrainingMode["Training Mode:\nSample tasks according to weights"]
        EvalMode["Evaluation Mode:\nProcess tasks sequentially"]
    end
    
    MTDataLoader --> TrainingMode
    MTDataLoader --> EvalMode
```

Key features:

1. **Task Sampling**: During training, tasks are sampled according to a distribution based on dataset sizes and a temperature parameter (τ)
2. **Temperature Control**: The τ parameter controls how balanced the sampling is:
   - Lower values prioritize smaller datasets
   - Higher values make sampling more proportional to dataset sizes

The sampling weights are calculated as:

```
weight(task) = (task_size/total_size)^τ / Z
```

where Z is a normalization factor ensuring weights sum to 1.

Sources: [hanlp/components/mtl/multi_task_learning.py:52-91]().

### Task Interface

Tasks in the MTL framework must implement the `Task` interface:

```mermaid
classDiagram
    class Task {
        <<interface>>
        +trn: Dataset
        +dev: Dataset 
        +tst: Dataset
        +dependencies: str
        +scalar_mix: ScalarMixBuilder
        +use_raw_hidden_states: bool
        +build_dataloader()
        +build_model()
        +build_criterion()
        +build_metric()
        +compute_loss()
        +decode_output()
        +update_metrics()
    }
    
    Task <|-- TokenizationTask
    Task <|-- POSTaggingTask
    Task <|-- NERTask
    Task <|-- DependencyParsingTask
    Task <|-- SemanticRoleLabeling
    Task <|-- ConstituencyParsingTask
    
    class TokenizationTask {
        +dict_force
        +dict_combine
    }
```

The task interface defines methods for:

1. **Data Handling**: Building dataloaders for training, development, and testing
2. **Model Components**: Creating task-specific models/decoders
3. **Training Logic**: Computing losses and updating metrics
4. **Inference**: Decoding model outputs into human-readable results

Sources: [hanlp/components/mtl/tasks/tok/tag_tok.py:36-186]().

## Task Dependency Resolution

Tasks in MTL can have dependencies on each other, which are resolved during decoding:

```mermaid
flowchart LR
    subgraph "Dependency Graph"
        direction LR
        Tokenization --> POS["Part-of-Speech Tagging"]
        Tokenization --> NER["Named Entity Recognition"]
        Tokenization --> SRL["Semantic Role Labeling"]
        Tokenization --> DEP["Dependency Parsing"]
        POS --> DEP
        Tokenization --> SDP["Semantic Dependency Parsing"]
        Tokenization --> CON["Constituency Parsing"]
    end
    
    subgraph "Topological Sorting"
        direction TB
        Level1["Level 1: Tokenization"]
        Level2["Level 2: POS, NER, SRL"]
        Level3["Level 3: DEP, SDP, CON"]
        
        Level1 --> Level2
        Level2 --> Level3
    end
```

The dependency resolution process:

1. Tasks declare their dependencies on other tasks
2. During prediction, tasks are executed in topological order
3. Output from prerequisite tasks is used as input for dependent tasks
4. Task grouping allows parallel execution of independent tasks

This ensures that, for example, dependency parsing has access to tokenization and POS tagging results when it runs.

Sources: [hanlp/components/mtl/multi_task_learning.py:458-568](), [hanlp/components/mtl/multi_task_learning.py:570-639]().

## Training and Optimization

The MTL framework employs specialized training and optimization techniques:

```mermaid
flowchart TD
    subgraph "MTL Optimization Strategy"
        Parameters["Parameter Groups"]
        Optimizers["Task Optimizers"]
        
        Parameters --> EncoderParams["Encoder Parameters\n(Transformer)"]
        Parameters --> DecoderParams["Decoder Parameters\n(Task-specific)"]
        
        EncoderParams --> SharedOptimizer["Shared Optimizer\n(AdamW + Linear Scheduler)"]
        DecoderParams --> Optimizers
        
        Optimizers --> SeparateOptimizers["Separate Optimizers\n(Task-specific)"]
        Optimizers --> SharedDecoderOptimizer["Shared Decoder Optimizer"]
    end
    
    subgraph "Training Loop"
        BatchSampling["Sample (task, batch)"]
        Forward["Forward Pass"]
        Loss["Compute Loss"]
        Backward["Backward Pass"]
        OptStep["Optimizer Step"]
        
        BatchSampling --> Forward
        Forward --> Loss
        Loss --> Backward
        Backward --> OptStep
        OptStep --> BatchSampling
    end
```

Key aspects of the training process:

1. **Parameter Grouping**: Different learning rates for encoder and decoders
2. **Optional Separate Optimizers**: Tasks can use custom optimizers
3. **Weight Decay Control**: No weight decay for bias and LayerNorm parameters
4. **Task Balancing**: Tasks are sampled based on dataset size and temperature
5. **Gradient Accumulation**: Support for larger effective batch sizes

Sources: [hanlp/components/mtl/multi_task_learning.py:208-263](), [hanlp/components/mtl/multi_task_learning.py:323-382]().

## Prediction and Inference

The prediction workflow:

```mermaid
flowchart TD
    subgraph "Prediction Process"
        Input["Text Input"]
        TaskResolution["Resolve Tasks and Dependencies"]
        FirstTask["Process First Task"]
        TaskGroups["Process Task Groups in Order"]
        Document["Output Document"]
        
        Input --> TaskResolution
        TaskResolution --> FirstTask
        FirstTask --> TaskGroups
        TaskGroups --> Document
    end
    
    subgraph "Document Structure"
        DocObj["Document Object"]
        TokensField["tokens: List[str]"]
        POSField["pos: List[str]"]
        NERField["ner: List[Tuple]"]
        DPField["dep: List[Tuple]"]
        
        DocObj --> TokensField
        DocObj --> POSField
        DocObj --> NERField
        DocObj --> DPField
    end
```

During prediction:

1. The system resolves which tasks to run based on user request and dependencies
2. Tasks are executed in topological order (respecting dependencies)
3. Results are collected in a `Document` object
4. The `Document` object contains fields corresponding to each task's output

Sources: [hanlp/components/mtl/multi_task_learning.py:458-568]().

## Available Pre-trained MTL Models

HanLP provides several pre-trained MTL models for different languages and task combinations:

| Model ID | Language | Encoder | Tasks | Description |
|----------|----------|---------|-------|-------------|
| `CLOSE_TOK_POS_NER_SRL_DEP_SDP_CON_ELECTRA_SMALL_ZH` | Chinese | ELECTRA Small | tok, pos, ner, srl, dep (SD), sdp, con | Trained on closed-source Chinese corpus |
| `CLOSE_TOK_POS_NER_SRL_UDEP_SDP_CON_ELECTRA_SMALL_ZH` | Chinese | ELECTRA Small | tok, pos, ner, srl, dep (UD), sdp, con | Trained with Universal Dependencies |
| `CLOSE_TOK_POS_NER_SRL_DEP_SDP_CON_ELECTRA_BASE_ZH` | Chinese | ELECTRA Base | tok, pos, ner, srl, dep, sdp, con | Larger model trained on closed-source Chinese corpus |
| `UD_ONTONOTES_TOK_POS_LEM_FEA_NER_SRL_DEP_SDP_CON_MMINILMV2L6` | Multilingual | mMiniLMv2 L6 | tok, pos, lem, fea, ner, srl, dep, sdp, con | Supports 130 languages, trained on UD 2.10 and OntoNotes5 |
| `UD_ONTONOTES_TOK_POS_LEM_FEA_NER_SRL_DEP_SDP_CON_XLMR_BASE` | Multilingual | XLM-R Base | tok, pos, lem, fea, ner, srl, dep, sdp, con | Higher accuracy multilingual model |

These models can be loaded using:

```python
import hanlp
mtl = hanlp.load(hanlp.pretrained.mtl.CLOSE_TOK_POS_NER_SRL_DEP_SDP_CON_ELECTRA_SMALL_ZH)
```

Sources: [hanlp/pretrained/mtl.py:1-45](), [tests/test_mtl.py:1-112]().

## Advanced Features

### Scalar Mix for Layer Selection

```mermaid
flowchart LR
    subgraph "Layer Selection with Scalar Mix"
        Trans["Transformer Layers\n0, 1, 2, ..., L"]
        Weights["Learnable Weights\nw0, w1, w2, ..., wL"]
        Mixed["Task-specific Mixed Representation"]
        
        Trans --> |"Layer representations\nh0, h1, h2, ..., hL"| WeightCalc
        Weights --> WeightCalc["Weight Calculation\nSoftmax(w) = α"]
        WeightCalc --> |"α0, α1, α2, ..., αL"| WeightedSum
        Trans --> |"Layer representations\nh0, h1, h2, ..., hL"| WeightedSum["Weighted Sum\n∑αi·hi"]
        WeightedSum --> Mixed
    end
```

Each task can use scalar mixing to create optimal representations from different transformer layers:

1. **Layer Selection**: Each task can focus on specific transformer layers
2. **Learnable Weights**: The importance of each layer is learned during training
3. **Adaptive Representations**: Different linguistic tasks can leverage different levels of abstraction

Sources: [hanlp/layers/scalar_mix.py](), [hanlp/components/mtl/multi_task_learning.py:448-456]().

### Dictionary Integration

Tasks like tokenization and NER can integrate external dictionaries:

```mermaid
flowchart TD
    subgraph "Dictionary Integration"
        TextInput["Input Text"]
        
        subgraph "Dictionary Types"
            DictForce["dict_force\n(Higher Priority)"]
            DictCombine["dict_combine\n(Lower Priority)"]
        end
        
        TextInput --> TokenizationProcess
        
        subgraph "Tokenization Process"
            DictForce --> LPM["Longest Prefix Matching"]
            LPM --> |"Split into segments"| ModelSplit["Model Processes\nNon-dictionary Segments"]
            ModelSplit --> |"Token Candidates"| DictCombine
            DictCombine --> |"Combine Tokens"| FinalTokens["Final Tokens"]
        end
    end
```

This provides two levels of dictionary integration:

1. **Force Dictionary (High Priority)**: Applied before model processing, can override model behavior
2. **Combine Dictionary (Low Priority)**: Applied after model processing, combines model outputs

Sources: [hanlp/components/tokenizers/transformer.py:21-45](), [hanlp/components/mtl/tasks/tok/tag_tok.py:92-97]().

## Usage Examples

Basic usage for analyzing Chinese text:

```python
import hanlp
mtl = hanlp.load(hanlp.pretrained.mtl.CLOSE_TOK_POS_NER_SRL_DEP_SDP_CON_ELECTRA_SMALL_ZH)
doc = mtl("2021年HanLPv2.1带来最先进的多语种NLP技术。")
print(doc)
```

Selecting specific tasks:

```python
# Run only tokenization and POS tagging
doc = mtl("商品和服务", tasks=['tok/fine', 'pos/ctb'])

# Skip specific tasks (useful for pre-tokenized input)
pre_tokenized = [["商品和服务", '一个', '词'], ["研究", "生命"]]
doc = mtl(pre_tokenized, skip_tasks='tok*')
```

Adding custom dictionaries for tokenization:

```python
mtl['tok/fine'].dict_force = {'用户ID'}  # Force dictionary
mtl['tok/fine'].dict_combine = {'先去'}  # Combine dictionary
```

Sources: [tests/test_mtl.py:14-40](), [tests/test_mtl.py:85-108]().

## Conclusion

HanLP's Multi-Task Learning framework provides an efficient way to perform multiple NLP tasks using a shared encoder. The architecture allows for knowledge sharing between tasks, parameter efficiency, and simplified deployment. Users can choose from various pre-trained models or train their own for specific domains and languages.

Sources: [hanlp/components/mtl/multi_task_learning.py:93-113]().

---

