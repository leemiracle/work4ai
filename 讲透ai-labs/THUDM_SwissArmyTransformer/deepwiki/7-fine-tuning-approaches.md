<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/SwissArmyTransformer · page 7 Fine-tuning Approaches · fetched 2026-11-19 -->

# Fine-tuning Approaches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/bert/README.md](examples/bert/README.md)
- [examples/bert/finetune_bert_adapter_boolq.py](examples/bert/finetune_bert_adapter_boolq.py)
- [examples/bert/finetune_bert_boolq.py](examples/bert/finetune_bert_boolq.py)
- [examples/bert/inference_bert.py](examples/bert/inference_bert.py)
- [examples/bert/scripts/finetune_adapter_boolq.sh](examples/bert/scripts/finetune_adapter_boolq.sh)
- [examples/bert/scripts/finetune_boolq.sh](examples/bert/scripts/finetune_boolq.sh)
- [examples/bert/scripts/inference_bert.sh](examples/bert/scripts/inference_bert.sh)
- [examples/bert/transform_param.py](examples/bert/transform_param.py)
- [examples/chatglm/README.md](examples/chatglm/README.md)
- [examples/chatglm/chat.py](examples/chatglm/chat.py)
- [examples/chatglm/chat_model.py](examples/chatglm/chat_model.py)
- [examples/chatglm/finetune_chatglm.py](examples/chatglm/finetune_chatglm.py)
- [examples/chatglm/inference_adgen.py](examples/chatglm/inference_adgen.py)
- [examples/chatglm/inference_chatglm.py](examples/chatglm/inference_chatglm.py)
- [examples/chatglm/scripts/finetune_adgen_lora.sh](examples/chatglm/scripts/finetune_adgen_lora.sh)
- [examples/chatglm/scripts/finetune_adgen_ptuning.sh](examples/chatglm/scripts/finetune_adgen_ptuning.sh)
- [examples/chatglm/transform_param.py](examples/chatglm/transform_param.py)

</details>



This document provides an overview of the various fine-tuning approaches available in the SwissArmyTransformer (SAT) framework. SAT offers both traditional full-parameter fine-tuning and parameter-efficient fine-tuning methods that allow for adaptation of large models with limited computational resources. For more information about specific model implementations that can be fine-tuned, see [Model Implementations](#5).

## Fine-tuning Architecture in SAT

The SwissArmyTransformer framework has been designed with flexibility in mind, particularly when it comes to fine-tuning pre-trained models for downstream tasks. The core architecture leverages a mixin system that allows for easily extending model functionality without modifying the base implementation.

```mermaid
flowchart TD
    BaseModel["BaseModel"] --> FT["Fine-tuning Process"]
    
    subgraph "Model Extension via Mixins"
        BaseMixin["BaseMixin"] --> PEFTMixins["Parameter-Efficient Fine-tuning Mixins"]
        BaseMixin --> TaskMixins["Task-specific Mixins"]
        
        PEFTMixins --> PTuningMixin["PTuningV2Mixin"]
        PEFTMixins --> LoraMixin["LoraMixin"]
        PEFTMixins --> AdapterMixin["AdapterMixin"]
        
        TaskMixins --> MLPHeadMixin["MLPHeadMixin for Classification"]
    end
    
    subgraph "Training Pipeline"
        FT --> TrainingMain["training_main"]
        TrainingMain --> ForwardStep["forward_step_function"]
        TrainingMain --> DatasetFunction["create_dataset_function"]
        TrainingMain --> Optimization["Optimizers & Learning Rates"]
    end
    
    BaseModel --> BaseMixin
```

Sources: [examples/chatglm/finetune_chatglm.py:14-28](), [examples/bert/finetune_bert_adapter_boolq.py:15-39]()

## Standard Full Model Fine-tuning

The most straightforward approach is to fine-tune all parameters of a pre-trained model. SAT supports this traditional method through its training pipeline, which handles data loading, optimization, and distributed training through DeepSpeed integration.

```mermaid
flowchart LR
    subgraph "Full Fine-tuning Process"
        PretrainedModel["Pretrained Model"] --> DownstreamTask["Task-specific Head"]
        DownstreamTask --> TrainingLoop["Update All Parameters"]
    end
    
    subgraph "Implementation Components"
        Model["BaseModel"] --> ForwardStep["Task-specific forward_step"]
        Model --> CreateDataset["create_dataset_function"]
        ForwardStep --> Loss["Task Loss Computation"]
        CreateDataset --> Batching["Batch Creation"]
    end
```

Sources: [examples/bert/finetune_bert_boolq.py:38-55](), [examples/bert/scripts/finetune_boolq.sh:28-52]()

### Example of Full Fine-tuning BERT

For classification tasks, such as the BoolQ dataset example, a typical implementation involves:

1. Extending the base model with a classification head
2. Defining a forward step function that computes task-specific loss
3. Creating a dataset processing function
4. Running the training pipeline with appropriate arguments

The following example shows how BERT is fine-tuned for the BoolQ task:

```mermaid
flowchart TD
    subgraph "BERT Fine-tuning Process"
        Input["Input Text + Question"] --> Tokenizer["Tokenizer"]
        Tokenizer --> TokenizedInput["input_ids, position_ids, token_type_ids, attention_mask"]
        TokenizedInput --> BertModel["BertModel"]
        BertModel --> ClassificationHead["Classification Head"]
        ClassificationHead --> BinaryCrossEntropy["Binary Cross Entropy Loss"]
    end
```

Sources: [examples/bert/finetune_bert_boolq.py:38-55](), [examples/bert/scripts/finetune_boolq.sh:28-52]()

## Parameter-Efficient Fine-tuning Methods

Parameter-Efficient Fine-Tuning (PEFT) methods allow adaptation of large pre-trained models with significantly fewer trainable parameters, reducing computational and storage requirements.

### P-tuning v2

P-tuning v2 inserts trainable continuous prompt vectors into the transformer layers while keeping most of the model frozen.

```mermaid
flowchart TD
    subgraph "P-tuning v2 Architecture"
        Input["Input Tokens"] --> PromptEncoder["Prompt Encoder"]
        Input --> Transformer["Transformer Layers"]
        PromptEncoder --> TrainablePrompts["Trainable Prompts"]
        TrainablePrompts --> Transformer
        Transformer --> Output["Model Output"]
    end
    
    subgraph "Implementation"
        PTuningMixin["PTuningV2Mixin"] --> PreSeqLen["pre_seq_len (Length of Prompt Tokens)"]
        PTuningMixin --> PromptEmbedding["Prompt Embedding Parameters"]
        PromptEmbedding --> Prefix["Inserted as Prefix to Input"]
    end
```

Sources: [examples/chatglm/finetune_chatglm.py:18](), [examples/chatglm/scripts/finetune_adgen_ptuning.sh:10-14]()

### LoRA (Low-Rank Adaptation)

LoRA injects trainable low-rank matrices into transformer layers, enabling efficient parameter updates while maintaining model quality.

```mermaid
flowchart TD
    subgraph "LoRA Architecture"
        OriginalWeight["Original Weight Matrix W"] --> FrozenPath["Frozen Path"]
        Input["Input"] --> FrozenPath
        Input --> LoRAPath["LoRA Path"]
        LoRAPath --> MatrixA["Low-rank Matrix A"]
        MatrixA --> MatrixB["Low-rank Matrix B"]
        MatrixB --> ScalingFactor["Scaling Factor"]
        ScalingFactor --> Addition["+"]
        FrozenPath --> Addition
        Addition --> Output["Output"]
    end
    
    subgraph "Implementation"
        LoraMixin["LoraMixin"] --> NumLayers["num_layers"]
        LoraMixin --> LoRArank["lora_rank (Rank of Low-rank Matrices)"]
        LoraMixin --> MatrixPairs["Creates Matrix A & B Pairs"]
    end
```

Sources: [examples/chatglm/finetune_chatglm.py:20](), [examples/chatglm/scripts/finetune_adgen_lora.sh:10-14]()

### Adapter Layers

Adapter layers insert small bottleneck architectures into transformer blocks, training only these additional components while keeping the original model frozen.

```mermaid
flowchart TD
    subgraph "Adapter Architecture"
        TransformerOutput["Transformer Layer Output"] --> Residual["Residual Connection"]
        TransformerOutput --> DownProject["Down Projection"]
        DownProject --> Activation["Activation Function"]
        Activation --> UpProject["Up Projection"]
        UpProject --> AddResidual["+"]
        Residual --> AddResidual
        AddResidual --> NextLayer["Next Layer Input"]
    end
    
    subgraph "Implementation"
        AdapterMixin["AdapterMixin"] --> NumLayers["num_layers"]
        AdapterMixin --> HiddenSize["hidden_size"]
        AdapterMixin --> AdapterHidden["adapter_hidden (Bottleneck Dimension)"]
    end
```

Sources: [examples/bert/finetune_bert_adapter_boolq.py:20](), [examples/bert/scripts/finetune_adapter_boolq.sh:28-54]()

## Selective Parameter Freezing 

A key implementation detail in SAT's fine-tuning approach is the ability to selectively freeze parameters. This is typically done through a `disable_untrainable_params` method that marks parameters not involved in fine-tuning as non-trainable.

```mermaid
flowchart LR
    subgraph "Parameter Selection Process"
        Model["Extended Model"] --> DisableParams["disable_untrainable_params()"]
        DisableParams --> CheckParam["For each parameter"]
        CheckParam --> IsTarget{"Is in target components?"}
        IsTarget -->|Yes| KeepTrainable["Keep trainable"]
        IsTarget -->|No| Freeze["Set requires_grad_(False)"]
    end
```

For example, when fine-tuning with adapters:

```python
def disable_untrainable_params(self):
    enable = ['layernorm', 'adapter', 'classification_head']
    for n, p in self.named_parameters():
        flag = False
        for e in enable:
            if e in n.lower():
                flag = True
                break
        if not flag:
            p.requires_grad_(False)
```

Sources: [examples/bert/finetune_bert_adapter_boolq.py:23-32](), [examples/chatglm/finetune_chatglm.py:33-46]()

## Fine-tuning Examples

### Fine-tuning BERT for Classification

The SAT framework provides examples for fine-tuning BERT on classification tasks like BoolQ:

```mermaid
flowchart TD
    subgraph "BERT Fine-tuning Process"
        Start["Define ClassificationModel"] --> LoadModel["Load Pretrained Model"]
        LoadModel --> CreateDataset["Create Dataset Function"]
        CreateDataset --> ForwardStep["Define Forward Step"]
        ForwardStep --> TrainingMain["Call training_main"]
    end
    
    subgraph "Components"
        GetBatch["get_batch()"] --> Tokens["input_ids, position_ids, token_type_ids"]
        ForwardFunc["forward_step()"] --> ModelOutput["Model Logits"]
        ModelOutput --> LossComputation["Binary Cross Entropy Loss"]
        LossComputation --> Metrics["Return loss, accuracy"]
    end
```

Example shell script command for standard fine-tuning:

```bash
deepspeed finetune_bert_boolq.py \
    --experiment-name finetune-bert-base-uncased-boolq \
    --train-data hf://super_glue/boolq/train \
    --valid-data hf://super_glue/boolq/validation \
    --lr 0.00002 \
    --batch-size 8 \
    --train-iters 1000
```

Sources: [examples/bert/finetune_bert_boolq.py:79-95](), [examples/bert/scripts/finetune_boolq.sh:28-58]()

### Fine-tuning BERT with Adapters

For adapter-based fine-tuning, the implementation includes:

1. Defining an `AdapterModel` that extends the base BERT model
2. Adding adapter and classification head mixins
3. Disabling parameters not in adapters or layernorms
4. Running the training pipeline

```mermaid
flowchart TD
    subgraph "Adapter Fine-tuning"
        BaseModel["BertModel"] --> AddMixins["Add Classification Head & Adapter Mixins"]
        AddMixins --> DisableParams["Disable Non-adapter Parameters"]
        DisableParams --> Training["Training Loop"]
    end
```

Sources: [examples/bert/finetune_bert_adapter_boolq.py:15-39](), [examples/bert/scripts/finetune_adapter_boolq.sh:28-60]()

### Fine-tuning ChatGLM

SAT also supports fine-tuning generative models like ChatGLM, with examples using P-tuning and LoRA:

```mermaid
flowchart TD
    subgraph "ChatGLM Fine-tuning"
        ChatGLMModel["ChatGLMModel"] --> FineTuneModel["FineTuneModel (Extends ChatGLMModel)"]
        FineTuneModel --> AddMixins["Add P-tuning or LoRA Mixin"]
        AddMixins --> ProcessData["Process Dataset (prompt/response pairs)"]
        ProcessData --> TrainingLoop["Training Loop with Generation"]
    end
    
    subgraph "Evaluation"
        Inference["Generation During Eval"] --> ComputeMetrics["ROUGE & BLEU Metrics"]
    end
```

Configuration for P-tuning:

```bash
--pre_seq_len 8 --use_ptuning --lr 0.01
```

Configuration for LoRA:

```bash
--lora_rank 10 --use_lora --lr 0.0001
```

Sources: [examples/chatglm/finetune_chatglm.py:14-28](), [examples/chatglm/finetune_chatglm.py:146-215](), [examples/chatglm/scripts/finetune_adgen_ptuning.sh:10-49](), [examples/chatglm/scripts/finetune_adgen_lora.sh:10-49]()

## Comparative Analysis of Fine-tuning Methods

The following table summarizes the key characteristics of different fine-tuning approaches in SAT:

| Method | Trainable Parameters | Memory Usage | Training Speed | Performance | Implementation Class |
|--------|---------------------|--------------|----------------|-------------|---------------------|
| Full Fine-tuning | All model parameters | High | Slower | Typically best | `ClassificationModel` |
| P-tuning v2 | Only prompt vectors | Low | Fast | Good for NLU tasks | `PTuningV2Mixin` |
| LoRA | Low-rank matrices | Low | Fast | Strong for many tasks | `LoraMixin` |
| Adapter Layers | Adapter modules | Medium | Medium | Good for classification | `AdapterMixin` |

Based on the ChatGLM examples in the SAT framework, LoRA seems to perform better than P-tuning at retaining the model's general knowledge while adapting to specific tasks:

```
It seems that lora forgets less about what it has learned than ptuning.
```

Sources: [examples/chatglm/README.md:19-82](), [examples/bert/README.md:21-29]()

## Conclusion

SAT provides a flexible framework for fine-tuning transformer models with support for both traditional full-parameter methods and parameter-efficient approaches. The mixin architecture makes it easy to implement and combine different fine-tuning techniques, while the integration with DeepSpeed enables efficient training on various hardware configurations.

For specific implementation details about parameter-efficient fine-tuning methods, see [Parameter-Efficient Fine-tuning](#7.1).

---

