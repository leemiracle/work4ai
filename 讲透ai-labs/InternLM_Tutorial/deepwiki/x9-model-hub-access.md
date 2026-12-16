<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/Tutorial · extra page Model Hub Access · fetched 2026-11-19 -->

# Model Hub Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/L0/maas/readme.md](docs/L0/maas/readme.md)
- [docs/L0/maas/task.md](docs/L0/maas/task.md)

</details>



This technical documentation provides a comprehensive guide for accessing and utilizing various AI model repositories within the InternLM Tutorial ecosystem. The document covers model downloading, uploading, and platform-specific features for Hugging Face, ModelScope (魔搭社区), Modelers (魔乐社区), and WiseModel (始智AI).

For information about Python environment setup required for working with these model repositories, see [Python Environment Setup](#2.1.3).

## Model Hub Ecosystem Overview

```mermaid
graph TD
    DevEnv["Development Environment"] --> ModelHubAccess["Model Hub Access"]
    ModelHubAccess --> HF["HuggingFace"]
    ModelHubAccess --> MS["ModelScope/魔搭"]
    ModelHubAccess --> ML["Modelers/魔乐"]
    ModelHubAccess --> WM["WiseModel/始智"]
    
    HF --> HF_DL["Download Models\n(hf_hub_download)"]
    HF --> HF_UL["Upload Models\n(git-lfs)"]
    HF --> HF_SP["Create Spaces"]
    
    MS --> MS_DL["Download Models\n(modelscope download)"]
    MS --> MS_UL["Upload Models"]
    MS --> MS_DEV["Create Dev Machine"]
    
    ML --> ML_DL["Download Models\n(git-lfs)"]
    ML --> ML_UL["Upload Models"]
    ML --> ML_OMD["Use openMind Library"]
    
    WM --> WM_DL["Download Models\n(git-lfs)"]
    WM --> WM_UL["Upload Models"]
    
    HF_DL --> Local["Local Development"]
    MS_DL --> Local
    ML_DL --> Local
    WM_DL --> Local
```

Sources: [docs/L0/maas/readme.md:14-40](docs/L0/maas/readme.md:14-40), [docs/L0/maas/readme.md:407-425](docs/L0/maas/readme.md:407-425), [docs/L0/maas/readme.md:483-516](docs/L0/maas/readme.md:483-516), [docs/L0/maas/readme.md:520-540](docs/L0/maas/readme.md:520-540)

## Model Access Workflow

```mermaid
flowchart TD
    Start["Start Development"] --> SelectHub["Select Model Repository"]
    SelectHub --> HF_Auth["HuggingFace Authentication\n(huggingface-cli login)"]
    SelectHub --> MS_Auth["ModelScope Authentication"]
    SelectHub --> ML_Auth["Modelers Authentication"]
    SelectHub --> WM_Auth["WiseModel Authentication"]
    
    HF_Auth --> HF_DL["Download via transformers\n(AutoModelForCausalLM.from_pretrained)"]
    HF_Auth --> HF_Hub["Download via Hub\n(hf_hub_download)"]
    
    MS_Auth --> MS_DL["Download via CLI\n(modelscope download)"]
    
    ML_Auth --> ML_Git["Download via Git\n(git clone)"]
    ML_Auth --> ML_OM["Download via openMind\n(AutoModel.from_pretrained)"]
    
    WM_Auth --> WM_Git["Download via Git\n(git clone)"]
    
    HF_DL --> LocalModel["Local Model Files"]
    HF_Hub --> LocalModel
    MS_DL --> LocalModel
    ML_Git --> LocalModel
    ML_OM --> LocalModel
    WM_Git --> LocalModel
    
    LocalModel --> Inference["Model Inference"]
```

Sources: [docs/L0/maas/readme.md:26-67](docs/L0/maas/readme.md:26-67), [docs/L0/maas/readme.md:70-167](docs/L0/maas/readme.md:70-167), [docs/L0/maas/readme.md:426-461](docs/L0/maas/readme.md:426-461), [docs/L0/maas/readme.md:487-510](docs/L0/maas/readme.md:487-510), [docs/L0/maas/readme.md:526-539](docs/L0/maas/readme.md:526-539)

## 1. Hugging Face Platform

Hugging Face is a leading platform for machine learning models, often referred to as the "GitHub of machine learning." It hosts over 100,000 pre-trained models and 10,000 datasets.

### 1.1 Registration and Access

1. Register at https://huggingface.co/
2. Generate an access token for authentication:
   - Go to Settings → Access Tokens
   - Create a new token with "Write" permissions

Sources: [docs/L0/maas/readme.md:14-26](docs/L0/maas/readme.md:14-26), [docs/L0/maas/readme.md:284-326](docs/L0/maas/readme.md:284-326)

### 1.2 Model Downloading

There are several methods to download models from Hugging Face:

#### Using Transformers Library

```python
from transformers import AutoTokenizer, AutoModelForCausalLM

# Download and load the model and tokenizer
tokenizer = AutoTokenizer.from_pretrained("internlm/internlm2_5-1_8b", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("internlm/internlm2_5-1_8b", trust_remote_code=True)

# Generate text
inputs = tokenizer(["A beautiful flower"], return_tensors="pt")
output = model.generate(**inputs, max_length=128, top_p=0.8, temperature=0.8, do_sample=True)
output_text = tokenizer.decode(output[0].tolist(), skip_special_tokens=True)
print(output_text)
```

Sources: [docs/L0/maas/readme.md:136-167](docs/L0/maas/readme.md:136-167)

#### Downloading Specific Files

For large models, downloading only specific files can be more efficient:

```python
import os
from huggingface_hub import hf_hub_download

# Specify model identifier
repo_id = "internlm/internlm2_5-7b"

# Specify files to download
files_to_download = [
    {"filename": "config.json"},
    {"filename": "model.safetensors.index.json"}
]

# Create directory for downloaded files
local_dir = f"{repo_id.split('/')[1]}"
os.makedirs(local_dir, exist_ok=True)

# Download each file
for file_info in files_to_download:
    file_path = hf_hub_download(
        repo_id=repo_id,
        filename=file_info["filename"],
        local_dir=local_dir
    )
    print(f"{file_info['filename']} file downloaded to: {file_path}")
```

Sources: [docs/L0/maas/readme.md:70-108](docs/L0/maas/readme.md:70-108)

### 1.3 Creating Spaces

Hugging Face Spaces allows you to host interactive web applications for your models:

1. Go to https://huggingface.co/spaces
2. Click "Create new Space"
3. Choose a template (e.g., Static, Gradio, Streamlit)
4. Clone the space repository and push your code

```bash
# Clone your space
git clone https://huggingface.co/<your_username>/<space_name>

# Edit files (e.g., index.html)

# Add files, commit and push
git add .
git commit -m "Update space"
git push
```

If you encounter authentication issues, set the remote URL with your token:
```bash
git remote set-url origin https://<user_name>:<token>@huggingface.co/spaces/<user_name>/<space_name>
```

Sources: [docs/L0/maas/readme.md:185-281](docs/L0/maas/readme.md:185-281)

### 1.4 Model Uploading

To upload a model to Hugging Face:

1. Install git-lfs for handling large files:
   ```bash
   git lfs install
   ```

2. Login to Hugging Face CLI:
   ```bash
   huggingface-cli login
   ```

3. Create a new model repository:
   ```bash
   huggingface-cli repo create <model_name>
   ```

4. Clone the repository:
   ```bash
   git clone https://huggingface.co/<your_username>/<model_name>
   ```

5. Add your model files, commit and push:
   ```bash
   cd <model_name>
   # Add your model files here
   git add .
   git commit -m "Add model files"
   git push
   ```

Sources: [docs/L0/maas/readme.md:284-390](docs/L0/maas/readme.md:284-390)

## 2. ModelScope (魔搭社区) Platform

ModelScope is a "Model as a Service" (MaaS) platform launched by Alibaba DAMO Academy, designed to collect state-of-the-art machine learning models.

### 2.1 Creating Development Machines

1. Register at ModelScope
2. Create a development machine with appropriate resources (e.g., 10% GPU, CUDA 12.2)
3. Access the development machine via the provided terminal interface

Sources: [docs/L0/maas/readme.md:407-420](docs/L0/maas/readme.md:407-420)

### 2.2 Environment Configuration

```bash
# Activate environment
conda activate /root/share/pre_envs/pytorch2.1.2cu12.1

# Install ModelScope
pip install modelscope -t /root/env/maas
pip install numpy==1.26.0 -t /root/env/maas
pip install packaging -t /root/env/maas

# Export path for dependencies
export PATH=$PATH:/root/env/maas/bin
export PYTHONPATH=/root/env/maas:$PYTHONPATH

# Create working directory
mkdir -p /root/ms_demo
```

Sources: [docs/L0/maas/readme.md:425-449](docs/L0/maas/readme.md:425-449)

### 2.3 Downloading Models

Using ModelScope CLI to download specific files:

```bash
modelscope download \
    --model 'Shanghai_AI_Laboratory/internlm2_5-7b-chat' \
    tokenizer.json config.json model.safetensors.index.json \
    --local_dir '/root/ms_demo'
```

Sources: [docs/L0/maas/readme.md:451-470](docs/L0/maas/readme.md:451-470)

### 2.4 Model Uploading

Models can be uploaded through the platform interface or using Git:

```bash
# Clone your model repository
git clone https://www.modelscope.cn/<your_username>/<your_model>

# Add files, commit and push
cd <your_model>
# Add your model files here
git add .
git commit -m "Add model files"
git push
```

Sources: [docs/L0/maas/readme.md:472-482](docs/L0/maas/readme.md:472-482)

## 3. Modelers (魔乐社区) Platform

Modelers is a platform providing diverse open-source models to promote collaboration among developers and researchers.

### 3.1 Model Downloading

```bash
# Install git-lfs for large file support
apt-get install git-lfs
git lfs install

# Clone model repository
git clone https://modelers.cn/Intern/internlm2_5-1_8b-chat.git
```

Sources: [docs/L0/maas/readme.md:483-506](docs/L0/maas/readme.md:483-506)

### 3.2 Using openMind Library

openMind Library is a deep learning development kit with simple APIs supporting model pre-training, fine-tuning, and inference:

```python
from openmind import AutoModel

# Load model
model = AutoModel.from_pretrained("Intern/internlm2_5-1_8b-chat", trust_remote_code="True")
```

Sources: [docs/L0/maas/readme.md:506-516](docs/L0/maas/readme.md:506-516)

### 3.3 Model Uploading

Models can be uploaded using openMind API or Git commands, similar to other platforms.

Sources: [docs/L0/maas/readme.md:517-519](docs/L0/maas/readme.md:517-519)

## 4. WiseModel (始智AI) Platform

WiseModel is a neutral and open AI community providing diverse open-source models, datasets, and a one-stop platform for training and fine-tuning.

### 4.1 Model Downloading

```bash
git lfs install
git clone https://www.wisemodel.cn/<username>/llava-internlm2-7b.git
```

Sources: [docs/L0/maas/readme.md:520-541](docs/L0/maas/readme.md:520-541)

### 4.2 Model Uploading

```bash
cd my_test_model
cp -rf /work/my_model_dir/* .
git add -A .
git commit -m "commit message"
git push
```

Sources: [docs/L0/maas/readme.md:543-553](docs/L0/maas/readme.md:543-553)

## Comparison of Model Hubs

| Feature | Hugging Face | ModelScope | Modelers | WiseModel |
|---------|--------------|------------|----------|-----------|
| Focus | Global ML community | Alibaba ecosystem | Chinese ML community | Chinese AI community |
| Model variety | Very high | High | Medium | Medium |
| Special features | Spaces, Datasets | Development machines | openMind Library | One-stop platform |
| CLI tools | huggingface-cli | modelscope | openmind | Git-based |
| Authentication | Token-based | Account-based | Account-based | Account-based |
| InternLM models | Available | Available | Available | Available |

Sources: [docs/L0/maas/readme.md:14-553](docs/L0/maas/readme.md:14-553)

## InternStudio Integration

In the InternStudio platform, pre-downloaded InternLM models are available in the `/root/share` directory:

```bash
# Path to InternLM2.5-7B-Chat model in InternStudio
/root/share/new_models/Shanghai_AI_Laboratory/internlm2_5-7b-chat
```

This allows you to use these models directly without downloading them, which is especially useful when working with large models on limited bandwidth connections.

Sources: [docs/L0/maas/readme.md:130-134](docs/L0/maas/readme.md:130-134)

---

