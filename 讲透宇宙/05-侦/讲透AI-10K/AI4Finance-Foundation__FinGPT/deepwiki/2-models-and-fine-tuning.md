<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinGPT · page 2 Models and Fine-tuning · fetched 2026-11-19 -->

# Models and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/Testing.ipynb](fingpt/FinGPT_Forecaster/AAAI-Good-Data/Testing.ipynb)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/Training.ipynb](fingpt/FinGPT_Forecaster/AAAI-Good-Data/Training.ipynb)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/config.json](fingpt/FinGPT_Forecaster/AAAI-Good-Data/config.json)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/train.sh](fingpt/FinGPT_Forecaster/AAAI-Good-Data/train.sh)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/train_lora.py](fingpt/FinGPT_Forecaster/AAAI-Good-Data/train_lora.py)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/utils.py](fingpt/FinGPT_Forecaster/AAAI-Good-Data/utils.py)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/yes.gitkeep](fingpt/FinGPT_Forecaster/AAAI-Good-Data/yes.gitkeep)
- [fingpt/FinGPT_RAG/README.md](fingpt/FinGPT_RAG/README.md)
- [fingpt/FinGPT_RAG/assets/framework.jpg](fingpt/FinGPT_RAG/assets/framework.jpg)
- [fingpt/FinGPT_RAG/assets/instruction_following_dataset.jpg](fingpt/FinGPT_RAG/assets/instruction_following_dataset.jpg)
- [fingpt/FinGPT_RAG/assets/showcase.png](fingpt/FinGPT_RAG/assets/showcase.png)
- [fingpt/FinGPT_RAG/instruct-FinGPT/README.md](fingpt/FinGPT_RAG/instruct-FinGPT/README.md)
- [fingpt/FinGPT_RAG/instruct-FinGPT/chat.py](fingpt/FinGPT_RAG/instruct-FinGPT/chat.py)
- [fingpt/FinGPT_RAG/instruct-FinGPT/convert_llama_weights_to_hf.py](fingpt/FinGPT_RAG/instruct-FinGPT/convert_llama_weights_to_hf.py)
- [fingpt/FinGPT_RAG/instruct-FinGPT/infer.sh](fingpt/FinGPT_RAG/instruct-FinGPT/infer.sh)
- [fingpt/FinGPT_RAG/instruct-FinGPT/inference/batchbot.py](fingpt/FinGPT_RAG/instruct-FinGPT/inference/batchbot.py)
- [fingpt/FinGPT_RAG/instruct-FinGPT/inference/batchbot_torch.py](fingpt/FinGPT_RAG/instruct-FinGPT/inference/batchbot_torch.py)
- [fingpt/FinGPT_RAG/instruct-FinGPT/inference/chatbot.py](fingpt/FinGPT_RAG/instruct-FinGPT/inference/chatbot.py)

</details>



This document provides a comprehensive overview of the base models used in FinGPT and the fine-tuning techniques applied to adapt these models for various financial tasks. For information about specific applications like sentiment analysis or forecasting, see [FinGPT Sentiment Analysis](#3) and [FinGPT Forecaster](#4) respectively.

## Base Models Overview

FinGPT leverages several open-source Large Language Models (LLMs) as foundation models, which are then adapted to financial domain-specific tasks through efficient fine-tuning methods. The selection of base models balances performance, resource requirements, and language capabilities.

```mermaid
flowchart TB
    subgraph "Base Models"
        direction LR
        LLAMA["Llama Models"]
        FALCON["Falcon"]
        MPT["MPT"]
        BLOOM["Bloom"]
        CHATGLM["ChatGLM2"]
        QWEN["Qwen"]
    end

    subgraph "Fine-tuning Methods"
        direction LR
        LORA["Low-Rank Adaptation (LoRA)"]
        INST["Instruction Tuning"]
        RLHF["Reinforcement Learning with\nHuman Feedback"]
    end

    subgraph "FinGPT Models"
        direction LR
        SENT["Sentiment Analysis Models\n(FinGPT v3.x)"]
        MULTI["Multi-task Financial LLMs"]
        FORECAST["Forecaster Models"]
    end

    LLAMA --> LORA --> SENT
    LLAMA --> LORA --> MULTI
    LLAMA --> LORA & INST --> FORECAST
    
    FALCON & MPT & BLOOM & CHATGLM & QWEN --> LORA --> MULTI
    CHATGLM --> LORA --> SENT
```

Sources: [README.md:198-209]()

The following table summarizes the key characteristics of the base models used in FinGPT:

| Base Model | Pretraining Tokens | Context Length | Model Advantages | Primary Use Cases |
|------------|-------------------|---------------|------------------|-------------------|
| Llama-2 | 2 Trillion | 4096 | Superior performance on English-based market data | Sentiment Analysis, Forecasting |
| Falcon | 1,500B | 2048 | Resource-efficient with good quality | Sentiment Analysis |
| MPT | 1T | 2048 | High throughput efficiency, stable convergence | Sentiment Analysis |
| Bloom | 366B | 2048 | Largest open multilingual language model | Sentiment Analysis |
| ChatGLM2 | 1.4T | 32K | Exceptional for Chinese language tasks | Chinese Sentiment Analysis, Financial Report Summary |
| Qwen | 2.2T | 8k | Fast response and high accuracy | Chinese Sentiment Analysis |

Sources: [README.md:198-209]()

## Fine-tuning Techniques

FinGPT employs several fine-tuning techniques to adapt base LLMs to financial tasks, with a focus on parameter-efficient methods that reduce computational requirements while maintaining performance.

### Low-Rank Adaptation (LoRA)

LoRA is the primary fine-tuning approach used in FinGPT, allowing efficient adaptation of large language models by training only a small number of parameters while freezing the base model weights.

```mermaid
flowchart TD
    subgraph "LoRA Fine-tuning Process"
        direction TB
        BASE["Base Model\n(Frozen Parameters)"] 
        DATA["Financial Training Data"]
        LORA_PARAMS["LoRA Parameters\n(Trainable)"]
        CONFIG["LoRA Configuration\n- Rank (r)\n- Alpha\n- Target Modules"]
        TRAINING["Training Process"]
        MERGED["Merged Model\n(Base + LoRA)"]
        
        DATA --> TRAINING
        BASE --> TRAINING
        LORA_PARAMS --> TRAINING
        CONFIG --> LORA_PARAMS
        TRAINING --> MERGED
    end
    
    subgraph "Implementation Details"
        direction TB
        RANK["Rank (r): 8"]
        ALPHA["Alpha: 16"]
        DROPOUT["Dropout: 0.1"]
        TARGET["Target Modules:\n- Attention layers\n- Feed-forward layers"]
    end
    
    RANK & ALPHA & DROPOUT & TARGET -.-> CONFIG
```

Sources: [fingpt/FinGPT_Forecaster/AAAI-Good-Data/train_lora.py:136-144]()

LoRA implementation in FinGPT involves:

1. **Target Modules Selection**: Different model architectures have specific layers targeted for adaptation:
   ```python
   lora_module_dict = {
       'chatglm2': ['query_key_value'],
       'llama2': [
           'q_proj', 'k_proj', 'v_proj',
           'o_proj', 'gate_proj', 'up_proj', 'down_proj',
       ],
       'llama3': [
           'q_proj', 'k_proj', 'v_proj',
           'o_proj', 'gate_proj', 'up_proj', 'down_proj',
       ],
   }
   ```

2. **Hyperparameters**: Typical LoRA configuration includes:
   - Rank (r): 8
   - Alpha: 16
   - Dropout: 0.1
   - Learning rate: 1e-4 to 5e-5

3. **Training Process**: The fine-tuning process involves:
   - Freezing the base model parameters
   - Only training the LoRA parameters
   - Using gradient accumulation for effective batch size management
   - Applying learning rate scheduling

Sources: [fingpt/FinGPT_Forecaster/AAAI-Good-Data/train_lora.py:136-144](), [fingpt/FinGPT_Forecaster/AAAI-Good-Data/utils.py:8-19]()

### Instruction Tuning

Instruction tuning adapts models to follow specific instructions for financial tasks, enhancing their ability to understand and execute domain-specific queries.

```mermaid
flowchart LR
    subgraph "Instruction Tuning Process"
        direction TB
        INPUT["Financial Task Instructions"]
        FINETUNE["Supervised Fine-tuning"]
        OUTPUT["Task-oriented Responses"]
        
        INPUT --> FINETUNE --> OUTPUT
    end
    
    subgraph "Instruction Datasets"
        direction TB
        SENT["Sentiment Analysis\nInstructions"]
        REL["Relation Extraction\nInstructions"]
        HEAD["Headline Analysis\nInstructions"]
        NER["Named Entity Recognition\nInstructions"]
        QA["Financial Q&A\nInstructions"]
    end
    
    SENT & REL & HEAD & NER & QA --> INPUT
```

Sources: [README.md:106-136](), [fingpt/FinGPT_RAG/instruct-FinGPT/README.md:1-53]()

The instruction tuning process in FinGPT involves:

1. **Instruction Dataset Creation**: Domain-specific instruction datasets are created for various financial tasks:
   - Sentiment analysis (76.8K training samples)
   - Financial relation extraction (27.6K training, 5.11K test samples)
   - Financial headline analysis (82.2K training, 20.5K test samples)
   - Financial named-entity recognition (511 training, 98 test samples)
   - Financial Q&A (17.1K training samples)

2. **Training Process**: The model is fine-tuned to follow these instructions using supervised learning, typically with DeepSpeed for distributed training.

Sources: [README.md:106-136](), [fingpt/FinGPT_RAG/instruct-FinGPT/README.md:4-53]()

## Training Infrastructure and Configuration

FinGPT's training process leverages several optimization techniques to enable efficient fine-tuning even on consumer hardware.

```mermaid
flowchart TB
    subgraph "Training Pipeline"
        direction TB
        DATA["Dataset Loading & Preparation"]
        TOKENIZE["Tokenization & Preprocessing"]
        CONFIG["Training Configuration"]
        TRAIN["Training Loop"]
        EVAL["Evaluation"]
        SAVE["Model Saving"]
        
        DATA --> TOKENIZE --> TRAIN
        CONFIG --> TRAIN
        TRAIN --> EVAL
        EVAL --> TRAIN
        TRAIN --> SAVE
    end
    
    subgraph "Optimization Techniques"
        direction TB
        DS["DeepSpeed Integration"]
        GA["Gradient Accumulation"]
        PREC["Mixed Precision (FP16)"]
        CHECK["Gradient Checkpointing"]
        ZERO["ZeRO Optimizer"]
    end
    
    DS & GA & PREC & CHECK & ZERO -.-> TRAIN
```

Sources: [fingpt/FinGPT_Forecaster/AAAI-Good-Data/config.json:1-40](), [fingpt/FinGPT_Forecaster/AAAI-Good-Data/train_lora.py:107-126]()

Key training configuration components include:

1. **DeepSpeed Integration**: FinGPT uses DeepSpeed for optimization and distributed training:
   ```json
   {
       "zero_optimization": {
           "stage": 2,
           "offload_optimizer": {
               "device": "none"
           },
           "offload_param": {
               "device": "none"
           }
       },
       "fp16": {
           "enabled": true
       },
       "activation_checkpointing": {
           "partition_activations": true,
           "contiguous_memory_optimization": true
       }
   }
   ```

2. **Training Arguments**: Includes batch size, learning rate, warmup ratio, and evaluation strategy:
   ```python
   training_args = TrainingArguments(
       output_dir=f'finetuned_models/{args.run_name}_{formatted_time}',
       logging_steps=args.log_interval,
       num_train_epochs=args.num_epochs,
       per_device_train_batch_size=args.batch_size,
       per_device_eval_batch_size=args.batch_size,
       gradient_accumulation_steps=args.gradient_accumulation_steps,
       learning_rate=args.learning_rate,
       weight_decay=args.weight_decay,
       warmup_ratio=args.warmup_ratio,
       lr_scheduler_type=args.scheduler,
       fp16=True,
       deepspeed=args.ds_config,
       evaluation_strategy=args.evaluation_strategy,
   )
   ```

3. **Model Optimization**: Several techniques are applied to optimize the training process:
   ```python
   model.gradient_checkpointing_enable()
   model.enable_input_require_grads()
   model.is_parallelizable = True
   model.model_parallel = True
   model.config.use_cache = False
   ```

Sources: [fingpt/FinGPT_Forecaster/AAAI-Good-Data/config.json:1-40](), [fingpt/FinGPT_Forecaster/AAAI-Good-Data/train_lora.py:107-133](), [fingpt/FinGPT_Forecaster/AAAI-Good-Data/train.sh:1-21]()

## Task-Specific Fine-tuned Models

FinGPT provides several fine-tuned models for specific financial tasks, each optimized for different use cases.

### Financial Sentiment Analysis Models

The FinGPT Sentiment Analysis models (FinGPT v3.x) are fine-tuned to analyze sentiment in financial texts, particularly news and social media content.

```mermaid
flowchart TD
    subgraph "Sentiment Analysis Models"
        direction TB
        V31["FinGPT v3.1\nBase: ChatGLM2-6B"]
        V32["FinGPT v3.2\nBase: Llama2-7B"]
        V33["FinGPT v3.3\nBase: Llama2-13B"]
    end
    
    subgraph "Evaluation Datasets"
        direction TB
        FPB["Financial PhraseBank (FPB)"]
        FIQA["FiQA-SA"]
        TFNS["Twitter Financial News\nSentiment (TFNS)"]
        NWGI["News with GPT Instructions\n(NWGI)"]
    end
    
    V31 & V32 & V33 --> FPB & FIQA & TFNS & NWGI
    
    subgraph "Performance Metrics"
        direction TB
        ACC["Accuracy"]
        F1["F1 Score"]
    end
    
    FPB & FIQA & TFNS & NWGI --> ACC & F1
```

Sources: [README.md:72-97]()

Performance comparison of sentiment analysis models:

| Model | FPB (F1) | FiQA-SA (F1) | TFNS (F1) | NWGI (F1) | Training Hardware | Training Time | Cost |
|-------|----------|--------------|-----------|-----------|-------------------|--------------|------|
| FinGPT v3.3 (Llama2-13B) | **0.882** | 0.874 | **0.903** | **0.643** | 1 × RTX 3090 | 17.25 hours | $17.25 |
| FinGPT v3.2 (Llama2-7B) | 0.850 | 0.860 | 0.894 | 0.636 | 1 × A100 | 5.5 hours | $22.55 |
| FinGPT v3.1 (ChatGLM2-6B) | 0.855 | 0.850 | 0.875 | 0.642 | 1 × A100 | 5.5 hours | $22.55 |
| FinGPT 8-bit (Llama2) | 0.855 | 0.847 | 0.879 | 0.632 | 1 × RTX 3090 | 6.47 hours | $6.47 |
| FinGPT QLoRA (Llama2) | 0.777 | 0.752 | 0.828 | 0.583 | 1 × RTX 3090 | 4.15 hours | $4.15 |
| GPT-4 | 0.833 | 0.630 | 0.808 | - | - | - | - |
| FinBERT | 0.880 | 0.596 | 0.733 | 0.538 | 4 × NVIDIA K80 | - | - |

Sources: [README.md:83-97]()

### Multi-task Financial LLMs

FinGPT provides multi-task financial language models that can handle various financial NLP tasks using different base architectures.

```mermaid
flowchart LR
    subgraph "Base Models"
        direction TB
        LLAMA2["Llama2-7B"]
        FALCON["Falcon-7B"]
        BLOOM["Bloom-7B1"]
        MPT["MPT-7B"]
        CHATGLM["ChatGLM2-6B"]
        QWEN["Qwen-7B"]
    end
    
    subgraph "Multi-task Models"
        direction TB
        LLAMA2MT["fingpt-mt_llama2-7b_lora"]
        FALCONMT["fingpt-mt_falcon-7b_lora"]
        BLOOMMT["fingpt-mt_bloom-7b1_lora"]
        MPTMT["fingpt-mt_mpt-7b_lora"]
        CHATGLMMT["fingpt-mt_chatglm2-6b_lora"]
        QWENMT["fingpt-mt_qwen-7b_lora"]
    end
    
    LLAMA2 --> LLAMA2MT
    FALCON --> FALCONMT
    BLOOM --> BLOOMMT
    MPT --> MPTMT
    CHATGLM --> CHATGLMMT
    QWEN --> QWENMT
    
    subgraph "Supported Tasks"
        direction TB
        SENT["Financial Sentiment Analysis"]
        REL["Financial Relation Extraction"]
        HEAD["Financial Headline Classification"]
        NER["Financial Named Entity Recognition"]
    end
    
    LLAMA2MT & FALCONMT & BLOOMMT & MPTMT & CHATGLMMT & QWENMT --> SENT & REL & HEAD & NER
```

Sources: [README.md:139-148]()

These multi-task models support various financial NLP tasks:
- Financial sentiment analysis
- Financial relation extraction
- Financial headline classification
- Financial named entity recognition
- Financial Q&A

Sources: [README.md:122-136](), [README.md:139-148]()

### Stock Price Forecasting Models

The FinGPT Forecaster models are fine-tuned for predicting stock price movements based on financial news and market data.

```mermaid
flowchart TD
    subgraph "Forecaster Model Architecture"
        direction TB
        BASE["Llama2-7B Base Model"]
        LORA["LoRA Fine-tuning Layer"]
        FORECAST["FinGPT-Forecaster Model"]
        
        BASE --> LORA --> FORECAST
    end
    
    subgraph "Input Data"
        direction TB
        NEWS["Financial News"]
        PRICE["Historical Price Data"]
        FINANCIALS["Basic Financials"]
        
        NEWS & PRICE & FINANCIALS --> FORECAST
    end
    
    subgraph "Output"
        direction TB
        PRED["Price Movement Prediction"]
        POS["Positive Developments Analysis"]
        CONS["Potential Concerns Analysis"]
        ANAL["Market Analysis"]
        
        FORECAST --> PRED & POS & CONS & ANAL
    end
```

Sources: [fingpt/FinGPT_Forecaster/AAAI-Good-Data/Testing.ipynb:1-111](), [README.md:31-33](), [README.md:51-68]()

The FinGPT Forecaster model:
1. Accepts multiple inputs:
   - Ticker symbol (e.g., AAPL, MSFT, NVDA)
   - Prediction date
   - Number of past weeks of market news to analyze
   - Optional basic financial data

2. Produces structured output:
   - Positive developments
   - Potential concerns
   - Price movement prediction
   - Detailed market analysis

Sources: [fingpt/FinGPT_Forecaster/AAAI-Good-Data/Testing.ipynb:59-114](), [README.md:51-68]()

## Performance and Hardware Requirements

FinGPT models are designed to be efficient and accessible, with performance that competes with or exceeds much larger proprietary models.

### Hardware Efficiency

```mermaid
flowchart LR
    subgraph "Hardware Requirements"
        direction TB
        CONSUMER["Consumer Hardware\n(e.g., RTX 3090)"]
        DATACENTER["Data Center Hardware\n(e.g., A100)"]
    end
    
    subgraph "Training Optimizations"
        direction TB
        BIT8["8-bit Training"]
        QLORA["QLoRA (4-bit)"]
        LORA["Standard LoRA"]
    end
    
    CONSUMER --> BIT8 & QLORA
    DATACENTER --> LORA
    
    subgraph "Model Sizes"
        direction TB
        SMALL["Small Models\n(~7B parameters)"]
        MEDIUM["Medium Models\n(~13B parameters)"]
    end
    
    BIT8 & QLORA --> SMALL
    LORA --> SMALL & MEDIUM
```

Sources: [README.md:76-99]()

Notable efficiency achievements:
- FinGPT v3.3 (Llama2-13B): Trainable on a single RTX 3090 GPU
- 8-bit and QLoRA variants: Enable training on consumer hardware with minimal performance loss
- Training times ranging from 4-17 hours for sentiment models on consumer hardware

Sources: [README.md:76-99](), [README.md:150-152]()

### Performance Comparison with Larger Models

The fine-tuned FinGPT models achieve performance that competes with or exceeds much larger proprietary models:

| Model | Params | FPB (F1) | Training Cost | 
|-------|--------|----------|---------------|
| FinGPT v3.3 | 13B | 0.882 | ~$17 |
| GPT-4 | ~1T | 0.833 | - |
| BloombergGPT | 50B | 0.511 | ~$2.67M |
| Llama2-7B (base) | 7B | 0.390 | ~$4.23M |

Sources: [README.md:83-97]()

This performance advantage demonstrates the effectiveness of domain-specific fine-tuning with efficient techniques like LoRA, which enables:
1. Faster adaptation to new data
2. Lower computational requirements
3. Better performance on specialized financial tasks
4. Affordable fine-tuning even on consumer hardware

Sources: [README.md:42-48]()

## Conclusion

FinGPT's approach to models and fine-tuning represents a balance between performance, efficiency, and accessibility. By leveraging parameter-efficient fine-tuning techniques like LoRA and instruction tuning, FinGPT delivers state-of-the-art performance on financial tasks while requiring significantly less computational resources than training models from scratch.

This approach enables frequent model updates to incorporate new financial data, making it particularly suitable for the dynamic nature of financial markets where timely information is crucial for accurate analysis and prediction.

---

