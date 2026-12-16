<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleNLP · page 8 End-to-End Examples · fetched 2026-11-19 -->

# End-to-End Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/gpu/fused_rotary_position_encoding.cu](csrc/gpu/fused_rotary_position_encoding.cu)
- [csrc/gpu/get_position_ids_and_mask_encoder_batch.cu](csrc/gpu/get_position_ids_and_mask_encoder_batch.cu)
- [csrc/gpu/speculate_decoding_kernels/draft_model_kernels/draft_model_preprocess.cu](csrc/gpu/speculate_decoding_kernels/draft_model_kernels/draft_model_preprocess.cu)
- [llm/README.md](llm/README.md)
- [llm/application/distill/README.md](llm/application/distill/README.md)
- [llm/application/information_extraction/README.md](llm/application/information_extraction/README.md)
- [llm/application/information_extraction/doccano.md](llm/application/information_extraction/doccano.md)
- [llm/auto_parallel/run_finetune_auto.py](llm/auto_parallel/run_finetune_auto.py)
- [llm/config/llama/lora_argument.json](llm/config/llama/lora_argument.json)
- [llm/config/llama/pretrain_argument.yaml](llm/config/llama/pretrain_argument.yaml)
- [llm/config/llama/reft_argument.json](llm/config/llama/reft_argument.json)
- [llm/config/llama/sft_argument.json](llm/config/llama/sft_argument.json)
- [llm/config/qwen/emb_argument.json](llm/config/qwen/emb_argument.json)
- [llm/config/xlm_roberta/emb_argument.json](llm/config/xlm_roberta/emb_argument.json)
- [llm/docs/finetune.md](llm/docs/finetune.md)
- [llm/docs/predict/best_practices.md](llm/docs/predict/best_practices.md)
- [llm/docs/predict/deepseek.md](llm/docs/predict/deepseek.md)
- [llm/docs/predict/inference.md](llm/docs/predict/inference.md)
- [llm/docs/predict/installation.md](llm/docs/predict/installation.md)
- [llm/docs/predict/llama.md](llm/docs/predict/llama.md)
- [llm/docs/predict/mixtral.md](llm/docs/predict/mixtral.md)
- [llm/docs/predict/qwen.md](llm/docs/predict/qwen.md)
- [llm/docs/predict/speculative_decoding.md](llm/docs/predict/speculative_decoding.md)
- [llm/predict/export_model.py](llm/predict/export_model.py)
- [llm/predict/predictor.py](llm/predict/predictor.py)
- [llm/predict/reft_predictor.py](llm/predict/reft_predictor.py)
- [llm/run_embedding.py](llm/run_embedding.py)
- [llm/run_finetune.py](llm/run_finetune.py)
- [llm/run_pretrain.py](llm/run_pretrain.py)
- [llm/run_quantization.py](llm/run_quantization.py)
- [llm/server/README.md](llm/server/README.md)
- [llm/server/docs/deploy_usage_tutorial.md](llm/server/docs/deploy_usage_tutorial.md)
- [llm/server/docs/general_model_inference.md](llm/server/docs/general_model_inference.md)
- [llm/server/docs/static_models.md](llm/server/docs/static_models.md)
- [llm/tools/merge_lora_params.py](llm/tools/merge_lora_params.py)
- [llm/utils/argument.py](llm/utils/argument.py)
- [llm/utils/data.py](llm/utils/data.py)
- [paddlenlp/data/data_collator.py](paddlenlp/data/data_collator.py)
- [paddlenlp/datasets/embedding_dataset.py](paddlenlp/datasets/embedding_dataset.py)
- [paddlenlp/experimental/transformers/__init__.py](paddlenlp/experimental/transformers/__init__.py)
- [paddlenlp/experimental/transformers/bloom/modeling.py](paddlenlp/experimental/transformers/bloom/modeling.py)
- [paddlenlp/experimental/transformers/chatglm/modeling.py](paddlenlp/experimental/transformers/chatglm/modeling.py)
- [paddlenlp/experimental/transformers/chatglm_v2/modeling.py](paddlenlp/experimental/transformers/chatglm_v2/modeling.py)
- [paddlenlp/experimental/transformers/deepseek_v2/modeling.py](paddlenlp/experimental/transformers/deepseek_v2/modeling.py)
- [paddlenlp/experimental/transformers/deepseek_v3/modeling.py](paddlenlp/experimental/transformers/deepseek_v3/modeling.py)
- [paddlenlp/experimental/transformers/fused_transformer_layers.py](paddlenlp/experimental/transformers/fused_transformer_layers.py)
- [paddlenlp/experimental/transformers/generation_utils.py](paddlenlp/experimental/transformers/generation_utils.py)
- [paddlenlp/experimental/transformers/gpt/modeling.py](paddlenlp/experimental/transformers/gpt/modeling.py)
- [paddlenlp/experimental/transformers/llama/modeling.py](paddlenlp/experimental/transformers/llama/modeling.py)
- [paddlenlp/experimental/transformers/mixtral/modeling.py](paddlenlp/experimental/transformers/mixtral/modeling.py)
- [paddlenlp/experimental/transformers/opt/modeling.py](paddlenlp/experimental/transformers/opt/modeling.py)
- [paddlenlp/experimental/transformers/proposers.py](paddlenlp/experimental/transformers/proposers.py)
- [paddlenlp/experimental/transformers/qwen/__init__.py](paddlenlp/experimental/transformers/qwen/__init__.py)
- [paddlenlp/experimental/transformers/qwen/modeling.py](paddlenlp/experimental/transformers/qwen/modeling.py)
- [paddlenlp/experimental/transformers/qwen2/modeling.py](paddlenlp/experimental/transformers/qwen2/modeling.py)
- [paddlenlp/experimental/transformers/qwen2_moe/modeling.py](paddlenlp/experimental/transformers/qwen2_moe/modeling.py)
- [paddlenlp/peft/reft/__init__.py](paddlenlp/peft/reft/__init__.py)
- [paddlenlp/peft/reft/interventions.py](paddlenlp/peft/reft/interventions.py)
- [paddlenlp/peft/reft/modeling_utils.py](paddlenlp/peft/reft/modeling_utils.py)
- [paddlenlp/peft/reft/predict.py](paddlenlp/peft/reft/predict.py)
- [paddlenlp/quantization/quantization_config.py](paddlenlp/quantization/quantization_config.py)
- [paddlenlp/quantization/quantization_linear.py](paddlenlp/quantization/quantization_linear.py)
- [paddlenlp/quantization/quantization_utils.py](paddlenlp/quantization/quantization_utils.py)
- [paddlenlp/trainer/argparser.py](paddlenlp/trainer/argparser.py)
- [paddlenlp/transformers/contrastive_loss.py](paddlenlp/transformers/contrastive_loss.py)
- [paddlenlp/transformers/embedding_utils.py](paddlenlp/transformers/embedding_utils.py)
- [paddlenlp/transformers/xlm_roberta/modeling.py](paddlenlp/transformers/xlm_roberta/modeling.py)
- [paddlenlp/trl/embedding_trainer.py](paddlenlp/trl/embedding_trainer.py)
- [paddlenlp/trl/llm_utils.py](paddlenlp/trl/llm_utils.py)
- [paddlenlp/trl/model_config.py](paddlenlp/trl/model_config.py)
- [paddlenlp/utils/__init__.py](paddlenlp/utils/__init__.py)
- [paddlenlp/utils/memory_utils.py](paddlenlp/utils/memory_utils.py)
- [tests/fixtures/llm/mora.yaml](tests/fixtures/llm/mora.yaml)
- [tests/llm/test_mora.py](tests/llm/test_mora.py)
- [tests/llm/test_reft.py](tests/llm/test_reft.py)
- [tests/peft/test_mora.py](tests/peft/test_mora.py)
- [tests/trainer/test_argparser.py](tests/trainer/test_argparser.py)

</details>



This page provides practical examples demonstrating how to use PaddleNLP for complete large language model (LLM) workflows, from training to deployment. These examples show how to implement common tasks with PaddleNLP's LLM toolkit, including model training, fine-tuning, inference, and deployment. For more detailed information about specific components like model architectures or training configurations, please refer to their respective documentation pages.

## Overview of Example Workflows

PaddleNLP provides several end-to-end examples that demonstrate the entire lifecycle of working with large language models:

```mermaid
graph TD
    subgraph "Model Development Workflow"
        A["Data Preparation"] --> B["Pretraining"]
        B --> C["Fine-tuning"]
        C --> D["Quantization"]
        D --> E["Inference"]
        E --> F["Deployment"]
    end

    subgraph "Optimization Options"
        G["Parameter-Efficient Fine-Tuning (PEFT)"]
        H["Weight Quantization (INT8/INT4)"]
        I["Speculative Decoding"]
        J["Flash Attention"]
        K["Model Fusion"]
    end

    B -.-> G
    C -.-> G
    D -.-> H
    E -.-> I
    B -.-> J
    C -.-> J
    E -.-> J
    C -.-> K
```

Sources:
- [llm/README.md:9-15]()
- [llm/run_pretrain.py:45-47]()
- [llm/run_finetune.py:50-78]()
- [llm/docs/predict/inference.md:1-23]()

## Pretraining Examples

PaddleNLP provides a unified interface for pretraining large language models, supporting multiple model architectures and Paddle's 4D parallelism strategy.

### Basic Pretraining Example

Here's an example of how to run pretraining with LLaMA model:

1. **Data Preparation**: Prepare tokenized data in the required format
2. **Configuration Setup**: Create or modify a configuration file (JSON format)
3. **Launch Training**: Run the training script with the configuration

```
# Download sample data for testing
wget https://bj.bcebos.com/paddlenlp/models/transformers/llama/data/llama_openwebtext_100k.bin
wget https://bj.bcebos.com/paddlenlp/models/transformers/llama/data/llama_openwebtext_100k.idx

# Place data files in a directory
mkdir data
mv llama_openwebtext_100k.bin ./data
mv llama_openwebtext_100k.idx ./data

# Run pretraining with a specific configuration file
python -u run_pretrain.py ./config/llama/pretrain_argument.json
```

For distributed training on multiple GPUs:

```
# Multi-GPU training example
python -u -m paddle.distributed.launch --devices "0,1,2,3,4,5,6,7" run_pretrain.py ./config/llama/pretrain_argument.json

# Multi-node training example
python -u -m paddle.distributed.launch --devices "0,1,2,3,4,5,6,7" --master=192.168.1.1:8090 --nnodes=2 run_pretrain.py ./config/llama/pretrain_argument.json
```

Sources:
- [llm/run_pretrain.py:1-47]()
- [llm/README.md:45-107]()

### Pretraining Workflow

```mermaid
graph TD
    subgraph "Pretraining Process"
        A["Data Preparation"] --> B["Configure Training Args"]
        B --> C["Initialize Model"]
        C --> D["Load Dataset"]
        D --> E["Create Trainer"]
        E --> F["Start Training"]
    end

    subgraph "PreTrainingArguments"
        G["TrainingArguments"] --> H["PreTrainingArguments"]
        H -- "Configures" --> B
    end

    subgraph "Parallel Strategies"
        I["Data Parallel"]
        J["Tensor Parallel"]
        K["Pipeline Parallel"]
        L["Sharding Parallel"]
    end

    E -- "Utilizes" --> I
    E -- "Utilizes" --> J
    E -- "Utilizes" --> K
    E -- "Utilizes" --> L
```

Sources:
- [llm/run_pretrain.py:57-103]()
- [llm/run_pretrain.py:182-255]()
- [llm/README.md:45-58]()

## Fine-tuning Examples

PaddleNLP provides a unified interface for fine-tuning large language models, supporting various techniques like SFT (Supervised Fine-Tuning), LoRA (Low-Rank Adaptation), and Prefix Tuning.

### Data Format

The fine-tuning examples expect data in a specific JSON format:

```
{"src": "Give three tips for staying healthy.", "tgt": "1.Eat a balanced diet and make sure to include plenty of fruits and vegetables. \n2. Exercise regularly to keep your body active and strong. \n3. Get enough sleep and maintain a consistent sleep schedule."}
```

Key fields:
- `src`: The instruction or prompt (input to the model)
- `tgt`: The desired output (target for the model to generate)

Sources:
- [llm/README.md:127-139]()

### Full-Parameter Fine-tuning (SFT)

Here's how to run full-parameter supervised fine-tuning:

```
# Single GPU
python -u run_finetune.py ./config/qwen/sft_argument_0p5b.json

# Multi-GPU
python -u -m paddle.distributed.launch --devices "0,1,2,3,4,5,6,7" run_finetune.py ./config/qwen/sft_argument.json
```

Sources:
- [llm/README.md:149-163]()
- [llm/run_finetune.py:101-127]()

### Parameter-Efficient Fine-tuning (PEFT)

PaddleNLP supports multiple PEFT techniques:

#### LoRA (Low-Rank Adaptation)

```
# Smaller model (requires ~9GB VRAM)
python run_finetune.py ./config/qwen/lora_argument_0p5b.json

# Larger model (requires ~29GB VRAM)
python run_finetune.py ./config/qwen/lora_argument.json
```

#### Prefix Tuning

```
# Smaller model (requires ~10GB VRAM)
python run_finetune.py ./config/qwen/pt_argument_0p5b.json

# Larger model (requires ~30GB VRAM)
python run_finetune.py ./config/qwen/pt_argument.json
```

Sources:
- [llm/README.md:166-185]()
- [llm/run_finetune.py:317-367]()

### Fine-tuning Workflow

```mermaid
graph TD
    subgraph "Fine-tuning Process"
        A["Data Preparation"] --> B["Configure Training Args"]
        B --> C["Load Tokenizer & Model"]
        C --> D["Transform Dataset"]
        D --> E["Apply PEFT (Optional)"]
        E --> F["Create Trainer"]
        F --> G["Start Training"]
    end

    subgraph "PEFT Options"
        H["LoRA"]
        I["Prefix Tuning"]
        J["LoKr"]
        K["VeRA"]
        L["MoRA"]
        M["ReFT"]
    end

    E -- "Options" --> H
    E -- "Options" --> I
    E -- "Options" --> J
    E -- "Options" --> K
    E -- "Options" --> L
    E -- "Options" --> M

    subgraph "ZeroPadding Optimization"
        N["ZeroPaddingIterableDataset"]
        O["ZeroPaddingMapDataset"]
    end

    D -- "Can use" --> N
    D -- "Can use" --> O
```

Sources:
- [llm/run_finetune.py:108-369]()
- [llm/README.md:112-116]()
- [llm/docs/finetune.md:1-5]()

## Inference Examples

PaddleNLP provides various modes for model inference, including dynamic graph inference, static graph inference, and optimized inference for production deployments.

### Dynamic Graph Inference

For easy experimentation with dynamic models:

```
python ./predict/predictor.py \
    --model_name_or_path Qwen/Qwen2.5-0.5B-Instruct \
    --inference_model \
    --dtype float16
```

Sources:
- [llm/README.md:375-377]()
- [llm/predict/predictor.py:227-306]()

### Static Graph Inference

For optimized inference with static graphs:

```
# Step 1: Export the model to static graph format
python ./predict/export_model.py \
    --model_name_or_path Qwen/Qwen2.5-0.5B-Instruct \
    --inference_model \
    --output_path ./inference \
    --dtype float16

# Step 2: Run inference with the exported model
python ./predict/predictor.py \
    --model_name_or_path ./inference \
    --inference_model \
    --dtype "float16" \
    --mode "static"
```

Sources:
- [llm/README.md:378-384]()
- [llm/predict/export_model.py:42-86]()

### Inference Optimizations

PaddleNLP offers several optimizations for inference:

1. **Quantization**: INT8, INT4, and other formats
2. **Flash Attention**: For faster attention computation
3. **Speculative Decoding**: For accelerated token generation
4. **BlockAttention**: For optimized memory usage
5. **AppendAttention**: For efficient attention computation with append tokens

Sources:
- [llm/docs/predict/inference.md:5-23]()
- [llm/predict/predictor.py:68-191]()

### Inference Architecture

```mermaid
graph TD
    subgraph "Inference Classes"
        A["BasePredictor"] --> B["DygraphPredictor"]
        A --> C["StaticGraphPredictor"]
        A --> D["InferencePredictorMixin"]
        D --> E["StaticGraphInferencePredictor"]
        D --> F["DygraphInferencePredictor"]
        A --> G["BlockInferencePredictorMixin"]
    end

    subgraph "Model Types"
        H["GenerationInferenceModel"]
        I["GenerationBlockInferenceModel"]
        J["GenerationAvxInferenceModel"]
    end

    subgraph "Optimization Techniques"
        K["FlashAttention"]
        L["FusedMultiTransformer"]
        M["Weight Quantization"]
        N["Speculative Decoding"]
    end

    B -- "Uses" --> H
    C -- "Uses" --> H
    E -- "Uses" --> L
    F -- "Uses" --> H
    G -- "Uses" --> I

    H -- "Can use" --> K
    H -- "Can use" --> M
    H -- "Can use" --> N
    I -- "Can use" --> L
    I -- "Can use" --> M
```

Sources:
- [llm/predict/predictor.py:227-795]()
- [paddlenlp/experimental/transformers/generation_utils.py:51-196]()
- [paddlenlp/experimental/transformers/fused_transformer_layers.py:367-434]()

### Speculative Decoding

PaddleNLP supports advanced speculative decoding techniques to accelerate inference:

```mermaid
graph TD
    subgraph "Speculative Decoding Methods"
        A["Inference with Reference"] 
        B["Multi-Token Prediction (MTP)"]
        C["Eagle"]
    end

    subgraph "Implementation"
        D["AppendAttention Mechanism"]
        E["BlockAttention Mechanism"]
        F["Draft Token Generation"]
        G["Token Verification"]
    end

    A -- "Uses" --> F
    A -- "Uses" --> G
    B -- "Uses" --> D
    B -- "Uses" --> E
    B -- "Uses" --> F
    B -- "Uses" --> G
    C -- "Uses" --> D
    C -- "Uses" --> E
    C -- "Uses" --> F
    C -- "Uses" --> G

    subgraph "Parameters"
        H["speculate_method"]
        I["speculate_max_draft_token_num"]
        J["speculate_max_ngram_size"]
        K["draft_model_name_or_path"]
    end

    H -- "Configures" --> A
    H -- "Configures" --> B
    H -- "Configures" --> C
    I -- "Limits" --> F
    J -- "Configures" --> A
    K -- "Required for" --> B
    K -- "Required for" --> C
```

Sources:
- [llm/docs/predict/speculative_decoding.md:1-65]()
- [paddlenlp/experimental/transformers/fused_transformer_layers.py:154-166]()
- [llm/predict/predictor.py:154-164]()

## Quantization Examples

PaddleNLP provides tools to quantize models for more efficient inference without significant loss in quality.

### PTQ (Post-Training Quantization)

To apply PaddleNLP's custom LLM.PTQ quantization:

```
python run_quantization.py ./config/llama/ptq_argument.json
```

### GPTQ Quantization

For GPTQ weight quantization to 4-bit integers:

```
python run_quantization.py ./config/llama/gptq_argument.json
```

### W8A8C8 Quantization

For 8-bit quantization of weights, activations, and cache:

```
python run_quantization.py ./config/llama/ptq_c8_argument.json
```

### FP8 Quantization

For FP8 quantization:

```
python run_quantization.py ./config/llama/fp8_ptq_argument.json
```

Sources:
- [llm/README.md:336-348]()
- [llm/docs/predict/inference.md:18-20]()

## Deployment Examples

PaddleNLP provides different options for deploying models as services.

### Flask & Gradio UI Deployment

For simple API and UI deployment:

```
python ./predict/flask_server.py \
    --model_name_or_path Qwen/Qwen2.5-0.5B-Instruct \
    --port 8010 \
    --flask_port 8011 \
    --dtype "float16"
```

Then access:
- UI interface: `http://127.0.0.1:8010`
- API endpoint: `http://127.0.0.1:8011/v1/chat/completions`

Sources:
- [llm/README.md:393-465]()

### Triton-based Server Deployment

For high-performance server deployment using NVIDIA Triton Inference Server:

```
export MODEL_PATH=${MODEL_PATH:-$PWD}
export model_name=${model_name:-"deepseek-ai/DeepSeek-R1-Distill-Llama-8B/weight_only_int8"}
docker run -i --rm --gpus all --shm-size 32G --network=host --privileged --cap-add=SYS_PTRACE \
-v $MODEL_PATH:/models -e "model_name=${model_name}" \
-dit ccr-2vdh3abv-pub.cnc.bj.baidubce.com/paddlepaddle/paddlenlp:llm-serving-cuda124-cudnn9-v2.3 /bin/bash \
-c -ex 'start_server $model_name && tail -f /dev/null'
```

Sources:
- [llm/README.md:471-481]()
- [llm/server/docs/deploy_usage_tutorial.md:1-20]()
- [llm/server/docs/static_models.md:1-42]()

### Service Architecture

```mermaid
graph TD
    subgraph "Deployment Options"
        A["Flask & Gradio UI"] 
        B["Triton-based Server"]
    end

    subgraph "API Interfaces"
        C["HTTP REST API"]
        D["OpenAI Compatible API"]
        E["gRPC Interface"]
        F["Web UI Interface"]
    end

    subgraph "Server Components"
        G["InferencePredictor"]
        H["Continuous Batching"]
        I["Token Streaming"]
        J["Request Queue"]
    end

    A -- "Provides" --> C
    A -- "Provides" --> D
    A -- "Provides" --> F
    B -- "Provides" --> C
    B -- "Provides" --> D
    B -- "Provides" --> E

    A -- "Uses" --> G
    B -- "Uses" --> G
    B -- "Uses" --> H
    A -- "Uses" --> I
    B -- "Uses" --> I
    B -- "Uses" --> J
```

Sources:
- [llm/README.md:393-465]()
- [llm/server/docs/deploy_usage_tutorial.md:147-175]()

## Integration Examples

PaddleNLP provides examples showing how different components integrate together for end-to-end solutions.

### Complete LLM Workflow

```mermaid
graph LR
    subgraph "Data Stage"
        A["Data Collection"]
        B["Data Processing"]
        C["Tokenization"]
    end
    
    subgraph "Training Stage"
        D["Pretraining"]
        E["SFT/Fine-tuning"]
        F["PEFT (LoRA/Prefix Tuning)"]
        G["Alignment (DPO/KTO/RLHF)"]
        H["Model Fusion"]
    end
    
    subgraph "Optimization Stage"
        I["Quantization (PTQ/GPTQ)"]
        J["Model Export"]
    end
    
    subgraph "Deployment Stage"
        K["Flask/Gradio Service"]
        L["Triton Server"]
        M["OpenAI API Compatibility"]
    end
    
    A --> B --> C --> D
    D --> E --> G
    E --> F --> G
    G --> H --> I --> J
    E --> I
    J --> K
    J --> L
    K --> M
    L --> M
```

Sources:
- [llm/README.md:17-36]()
- [llm/README.md:101-494]()

### Component Interactions

```mermaid
graph TD
    subgraph "Code Components"
        A["run_pretrain.py"] 
        B["run_finetune.py"]
        C["run_quantization.py"]
        D["predict/predictor.py"]
        E["predict/export_model.py"]
        F["predict/flask_server.py"]
    end

    subgraph "PaddleNLP System"
        G["AutoModelForCausalLM"]
        H["Trainer"]
        I["PEFT (LoRA/Prefix)"]
        J["GenerationInferenceModel"]
        K["ZeroPaddingDataset"]
        L["FusedMultiTransformer"]
    end

    A -- "Uses" --> G
    A -- "Uses" --> H
    B -- "Uses" --> G
    B -- "Uses" --> H
    B -- "Uses" --> I
    B -- "Uses" --> K
    C -- "Uses" --> G
    D -- "Uses" --> G
    D -- "Uses" --> J
    D -- "Uses" --> L
    E -- "Uses" --> J
    E -- "Uses" --> L
    F -- "Uses" --> D

    subgraph "Configuration Files"
        M["pretrain_argument.json"]
        N["sft_argument.json"]
        O["lora_argument.json"]
        P["pt_argument.json"]
        Q["ptq_argument.json"]
    end

    A -- "Reads" --> M
    B -- "Reads" --> N
    B -- "Reads" --> O
    B -- "Reads" --> P
    C -- "Reads" --> Q
```

Sources:
- [llm/run_pretrain.py:111-122]()
- [llm/run_finetune.py:110-125]()
- [llm/predict/predictor.py:227-245]()
- [llm/predict/export_model.py:42-88]()

## Common End-to-End Examples

Here are some of the most common end-to-end examples with PaddleNLP:

### Customized Fine-tuning and Deployment

This example demonstrates how to fine-tune a model on custom data and deploy it as a service:

1. **Data Preparation**:
   - Prepare data in JSON format with `src` and `tgt` fields

2. **Fine-tune with LoRA**:
   ```
   python run_finetune.py ./config/llama/lora_argument.json
   ```

3. **Quantize the Model**:
   ```
   python run_quantization.py ./config/llama/ptq_argument.json
   ```

4. **Export to Static Graph**:
   ```
   python ./predict/export_model.py \
       --model_name_or_path ./checkpoint \
       --inference_model \
       --output_path ./inference \
       --dtype float16
   ```

5. **Deploy as Service**:
   ```
   python ./predict/flask_server.py \
       --model_name_or_path ./inference \
       --port 8010 \
       --flask_port 8011 \
       --dtype "float16"
   ```

Sources:
- [llm/README.md:149-185]()
- [llm/README.md:336-348]()
- [llm/README.md:375-465]()

### Pretraining to Deployment

This example demonstrates the full workflow from pretraining to deployment:

1. **Pretraining**:
   ```
   python -u -m paddle.distributed.launch --devices "0,1,2,3,4,5,6,7" run_pretrain.py ./config/llama/pretrain_argument.json
   ```

2. **Supervised Fine-tuning**:
   ```
   python -u -m paddle.distributed.launch --devices "0,1,2,3,4,5,6,7" run_finetune.py ./config/llama/sft_argument.json
   ```

3. **Alignment with DPO**:
   ```
   python -u -m paddle.distributed.launch --devices "0,1,2,3,4,5,6,7" ./alignment/dpo/run_dpo.py ./config/llama/dpo_argument.json
   ```

4. **Quantization**:
   ```
   python run_quantization.py ./config/llama/ptq_argument.json
   ```

5. **High-performance Server Deployment**:
   ```
   export MODEL_PATH=${MODEL_PATH:-$PWD}
   export model_name=${model_name:-"custom-model"}
   docker run -i --rm --gpus all --shm-size 32G --network=host --privileged --cap-add=SYS_PTRACE \
   -v $MODEL_PATH:/models \
   -dit ccr-2vdh3abv-pub.cnc.bj.baidubce.com/paddlepaddle/paddlenlp:llm-serving-cuda124-cudnn9-v2.3 /bin/bash \
   -c -ex 'start_server $model_name && tail -f /dev/null'
   ```

Sources:
- [llm/README.md:81-98]()
- [llm/README.md:149-163]()
- [llm/README.md:229-231]()
- [llm/README.md:336-348]()
- [llm/README.md:471-481]()

## Available Configuration Examples

Here's a table of example configuration files for different tasks:

| Task | Model | Configuration File | Description |
|------|-------|-------------------|-------------|
| Pretraining | LLaMA | `./config/llama/pretrain_argument.json` | Full model pretraining |
| Pretraining | Qwen | `./config/qwen/pretrain_argument_0p5b.json` | Smaller model pretraining (0.5B) |
| SFT | Qwen | `./config/qwen/sft_argument.json` | Full parameter fine-tuning |
| SFT | Qwen | `./config/qwen/sft_argument_0p5b.json` | Smaller model fine-tuning (0.5B) |
| LoRA | Qwen | `./config/qwen/lora_argument.json` | LoRA fine-tuning |
| LoRA | Qwen | `./config/qwen/lora_argument_0p5b.json` | Smaller model LoRA fine-tuning (0.5B) |
| Prefix Tuning | Qwen | `./config/qwen/pt_argument.json` | Prefix Tuning fine-tuning |
| Prefix Tuning | Qwen | `./config/qwen/pt_argument_0p5b.json` | Smaller model Prefix Tuning (0.5B) |
| DPO | LLaMA | `./config/llama/dpo_argument.json` | Full parameter DPO alignment |
| DPO | LLaMA | `./config/llama/dpo_lora_argument.json` | LoRA DPO alignment |
| KTO | LLaMA | `./config/llama/kto_argument.json` | Full parameter KTO alignment |
| KTO | LLaMA | `./config/llama/kto_lora_argument.json` | LoRA KTO alignment |
| PTQ | LLaMA | `./config/llama/ptq_argument.json` | Post-training quantization |
| GPTQ | LLaMA | `./config/llama/gptq_argument.json` | GPTQ weight-only quantization |

Sources:
- [llm/README.md:81-98]()
- [llm/README.md:149-185]()
- [llm/README.md:229-246]()
- [llm/README.md:336-348]()

## Summary

This page has provided an overview of the end-to-end examples available in PaddleNLP for working with large language models. These examples cover the entire lifecycle from pretraining to deployment, including fine-tuning, optimization, and serving. By following these examples, users can quickly implement common LLM workflows using PaddleNLP's unified and performance-optimized APIs.

For more detailed information on specific topics, please refer to these resources:
- For model architectures and details, see [Transformer Models Framework](#2)
- For training systems, see [Training System](#3)
- For inference and serving details, see [Inference and Serving](#4)
- For fine-tuning techniques, see [Parameter-Efficient Fine-Tuning (PEFT)](#3.2)
- For task-specific implementations, see [Taskflow API](#5)

Sources:
- [llm/README.md:1-13]()
- [llm/README.md:17-36]()