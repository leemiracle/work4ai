<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleNLP · page 4 Inference and Serving · fetched 2026-11-19 -->

# Inference and Serving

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
- [llm/server/README.md](llm/server/README.md)
- [llm/server/docs/deploy_usage_tutorial.md](llm/server/docs/deploy_usage_tutorial.md)
- [llm/server/docs/general_model_inference.md](llm/server/docs/general_model_inference.md)
- [llm/server/docs/static_models.md](llm/server/docs/static_models.md)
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
- [paddlenlp/trl/llm_utils.py](paddlenlp/trl/llm_utils.py)

</details>



## Purpose and Scope

This document outlines PaddleNLP's inference and serving capabilities for language models. It covers the framework for running inference with different execution modes (dynamic, static, optimized inference), model optimization techniques, and deployment options. For information about model training, please refer to the [Training System](#3) page, and for details about the supported models, see the [Transformer Models Framework](#2) page.

## Inference Architecture Overview

PaddleNLP provides a comprehensive framework for efficient model inference with different execution modes and optimization techniques.

```mermaid
graph TD
    subgraph "Predictor Framework"
        BasePredictor["BasePredictor"]
        DygraphPredictor["DygraphPredictor"]
        StaticGraphPredictor["StaticGraphPredictor"] 
        InferencePredictor["InferencePredictorMixin"]
        BlockInferencePredictor["BlockInferencePredictorMixin"]
        
        BasePredictor --> DygraphPredictor
        BasePredictor --> StaticGraphPredictor
        BasePredictor --> InferencePredictor
        InferencePredictor --> BlockInferencePredictor
    end
    
    subgraph "Model Optimization"
        FusedTransformer["FusedMultiTransformer"]
        Quantization["Quantization"]
        FlashAttention["FlashAttention"]
        BlockAttention["BlockAttention"]
        SpeculativeDecoding["SpeculativeDecoding"]
        
        FusedTransformer --> FlashAttention
        FusedTransformer --> Quantization
        BlockInferencePredictor --> BlockAttention
        BlockInferencePredictor --> SpeculativeDecoding
    end
    
    subgraph "Generation System"
        GenerationModel["GenerationInferenceModel"]
        GenerationBlockModel["GenerationBlockInferenceModel"]
        GenerationAvxModel["GenerationAvxInferenceModel"]
        LogitsProcessor["LogitsProcessor"]
        
        GenerationModel --> LogitsProcessor
        GenerationModel --> GenerationBlockModel
    end
    
    BasePredictor --> GenerationModel
    InferencePredictor --> FusedTransformer
```

Sources: [llm/predict/predictor.py:227-304](). [paddlenlp/experimental/transformers/generation_utils.py:52-129](). [paddlenlp/experimental/transformers/fused_transformer_layers.py:83-97]()

### Predictor Framework

The Predictor Framework is built on a hierarchy of predictor classes that handle different execution modes:

```mermaid
classDiagram
    class BasePredictor {
        +__init__(config, tokenizer, model)
        +_preprocess(source)
        +_infer(inputs)
        +_postprocess(predictions)
        +predict(input_texts, return_tokens)
    }
    
    class DygraphPredictor {
        +__init__(config, tokenizer, model)
        +_infer(inputs)
        +stream_predict(inputs)
    }
    
    class StaticGraphPredictor {
        +__init__(config, tokenizer, model)
        +_preprocess(input_text)
        +_infer(inputs)
    }
    
    class InferencePredictorMixin {
        +__init__(config, tokenizer, model)
        +_preprocess(source)
        +_postprocess(predictions)
    }
    
    class StaticGraphInferencePredictor {
        +__init__(config, tokenizer, model)
        +_create_predictor(predictor_args)
        +_infer(inputs)
    }
    
    class DygraphInferencePredictor {
        +__init__(config, tokenizer, model)
        +_infer(inputs)
    }
    
    class BlockInferencePredictorMixin {
        +__init__(config, tokenizer, model)
    }
    
    BasePredictor <|-- DygraphPredictor
    BasePredictor <|-- StaticGraphPredictor
    BasePredictor <|-- InferencePredictorMixin
    InferencePredictorMixin <|-- StaticGraphInferencePredictor
    InferencePredictorMixin <|-- DygraphInferencePredictor
    InferencePredictorMixin <|-- BlockInferencePredictorMixin
```

#### BasePredictor

The `BasePredictor` class provides the foundation interface for all predictor implementations with a standard pipeline:

1. `_preprocess`: Converts input text to model inputs
2. `_infer`: Executes the model on processed inputs
3. `_postprocess`: Converts model outputs back to readable text
4. `predict`: Public method that runs the full pipeline

```python
def predict(self, input_texts: str | list[str], return_tokens=False):
    tokenized_source = self._preprocess(input_texts)
    predictions = self._infer(tokenized_source)
    decoded_predictions = self._postprocess(predictions, return_tokens=return_tokens)
    return decoded_predictions
```

Sources: [llm/predict/predictor.py:227-304]()

#### DygraphPredictor

`DygraphPredictor` implements inference using Paddle's dynamic graph mode, suitable for development and experimentation. It supports both standard generation and streaming output.

Key features:
- Direct use of Paddle models
- Support for streaming text generation
- Flexible for debugging and experimentation

Sources: [llm/predict/predictor.py:306-385]()

#### StaticGraphPredictor

`StaticGraphPredictor` implements inference using Paddle's static graph mode, optimized for production environments.

Key features:
- Better performance than dynamic graph
- Lower memory usage
- Better for production deployment

Sources: [llm/predict/predictor.py:387-438]()

#### Inference Predictors

The inference predictors (`InferencePredictorMixin`, `StaticGraphInferencePredictor`, `DygraphInferencePredictor`, `BlockInferencePredictorMixin`) provide optimized inference using custom operators for high-performance generation.

Key features:
- Use of optimized custom operators from `paddlenlp_ops`
- Support for advanced optimizations like fused transformers
- BlockInferencePredictorMixin adds block-wise attention for efficient memory usage

Sources: [llm/predict/predictor.py:441-797]()

### Model Optimization Techniques

PaddleNLP provides various techniques to optimize inference performance:

#### FusedTransformer

The FusedMultiTransformer module fuses operations in transformer layers to reduce memory access and improve throughput:

```mermaid
graph TD
    subgraph "FusedTransformer Classes"
        FMTBase["FusedMultiTransformerBase"]
        FMTPL["FusedMultiTransformerPostLayernorm"]
        FMTWOPL["FusedMultiTransformerWeightOnlyPostLayernorm"]
        FMTWO["FusedMultiTransformerWeightOnly"]
        FMTA8W8["FusedMultiTransformerA8W8"]
        FMTBlock["FusedBlockMultiTransformer"]
        FMTBlockWO["FusedBlockMultiTransformerWeightOnly"]
        FMTBlockA8W8["FusedBlockMultiTransformerA8W8"]
        FMTBlockFP8["FusedBlockMultiTransformerFP8"]
        
        FMTBase --> FMTPL
        FMTBase --> FMTWO
        FMTBase --> FMTA8W8
        FMTBase --> FMTBlock
        FMTPL --> FMTWOPL
        FMTBlock --> FMTBlockWO
        FMTBlock --> FMTBlockA8W8
        FMTBlock --> FMTBlockFP8
    end
```

Sources: [paddlenlp/experimental/transformers/fused_transformer_layers.py:83-97](), [paddlenlp/experimental/transformers/fused_transformer_layers.py:368-725]()

#### Quantization Options

Quantization reduces model precision to improve performance and reduce memory usage:

| Quantization Type | Description | Configuration Parameter |
|-------------------|-------------|-------------------------|
| Weight-Only INT8 | 8-bit integer quantization for weights | `--quant_type weight_only_int8` |
| Weight-Only INT4 | 4-bit integer quantization for weights | `--quant_type weight_only_int4` |
| A8W8 | 8-bit activation and weight quantization | `--quant_type a8w8` |
| A8W8C8 | 8-bit activation, weight, and cache quantization | `--quant_type a8w8c8` |
| FP8 | 8-bit floating point quantization | `--quant_type a8w8_fp8` or `--quant_type a8w8c8_fp8` |

Sources: [llm/predict/predictor.py:99-121](), [paddlenlp/experimental/transformers/llama/modeling.py:396-417]()

#### Attention Optimizations

PaddleNLP provides specialized attention implementations for improved performance:

| Optimization | Description | Configuration Parameter |
|--------------|-------------|-------------------------|
| Flash Attention | Memory-efficient attention implementation | `--use_flash_attention True` |
| Block Attention | Attention mechanism that processes blocks of tokens | `--block_attn True` |
| Append Attention | Efficiently handles appending new tokens | `--append_attn True` |
| Cache KV INT8 | Uses INT8 quantization for KV cache | `--cachekv_int8_type dynamic` or `--cachekv_int8_type static` |

Sources: [llm/predict/predictor.py:132-146](), [paddlenlp/experimental/transformers/fused_transformer_layers.py:24-43]()

#### Speculative Decoding

Speculative decoding techniques generate text faster by predicting multiple tokens at once:

| Method | Description | Configuration Parameters |
|--------|-------------|--------------------------|
| Inference with Reference | Uses n-gram matching to predict completions | `--speculate_method inference_with_reference --speculate_max_draft_token_num N --speculate_max_ngram_size M` |
| Eagle | Uses a small model to draft tokens for verification by main model | `--speculate_method eagle --draft_model_name_or_path PATH` |
| Multi-Token Prediction (MTP) | Predicts multiple tokens at once | `--speculate_method mtp --draft_model_name_or_path PATH` |

Sources: [llm/docs/predict/speculative_decoding.md:9-25](), [llm/predict/predictor.py:152-171]()

### Generation System

The Generation System provides the infrastructure for text generation with language models:

```mermaid
graph TD
    subgraph "Generation Base Classes"
        GM["GenerationMixin"]
        GIM["GenerationInferenceModel"]
        GBIM["GenerationBlockInferenceModel"]
        GAIM["GenerationAvxInferenceModel"]
        
        GM --> GIM
        GIM --> GBIM
        GM --> GAIM
    end
    
    subgraph "Model-Specific Implementations"
        L["LlamaForCausalLMInferenceModel"]
        Q["Qwen2ForCausalLMInferenceModel"]
        CG["ChatGLMForCausalLMInferenceModel"]
        M["MixtralForCausalLMInferenceModel"]
        
        GIM --> L
        GIM --> Q
        GIM --> CG
        GBIM --> M
    end
    
    subgraph "Generation Process"
        Sample["sample() method"]
        Processors["LogitsProcessors"]
        Decode["update_model_kwargs_for_generation()"]
        
        GIM --> Sample
        Sample --> Processors
        Sample --> Decode
    end
```

Sources: [paddlenlp/experimental/transformers/generation_utils.py:52-408]()

The `GenerationInferenceModel` class extends `GenerationMixin` to provide optimized generation capabilities:

- Handles different generation strategies (sampling, greedy search)
- Manages attention caching for efficient generation
- Supports various decoding strategies and parameters
- Provides streaming token output capability

Model-specific implementations inherit from these base classes to tailor generation for specific model architectures (Llama, Qwen, ChatGLM, etc.).

Sources: [paddlenlp/experimental/transformers/llama/modeling.py:121-380](), [paddlenlp/experimental/transformers/qwen2/modeling.py:90-266](), [paddlenlp/experimental/transformers/chatglm/modeling.py:44-116]() 

## Serving Architecture

PaddleNLP provides multiple options for deploying models as services:

```mermaid
graph TD
    subgraph "Model Deployment"
        DynamicDeployment["Dynamic Graph Deployment"]
        StaticDeployment["Static Graph Deployment<br/>(export_model.py)"]
    end
    
    subgraph "Serving Methods"
        FlaskServer["Flask Server<br/>(flask_server.py)"]
        GradioUI["Gradio UI Interface"]
        TritonServer["Triton-based Server"]
    end
    
    subgraph "Client Interfaces"
        RESTAPI["REST API"]
        GRPCAPI["gRPC API"]
        OpenAIAPI["OpenAI Compatible API"]
        WebUI["Web UI"]
    end
    
    DynamicDeployment --> FlaskServer
    StaticDeployment --> FlaskServer
    StaticDeployment --> TritonServer
    
    FlaskServer --> GradioUI
    FlaskServer --> RESTAPI
    FlaskServer --> OpenAIAPI
    
    TritonServer --> RESTAPI
    TritonServer --> GRPCAPI
    
    GradioUI --> WebUI
```

Sources: [llm/README.md:366-489](), [llm/server/docs/deploy_usage_tutorial.md:1-121]()

### Flask & Gradio UI Serving

The Flask & Gradio UI serving option provides a lightweight, easy-to-use deployment solution:

1. `flask_server.py`: Handles API requests and model inference
2. Gradio UI: Provides a web interface for interactive use
3. OpenAI-compatible API: Follows OpenAI's API structure for easy integration

Key features:
- Simple setup and configuration
- Suitable for development and small-scale deployment
- Interactive UI for demonstration and testing

Example deployment command:
```bash
python llm/predict/flask_server.py \
    --model_name_or_path Qwen/Qwen2.5-0.5B-Instruct \
    --port 8010 \
    --flask_port 8011 \
    --dtype float16
```

Sources: [llm/README.md:393-457]()

### Triton-based Serving

For production deployment, PaddleNLP provides a Triton-based serving solution:

Key features:
- High throughput and low latency
- Dynamic batching for efficient processing
- Streaming output capability
- Support for both HTTP and gRPC protocols
- Monitoring and metrics

Deployment workflow:
1. Export model using `export_model.py`
2. Configure server parameters
3. Start server with appropriate settings
4. Access via HTTP/gRPC API

Example deployment command:
```bash
# Export model first
python llm/predict/export_model.py \
    --model_name_or_path Qwen/Qwen2.5-0.5B-Instruct \
    --inference_model \
    --output_path ./inference \
    --dtype float16

# Deploy with Triton
export MODEL_PATH=${MODEL_PATH:-$PWD}
export model_name=${model_name:-"deepseek-ai/DeepSeek-R1-Distill-Llama-8B/weight_only_int8"}
docker run -i --rm  --gpus all --shm-size 32G --network=host --privileged --cap-add=SYS_PTRACE \
-v $MODEL_PATH:/models -e "model_name=${model_name}" \
-dit ccr-2vdh3abv-pub.cnc.bj.baidubce.com/paddlepaddle/paddlenlp:llm-serving-cuda124-cudnn9-v2.3 /bin/bash \
-c -ex 'start_server $model_name && tail -f /dev/null'
```

Sources: [llm/server/docs/deploy_usage_tutorial.md:42-121](), [llm/predict/export_model.py:1-102]()

## Performance Considerations

### Model Optimization Impact

The following optimizations can significantly improve inference performance:

| Optimization Technique | Performance Impact | Memory Impact | Use Case |
|------------------------|-------------------|---------------|----------|
| Weight-Only INT8 | 1.5-2x speedup | ~50% reduction | General deployment |
| Weight-Only INT4 | 2-3x speedup | ~75% reduction | Memory-constrained environments |
| A8W8 Quantization | 2-3x speedup | ~60% reduction | High-performance deployment |
| FP8 Quantization | 1.5-2x speedup | ~50% reduction | Accuracy-sensitive deployment |
| Flash Attention | 1.2-1.5x speedup | ~30% reduction | Long sequence generation |
| Block Attention | 1.3-1.8x speedup | ~40% reduction | Memory-efficient generation |
| Speculative Decoding | 2-4x speedup | Increased usage | Latency-sensitive applications |

Sources: [llm/README.md:319-334](), [llm/docs/predict/inference.md:15-22]()

### Serving Configuration

For optimal performance with Triton-based serving, consider these parameters:

| Parameter | Description | Recommendation |
|-----------|-------------|----------------|
| `BATCH_SIZE` | Maximum concurrent requests | Based on GPU memory, typically 32-128 |
| `BLOCK_BS` | KV cache block batch size | Set to 5-10 for A100, lower for less memory |
| `BLOCK_RATIO` | Block allocation ratio | 0.75 for balanced, lower for long outputs |
| `MP_NUM` | Model parallel degree | Number of GPUs for model parallelism |
| `DISABLE_STREAMING` | Disable token streaming | Enable (1) for throughput, disable (0) for latency |

Sources: [llm/server/docs/deploy_usage_tutorial.md:167-189](), [llm/server/docs/deploy_usage_tutorial.md:423-441]()

## End-to-End Workflow Examples

### Dynamic Graph Inference Example

```python
from llm.predict.predictor import PredictorArgument, DygraphPredictor
from paddlenlp.transformers import AutoTokenizer, AutoModelForCausalLM

# 1. Configure the predictor
args = PredictorArgument(
    model_name_or_path="Qwen/Qwen2.5-0.5B-Instruct",
    dtype="float16",
    max_length=100,
    top_p=0.7,
    temperature=0.95
)

# 2. Load tokenizer and model
tokenizer = AutoTokenizer.from_pretrained(args.model_name_or_path)
model = AutoModelForCausalLM.from_pretrained(
    args.model_name_or_path, 
    dtype=args.dtype
)

# 3. Create predictor and run inference
predictor = DygraphPredictor(args, tokenizer, model)
outputs = predictor.predict("Hello, how are you?")
print(outputs)
```

Sources: [llm/predict/predictor.py:227-385]()

### Static Graph Deployment Example

```bash
# 1. Export the model to static graph
python llm/predict/export_model.py \
    --model_name_or_path Qwen/Qwen2.5-0.5B-Instruct \
    --inference_model \
    --output_path ./inference \
    --dtype float16

# 2. Run static graph inference
python llm/predict/predictor.py \
    --model_name_or_path ./inference \
    --inference_model \
    --dtype float16 \
    --mode static
```

Sources: [llm/predict/export_model.py:1-102](), [llm/README.md:374-390]()

### Triton Serving Example

```bash
# 1. Start the server
export MODEL_DIR=${MODEL_DIR:-"/models"}
export MP_NUM=1
export CUDA_VISIBLE_DEVICES=0
export BATCH_SIZE=32
export BLOCK_BS=5
export SERVICE_HTTP_PORT=9965
start_server

# 2. Make a request
curl 127.0.0.1:9965/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"text": "Hello, how are you?"}'
```

Sources: [llm/server/docs/deploy_usage_tutorial.md:206-230](), [llm/server/docs/deploy_usage_tutorial.md:258-294]()

## Conclusion

PaddleNLP's Inference and Serving system provides a comprehensive framework for deploying language models. By leveraging optimizations like quantization, fused operators, and efficient attention mechanisms, users can achieve significant performance improvements. The system supports both lightweight development deployments with Flask and Gradio UI, as well as high-performance production deployments with Triton-based serving.

For model-specific deployment guides, refer to:
- [LLaMA Inference Guide](#)
- [Qwen Inference Guide](#)
- [DeepSeek Inference Guide](#)
- [Mixtral Inference Guide](#)

Sources: [llm/docs/predict/inference.md:1-40](), [llm/server/docs/static_models.md:1-159]()

---

