<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/Tutorial · extra page InternVL Deployment and Fine-tuning · fetched 2026-11-19 -->

# InternVL Deployment and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/L2/InternVL/README.md](docs/L2/InternVL/README.md)
- [docs/L2/InternVL/easy_README.md](docs/L2/InternVL/easy_README.md)
- [docs/L2/InternVL/task.md](docs/L2/InternVL/task.md)

</details>



## Purpose and Scope

This document provides a comprehensive guide to deploying and fine-tuning InternVL, a multimodal vision-language model in the InternLM ecosystem. It covers environment setup, deployment using LMDeploy, fine-tuning with XTuner, and practical applications with the FoodieQA dataset. For information about other advanced applications in the InternLM Camp Educational Framework, see [L2: Advanced Applications](#2.3).

## 1. System Architecture

InternVL is a multimodal model that processes both images and text, generating responses that incorporate visual understanding. It integrates with deployment tools (LMDeploy) for inference and fine-tuning frameworks (XTuner) for customization.

### InternVL Architecture and Component Integration

```mermaid
graph TD
    subgraph "InternVL_System"
        direction TB
        VisionEncoder["VisionEncoder"]
        Projector["Vision-Language Projector"]
        LLM["InternLM2 Language Model"]
    end

    subgraph "Deployment_Tools"
        direction TB
        Pipeline["lmdeploy.pipeline"]
        TurbomindEngine["TurbomindEngineConfig"]
        GenerationConfig["GenerationConfig"]
    end

    subgraph "Fine-tuning_Framework"
        direction TB
        XTuner["XTuner"]
        LoRA["LoRA Adapters"]
        DeepSpeed["DeepSpeed Integration"]
    end

    ImageInput["Image Input"] --> VisionEncoder
    TextInput["Text Prompt"] --> LLM
    VisionEncoder --> Projector
    Projector --> LLM
    LLM --> Response["Multimodal Response"]
    
    InternVL_System --> Pipeline
    Pipeline --> TurbomindEngine
    TurbomindEngine --> GenerationConfig
    
    InternVL_System --> XTuner
    XTuner --> LoRA
    LoRA --> DeepSpeed
```

Sources: [docs/L2/InternVL/README.md:79-108]()

## 2. Environment Setup

Setting up proper environments for both training and inference is essential.

### 2.1 Training Environment

```bash
conda create --name xtuner-env python=3.10 -y
conda activate xtuner-env
pip install xtuner==0.1.23 timm==1.0.9
pip install 'xtuner[deepspeed]'
pip install torch==2.4.1 torchvision==0.19.1 torchaudio==2.4.1 --index-url https://download.pytorch.org/whl/cu121
pip install transformers==4.39.0 tokenizers==0.15.2 peft==0.13.2 datasets==3.1.0 accelerate==1.2.0 huggingface-hub==0.26.5
```

Sources: [docs/L2/InternVL/README.md:51-66]()

### 2.2 Inference Environment

```bash
conda create -n lmdeploy python=3.10 -y
conda activate lmdeploy
pip install lmdeploy==0.6.1 gradio==4.44.1 timm==1.0.9
```

Sources: [docs/L2/InternVL/README.md:73-77]()

## 3. LMDeploy Deployment

LMDeploy allows efficient inference and deployment of InternVL models.

### 3.1 Core Deployment Components and Flow

```mermaid
graph TD
    subgraph "LMDeploy_Pipeline"
        direction TB
        Import["Import Libraries"]
        LoadModel["Load InternVL Model"]
        InitializePipeline["Initialize Pipeline"]
        ConfigureGeneration["Configure Generation Parameters"]
        CreateChatSession["Create Chat Session"]
        ProcessResponse["Process Response"]
    end
    
    subgraph "Code_Entities"
        direction TB
        lmdeploy_import["from lmdeploy import pipeline, TurbomindEngineConfig"]
        image_load["from lmdeploy.vl import load_image"]
        pipeline_init["pipe = pipeline(model_path, backend_config=TurbomindEngineConfig())"]
        load_image["image = load_image('path')"]
        gen_config["GenerationConfig(top_p=0.8, temperature=0.8)"]
        chat_method["pipe.chat(('prompt', image), gen_config)"]
    end
    
    Import --> lmdeploy_import
    Import --> image_load
    LoadModel --> pipeline_init
    InitializePipeline --> load_image
    ConfigureGeneration --> gen_config
    CreateChatSession --> chat_method
    
    lmdeploy_import --> LoadModel
    pipeline_init --> InitializePipeline
    load_image --> ConfigureGeneration
    gen_config --> CreateChatSession
    chat_method --> ProcessResponse
```

Sources: [docs/L2/InternVL/README.md:85-108]()

### 3.2 Basic Usage

The core code for deploying InternVL with LMDeploy includes:

```python
# Import dependencies
from lmdeploy import pipeline, TurbomindEngineConfig, GenerationConfig
from lmdeploy.vl import load_image

# Initialize the pipeline with your model
model_path = "your_model_path"
pipe = pipeline(model_path, backend_config=TurbomindEngineConfig(session_len=8192))

# Load an image
image = load_image('your_image_path')

# Configure generation parameters
gen_config = GenerationConfig(top_p=0.8, temperature=0.8)

# Start a chat session
sess = pipe.chat(('describe this image', image), gen_config=gen_config)
print(sess.response.text)

# Continue the conversation
sess = pipe.chat('What is in the image?', session=sess, gen_config=gen_config)
print(sess.response.text)
```

Sources: [docs/L2/InternVL/README.md:88-108]()

### 3.3 Web Application Deployment

To deploy a web interface for interacting with InternVL:

1. Clone the repository:
   ```bash
   git clone https://github.com/Control-derek/InternVL2-Tutorial.git
   cd InternVL2-Tutorial
   ```

2. Configure the model path in `demo.py`

3. Run the demo:
   ```bash
   conda activate lmdeploy
   python demo.py
   ```

Sources: [docs/L2/InternVL/README.md:116-138]()

### 3.4 Troubleshooting

If you encounter errors when using multiple images or handling multi-turn conversations, there's a known issue with the engine.py file. The solution involves:

1. Locating lines 126-127 in the engine.py file
2. Adding `self._create_event_loop_task()` after these lines

This workaround is documented in [GitHub issue #2101](https://github.com/InternLM/lmdeploy/issues/2101).

Sources: [docs/L2/InternVL/README.md:152-170]()

## 4. XTuner Fine-tuning

XTuner allows fine-tuning InternVL for improved performance on specific domains.

### 4.1 Fine-tuning Workflow

```mermaid
graph TD
    subgraph "XTuner_Workflow"
        direction TB
        ConfigSetup["Configuration Setup"]
        DatasetPrep["Dataset Preparation"]
        Training["Training with DeepSpeed"]
        ModelConversion["Model Conversion"]
        Evaluation["Evaluation & Testing"]
    end
    
    subgraph "Code_Components"
        direction TB
        config_file["internvl_v2_internlm2_2b_lora_finetune_food.py"]
        data_process["process_food.py"]
        train_cmd["xtuner train <config_file> --deepspeed deepspeed_zero2"]
        convert_cmd["convert_to_official.py <config> <checkpoint> <output_dir>"]
        demo_py["demo.py (update MODEL_PATH)"]
    end
    
    ConfigSetup --> config_file
    DatasetPrep --> data_process
    Training --> train_cmd
    ModelConversion --> convert_cmd
    Evaluation --> demo_py
    
    config_file --> Training
    data_process --> Training
    train_cmd --> ModelConversion
    convert_cmd --> Evaluation
```

Sources: [docs/L2/InternVL/README.md:174-196](), [docs/L2/InternVL/README.md:302-307]()

### 4.2 Configuration Setup

Prepare a configuration file for XTuner:

```bash
cp /root/InternVL2-Tutorial/xtuner_config/internvl_v2_internlm2_2b_lora_finetune_food.py /root/xtuner/xtuner/configs/internvl/v2/
```

Key parameters in the configuration file include:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `path` | Path to pre-trained model | `/root/share/pretrained_models/internvl/internvl-v2-internlm2-2b` |
| `data_root` | Dataset root directory | `/root/share/datasets/FoodieQA` |
| `max_length` | Maximum token length | 2048 |
| `batch_size` | Training batch size | 1 |
| `accumulative_counts` | Gradient accumulation steps | 16 |
| `max_epochs` | Training epochs | 10 |
| `lr` | Learning rate | 3.5e-5 |
| `r` | LoRA rank | 16 |
| `lora_alpha` | LoRA scaling factor | 32 |
| `lora_dropout` | LoRA dropout rate | 0.05 |

Sources: [docs/L2/InternVL/README.md:197-240]()

### 4.3 Dataset Preparation

For this guide, we use the FoodieQA dataset for fine-tuning food recognition capabilities:

1. Option 1: Download from Hugging Face (requires login and approval):
   ```bash
   huggingface-cli login
   huggingface-cli download --repo-type dataset --resume-download lyan62/FoodieQA --local-dir /root/huggingface/FoodieQA --local-dir-use-symlinks False
   ```
   
   Then process the data:
   ```bash
   python process_food.py
   ```

2. Option 2: Use the pre-processed dataset at `/root/share/datasets/FoodieQA`

Sources: [docs/L2/InternVL/README.md:243-286]()

### 4.4 Training Process

Start the fine-tuning process:

```bash
xtuner train internvl_v2_internlm2_2b_lora_finetune_food --deepspeed deepspeed_zero2
```

If XTuner cannot find the configuration file, specify the full path:

```bash
xtuner train /root/xtuner/xtuner/configs/internvl/v2/internvl_v2_internlm2_2b_lora_finetune_food.py --deepspeed deepspeed_zero2
```

Sources: [docs/L2/InternVL/README.md:302-316]()

### 4.5 Model Conversion

After fine-tuning, convert the checkpoint to the format required for inference:

```bash
python xtuner/configs/internvl/v1_5/convert_to_official.py \
    xtuner/configs/internvl/v2/internvl_v2_internlm2_2b_lora_finetune_food.py \
    ./work_dirs/internvl_v2_internlm2_2b_lora_finetune_food/iter_640.pth \
    ./work_dirs/internvl_v2_internlm2_2b_lora_finetune_food/lr35_ep10/
```

Sources: [docs/L2/InternVL/README.md:323-327]()

## 5. Practical Applications

The fine-tuned InternVL model demonstrates improved domain-specific capabilities, particularly in food recognition.

### 5.1 Testing the Fine-tuned Model

To test your fine-tuned model:

1. Update the `MODEL_PATH` in demo.py to point to your fine-tuned model
2. Run the web interface:
   ```bash
   cd /root/InternVL2-Tutorial
   conda activate lmdeploy
   python demo.py
   ```

Sources: [docs/L2/InternVL/README.md:330-343]()

### 5.2 Performance Improvements

The fine-tuned model shows significant improvements in food recognition tasks:

| Case | Before Fine-tuning | After Fine-tuning |
|------|-------------------|-------------------|
| 肠粉 (Rice noodle rolls) | Misidentified as dumplings | Correctly identified with cultural context |
| 锅包肉 (Northeastern Chinese dish) | Unable to recognize | Correctly identified with preparation details |

Sources: [docs/L2/InternVL/README.md:345-366]()

## 6. Summary

This guide has covered:

1. Setting up training and inference environments for InternVL
2. Deploying InternVL using LMDeploy for inference
3. Fine-tuning InternVL with XTuner on the FoodieQA dataset
4. Testing and comparing the performance of the fine-tuned model

By following these steps, you can deploy and customize InternVL for specific domain applications, particularly enhancing its visual recognition capabilities in specialized areas.

Sources: [docs/L2/InternVL/README.md](), [docs/L2/InternVL/easy_README.md](), [docs/L2/InternVL/task.md]()

---

