<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ToolBench · page 8 Getting Started Guide · fetched 2026-11-13 -->

# Getting Started Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [requirements.txt](requirements.txt)
- [scripts/inference_chatgpt_pipeline.sh](scripts/inference_chatgpt_pipeline.sh)
- [scripts/inference_davinci_pipeline.sh](scripts/inference_davinci_pipeline.sh)
- [scripts/inference_toolllama_lora_pipeline.sh](scripts/inference_toolllama_lora_pipeline.sh)
- [scripts/inference_toolllama_lora_pipeline_open_domain.sh](scripts/inference_toolllama_lora_pipeline_open_domain.sh)
- [scripts/inference_toolllama_pipeline.sh](scripts/inference_toolllama_pipeline.sh)
- [toolbench/retrieval/inference_example.py](toolbench/retrieval/inference_example.py)
- [toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv](toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv)

</details>



This guide provides step-by-step instructions for setting up and using the ToolBench framework. ToolBench is a comprehensive system for developing and evaluating large language models with general tool-use capabilities, including dataset creation, model training, inference, and evaluation. For more specific information about the ToolLLaMA models, see [ToolLLaMA Models](#2), or for details about evaluation, see [Tool Evaluation (ToolEval)](#6).

## Prerequisites

Before getting started with ToolBench, ensure you have:

1. Python 3.9 or higher
2. CUDA-compatible GPU (recommended for training and inference)
3. Git installed

## Installation

### Clone the Repository

```bash
git clone https://github.com/OpenBMB/ToolBench.git
cd ToolBench
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

For ToolEval only:

```bash
pip install -r toolbench/tooleval/requirements.txt
```

Sources: [requirements.txt:1-30]()

### Download and Prepare Data

```bash
wget --no-check-certificate 'https://drive.google.com/uc?export=download&id=1XFjDxVZdUY7TXYF2yvzx3pJlS2fy78jk&confirm=yes' -O data.zip
unzip data.zip
```

## System Architecture Overview

Below is a high-level overview of how the different components in ToolBench interact:

```mermaid
flowchart TB
    subgraph "ToolBench Framework"
        Data["Data Collection"] --> Training["Model Training"]
        Training --> Models["ToolLLaMA Models"]
        Data --> Evaluation["ToolEval"]
        Models --> Pipeline["Inference Pipeline"]
        Pipeline --> Evaluation
    end

    subgraph "Tool Environment"
        RapidAPI["RapidAPI Service"]
        Tools["Tool Definitions"]
        API["API Code & Documentation"]
    end

    Pipeline --> RapidAPI
    Tools --> Pipeline
    API --> Pipeline

    User["User Query"] --> Pipeline
    Pipeline --> Response["Generated Response"]
```

Sources: [README.md:52-62]()

## Configuring API Access

ToolBench can work with either a shared RapidAPI backend or your own RapidAPI key.

### Using ToolBench's RapidAPI Server

1. Fill out the form at https://forms.gle/S4hqVLtnqeXcNTCJA
2. After approval, you'll receive a ToolBench key
3. Set up your environment variable:

```bash
export TOOLBENCH_KEY="your_toolbench_key"
```

### Using Your Own RapidAPI Key

If you prefer to use your own RapidAPI account:

```bash
export RAPIDAPI_KEY="your_rapidapi_key"
```

## Basic Usage

The following sections demonstrate how to use the different components of ToolBench.

### Inference Pipeline Components

```mermaid
flowchart LR
    subgraph "Inference Components"
        direction TB
        QA["qa_pipeline.py"] --> Environment["RapidAPI Wrapper"]
        QA --> Algorithm["Inference Algorithm (DFS/CoT)"]
        OpenDomain["qa_pipeline_open_domain.py"] -.-> Retriever["Tool Retriever"]
        OpenDomain --> QA
    end

    subgraph "Models"
        LLM["ToolLLaMA"] --> QA
        ChatGPT["ChatGPT"] -.-> QA
        TextDavinci["Text-Davinci"] -.-> QA
    end

    subgraph "Input/Output"
        Query["User Query"] --> QA
        QA --> Answer["Generated Answer"]
    end

    Environment --> RapidAPI["RapidAPI Service"]
    Retriever --> Tools["Tool Definitions"]
```

Sources: [README.md:275-368]()

### Running Inference with ToolLLaMA

To run inference with the ToolLLaMA model:

```bash
export PYTHONPATH=./
python toolbench/inference/qa_pipeline.py \
    --tool_root_dir data/toolenv/tools/ \
    --backbone_model toolllama \
    --model_path ToolBench/ToolLLaMA-2-7b-v2 \
    --max_observation_length 1024 \
    --observ_compress_method truncate \
    --method DFS_woFilter_w2 \
    --input_query_file data/test_instruction/G1_instruction.json \
    --output_answer_file toolllama_dfs_inference_result \
    --toolbench_key $TOOLBENCH_KEY
```

Sources: [scripts/inference_toolllama_pipeline.sh:1-17](), [README.md:284-294]()

### Running Inference with ToolLLaMA-LoRA

For the LoRA version:

```bash
export PYTHONPATH=./
python toolbench/inference/qa_pipeline.py \
    --tool_root_dir data/toolenv/tools/ \
    --backbone_model toolllama \
    --model_path huggyllama/llama-7b \
    --lora \
    --lora_path ToolBench/ToolLLaMA-7b-LoRA-v1 \
    --max_observation_length 1024 \
    --observ_compress_method truncate \
    --method DFS_woFilter_w2 \
    --input_query_file data/test_instruction/G1_instruction.json \
    --output_answer_file toolllama_lora_dfs_inference_result \
    --toolbench_key $TOOLBENCH_KEY
```

Sources: [scripts/inference_toolllama_lora_pipeline.sh:1-19](), [README.md:299-311]()

### Running Open-Domain Inference

For open-domain inference with API retrieval:

```bash
export PYTHONPATH=./
python toolbench/inference/qa_pipeline_open_domain.py \
    --tool_root_dir data/toolenv/tools/ \
    --corpus_tsv_path data/retrieval/G1/corpus.tsv \
    --retrieval_model_path /path/to/retrieval_model \
    --retrieved_api_nums 5 \
    --backbone_model toolllama \
    --model_path huggyllama/llama-7b \
    --lora \
    --lora_path /path/to/toolllama_lora \
    --max_observation_length 1024 \
    --observ_compress_method truncate \
    --method DFS_woFilter_w2 \
    --input_query_file data/test_instruction/G1_instruction.json \
    --output_answer_file toolllama_lora_dfs_open_domain_inference_result \
    --toolbench_key $TOOLBENCH_KEY
```

Sources: [scripts/inference_toolllama_lora_pipeline_open_domain.sh:1-23](), [README.md:316-331]()

### Running Inference with OpenAI Models

For ChatGPT:

```bash
export OPENAI_KEY="your_openai_key"
export PYTHONPATH=./
python toolbench/inference/qa_pipeline.py \
    --tool_root_dir data/toolenv/tools/ \
    --backbone_model chatgpt_function \
    --openai_key $OPENAI_KEY \
    --max_observation_length 1024 \
    --method DFS_woFilter_w2 \
    --input_query_file data/test_instruction/G1_instruction.json \
    --output_answer_file chatgpt_dfs_inference_result \
    --toolbench_key $TOOLBENCH_KEY
```

Sources: [scripts/inference_chatgpt_pipeline.sh:1-16](), [README.md:336-348]()

For Text-Davinci-003:

```bash
export OPENAI_KEY="your_openai_key"
export PYTHONPATH=./
python toolbench/inference/qa_pipeline.py \
    --tool_root_dir data/toolenv/tools/ \
    --backbone_model davinci \
    --openai_key $OPENAI_KEY \
    --max_observation_length 1024 \
    --method DFS_woFilter_w2 \
    --input_query_file data/test_instruction/G1_instruction.json \
    --output_answer_file davinci_dfs_inference_result \
    --toolbench_key $TOOLBENCH_KEY
```

Sources: [scripts/inference_davinci_pipeline.sh:1-16](), [README.md:350-364]()

## API Customization

You can customize APIs to use with ToolBench by following these steps:

### 1. Prepare API Documentation

Create a JSON file describing your API following this format:

```json
{
    "tool_description": "Return hello world.",
    "tool_name": "hello world",
    "title": "hello world",
    "api_list": [
        {
            "name": "get_hello_world",
            "url": "",
            "description": "To get 'hello world'.",
            "method": "GET",
            "required_parameters": [],
            "optional_parameters": []
        }
    ],
    "standardized_name": "hello_world"
}
```

Place this file under `data/toolenv/tools/[Category]/` where `[Category]` can be an existing category or a new one like `Customized`.

### 2. Implement API Code

Create a directory for your API implementation:

```
data/toolenv/tools/Customized/hello_world/
```

Inside this directory, create an `api.py` file with your implementation:

```python
def get_hello_world():
    """
    To get hello world 
    """
    observation = "hello world"
    return observation
```

### 3. Create a Query File

Create a JSON file for your query:

```json
[
    {
        "query": "I want to get a 'hello world' string.",
        "query_id": 200001,
        "api_list": [
            {
                "category_name": "Customized",
                "tool_name": "hello world",
                "api_name": "get_hello_world"
            }
        ]
    }
]
```

### 4. Run Inference with Custom API

```bash
export PYTHONPATH=./
python toolbench/inference/qa_pipeline.py \
    --tool_root_dir data/toolenv/tools/ \
    --backbone_model toolllama \
    --model_path ToolBench/ToolLLaMA-7b \
    --max_observation_length 1024 \
    --observ_compress_method truncate \
    --method DFS_woFilter_w2 \
    --input_query_file /path/to/your/query/file \
    --output_answer_file /path/to/your/output/file \
    --api_customization
```

Sources: [README.md:385-459]()

## Setting Up the Web Interface

ToolBench provides a web UI based on Chatbot UI. The interface consists of two components: a backend server and a web frontend.

### Setting Up the Frontend

```bash
git clone https://github.com/lilbillybiscuit/chatbot-ui-toolllama
cd chatbot-ui-toolllama
npm install
npm run dev
```

This will start the UI at `http://localhost:3000/`.

### Running the Backend Server

```bash
export PYTHONPATH=./
python toolbench/inference/toolbench_server.py \
    --tool_root_dir data/toolenv/tools/ \
    --corpus_tsv_path data/retrieval/G1/corpus.tsv \
    --retrieval_model_path /path/to/retrival_model \
    --retrieved_api_nums 5 \
    --backbone_model toolllama \
    --model_path huggyllama/llama-7b \
    --lora \
    --lora_path /path/to/toolllama_lora \
    --max_observation_length 1024 \
    --method DFS_woFilter_w2 \
    --input_query_file data/test_instruction/G1_instruction.json \
    --output_answer_file toolllama_lora_dfs_open_domain_result \
    --rapidapi_key $RAPIDAPI_KEY
```

The server will be available at `http://localhost:5000/`. To send a request:

```
http://localhost:5000/stream
```

With JSON payload:

```json
{
    "text": "What is the weather in New York today?",
    "top_k": 5,
    "method": "DFS_woFilter_w2"
}
```

Sources: [README.md:467-507]()

## Training Components

If you want to train your own models or retrievers, this section provides the necessary information.

### Data Structure

The ToolBench training data is organized as follows:

```
├── /data/
│  ├── /instruction/        # Instruction data
│  ├── /answer/             # Solution path annotations
│  ├── /toolenv/            # Tool environment data
│  ├── /retrieval/          # Retrieval training data
│  ├── /test_instruction/   # Test queries
│  ├── /test_query_ids/     # Test query IDs
│  ├── toolllama_G123_dfs_train.json  # Preprocessed training data
│  └── toolllama_G123_dfs_eval.json   # Preprocessed evaluation data
```

```mermaid
flowchart TD
    subgraph "Training Data Flow"
        Raw["Raw API Collection"] --> Instruct["Instruction Generation"]
        Instruct --> Training["Training Dataset"]
        Training --> Preprocess["Data Preprocessing"]
        Preprocess --> Final["Final Training Data"]
    end

    subgraph "Training Pipeline"
        Data["toolllama_G123_dfs_train.json"] --> FSDP["FSDP Training (train_mem.py)"]
        Data --> LoRA["LoRA Training (train_lora.py)"]
        FSDP --> FullModel["ToolLLaMA Full Model"]
        LoRA --> LoRAModel["ToolLLaMA-LoRA Model"]
    end

    subgraph "Retriever Pipeline"
        RetrieverData["retrieval/*.tsv"] --> RetrieverTraining["retrieval/train.py"]
        RetrieverTraining --> RetrieverModel["API Retriever Model"]
    end
```

Sources: [README.md:118-146]()

### Training the Retriever

Data preprocessing:

```bash
export PYTHONPATH=./
python preprocess/preprocess_retriever_data.py \
    --query_file data/instruction/G1_query.json \
    --index_file data/test_query_ids/G1_instruction_test_query_ids.json \
    --dataset_name G1 \
    --output_dir data/retrieval/G1
```

Training:

```bash
export PYTHONPATH=./
python toolbench/retrieval/train.py \
    --data_path data/retrieval/G1/ \
    --model_name bert-base-uncased \
    --output_path retrieval_model \
    --num_epochs 5 \
    --train_batch_size 32 \
    --learning_rate 2e-5 \
    --warmup_steps 500 \
    --max_seq_length 256
```

Sources: [README.md:175-196](), [toolbench/retrieval/inference_example.py:1-68]()

### Training ToolLLaMA

Data preprocessing:

```bash
export PYTHONPATH=./
python preprocess/preprocess_toolllama_data.py \
    --tool_data_dir data/answer/G1_answer \
    --method DFS_woFilter_w2 \
    --output_file data/answer/toolllama_G1_dfs.json
```

Full fine-tuning:

```bash
export PYTHONPATH=./
torchrun --nproc_per_node=2 --master_port=20001 toolbench/train/train_mem.py \
    --model_name_or_path huggyllama/llama-7b  \
    --data_path  data/toolllama_G123_dfs_train.json \
    --eval_data_path  data/toolllama_G123_dfs_eval.json \
    --conv_template tool-llama-single-round \
    --bf16 True \
    --output_dir toolllama \
    --num_train_epochs 2 \
    --per_device_train_batch_size 2 \
    --per_device_eval_batch_size 2 \
    --gradient_accumulation_steps 8 \
    --evaluation_strategy "epoch" \
    --prediction_loss_only \
    --save_strategy "epoch" \
    --save_total_limit 8 \
    --learning_rate 5e-5 \
    --weight_decay 0. \
    --warmup_ratio 0.04 \
    --lr_scheduler_type "cosine" \
    --logging_steps 1 \
    --fsdp "full_shard auto_wrap" \
    --fsdp_transformer_layer_cls_to_wrap 'LlamaDecoderLayer' \
    --tf32 True \
    --source_model_max_length 2048 \
    --model_max_length 8192 \
    --gradient_checkpointing True \
    --lazy_preprocess True \
    --report_to none
```

LoRA fine-tuning:

```bash
export PYTHONPATH=./
deepspeed --master_port=20001 toolbench/train/train_lora.py \
    --model_name_or_path huggyllama/llama-7b  \
    --data_path  data/toolllama_G123_dfs_train.json \
    --eval_data_path  data/toolllama_G123_dfs_eval.json \
    --conv_template tool-llama-single-round \
    --bf16 True \
    --output_dir toolllama_lora \
    --num_train_epochs 5 \
    --per_device_train_batch_size 4 \
    --per_device_eval_batch_size 2 \
    --gradient_accumulation_steps 2 \
    --evaluation_strategy "epoch" \
    --prediction_loss_only \
    --save_strategy "epoch" \
    --save_total_limit 8 \
    --learning_rate 5e-5 \
    --weight_decay 0. \
    --warmup_ratio 0.04 \
    --lr_scheduler_type "cosine" \
    --logging_steps 1 \
    --source_model_max_length 2048 \
    --model_max_length 8192 \
    --gradient_checkpointing True \
    --lazy_preprocess True \
    --deepspeed ds_configs/stage2.json \
    --report_to none
```

Sources: [README.md:197-277]()

## Evaluation with ToolEval

ToolEval provides two evaluation metrics:
1. **Pass Rate**: Measures the percentage of tasks successfully completed
2. **Win Rate**: Compares answers from different models to determine preferences

### Evaluation Process

```mermaid
flowchart TB
    subgraph "ToolEval Workflow"
        direction LR
        ModelPreds["Model Predictions"] --> Preprocess["Prediction Preprocessing"]
        Preprocess --> PassRate["Pass Rate Evaluation"]
        Preprocess --> Preference["Preference/Win Rate Evaluation"]
        PassRate --> Results["Evaluation Results"]
        Preference --> Results
    end

    subgraph "Leaderboard"
        PassRateMetric["Pass Rate"] --> Ranking["Model Ranking"]
        WinRateMetric["Win Rate"] --> Ranking
    end

    Results --> Leaderboard["Visualization Dashboard"]
    Leaderboard --> PassRateMetric
    Leaderboard --> WinRateMetric
```

Sources: [README.md:508-522](), [toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv:1-11]()

### Evaluating Pass Rate

```bash
export CONVERTED_ANSWER_PATH=../../data/reproduction_data/model_predictions_converted/
export SAVE_PATH=pass_rate_results
export CANDIDATE_MODEL=chatgpt_cot
export API_POOL_FILE=path/to/your/openai_key_json_file.json

python eval_pass_rate.py \
    --converted_answer_path ${CONVERTED_ANSWER_PATH} \
    --save_path ${SAVE_PATH} \
    --reference_model ${CANDIDATE_MODEL} \
    --test_ids ../../data/test_ids/ \
    --max_eval_threads 20 \
    --evaluate_times 7
```

### Evaluating Win Rate

```bash
export CONVERTED_ANSWER_PATH=../../data/reproduction_data/model_predictions_converted/
export SAVE_PATH=preference_results
export PASS_TARE_PATH=pass_rate_results
export REFERENCE_MODEL=chatgpt_cot
export CANDIDATE_MODEL=gpt-4-0613_cot
export API_POOL_FILE=path/to/your/openai_key_json_file.json

python eval_preference.py \
    --converted_answer_path ${CONVERTED_ANSWER_PATH} \
    --reference_model ${REFERENCE_MODEL} \
    --output_model ${CANDIDATE_MODEL} \
    --test_ids ../../data/test_ids/ \
    --save_path ${SAVE_PATH} \
    --pass_rate_result_path ${PASS_TARE_PATH} \
    --max_eval_threads 20 \
    --use_pass_rate true \
    --evaluate_times 7
```

Sources: [README.md:573-609]()

## Troubleshooting

Here are some common issues and solutions:

### RapidAPI Connection Issues

- Ensure your RapidAPI key or ToolBench key is valid and properly exported
- Check network connectivity to RapidAPI servers
- Verify the API you're trying to use is correctly subscribed

### CUDA Out of Memory

- Reduce batch size with `--per_device_train_batch_size` and `--per_device_eval_batch_size`
- Enable gradient checkpointing with `--gradient_checkpointing True`
- Use LoRA instead of full fine-tuning

### Model Loading Issues

- Check if your model path is correct
- Ensure you have sufficient disk space
- For ToolLLaMA-LoRA, make sure both base model and LoRA weights are specified

## Additional Resources

- **ToolBench Repository**: https://github.com/OpenBMB/ToolBench
- **ToolBench Paper**: https://arxiv.org/abs/2307.16789
- **ToolLLaMA Models**: https://huggingface.co/ToolBench
- **BMTools**: https://github.com/OpenBMB/BMTools
- **Tool Learning Survey**: https://arxiv.org/abs/2304.08354

Sources: [README.md:655-668]()