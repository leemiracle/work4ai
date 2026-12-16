<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/SwissArmyTransformer · page 5 Model Implementations · fetched 2026-11-19 -->

# Model Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/chatglm/chat_sat.py](examples/chatglm/chat_sat.py)
- [examples/gpt2/README.md](examples/gpt2/README.md)
- [examples/gpt2/inference_gpt2.py](examples/gpt2/inference_gpt2.py)
- [examples/gpt2/transform_param.py](examples/gpt2/transform_param.py)
- [examples/llama/README.md](examples/llama/README.md)
- [examples/llama/chat_sat.py](examples/llama/chat_sat.py)
- [examples/llama/transform_param.py](examples/llama/transform_param.py)
- [sat/model/official/chatglm_model.py](sat/model/official/chatglm_model.py)
- [sat/model/official/gpt2_model.py](sat/model/official/gpt2_model.py)
- [sat/model/official/llama_model.py](sat/model/official/llama_model.py)

</details>



This page documents the various model architectures implemented in the SwissArmyTransformer (SAT) framework. It focuses on how specific model families are implemented using the base architecture and mixin system described in the [Core Architecture](#2) section.

## Model Implementation Pattern

SAT implements different model architectures by extending the `BaseModel` class and applying model-specific mixins. This pattern allows for flexible implementation of various model families while reusing common transformer components.

```mermaid
graph TD
    subgraph "Base Architecture"
        BaseModel["BaseModel"]
        BaseMixin["BaseMixin"]
    end
    
    subgraph "Model Implementations"
        LLaMAModel["LLaMAModel"] --> BaseModel
        ChatGLMModel["ChatGLMModel"] --> BaseModel
        GPT2Model["GPT2Model"] --> BaseModel
        VisionModels["Vision Models"] --> BaseModel
        OtherModels["Other Models"] --> BaseModel
    end
    
    subgraph "Model-Specific Mixins"
        RotaryMixin["RotaryMixin"] --> BaseMixin
        LMMixin["LMMixin"] --> BaseMixin
        LLaMAMlpMixin["LLaMAMlpMixin"] --> BaseMixin
        ChatGLMFinalMixin["ChatGLMFinalMixin"] --> BaseMixin
        ChatGLMAttnMixin["ChatGLMAttnMixin"] --> BaseMixin
        ChatGLMLayerMixin["ChatGLMLayerMixin"] --> BaseMixin
        GPT2FinalMixin["GPT2FinalMixin"] --> BaseMixin
    end
    
    LLaMAModel --> RotaryMixin
    LLaMAModel --> LMMixin
    LLaMAModel --> LLaMAMlpMixin
    
    ChatGLMModel --> ChatGLMFinalMixin
    ChatGLMModel --> ChatGLMAttnMixin
    ChatGLMModel --> ChatGLMLayerMixin
    
    GPT2Model --> GPT2FinalMixin
```

Sources: 
- [sat/model/official/llama_model.py:91-113]()
- [sat/model/official/chatglm_model.py:165-178]()
- [sat/model/official/gpt2_model.py:19-24]()

## LLaMA Models

The LLaMA model implementation in SAT follows the architecture of Meta's LLaMA large language models (v1 and v2).

### Architecture Components

LLaMAModel extends BaseModel with the following key components:

1. **RotaryMixin**: Implements rotary position embeddings for attention
2. **LMMixin**: Adds a language modeling head via ColumnParallelLinear
3. **LLaMAMlpMixin**: Implements the gated MLP architecture in LLaMA

```mermaid
flowchart TD
    subgraph "LLaMAModel Initialization"
        init["LLaMAModel.__init__"]
        baseInit["BaseModel.__init__"]
        addRotary["add_mixin('rotary', RotaryMixin)"]
        addLM["add_mixin('lm', LMMixin)"]
        addMLP["add_mixin('mlp', LLaMAMlpMixin)"]
        
        init --> baseInit
        init --> addRotary
        init --> addLM
        init --> addMLP
    end
    
    subgraph "RotaryMixin"
        rotaryEmb["FastRotaryEmbedding"]
        attForward["attention_forward"]
        
        rotaryEmb --> attForward
    end
    
    subgraph "LMMixin"
        lmHead["lm_head (ColumnParallelLinear)"]
        finalForward["final_forward"]
        
        lmHead --> finalForward
    end
    
    subgraph "LLaMAMlpMixin"
        gateProj["gate_proj (ColumnParallelLinear)"]
        mlpForward["mlp_forward"]
        
        gateProj --> mlpForward
    end
    
    init --> rotaryEmb
    init --> lmHead
    init --> gateProj
```

Sources:
- [sat/model/official/llama_model.py:12-45]() (RotaryMixin)
- [sat/model/official/llama_model.py:47-68]() (LLaMAMlpMixin)
- [sat/model/official/llama_model.py:70-87]() (LMMixin)
- [sat/model/official/llama_model.py:91-113]() (LLaMAModel)

### Key Features

1. **RMSNorm Layer Normalization**: Uses RMSNorm instead of traditional LayerNorm
2. **SiLU Activation Function**: Uses SiLU (Sigmoid Linear Unit) as the activation function
3. **Rotary Position Embeddings**: Implements rotary position embeddings for better handling of positional information
4. **Gated MLP**: Implements the gated MLP architecture used in LLaMA

### LLaMA Loading Example

The SAT framework provides utilities for loading LLaMA models from HuggingFace-compatible formats:

```python
model, model_args = AutoModel.from_pretrained('llama-7b', args=argparse.Namespace(
    fp16=True,
    skip_init=True,
    use_gpu_initialization=True,
))
```

Sources:
- [examples/llama/chat_sat.py:43-47]()
- [examples/llama/transform_param.py:1-104]() (parameter transformation utilities)

## ChatGLM Models

The ChatGLM implementation in SAT supports the series of bilingual (Chinese-English) chat models developed by THUDM.

### Architecture Components

ChatGLMModel extends BaseModel with the following key components:

1. **ChatGLMFinalMixin**: Adds a language modeling head
2. **ChatGLMAttnMixin**: Implements attention with rotary embeddings
3. **ChatGLMLayerMixin**: Implements layer-specific behavior

```mermaid
flowchart TD
    subgraph "ChatGLMModel Initialization"
        init["ChatGLMModel.__init__"]
        baseInit["BaseModel.__init__"]
        addFinal["add_mixin('chatglm-final', ChatGLMFinalMixin)"]
        addAttn["add_mixin('chatglm-attn', ChatGLMAttnMixin)"]
        addLayer["add_mixin('chatglm-layer', ChatGLMLayerMixin)"]
        
        init --> baseInit
        init --> addFinal
        init --> addAttn
        init --> addLayer
    end
    
    subgraph "ChatGLMAttnMixin"
        rotaryEmb["RotaryEmbedding"]
        attForward["attention_forward"]
        applyRotary["apply_rotary_pos_emb_index"]
        
        rotaryEmb --> attForward
        attForward --> applyRotary
    end
    
    subgraph "ChatGLMFinalMixin"
        lmHead["lm_head (ColumnParallelLinear)"]
        finalForward["final_forward"]
        
        lmHead --> finalForward
    end
    
    subgraph "ChatGLMLayerMixin"
        layerForward["layer_forward"]
        inputLayerNorm["input_layernorm"]
        attentionBlock["attention"]
        postAttentionLayerNorm["post_attention_layernorm"]
        mlpBlock["mlp"]
        
        layerForward --> inputLayerNorm
        layerForward --> attentionBlock
        layerForward --> postAttentionLayerNorm
        layerForward --> mlpBlock
    end
    
    init --> rotaryEmb
    init --> lmHead
    init --> layerForward
```

Sources:
- [sat/model/official/chatglm_model.py:22-39]() (ChatGLMFinalMixin)
- [sat/model/official/chatglm_model.py:41-106]() (ChatGLMAttnMixin)
- [sat/model/official/chatglm_model.py:108-163]() (ChatGLMLayerMixin)
- [sat/model/official/chatglm_model.py:165-178]() (ChatGLMModel)

### Key Features

1. **Custom Attention Mechanism**: Implements specialized attention with rotary position embeddings
2. **Two-dimensional Position IDs**: Uses 2D position IDs for better handling of context and response positions
3. **Specialized Masking Logic**: Implements custom masking for dialog generation
4. **GELU Activation**: Uses the GELU activation function

### ChatGLM Usage Example

```python
# Load and initialize ChatGLM model
model, model_args = AutoModel.from_pretrained('chatglm-6b', args=argparse.Namespace(
    fp16=True,
    skip_init=True,
    use_gpu_initialization=True,
))
model = model.eval()
model.add_mixin('auto-regressive', CachedAutoregressiveMixin())

# Load tokenizer
tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm-6b", trust_remote_code=True)
```

Sources:
- [examples/chatglm/chat_sat.py:133-141]()

## GPT-2 Model

SAT also implements the GPT-2 architecture, which is a widely used causal language model.

### Architecture Components

GPT2Model extends BaseModel with:

1. **GPT2FinalMixin**: Adds a language modeling head
2. **Standard Position Embeddings**: Uses the base position embeddings from BaseModel

```mermaid
flowchart TD
    subgraph "GPT2Model Initialization"
        init["GPT2Model.__init__"]
        baseInit["BaseModel.__init__"]
        addFinal["add_mixin('gpt2-final', GPT2FinalMixin)"]
        
        init --> baseInit
        init --> addFinal
    end
    
    subgraph "GPT2FinalMixin"
        lmHead["lm_head (Linear)"]
        finalForward["final_forward"]
        
        lmHead --> finalForward
    end
    
    subgraph "BaseModel Components"
        wordEmb["word_embeddings"]
        posEmb["position_embeddings"]
        attention["attention"]
        mlp["mlp"]
        
        wordEmb --> attention
        posEmb --> attention
        attention --> mlp
    end
    
    init --> lmHead
    baseInit --> wordEmb
    baseInit --> posEmb
    baseInit --> attention
    baseInit --> mlp
```

Sources:
- [sat/model/official/gpt2_model.py:11-17]() (GPT2FinalMixin)
- [sat/model/official/gpt2_model.py:19-24]() (GPT2Model)

### Key Features

1. **Standard Self-attention**: Uses standard self-attention mechanism
2. **GELU New Activation**: Uses the "new" GELU activation function
3. **Simple Architecture**: Simpler than newer models like LLaMA and ChatGLM

## Model Parameter Transformation

SAT provides utilities for transforming model parameters from other frameworks (like HuggingFace Transformers) to the SAT format.

```mermaid
flowchart LR
    subgraph "Parameter Transformation Process"
        huggingModel["HuggingFace Model"]
        swissModel["SAT Model"]
        transformFunc["transform_weight()"]
        copyFunc["copy_layer_param()"]
        
        huggingModel -->|"weights"| transformFunc
        transformFunc -->|"transformed weights"| swissModel
        transformFunc -->|"calls"| copyFunc
        copyFunc -->|"copy weights layer by layer"| swissModel
    end
    
    subgraph "Model Components"
        wordEmb["word_embeddings"]
        posEmb["position_embeddings"]
        attention["attention.query_key_value"]
        dense["attention.dense"]
        mlp["mlp layers"]
        lmHead["lm_head"]
        
        wordEmb --> attention
        posEmb --> attention
        attention --> dense
        dense --> mlp
        mlp --> lmHead
    end
    
    transformFunc --> wordEmb
    transformFunc --> posEmb
    transformFunc --> attention
    transformFunc --> dense
    transformFunc --> mlp
    transformFunc --> lmHead
```

The transformation process typically involves:

1. Creating an appropriately configured SAT model
2. Creating a HuggingFace model of the same architecture
3. Copying weights from the HuggingFace model to the SAT model, with appropriate reshaping
4. Validating the transformation by comparing outputs

### Example transformation utilities

For LLaMA:
```python
def copy_transformer_layer(src, dst):
    new_weight = torch.cat([src.self_attn.q_proj.weight.data, src.self_attn.k_proj.weight.data, src.self_attn.v_proj.weight.data], 0)
    dst.attention.query_key_value.weight.data = new_weight
    copy_layer_param(src.self_attn.o_proj, dst.attention.dense)
    copy_layer_param(src.mlp.up_proj, dst.mlp.dense_h_to_4h)
    copy_layer_param(src.mlp.gate_proj, dst.mlp.dense_h_to_4h_gate)
    copy_layer_param(src.mlp.down_proj, dst.mlp.dense_4h_to_h)
    copy_layer_param(src.input_layernorm, dst.input_layernorm)
    copy_layer_param(src.post_attention_layernorm, dst.post_attention_layernorm)
```

For GPT-2:
```python
def copy_transformer_layer_wo_ln(src, dst):
    new_weight = src.attn.c_attn.weight.data.transpose(0, 1)
    dst.attention.query_key_value.weight.data = new_weight
    new_bias = src.attn.c_attn.bias.data
    dst.attention.query_key_value.bias.data = new_bias
    copy_linear_to_conv1d(src.attn.c_proj, dst.attention.dense)
    copy_linear_to_conv1d(src.mlp.c_fc, dst.mlp.dense_h_to_4h)
    copy_linear_to_conv1d(src.mlp.c_proj, dst.mlp.dense_4h_to_h)
```

Sources:
- [examples/llama/transform_param.py:54-85]() (LLaMA parameter transformation)
- [examples/gpt2/transform_param.py:61-110]() (GPT-2 parameter transformation)

## Model Usage Patterns

All model implementations in SAT follow a common usage pattern for inference and generation:

1. **Load the model**: Use `AutoModel.from_pretrained()` to load a model
2. **Add mixins if needed**: Add mixins like `CachedAutoregressiveMixin` for efficient generation
3. **Prepare inputs**: Tokenize input text and prepare position IDs and attention masks
4. **Run inference**: Pass the prepared inputs to the model
5. **Post-process outputs**: Decode the model outputs if needed

### Summary of Supported Model Architectures

| Model Family | Description | Key Features |
|--------------|-------------|--------------|
| LLaMA | Meta's LLaMA v1/v2 models | Rotary position embeddings, SiLU activation, RMSNorm |
| ChatGLM | Bilingual chat models | 2D position IDs, specialized masking, rotary embeddings |
| GPT-2 | Standard causal language model | Simple architecture, GELU activation |
| Vision Models | Vision Transformer models | Vision-specific architectures |
| Other Text Models | BERT, RoBERTa, T5, etc. | Various encoder and encoder-decoder architectures |

Sources:
- [examples/llama/chat_sat.py:8-55]() (LLaMA usage example)
- [examples/chatglm/chat_sat.py:70-120]() (ChatGLM usage example)
- [examples/gpt2/inference_gpt2.py:6-30]() (GPT-2 usage example)

---

