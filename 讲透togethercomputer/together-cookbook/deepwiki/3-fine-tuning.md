<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/together-cookbook · page 3 Fine-tuning · fetched 2026-12-02 -->

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Finetuning/Continual_Finetuning.ipynb](Finetuning/Continual_Finetuning.ipynb)
- [Finetuning/DPO_Finetuning.ipynb](Finetuning/DPO_Finetuning.ipynb)
- [Finetuning/Finetuning_Guide.ipynb](Finetuning/Finetuning_Guide.ipynb)
- [LoRA_Finetuning&Inference.ipynb](LoRA_Finetuning&Inference.ipynb)
- [LongContext_Finetuning_RepetitionTask.ipynb](LongContext_Finetuning_RepetitionTask.ipynb)
- [Summarization_LongContext_Finetuning.ipynb](Summarization_LongContext_Finetuning.ipynb)
- [datasets/small_coqa_10.jsonl](datasets/small_coqa_10.jsonl)
- [images/lora.png](images/lora.png)

</details>



Fine-tuning allows you to customize large language models (LLMs) for specific tasks or domains by training them on targeted datasets. The Together AI platform offers various approaches to fine-tuning, from standard supervised fine-tuning to more specialized techniques like LoRA, DPO, and long context fine-tuning. This page explains the fine-tuning capabilities available through Together AI, including preparation steps, execution, monitoring, and inference using fine-tuned models.

For specialized fine-tuning approaches, refer to the following pages:
- Continual Fine-tuning in [Fine-tuning Guide](#3.1)
- Direct Preference Optimization in [DPO Fine-tuning](#3.3)
- Long Context Fine-tuning in [Long Context Fine-tuning](#3.4)
- LoRA Fine-tuning in [LoRA Fine-tuning and Inference](#3.5)
- Multi-turn Conversation Fine-tuning in [Multiturn Conversation Fine-tuning](#3.6)

## Fine-tuning Approaches Overview

Together AI supports multiple fine-tuning approaches, each with specific use cases and advantages.

### Fine-tuning Approaches Diagram

```mermaid
graph TD
    A["Fine-tuning Approaches"] --> B["Standard Fine-tuning"]
    A --> C["Continual Fine-tuning (CFT)"]
    A --> D["LoRA (Low-Rank Adaptation)"]
    A --> E["Direct Preference Optimization (DPO)"]
    A --> F["Long Context Fine-tuning"]
    
    B --> B1["General purpose task adaptation"]
    C --> C1["Sequential learning on multiple datasets"]
    D --> D1["Parameter-efficient fine-tuning"]
    E --> E1["Learning from human preferences"]
    F --> F1["Specialized for long input contexts"]
    
    B1 --> BA["Full parameter updates"]
    C1 --> CA["Builds on previous checkpoints"]
    D1 --> DA["Small adapter matrices"]
    E1 --> EA["Preference pair optimization"]
    F1 --> FA["Context length extension"]
    
    classDef approach fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef detail fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class B,C,D,E,F approach;
    class B1,C1,D1,E1,F1,BA,CA,DA,EA,FA detail;
```

Sources: [Finetuning/Finetuning_Guide.ipynb:14-27](), [Finetuning/Continual_Finetuning.ipynb:19-31](), [LoRA_Finetuning&Inference.ipynb:19-38](), [Finetuning/DPO_Finetuning.ipynb:18-26](), [LongContext_Finetuning_RepetitionTask.ipynb:20-38]()

### Standard Fine-tuning
Standard fine-tuning adapts a pre-trained model to specific tasks or domains by training on a targeted dataset. This approach updates all model parameters and is suitable for general-purpose adaptation of model behavior to specific tasks.

### Continual Fine-tuning (CFT)
Continual fine-tuning sequentially trains a model on multiple datasets over time, building upon previous checkpoints. This approach allows for:
- Efficient learning that retains knowledge from previous training
- Iterative improvement of models with new data
- Reduced catastrophic forgetting compared to independent fine-tuning sessions

### LoRA (Low-Rank Adaptation)
LoRA is a parameter-efficient fine-tuning technique that adds small trainable parameters (adapter matrices) alongside original model weights instead of updating all parameters. Benefits include:
- Dramatically reduced computing resources required
- Faster training time
- The ability to swap between multiple adapters during inference
- Maintained performance comparable to full fine-tuning

### Direct Preference Optimization (DPO)
DPO fine-tunes models using pairs of responses where one is preferred over the other. Unlike Reinforcement Learning from Human Feedback (RLHF), DPO:
- Directly optimizes the model using preference data
- Doesn't require a separate reward model
- Is more efficient while achieving comparable or better results

### Long Context Fine-tuning
Long context fine-tuning specializes models for handling extended input sequences (32k-128k tokens). This approach is useful for tasks requiring comprehension of lengthy documents, such as:
- Document summarization
- Information extraction from long sources
- Content repetition from distant parts of the input

Sources: [Finetuning/Finetuning_Guide.ipynb:14-27](), [Finetuning/Continual_Finetuning.ipynb:19-31](), [LoRA_Finetuning&Inference.ipynb:19-38](), [Finetuning/DPO_Finetuning.ipynb:18-26](), [LongContext_Finetuning_RepetitionTask.ipynb:20-38](), [Summarization_LongContext_Finetuning.ipynb:19-34]()

## Fine-tuning Workflow

The standard fine-tuning process on Together AI follows these key steps:

### Fine-tuning Process Diagram

```mermaid
flowchart LR
    A["Data Preparation"] --> B["Dataset Upload"]
    B --> C["Job Configuration"]
    C --> D["Job Execution"]
    D --> E["Monitoring"]
    E --> F["Evaluation"]
    F --> G["Inference"]
    
    subgraph "Data Pipeline"
        A --> A1["Format Selection\n(Chat/Instruction/Preference)"]
        A --> A2["JSON/JSONL Conversion"]
        A --> A3["Data Validation"]
    end
    
    subgraph "Job Parameters"
        C --> C1["Base Model Selection"]
        C --> C2["Hyperparameter Selection"]
        C --> C3["Fine-tuning Approach"]
    end
    
    subgraph "Monitoring Tools"
        E --> E1["Together AI Dashboard"]
        E --> E2["Weights & Biases Integration"]
        E --> E3["API Status Checks"]
    end
    
    subgraph "Deployment Options"
        G --> G1["Serverless Inference"]
        G --> G2["Dedicated Endpoints"]
        G --> G3["LoRA Adapter Inference"]
    end
    
    classDef mainStep fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef subStep fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class A,B,C,D,E,F,G mainStep;
    class A1,A2,A3,C1,C2,C3,E1,E2,E3,G1,G2,G3 subStep;
```

Sources: [Finetuning/Finetuning_Guide.ipynb:33-42](), [Finetuning/Finetuning_Guide.ipynb:56-73](), [Finetuning/Finetuning_Guide.ipynb:435-452](), [Finetuning/Finetuning_Guide.ipynb:483-494]()

### Data Preparation
The first step is to prepare your data in the format required by Together AI:

#### Data Format Requirements by Fine-tuning Type

| Fine-tuning Type | Required Format | Example Structure |
|------------------|-----------------|-------------------|
| Standard (Chat) | JSONL with messages array | `{"messages": [{"role": "system", "content": "..."}, {"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}]}` |
| Standard (Instruction) | JSONL with input/output | `{"input": "...", "output": "..."}` |
| Preference (DPO) | JSONL with preferred/non-preferred | `{"input": {"messages": [...]}, "preferred_output": [...], "non_preferred_output": [...]}` |
| Generic Text | JSONL with text field | `{"text": "..."}` |

The most common format for conversation data requires:
- A JSON object per line
- Each object containing a list of messages under the `"messages"` key
- Each message having a `"role"` (`system`, `user`, or `assistant`) and `"content"`

```
{"messages": [{"role": "system", "content": "You are a helpful assistant."}, 
              {"role": "user", "content": "Hello!"}, 
              {"role": "assistant", "content": "Hi! How can I help you?"}]}
```

Sources: [Finetuning/Finetuning_Guide.ipynb:56-73](), [Finetuning/DPO_Finetuning.ipynb:192-225]()

### Dataset Upload
Once you've prepared your dataset, use the Together Python client to:
1. Validate the format with `check_file`
2. Upload to Together AI with `files.upload()`

```python
from together.utils import check_file
sft_report = check_file("your_dataset.jsonl")
train_file_resp = client.files.upload("your_dataset.jsonl", check=True)
training_file_id = train_file_resp.id
```

Sources: [Finetuning/Finetuning_Guide.ipynb:389-429](), [LoRA_Finetuning&Inference.ipynb:96-126]()

### Job Configuration and Execution
Configure your fine-tuning job using the `fine_tuning.create()` method with appropriate parameters:

```python
ft_resp = client.fine_tuning.create(
    training_file = training_file_id,
    model = "meta-llama/Meta-Llama-3.1-8B-Instruct-Reference",
    train_on_inputs = "auto",
    n_epochs = 3,
    n_checkpoints = 1,
    wandb_api_key = WANDB_API_KEY,
    lora = True,  # For LoRA fine-tuning
    learning_rate = 1e-5,
    suffix = "my-custom-model",
)
```

#### Key Configuration Parameters

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `model` | Base model to fine-tune | `"meta-llama/Meta-Llama-3.1-8B-Instruct-Reference"` |
| `training_file` | ID of uploaded dataset | `"file-xxxx-xxxx-xxxx"` |
| `validation_file` | Optional validation dataset ID | `"file-xxxx-xxxx-xxxx"` |
| `n_epochs` | Training iterations over data | `1-5` |
| `learning_rate` | Step size for updates | `1e-6` to `1e-4` |
| `batch_size` | Examples processed per iteration | `"auto"` or numeric value |
| `lora` | Enable LoRA fine-tuning | `True/False` |
| `suffix` | Custom name component | `"my-custom-model"` |
| `train_on_inputs` | Include input tokens in training | `True/False/"auto"` |

Sources: [Finetuning/Finetuning_Guide.ipynb:435-475](), [LoRA_Finetuning&Inference.ipynb:131-163](), [Finetuning/DPO_Finetuning.ipynb:356-380]()

### Monitoring and Evaluation
Monitor your fine-tuning job using:

```python
# Get job status
job_status = client.fine_tuning.retrieve(ft_resp.id)

# View logs and events
for event in client.fine_tuning.list_events(id=ft_resp.id).data:
    print(event.message)
```

The job status will be one of:
- `STATUS_PENDING`: Job is in queue
- `STATUS_RUNNING`: Fine-tuning is in progress
- `STATUS_SUCCEEDED`: Job completed successfully
- `STATUS_FAILED`: Job failed with errors
- `STATUS_CANCELLED`: Job was manually cancelled

You can also monitor training metrics and progress through Weights & Biases if you provided a `wandb_api_key`.

Sources: [Finetuning/Finetuning_Guide.ipynb:483-546]()

## Inference with Fine-tuned Models

Once fine-tuning completes, you can use your fine-tuned model in two ways:

### Inference Methods Diagram

```mermaid
graph TD
    A["Inference with Fine-tuned Models"] --> B["Serverless Inference"]
    A --> C["Dedicated Endpoints"]
    A --> D["LoRA Adapter Inference"]
    
    B --> B1["model = ft_resp.output_name"]
    B --> B2["client.chat.completions.create(model=model)"]
    
    C --> C1["Deploy via Together Dashboard"]
    C --> C2["Use Custom Endpoint URL"]
    
    D --> D1["model = ft_resp.output_name + '-adapter'"]
    D --> D2["Swap Between Multiple Adapters"]
    
    classDef methods fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef impl fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class A,B,C,D methods;
    class B1,B2,C1,C2,D1,D2 impl;
```

Sources: [Finetuning/Finetuning_Guide.ipynb:561-599](), [LoRA_Finetuning&Inference.ipynb:220-239](), [LoRA_Finetuning&Inference.ipynb:255-333](), [Summarization_LongContext_Finetuning.ipynb:221-224]()

### Serverless Inference
Inference with fine-tuned models follows the same pattern as regular model inference:

```python
# Get the fine-tuned model name
finetuned_model = ft_resp.output_name

# Run inference
response = client.chat.completions.create(
    model = finetuned_model,
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "What is the capital of France?"},
    ],
    temperature=0.7,
)
```

For LoRA models, append `-adapter` to the model name for serverless LoRA inference:

```python
response = client.chat.completions.create(
    model = finetuned_model + '-adapter',
    messages=[ ... ],
)
```

### Dedicated Endpoint Deployment
For high-throughput or low-latency requirements, you can deploy your model to a dedicated endpoint through the Together AI dashboard. This gives you:
- Consistent performance
- Higher throughput
- Custom hardware selection
- Reserve capacity for your use case

### LoRA Adapter Swapping
A unique benefit of LoRA fine-tuning is the ability to swap between different fine-tuned adapters while using the same base model. This allows efficient evaluation of multiple fine-tunes:

```python
# Define multiple LoRA adapters
adapters = [
    "account/model-name-adapter-1",
    "account/model-name-adapter-2",
    "account/model-name-adapter-3"
]

# Loop through adapters with the same query
for adapter in adapters:
    response = client.chat.completions.create(
        model = adapter,
        messages=[ ... ],
    )
    print(f"Response from {adapter}:\n{response.choices[0].message.content}")
```

Sources: [Finetuning/Finetuning_Guide.ipynb:561-653](), [LoRA_Finetuning&Inference.ipynb:220-239](), [LoRA_Finetuning&Inference.ipynb:255-333]()

## Evaluation

Evaluate your fine-tuned model's performance by comparing it to the base model on appropriate metrics:

### Evaluation Approaches

| Task Type | Evaluation Metrics | Implementation |
|-----------|-------------------|----------------|
| General/Classification | Accuracy, F1, Precision/Recall | Compare predictions to ground truth |
| Summarization | ROUGE scores | Use `rouge` package from HuggingFace |
| Long-context tasks | Levenshtein distance, ROUGE | Compare with expected outputs |
| Text generation | Human evaluation, automated metrics | Quality, coherence, relevance |

The most common pattern is:
1. Define test examples with known ground truth
2. Get predictions from both base and fine-tuned models
3. Calculate metrics for both sets of predictions
4. Compare the results to quantify improvement

Sources: [Finetuning/Finetuning_Guide.ipynb:654-689](), [LongContext_Finetuning_RepetitionTask.ipynb:436-495](), [Summarization_LongContext_Finetuning.ipynb:330-441]()

## Fine-tuning Implementations by Type

Together AI provides specialized implementations for various fine-tuning approaches:

### Fine-tuning Implementation Comparison

```mermaid
graph TD
    A["Together AI Fine-tuning Implementations"] --> B["Standard\nFine-tuning"]
    A --> C["Continual\nFine-tuning"]
    A --> D["LoRA\nFine-tuning"]
    A --> E["DPO\nFine-tuning"]
    A --> F["Long-Context\nFine-tuning"]
    
    B --> B1["client.fine_tuning.create()"]
    B --> B2["Full Parameter Updates"]
    B --> B3["General Task Adaptation"]
    
    C --> C1["Sequential Training"]
    C --> C2["Use Previous Checkpoints"]
    C --> C3["Reduced Forgetting"]
    
    D --> D1["lora=True Parameter"]
    D --> D2["Low-Rank Adaptation Matrices"]
    D --> D3["Adapter Swappable"]
    
    E --> E1["Preference Data Format"]
    E --> E2["Preferred/Non-preferred Pairs"]
    E --> E3["No Reward Model Required"]
    
    F --> F1["Extended Context Windows"]
    F --> F2["Task-specific Long-input Data"]
    F --> F3["32k-128k Token Support"]
    
    classDef mainTypes fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef details fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class A,B,C,D,E,F mainTypes;
    class B1,B2,B3,C1,C2,C3,D1,D2,D3,E1,E2,E3,F1,F2,F3 details;
```

Sources: [Finetuning/Finetuning_Guide.ipynb](), [Finetuning/Continual_Finetuning.ipynb](), [LoRA_Finetuning&Inference.ipynb](), [Finetuning/DPO_Finetuning.ipynb](), [LongContext_Finetuning_RepetitionTask.ipynb](), [Summarization_LongContext_Finetuning.ipynb]()

### Standard Fine-tuning Implementation
Standard fine-tuning updates all model parameters with your custom dataset:

```python
ft_resp = client.fine_tuning.create(
    training_file = training_file_id,
    model = "meta-llama/Meta-Llama-3.1-8B-Instruct-Reference",
    n_epochs = 3,
    learning_rate = 2e-5,
    suffix = "my-custom-model",
)
```

### Continual Fine-tuning Implementation
Continual fine-tuning builds upon previous fine-tuning checkpoints:

```python
# First fine-tuning job
ft1_resp = client.fine_tuning.create(
    training_file = dataset1_id,
    model = "meta-llama/Meta-Llama-3.1-8B-Instruct-Reference",
    suffix = "stage1",
)

# Subsequent fine-tuning starting from previous checkpoint
ft2_resp = client.fine_tuning.create(
    training_file = dataset2_id,
    model = ft1_resp.output_name,  # Use previous fine-tuned model as base
    suffix = "stage2",
)
```

### LoRA Fine-tuning Implementation
LoRA fine-tuning uses parameter-efficient adapters:

```python
ft_resp = client.fine_tuning.create(
    training_file = training_file_id,
    model = "meta-llama/Meta-Llama-3.1-8B-Instruct-Reference",
    lora = True,  # Enable LoRA
    lora_r = 32,  # LoRA rank
    lora_alpha = 64,  # LoRA scaling
    lora_dropout = 0.05,  # LoRA dropout
    suffix = "lora-adapter",
)
```

### DPO Fine-tuning Implementation
DPO fine-tuning uses preference data for alignment:

```python
ft_resp = client.fine_tuning.create(
    training_file = preference_file_id,
    validation_file = validation_file_id,
    model = "meta-llama/Meta-Llama-3.1-8B-Instruct-Reference", 
    suffix = "dpo-helpfulness",
    method = "dpo",  # Specify DPO method
    dpo_beta = 0.1,  # DPO hyperparameter
    learning_rate = 5e-7,
    n_epochs = 1,
)
```

### Long Context Fine-tuning Implementation
Fine-tune models specifically for handling long contexts:

```python
ft_resp = client.fine_tuning.create(
    training_file = long_context_file_id, 
    model = "meta-llama/Meta-Llama-3.1-8B-32k-Instruct-Reference",  # Long context base model
    learning_rate = 7e-5,
    n_epochs = 4,
    lora = True,
    suffix = "long-context-summarization",
)
```

Sources: [Finetuning/Finetuning_Guide.ipynb:454-475](), [Finetuning/Continual_Finetuning.ipynb:47-69](), [LoRA_Finetuning&Inference.ipynb:128-163](), [Finetuning/DPO_Finetuning.ipynb:356-380](), [Summarization_LongContext_Finetuning.ipynb:126-195]()

## Summary

Fine-tuning on Together AI offers a flexible way to customize LLMs for specific applications. The platform supports multiple approaches from standard supervised fine-tuning to specialized techniques like LoRA and DPO. The workflow involves data preparation, job configuration, execution, monitoring, and deployment for inference. By selecting the appropriate fine-tuning approach and carefully preparing your data, you can significantly enhance model performance for your specific use cases.

---

