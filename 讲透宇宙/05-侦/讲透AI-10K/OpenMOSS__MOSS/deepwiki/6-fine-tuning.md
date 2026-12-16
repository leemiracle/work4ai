<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS · page 6 Fine-tuning · fetched 2026-11-19 -->

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [SFT_data/conversations/conversation_without_plugins/helpful_conversations/helpful_complex_instruction_conversations/helpful_complex_instruction_conversation_2.json](SFT_data/conversations/conversation_without_plugins/helpful_conversations/helpful_complex_instruction_conversations/helpful_complex_instruction_conversation_2.json)
- [SFT_data/user_prompts/helpful_prompts_without_plugins/helpful_complex_instruction_prompts.jsonl](SFT_data/user_prompts/helpful_prompts_without_plugins/helpful_complex_instruction_prompts.jsonl)
- [requirements.txt](requirements.txt)

</details>



This page provides a technical guide for fine-tuning the MOSS language model. It covers the process of preparing training data, configuring the training environment, and running the fine-tuning process to create custom versions of MOSS tailored to specific use cases.

## Overview of MOSS Fine-tuning

Fine-tuning allows you to customize the MOSS base model for specific applications by training it on domain-specific conversational data. The MOSS project provides tools for Supervised Fine-Tuning (SFT), which enables you to adapt the pre-trained base model (`moss-moon-003-base`) to follow instructions, engage in multi-turn dialogues, or use various plugins.

```mermaid
flowchart TD
    subgraph "Fine-tuning Pipeline"
        direction LR
        A["Prepare Training Data"] --> B["Configure Training Environment"]
        B --> C["Run Fine-tuning Script"]
        C --> D["Evaluate Fine-tuned Model"]
        D --> E["Deploy Fine-tuned Model"]
    end

    subgraph "MOSS Models"
        direction TB
        F["moss-moon-003-base"] --> |"Fine-tune without plugins"| G["moss-moon-003-sft"]
        F --> |"Fine-tune with plugins"| H["moss-moon-003-sft-plugin"]
        G --> |"Quantize"| I["moss-moon-003-sft-int4/int8"]
        H --> |"Quantize"| J["moss-moon-003-sft-plugin-int4/int8"]
    end
```

Sources: [README.md:450-500](), [README_en.md:436-491]()

## Hardware and Software Requirements

### Hardware Requirements

Fine-tuning MOSS requires significant computational resources due to the model's size (16 billion parameters). Recommended hardware configurations:

| Configuration | Hardware |
|--------------|----------|
| Recommended | 4 machines with 8 GPUs each (32 GPUs total) |
| Minimum | 2 machines with 8 GPUs each (16 GPUs total) |
| Single machine | 1 machine with 8 A100/A800 GPUs |

### Software Dependencies

The following software dependencies are required for fine-tuning MOSS:

```
accelerate==0.17.1
numpy==1.24.2
regex==2022.10.31
torch==1.13.1+cu117
tqdm==4.64.1
transformers==4.25.1
```

Sources: [README.md:454-462](), [README_en.md:440-449]()

## Data Preparation

Fine-tuning MOSS requires properly structured conversational data. The data follows a specific JSON format with support for both regular conversations and plugin-augmented conversations.

### Data Format

MOSS fine-tuning data consists of conversation examples in JSON format. Each conversation includes:

1. A conversation ID
2. Meta instructions for the model
3. Multiple turns of dialogue
4. Optional plugin interactions (for plugin models)

```mermaid
classDiagram
    class ConversationData {
        +string conversation_id
        +string meta_instruction
        +int num_turns
        +object chat
    }
    
    class Chat {
        +object turn_1
        +object turn_2
        +object turn_n
    }
    
    class Turn {
        +string Human
        +string Inner Thoughts
        +string Commands
        +string Tool Responses
        +string MOSS
    }
    
    ConversationData --> Chat: contains
    Chat --> Turn: contains multiple
```

Example conversation format:

```
{
    "conversation_id": "2",
    "meta_instruction": "You are an AI assistant whose name is MOSS...",
    "num_turns": 4,
    "chat": {
        "turn_1": {
            "Human": "<|Human|>: [user message]<eoh>\n",
            "Inner Thoughts": "<|Inner Thoughts|>: [thoughts]<eot>\n",
            "Commands": "<|Commands|>: [commands]<eoc>\n",
            "Tool Responses": "<|Results|>: [results]<eor>\n",
            "MOSS": "<|MOSS|>: [assistant response]<eom>\n"
        },
        "turn_2": {
            ...
        }
    },
    "category": "awesome_zh"
}
```

Sources: [SFT_data/conversations/conversation_without_plugins/helpful_conversations/helpful_complex_instruction_conversations/helpful_complex_instruction_conversation_2.json:1-36]()

### Training Data Organization

The MOSS repository provides extensive fine-tuning datasets:

1. **Without Plugins**: Located in `SFT_data/conversations/conversation_without_plugins/` - Contains standard multi-turn dialogues for training general conversational ability
2. **With Plugins**: Located in `SFT_data/conversations/conversation_with_plugins/` - Contains dialogues with integrated tool use (search, calculator, etc.)

For your own fine-tuning, you should organize your data following the same structure and place it in the `sft_data` directory.

Sources: [README.md:49-52](), [README_en.md:49-52]()

## Fine-tuning Process

### Configuration Setup

Before starting fine-tuning, you need to configure the training environment:

1. Download the accelerate configuration files from the MOSS repository
2. Modify the configuration according to your hardware setup
3. For multi-node training, ensure proper network communication between nodes

### Running Fine-tuning

The fine-tuning process is executed using the `finetune_moss.py` script with appropriate arguments. Here's a typical execution flow:

```mermaid
sequenceDiagram
    participant User
    participant Accelerate
    participant DeepSpeed
    participant Model
    participant Data

    User->>Accelerate: Launch with config
    Accelerate->>DeepSpeed: Initialize distributed environment
    Accelerate->>Model: Load moss-moon-003-base
    Accelerate->>Data: Load training data
    loop Training
        Model->>Data: Process batch
        Data->>Model: Return tokenized conversations
        Model->>Model: Forward pass
        Model->>Model: Calculate loss
        Model->>Model: Backward pass
        DeepSpeed->>Model: Optimize parameters
    end
    Model->>User: Save checkpoints
```

An example bash script to start fine-tuning:

```bash
num_machines=4
num_processes=$((num_machines * 8))
machine_rank=0

accelerate launch \
    --config_file ./configs/sft.yaml \
    --num_processes $num_processes \
    --num_machines $num_machines \
    --machine_rank $machine_rank \
    --deepspeed_multinode_launcher standard finetune_moss.py \
    --model_name_or_path fnlp/moss-moon-003-base \
    --data_dir ./sft_data \
    --output_dir ./ckpts/moss-moon-003-sft \
    --log_dir ./train_logs/moss-moon-003-sft \
    --n_epochs 2 \
    --train_bsz_per_gpu 4 \
    --eval_bsz_per_gpu 4 \
    --learning_rate 0.000015 \
    --eval_step 200 \
    --save_step 2000
```

Sources: [README.md:469-491](), [README_en.md:455-488]()

### Important Training Parameters

The following table lists key parameters for the fine-tuning process:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| model_name_or_path | Path to the base model | fnlp/moss-moon-003-base |
| data_dir | Directory containing training data | ./sft_data |
| output_dir | Directory to save checkpoints | ./ckpts/moss-moon-003-sft |
| log_dir | Directory to save training logs | ./train_logs/moss-moon-003-sft |
| n_epochs | Number of training epochs | 2 |
| train_bsz_per_gpu | Training batch size per GPU | 4 |
| eval_bsz_per_gpu | Evaluation batch size per GPU | 4 |
| learning_rate | Learning rate for optimization | 0.000015 |
| eval_step | Number of steps between evaluations | 200 |
| save_step | Number of steps between checkpoint saves | 2000 |

Sources: [README.md:480-491](), [README_en.md:466-481]()

### Multi-node Training

For distributed training across multiple machines:

1. Run the same script on each machine
2. Set the correct `machine_rank` for each machine (0 for first machine, 1 for second, etc.)
3. Ensure all machines can communicate over the network
4. Use the same configuration file on all machines

## Special Notes and Considerations

When fine-tuning MOSS, there are some important considerations to keep in mind:

1. **Tokenizer Configuration**: In the `moss-moon-003-base` model tokenizer, the EOS token is `<|endoftext|>`, but during SFT it needs to be specified as `<eom>` token.

2. **Memory Requirements**: Fine-tuning requires significant GPU memory. Using mixed precision (FP16) and gradient accumulation can help reduce memory requirements.

3. **Data Quality**: The quality and diversity of your training data will significantly impact the performance of your fine-tuned model. Ensure your data covers a wide range of scenarios.

Sources: [README.md:501-502](), [README_en.md:490-490]()

## Available Fine-tuned Models

The MOSS project provides several pre-fine-tuned models that you can use as starting points or for reference:

| Model | Description | Use Case |
|-------|-------------|----------|
| moss-moon-003-base | Base model pre-trained on ~700B tokens | Starting point for fine-tuning |
| moss-moon-003-sft | Fine-tuned on ~1.1M conversations | General conversational AI |
| moss-moon-003-sft-plugin | Fine-tuned with plugin support | Tool-augmented conversational AI |
| moss-moon-003-sft-int4 | 4-bit quantized version of SFT model | Memory-constrained deployments |
| moss-moon-003-sft-int8 | 8-bit quantized version of SFT model | Memory-constrained deployments |
| moss-moon-003-sft-plugin-int4 | 4-bit quantized plugin model | Memory-constrained tool-using AI |
| moss-moon-003-sft-plugin-int8 | 8-bit quantized plugin model | Memory-constrained tool-using AI |

Sources: [README.md:36-45](), [README_en.md:36-45]()

## After Fine-tuning

After completing the fine-tuning process, you can:

1. **Evaluate the model**: Test the fine-tuned model on validation data to ensure it performs as expected
2. **Deploy the model**: Use the fine-tuned model in your application using the deployment methods described in [Deployment Guide](#4)
3. **Quantize the model**: If necessary, quantize the model to reduce memory requirements for deployment

For using the fine-tuned model, see the deployment sections in [Usage and Interfaces](#3).

---

