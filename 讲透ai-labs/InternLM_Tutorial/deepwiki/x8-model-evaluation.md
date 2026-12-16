<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/Tutorial · extra page Model Evaluation · fetched 2026-11-19 -->

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/L1/Evaluation/readme.md](docs/L1/Evaluation/readme.md)
- [docs/L1/Evaluation/task.md](docs/L1/Evaluation/task.md)
- [docs/L1/Evaluation/vlmevalkit.md](docs/L1/Evaluation/vlmevalkit.md)

</details>



## Purpose and Overview

This document covers methods and tools for evaluating language models (LLMs) and visual language models (VLMs) in the InternLM ecosystem. It focuses on two primary evaluation frameworks:

1. **OpenCompass**: For evaluating large language models
2. **VLMEvalKit**: For evaluating multimodal models

Model evaluation is a critical phase in the AI development lifecycle, providing quantitative and qualitative assessment of model capabilities across various benchmarks and datasets.

## Evaluation Framework Architecture

```mermaid
graph TD
    subgraph "Model Evaluation Systems"
        OpenCompass["OpenCompass"] --> OpenCompassAPIEval["opencompass.models.OpenAISDK"]
        OpenCompass --> OpenCompassLocalEval["opencompass.models.HuggingFace"]
        
        VLMEvalKit["VLMEvalKit"] --> VLMEvalImgEval["vlmeval.InternVLChat"]
        VLMEvalKit --> VLMEvalVideoEval["vlmeval.models.VideoChat"]
    end
    
    subgraph "Benchmark Datasets"
        LLMDatasets["LLM Benchmarks"] --> CEval["C-Eval"]
        LLMDatasets --> CMMLU["CMMLU"]
        
        VLMDatasets["VLM Benchmarks"] --> MMBench["MMBench"]
        VLMDatasets --> MME["MME"]
        VLMDatasets --> SEEDBench["SEEDBench_IMG"]
    end
    
    OpenCompass --> LLMDatasets
    VLMEvalKit --> VLMDatasets
```

Sources: 
- [docs/L1/Evaluation/readme.md:4-26]()
- [docs/L1/Evaluation/vlmevalkit.md:1-4]()

## OpenCompass for Language Model Evaluation

OpenCompass provides two primary evaluation modes:

1. **API Mode**: For models deployed as API services
2. **Local Mode**: For models with accessible weights

### Installation and Setup

```bash
conda create -n opencompass python=3.10
conda activate opencompass

cd /root
git clone -b 0.3.3 https://github.com/open-compass/opencompass
cd opencompass
pip install -e .
pip install -r requirements.txt
pip install huggingface_hub==0.25.2
pip install importlib-metadata
```

Sources: 
- [docs/L1/Evaluation/readme.md:10-26]()

### OpenCompass Evaluation Workflow

```mermaid
graph TD
    subgraph "Configuration"
        ModelConfig["Model Config (.py)"] --> ModelTypes["Model Types"]
        ModelTypes --> OpenAISDK["OpenAISDK (API Models)"]
        ModelTypes --> HFModel["HuggingFacewithChatTemplate (Local Models)"]
        
        DatasetConfig["Dataset Config (.py)"] --> DatasetTypes["Dataset Types"]
        DatasetTypes --> CEvalGen["ceval_gen"]
        DatasetTypes --> CMMUGen["cmmlu_gen"]
    end
    
    subgraph "Execution"
        RunPy["run.py/opencompass CLI"] --> RunArgs["Command Arguments"]
        RunArgs --> ModelsArg["--models (model config)"]
        RunArgs --> DatasetsArg["--datasets (dataset config)"]
        RunArgs --> DebugFlag["--debug (sequential mode)"]
    end
    
    Configuration --> Execution
    Execution --> Results["Evaluation Results (.csv)"]
```

Sources: 
- [docs/L1/Evaluation/readme.md:30-102]()

### Evaluating API Models

For models accessed via API services:

1. **Obtain API credentials**:
   - Get API key from model provider (e.g., InternLM official site)
   - Set API key in environment: `export INTERNLM_API_KEY=xxxxxxxxxxxxxxxxxxxxxxx`

2. **Configure model**:
   ```python
   # Example: puyu_api.py
   import os
   from opencompass.models import OpenAISDK

   internlm_url = 'https://internlm-chat.intern-ai.org.cn/puyu/api/v1/'
   internlm_api_key = os.getenv('INTERNLM_API_KEY')

   models = [
       dict(
           type=OpenAISDK,
           path='internlm2.5-latest',
           key=internlm_api_key,
           openai_api_base=internlm_url,
           rpm_verbose=True,
           query_per_second=0.16,
           max_out_len=1024,
           max_seq_len=4096,
           temperature=0.01,
           batch_size=1,
           retry=3,
       )
   ]
   ```

3. **Configure dataset**:
   ```python
   # Example: demo_cmmlu_chat_gen.py
   from mmengine import read_base

   with read_base():
       from ..cmmlu.cmmlu_gen_c13365 import cmmlu_datasets

   for d in cmmlu_datasets:
       d['abbr'] = 'demo_' + d['abbr']
       d['reader_cfg']['test_range'] = '[0:1]'  # Sample only 1 example
   ```

4. **Run evaluation**:
   ```bash
   python run.py --models puyu_api.py --datasets demo_cmmlu_chat_gen.py --debug
   ```

Sources: 
- [docs/L1/Evaluation/readme.md:30-95]()

### Evaluating Local Models

For models with accessible weights:

1. **Install required dependencies**:
   ```bash
   cd /root/opencompass
   conda activate opencompass
   conda install pytorch==2.3.1 torchvision==0.18.1 torchaudio==2.3.1 pytorch-cuda=12.1 -c pytorch -c nvidia -y
   apt-get update
   apt-get install cmake
   pip install protobuf==4.25.3

   # Fix dependency issues
   pip uninstall numpy -y
   pip install "numpy<2.0.0,>=1.23.4"
   pip uninstall pandas -y
   pip install "pandas<2.0.0"
   pip install onnxscript
   pip uninstall transformers -y
   pip install transformers==4.39.0
   ```

2. **Download evaluation datasets** (optional):
   ```bash
   cp /share/temp/datasets/OpenCompassData-core-20231110.zip /root/opencompass/
   unzip OpenCompassData-core-20231110.zip
   ```

3. **Configure model**:
   ```python
   # Example: hf_internlm2_5_1_8b_chat.py
   from opencompass.models import HuggingFacewithChatTemplate

   models = [
       dict(
           type=HuggingFacewithChatTemplate,
           abbr='internlm2_5-1_8b-chat-hf',
           path='/share/new_models/Shanghai_AI_Laboratory/internlm2_5-1_8b-chat/',
           max_out_len=2048,
           batch_size=8,
           run_cfg=dict(num_gpus=1),
       )
   ]
   ```

4. **Run evaluation**:
   ```bash
   python run.py --datasets ceval_gen --models hf_internlm2_5_1_8b_chat --debug
   ```

Sources: 
- [docs/L1/Evaluation/readme.md:102-182]()

### Deploying Local Models as API Services

You can deploy local models as API services using LMDeploy:

1. **Install LMDeploy**:
   ```bash
   pip install lmdeploy==0.6.1 openai==1.52.0
   ```

2. **Deploy model as API service**:
   ```bash
   lmdeploy serve api_server /share/new_models/Shanghai_AI_Laboratory/internlm2_5-1_8b-chat/ --server-port 23333
   ```

3. **Get registered model name**:
   ```python
   from openai import OpenAI
   client = OpenAI(
       api_key='sk-123456',  # Any value works for local deployment
       base_url="http://0.0.0.0:23333/v1"
   )
   model_name = client.models.list().data[0].id
   ```

4. **Configure model for evaluation**:
   ```python
   # Example: hf_internlm2_5_1_8b_chat_api.py
   from opencompass.models import OpenAI

   api_meta_template = dict(round=[
       dict(role='HUMAN', api_role='HUMAN'),
       dict(role='BOT', api_role='BOT', generate=True),
   ])

   models = [
       dict(
           abbr='InternLM-2.5-1.8B-Chat',
           type=OpenAI,
           path='/share/new_models/Shanghai_AI_Laboratory/internlm2_5-1_8b-chat/',  # Model name
           key='sk-123456',
           openai_api_base='http://0.0.0.0:23333/v1/chat/completions',
           meta_template=api_meta_template,
           query_per_second=1,
           max_out_len=2048,
           max_seq_len=4096,
           batch_size=8),
   ]
   ```

5. **Run evaluation**:
   ```bash
   opencompass --models hf_internlm2_5_1_8b_chat_api --datasets ceval_gen --debug
   ```

Sources: 
- [docs/L1/Evaluation/readme.md:212-283]()

## VLMEvalKit for Multimodal Model Evaluation

VLMEvalKit is designed for evaluating Large Vision-Language Models (LVLMs), supporting one-click evaluation across various benchmarks without heavy data preparation.

### VLMEvalKit Component Architecture

```mermaid
graph TD
    subgraph "VLMEvalKit Core"
        Config["vlmeval/config.py"] --> ModelRegistry["supported_VLM registry"]
        ModelRegistry --> ModelImplementations["Model Implementations"]
        ModelImplementations --> InternVLChat["InternVLChat class"]
        ModelImplementations --> OpenAIVLM["OpenAIVLM class"]
        
        DatasetConfig["vlmeval/utils/dataset_config.py"] --> DatasetRegistry["Dataset Registry"]
        DatasetRegistry --> DatasetLoaders["Dataset Loaders"]
        
        RunPy["run.py"] --> EvalEngine["Evaluation Engine"]
        EvalEngine --> Inference["Inference Module"]
        EvalEngine --> Metrics["Metrics Calculation"]
        
        JudgeLLM["Judge LLM"] --> ExactMatch["Exact Matching"]
        JudgeLLM --> LLMJudge["LLM-based Judging"]
    end
    
    Config --> RunPy
    DatasetConfig --> RunPy
    JudgeLLM --> EvalEngine
```

Sources: 
- [docs/L1/Evaluation/vlmevalkit.md:1-4]()
- [docs/L1/Evaluation/vlmevalkit.md:31-56]()

### Installation and Setup

```bash
git clone https://github.com/open-compass/VLMEvalKit.git
cd VLMEvalKit/
pip install -e .
pip install timm==1.0.11
```

To use API models or LLM-based judges, you'll need to set API keys in `$VLMEvalKit/.env` or as environment variables.

Sources: 
- [docs/L1/Evaluation/vlmevalkit.md:15-30]()

### Configuring Models

Models are configured in `vlmeval/config.py`:

```python
# Example: InternVL series configuration
internvl_series = {
    'InternVL-Chat-V1-5': partial(InternVLChat, model_path='OpenGVLab/InternVL-Chat-V1-5', version='V1.5'),
    'Mini-InternVL-Chat-2B-V1-5': partial(InternVLChat, model_path='OpenGVLab/Mini-InternVL-Chat-2B-V1-5', version='V1.5'),
    # InternVL2 series
    'InternVL2-1B': partial(InternVLChat, model_path='OpenGVLab/InternVL2-1B', version='V2.0'),
    'InternVL2-2B': partial(InternVLChat, model_path="/share/new_models/OpenGVLab/InternVL2-2B", version='V2.0'),
    'InternVL2-4B': partial(InternVLChat, model_path='OpenGVLab/InternVL2-4B', version='V2.0'),
}
```

Sources: 
- [docs/L1/Evaluation/vlmevalkit.md:31-54]()

### Running Evaluations

Use `run.py` with the following parameters:

- `--data`: Dataset names (e.g., MMBench_DEV_EN, MME, SEEDBench_IMG)
- `--model`: Model names (e.g., InternVL2-2B)
- `--mode`: Evaluation mode ('all' for inference and evaluation, 'infer' for inference only)
- `--work-dir`: Directory for storing results

Example:
```bash
python run.py --data MMBench_DEV_EN MME SEEDBench_IMG --model InternVL2-2B --verbose
```

Results are output in logs and saved as CSV files in your working directory.

Sources: 
- [docs/L1/Evaluation/vlmevalkit.md:62-87]()

### Using Local Language Models as Judges

To use a local model as the judging LLM:

1. **Deploy local model using LMDeploy**:
   ```bash
   lmdeploy serve api_server /share/new_models/Shanghai_AI_Laboratory/internlm2_5-1_8b-chat/ --cache-max-entry-count 0.4 --server-port 23333
   ```

2. **Get registered model name**:
   ```python
   from openai import OpenAI
   client = OpenAI(
       api_key='sk-123456',
       base_url="http://0.0.0.0:23333/v1"
   )
   model_name = client.models.list().data[0].id
   ```

3. **Configure environment variables**:
   ```
   OPENAI_API_KEY=sk-123456
   OPENAI_API_BASE=http://0.0.0.0:23333/v1/chat/completions
   LOCAL_LLM='/share/new_models/Shanghai_AI_Laboratory/internlm2_5-1_8b-chat'
   ```

4. **Run evaluation with local judge**:
   ```bash
   python run.py --data MMBench_DEV_EN MME SEEDBench_IMG --model InternVL2-2B --verbose
   ```

Sources: 
- [docs/L1/Evaluation/vlmevalkit.md:89-131]()

## Common Evaluation Benchmarks

### Language Model Benchmarks

| Benchmark | Description | Evaluation Format |
|-----------|-------------|-------------------|
| C-Eval    | Chinese evaluation suite for foundation models | Multiple-choice |
| CMMLU     | Chinese Multi-task Language Understanding | Multiple-choice |

### Multimodal Model Benchmarks

| Benchmark | Description | Evaluation Format |
|-----------|-------------|-------------------|
| MMBench_DEV_EN | English development set of MMBench | Image understanding with multiple-choice |
| MME | Multimodal Evaluation suite | Image understanding with multiple tasks |
| SEEDBench_IMG | Image understanding benchmark | Image understanding with multiple tasks |

Sources: 
- [docs/L1/Evaluation/readme.md:104-178]()
- [docs/L1/Evaluation/vlmevalkit.md:76-82]()

## Evaluation Process Flow

```mermaid
flowchart TD
    subgraph "Preparation"
        InstallTools["Install Evaluation Tools"] --> SetupEnv["Setup Environment"]
        SetupEnv --> ConfigModel["Configure Model"]
        ConfigModel --> ConfigDataset["Configure Dataset"]
    end

    subgraph "Evaluation Pipeline"
        RunCommand["Run Evaluation Command"] --> ModelLoad["Model Loading"]
        ModelLoad --> DataLoader["Dataset Loading"]
        DataLoader --> InferenceRun["Inference"]
        InferenceRun --> ResultProcess["Result Processing"]
        ResultProcess --> MetricCalc["Metric Calculation"]
    end
    
    Preparation --> EvaluationPipeline
    EvaluationPipeline --> Results["View Results (.csv)"]
```

Sources: 
- [docs/L1/Evaluation/readme.md:30-95]()
- [docs/L1/Evaluation/readme.md:102-182]()
- [docs/L1/Evaluation/vlmevalkit.md:62-87]()

This page covers the essential tools and methods for evaluating both language models and multimodal models in the InternLM ecosystem. For information about fine-tuning models, see [XTuner Fine-tuning](#2.2.3).

---

