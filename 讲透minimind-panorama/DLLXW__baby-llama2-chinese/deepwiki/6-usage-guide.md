<!-- source: DeepWiki mcp.deepwiki.com · repo DLLXW/baby-llama2-chinese · page 6 Usage Guide · fetched 2026-11-26 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide provides practical instructions for using the Baby-Llama2-Chinese system. It covers the complete workflow from environment setup and data preparation to model training, evaluation, and generation using trained models. This document is intended for technical users who want to train and use small-parameter Chinese language models based on the Llama2 architecture.

For conceptual information about the project goals, see [Project Goals and Features](#1.1). For details about the system architecture, see [System Architecture](#2).

## Installation and Setup

### Requirements

- Python 3.8+
- PyTorch 1.10+
- CUDA-compatible GPU(s)
- Minimum 24GB VRAM for training small models (e.g., NVIDIA 3090)
- For distributed training: Multiple GPUs (examples use 4x NVIDIA 3090)
- Approximately 120GB disk space for the full pre-training dataset (634 billion tokens)

### Environment Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/DLLXW/baby-llama2-chinese.git
   cd baby-llama2-chinese
   ```

2. Install required packages:
   ```bash
   pip install torch torchvision torchaudio
   pip install transformers datasets
   pip install pandas numpy tqdm
   ```

### Data Preparation

#### Pre-training Data

The system uses the ChatGLM2-6B tokenizer with a vocabulary size of 64,793:

1. Download pre-processed pre-training data from Baidu Cloud:
   - Link and extraction code are provided in the README
   
2. Place the downloaded data in the `./data/` directory

3. Update the data paths in `data_process.py`:
   ```python
   data_path_list = [
       "./data/wiki_zh",          # Chinese Wikipedia
       "./data/baike",            # Baidu Baike
       "./data/c4_zh",            # C4_zh dataset
       "./data/wudao",            # WuDaoCorpora
       "./data/medical"           # Medical datasets
   ]
   ```

4. Generate the binary training file:
   ```bash
   python data_process.py
   ```

#### Supervised Fine-Tuning (SFT) Data

Process the SFT data:
```bash
python sft_data_process.py
```

This generates `sft_data.csv` in the `./sft_data/` directory containing processed instruction data from alpaca-zh, bell, and medical datasets.

#### Data Cleaning (Optional)

For cleaning your own data:
```bash
cd data_clean
python clear.py
```

This provides functions for text filtering, deduplication, and format conversion.

##### Data Preparation Workflow

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Download Pre-processed Data"]
    
    subgraph "Pre-training Data Flow"
        C --> D["Place in ./data/ Directory"]
        D --> E["Update data_path_list in data_process.py"]
        E --> F["Run data_process.py"]
        F --> G["pretrain_data.bin Generated"]
    end
    
    subgraph "SFT Data Flow"
        C --> H["Run sft_data_process.py"]
        H --> I["sft_data.csv Generated"]
    end
    
    subgraph "Optional Data Cleaning"
        J["Run clear.py in data_clean/"]
        J --> K["Short Text Filtering"]
        K --> L["Deduplication (Minhash/Simhash)"]
        L --> M["Format Conversion"]
    end
    
    D --> J
```

Sources: [README.md:17-24](), [README.md:30-32](), [README.md:66-90]()

## Training a Model

### Pre-training

1. Adjust model parameters in `pretrain.py` based on your hardware capabilities:

   | Model Size | Parameters | Configuration |
   |------------|------------|--------------|
   | Small | ~92M | `max_seq_len=512, dim=512, n_layers=8, n_heads=8` |
   | Medium | ~218M | `max_seq_len=1024, dim=1024, n_layers=12, n_heads=8` |

2. Start pre-training using distributed training:

   ```bash
   # For running in the background
   screen -S pretraining
   
   # Start distributed training on 4 GPUs
   torchrun --standalone --nproc_per_node=4 pretrain.py
   ```

3. Pre-trained models will be saved in the `out/pretrain/` directory

### Supervised Fine-Tuning (SFT)

1. Ensure you have processed the SFT data as described above

2. Start fine-tuning:
   ```bash
   python sft.py
   ```

3. Fine-tuned models will be saved in the `out/sft/` directory

The system supports two categories of fine-tuning:
- **General-purpose chat models**: Using alpaca-zh and bell datasets
- **Domain-specific models**: Using medical datasets for healthcare applications

##### Training Workflow

```mermaid
flowchart TD
    A["pretrain_data.bin"] --> B["Configure Model Parameters in pretrain.py"]
    
    B --> C["Run Distributed Pre-training
    torchrun --nproc_per_node=4 pretrain.py"]
    
    C --> D["Pre-trained Model
    saved in out/pretrain/"]
    
    E["sft_data.csv"] --> F["Run Fine-tuning
    python sft.py"]
    
    D -->|"Base Model"| F
    
    F --> G["Fine-tuned Model
    saved in out/sft/"]
    
    subgraph "Model Configuration in pretrain.py"
        H["Small (92M):
        max_seq_len=512
        dim=512
        n_layers=8
        n_heads=8"]
        
        I["Medium (218M):
        max_seq_len=1024
        dim=1024
        n_layers=12
        n_heads=8"]
    end
    
    B --- H
    B --- I
```

Sources: [README.md:25-29](), [README.md:33-35](), [README.md:97-106](), [README.md:154-162]()

## Evaluating and Using Models

### Evaluating Pre-trained Models

Pre-trained models are evaluated on their text continuation capabilities:

1. Run the evaluation script:
   ```bash
   python eval_pretrain.py
   ```

2. Example prompts for testing:
   - Classical Chinese poetry: `床前明月光，疑是地上霜。举头望明月，`
   - Story continuation: `《小王子》是一本畅销童话书，它讲述了：`

3. Analyze the quality and coherence of generated continuations

### Evaluating Fine-tuned Models

Fine-tuned models are evaluated on their instruction-following capabilities:

1. Run the evaluation script:
   ```bash
   python eval.py
   ```

2. Example questions for testing:
   - Medical questions: `最近我在办公室坐久了会感到头晕，请问这是什么原因?有什么缓解办法吗？`
   - Domain-specific inquiries: `前列腺囊肿的症状是什么？`
   - General knowledge questions: `请问，世界上最大的动物是什么？`

3. Assess response quality, accuracy, and helpfulness

### Using Models for Text Generation

To integrate models into your applications:

1. Load the model:
   ```python
   from model import Transformer
   import torch
   
   # Define model configuration
   model_args = {
       'dim': 1024,
       'n_layers': 12,
       'n_heads': 8,
       'vocab_size': 64793,  # ChatGLM2 tokenizer vocabulary size
       'max_seq_len': 1024,
   }
   
   # Initialize model
   model = Transformer(**model_args)
   
   # Load weights
   checkpoint_path = 'out/sft/model.pth'  # or 'out/pretrain/model.pth'
   checkpoint = torch.load(checkpoint_path, map_location='cpu')
   model.load_state_dict(checkpoint)
   
   # Set to evaluation mode
   model.eval()
   ```

2. Generate text:
   ```python
   from tokenizer import tokenizer
   import torch
   
   def generate(prompt, max_new_tokens=100, temperature=0.8, top_k=40):
       # Tokenize prompt
       tokens = tokenizer.encode(prompt)
       x = torch.tensor([tokens], dtype=torch.long)
       
       # Generate tokens
       y = model.generate(
           x, 
           max_new_tokens=max_new_tokens,
           temperature=temperature,
           top_k=top_k
       )[0]
       
       # Decode and return
       return tokenizer.decode(y.tolist())
   
   # Example usage
   response = generate("请问，世界上最大的动物是什么？")
   print(response)
   ```

##### Evaluation and Inference Flow

```mermaid
flowchart TD
    subgraph "Model Artifacts"
        A["Pre-trained Model
        out/pretrain/model.pth"] 
        B["Fine-tuned Model
        out/sft/model.pth"]
    end
    
    subgraph "Evaluation Scripts"
        C["eval_pretrain.py
        Text Continuation Testing"]
        D["eval.py
        Instruction Following Testing"]
    end
    
    subgraph "Application Integration"
        E["Load Model (Transformer)"] --> F["Initialize Tokenizer"]
        F --> G["Text Generation"]
        G --> H["Response Processing"]
    end
    
    A --> C
    B --> D
    A --> E
    B --> E
```

##### Model Integration Components

```mermaid
flowchart LR
    A["User Input (prompt)"] --> B["Tokenization
    tokenizer.encode()"]
    
    B --> C["Input Tensor Creation
    torch.tensor()"]
    
    C --> D["Model.generate()
    - max_new_tokens
    - temperature
    - top_k"]
    
    D --> E["Token Decoding
    tokenizer.decode()"]
    
    E --> F["Final Response"]
    
    subgraph "Model Components"
        G["Transformer
        - dim
        - n_layers
        - n_heads
        - vocab_size
        - max_seq_len"]
    end
    
    D --- G
```

Sources: [README.md:36-38](), [README.md:191-210](), [README.md:226-267]()

## Common Workflows

This section outlines the common end-to-end workflows for using the Baby-Llama2-Chinese system.

### Pre-training Workflow

1. Download and prepare pre-training data
2. Configure model parameters in `pretrain.py`
3. Run distributed pre-training with `torchrun`
4. Evaluate the pre-trained model with `eval_pretrain.py`
5. Use the pre-trained model as a base for fine-tuning or for text continuation tasks

### Fine-tuning Workflow

1. Process SFT data with `sft_data_process.py`
2. Use a pre-trained model as the starting point
3. Run fine-tuning with `sft.py`
4. Evaluate the fine-tuned model with `eval.py`
5. Use the fine-tuned model for instruction-following tasks

### Quick-Start Example

For users who want to get started quickly:

```bash
# 1. Download pre-processed pre-training data and place in ./data/
# 2. Process the data
python data_process.py
# 3. Start pre-training (adjust parameters in pretrain.py first)
torchrun --standalone --nproc_per_node=4 pretrain.py
# 4. Process SFT data
python sft_data_process.py
# 5. Fine-tune the model
python sft.py
# 6. Evaluate the fine-tuned model
python eval.py
```

Sources: [README.md:17-39]()

## Troubleshooting

Common issues and their solutions:

1. **Out of memory errors during training**:
   - Reduce batch size in training scripts
   - Decrease model size (dim, n_layers, n_heads)
   - Use gradient accumulation with smaller per-device batch sizes

2. **Slow training speed**:
   - Check GPU utilization to ensure all GPUs are being used effectively
   - Optimize data loading pipeline by using mmap for large datasets
   - Consider using FP16 mixed precision training

3. **Poor model performance**:
   - Ensure data is properly tokenized and formatted
   - Increase training duration
   - Try different learning rates and optimization strategies
   - Check for data quality issues in pre-training or SFT datasets

4. **Generation issues**:
   - Adjust temperature and top_k parameters for better text quality
   - Increase max_new_tokens for longer outputs
   - Improve prompt design to guide the model better

Sources: Experience with similar systems and code review

---

