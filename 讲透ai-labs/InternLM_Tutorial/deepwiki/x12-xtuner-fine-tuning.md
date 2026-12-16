<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/Tutorial · extra page XTuner Fine-tuning · fetched 2026-11-19 -->

# XTuner Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/L1/XTuner/README.md](docs/L1/XTuner/README.md)
- [docs/L1/XTuner/easy_README.md](docs/L1/XTuner/easy_README.md)
- [docs/L1/XTuner/task.md](docs/L1/XTuner/task.md)

</details>



## Purpose and Scope

This document provides a comprehensive guide to fine-tuning large language models (LLMs) using XTuner within the InternLM ecosystem. XTuner is a specialized tool that enables efficient adaptation of LLMs for specific use cases through techniques like QLoRA (Quantized Low-Rank Adaptation). The primary focus is on fine-tuning the [InternLM2.5-7B-Chat](https://huggingface.co/internlm/internlm2_5-7b-chat) model to create a personalized assistant with custom knowledge or behavior.

After completing this guide, you will be able to:
- Set up the XTuner environment
- Prepare and customize training data
- Configure and execute the fine-tuning process
- Convert and merge model weights
- Deploy your fine-tuned model for interactive use

For more general information about the InternLM educational framework, see [InternLM Camp Educational Framework](#2).

## Fine-tuning Process Overview

```mermaid
flowchart TD
    subgraph "XTuner Fine-tuning Pipeline"
        A["Environment Setup"] --> B["Data Preparation"]
        B --> C["Configuration"]
        C --> D["Training"]
        D --> E["Weight Conversion"]
        E --> F["Model Merging"]
        F --> G["Deployment"]
    end
    
    subgraph "Key Components"
        M["Base Model\n(InternLM2.5-7B-Chat)"]
        D1["Training Data\n(JSONL format)"]
        C1["Configuration Files"]
        A1["LoRA Adapter"]
        F1["Merged Model"]
    end
    
    M -.-> D
    D1 -.-> B
    C1 -.-> C
    D --> A1
    A1 --> E
    M -.-> F
    A1 -.-> F
    F --> F1
    F1 -.-> G
```

Sources: [docs/L1/XTuner/README.md:10-17](), [docs/L1/XTuner/README.md:339-468]()

## Environment Setup

Before beginning the fine-tuning process, you need to set up a suitable environment with XTuner and its dependencies.

### Prerequisites

- Python 3.10 environment (recommended)
- GPU with at least 30% of an A100's capacity
- Access to the InternLM2.5-7B-Chat model

### Installation Steps

1. Create and activate a Python 3.10 virtual environment:
   ```bash
   mkdir -p /root/finetune && cd /root/finetune
   conda create -n xtuner-env python=3.10 -y
   conda activate xtuner-env
   ```

2. Install XTuner and its dependencies:
   ```bash
   cd /path/to/Tutorial/docs/L1/XTuner
   pip install -r requirements.txt
   ```

3. Verify the installation by checking if configuration files can be listed:
   ```bash
   xtuner list-cfg
   ```

Sources: [docs/L1/XTuner/README.md:20-62]()

## Data Preparation

XTuner requires training data in a specific format. This section explains how to prepare and customize your training data.

### Data Structure

The training data should be in JSONL format with the following structure:

```mermaid
classDiagram
    class "Training Data Format" {
        +List~Conversation~ conversations
    }
    
    class "Conversation" {
        +List~Message~ messages
    }
    
    class "Message" {
        +String role
        +String content
    }
    
    "Training Data Format" --> "Conversation" : contains
    "Conversation" --> "Message" : contains
```

### Customizing Training Data

The tutorial provides a script to modify existing training data by replacing specific text (e.g., changing the assistant's name):

1. Create a data directory and copy the sample data:
   ```bash
   mkdir -p /root/finetune/data && cd /root/finetune/data
   cp -r /root/Tutorial/data/assistant_Tuner.jsonl /root/finetune/data
   ```

2. Create and modify a script to customize the data:
   ```bash
   touch /root/finetune/data/change_script.py
   # Edit the script to replace "尖米" with your preferred name
   ```

3. Run the script to generate customized training data:
   ```bash
   python change_script.py ./assistant_Tuner.jsonl ./assistant_Tuner_change.jsonl
   ```

Sources: [docs/L1/XTuner/README.md:112-243]()

## Configuration Setup

XTuner uses configuration files to control the fine-tuning process. This section explains how to set up and modify these configurations.

### Creating a Configuration File

1. Create a configuration directory:
   ```bash
   mkdir -p /root/finetune/config && cd /root/finetune/config
   ```

2. Copy a template configuration:
   ```bash
   xtuner copy-cfg internlm2_5_chat_7b_qlora_alpaca_e3 ./
   ```

3. Modify the configuration file to specify:
   - The path to the pre-trained model
   - The path to your custom training data
   - Evaluation prompts
   - Dataset processing parameters

```mermaid
flowchart LR
    subgraph "Configuration Components"
        A["Model Settings"] --> A1["pretrained_model_name_or_path"]
        A --> A2["prompt_template"]
        
        B["Data Settings"] --> B1["alpaca_en_path"]
        B --> B2["dataset_map_fn"]
        
        C["Training Settings"] --> C1["max_length"]
        C --> C2["batch_size"]
        C --> C3["learning_rate"]
        C --> C4["max_epochs"]
        
        D["Evaluation Settings"] --> D1["evaluation_inputs"]
    end
```

### Key Configuration Parameters

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `pretrained_model_name_or_path` | Path to base model | `/root/finetune/models/internlm2_5-7b-chat` |
| `alpaca_en_path` | Path to training data | `/root/finetune/data/assistant_Tuner_change.jsonl` |
| `max_length` | Maximum token length | 2048 |
| `batch_size` | Batch size per device | 1 |
| `max_epochs` | Number of training epochs | 3 |
| `lr` | Learning rate | 2e-4 |
| `warmup_ratio` | Learning rate warmup ratio | 0.03 |
| `evaluation_inputs` | Prompts for evaluation | ["请介绍一下你自己", "Please introduce yourself"] |

Sources: [docs/L1/XTuner/README.md:253-303](), [docs/L1/XTuner/README.md:307-332]()

## Training Process

Once the environment, data, and configuration are set up, you can start the fine-tuning process.

### Model Preparation

1. Create a models directory and link to the base model:
   ```bash
   mkdir /root/finetune/models
   ln -s /path/to/internlm2_5-7b-chat /root/finetune/models/internlm2_5-7b-chat
   ```

### Running Fine-tuning

Execute the training with DeepSpeed for efficient GPU memory usage:

```bash
cd /root/finetune
xtuner train ./config/internlm2_5_chat_7b_qlora_alpaca_e3_copy.py --deepspeed deepspeed_zero2 --work-dir ./work_dirs/assistTuner
```

The `--deepspeed deepspeed_zero2` option enables efficient memory usage through the DeepSpeed optimization library, while `--work-dir` specifies where to save training outputs and checkpoints.

```mermaid
flowchart TD
    subgraph "Training Architecture"
        A["XTuner"] --> B["DeepSpeed Zero-2"]
        B --> C["QLoRA Mechanism"]
        C --> D["Base Model\n(Frozen Weights)"]
        C --> E["LoRA Adapter\n(Trainable Weights)"]
    end
    
    subgraph "Training Process"
        F["Configuration"] --> A
        G["Training Data"] --> A
        A --> H["Checkpoint Files"]
        H --> I["Final Model (.pth)"]
    end
```

Sources: [docs/L1/XTuner/README.md:340-356]()

## Model Conversion and Merging

After fine-tuning, you need to convert the trained weights and merge them with the base model.

### Weight Conversion

Convert the PyTorch checkpoint to the HuggingFace format:

```bash
cd /root/finetune/work_dirs/assistTuner
pth_file=`ls -t /root/finetune/work_dirs/assistTuner/*.pth | head -n 1 | sed 's/:$//'`
export MKL_SERVICE_FORCE_INTEL=1
export MKL_THREADING_LAYER=GNU
xtuner convert pth_to_hf ./internlm2_5_chat_7b_qlora_alpaca_e3_copy.py ${pth_file} ./hf
```

This creates a HuggingFace-compatible adapter model in the `./hf` directory.

### Model Merging

Merge the LoRA adapter with the base model to create a complete, fine-tuned model:

```bash
export MKL_SERVICE_FORCE_INTEL=1
export MKL_THREADING_LAYER=GNU
xtuner convert merge /root/finetune/models/internlm2_5-7b-chat ./hf ./merged --max-shard-size 2GB
```

This creates a fully merged model in the `./merged` directory, with weights split into multiple files of maximum 2GB each.

```mermaid
flowchart LR
    subgraph "Conversion Process"
        A["PyTorch Checkpoint (.pth)"] --> B["xtuner convert pth_to_hf"]
        B --> C["HuggingFace LoRA Adapter"]
    end
    
    subgraph "Merging Process"
        D["Base Model"] --> E["xtuner convert merge"]
        C --> E
        E --> F["Merged Model"]
    end
```

Sources: [docs/L1/XTuner/README.md:358-467]()

## Model Deployment

After obtaining the merged model, you can deploy it for interactive use.

### Using the Streamlit Web UI

1. Modify the provided demo script to use your fine-tuned model:
   ```bash
   cd ~/Tutorial/tools/L1_XTuner_code
   # Edit the script to point to your merged model
   ```

2. Launch the Streamlit interface:
   ```bash
   conda activate xtuner-env
   pip install streamlit==1.31.0
   streamlit run /root/Tutorial/tools/L1_XTuner_code/xtuner_streamlit_demo.py
   ```

3. Access the interface through your browser at `http://127.0.0.1:8501`

Sources: [docs/L1/XTuner/README.md:469-503]()

## Advanced Settings and Troubleshooting

### Fine-tuning Parameters

XTuner allows customization of numerous parameters to optimize the fine-tuning process:

| Parameter Category | Example Parameters |
|-------------------|-------------------|
| Data Processing | `max_length`, `pack_to_max_length` |
| Training Strategy | `accumulative_counts`, `max_epochs` |
| Optimization | `lr`, `betas`, `weight_decay`, `warmup_ratio` |
| Model Saving | `save_steps`, `save_total_limit` |

### Common Issues

1. **SSL Certificate Errors**: If you encounter SSL certificate verification errors during installation, you might need to use the `--trusted-host` option:
   ```bash
   pip install --trusted-host mirrors.aliyun.com -e '.[deepspeed]' -i https://mirrors.aliyun.com/pypi/simple/
   ```

2. **Path Errors**: Ensure all file paths in the configuration file are correct and accessible.

3. **Memory Issues**: If you encounter out-of-memory errors, try reducing the batch size or using DeepSpeed with a more aggressive optimization level.

Sources: [docs/L1/XTuner/README.md:43-51](), [docs/L1/XTuner/README.md:307-332]()

## Conclusion

XTuner provides a streamlined workflow for fine-tuning InternLM models to create customized assistants with specific knowledge or behavior patterns. By following this guide, you should be able to successfully fine-tune an InternLM2.5-7B-Chat model and deploy it for interactive use.

For more advanced applications and multi-agent systems, see [Lagent Multi-Agent System](#2.3.1).

---

