<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/EasyR1 · page 9 Monitoring and Logging · fetched 2026-11-13 -->

# Monitoring and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/qwen3_4b_math_grpo.sh](examples/qwen3_4b_math_grpo.sh)
- [verl/models/monkey_patch.py](verl/models/monkey_patch.py)
- [verl/utils/flops_counter.py](verl/utils/flops_counter.py)
- [verl/utils/logger/gen_logger.py](verl/utils/logger/gen_logger.py)
- [verl/utils/logger/logger.py](verl/utils/logger/logger.py)

</details>



EasyR1 provides a comprehensive monitoring and logging infrastructure for tracking experiment progress, debugging training runs, and analyzing model performance. The system is built around a unified `Tracker` interface that supports multiple logging backends, along with a `FlopsCounter` for computing model training efficiency metrics such as Model FLOPs Utilization (MFU).

The logging system integrates seamlessly with the distributed training pipeline, automatically aggregating metrics from Ray workers and providing both training metrics and generated sample outputs during validation.

## PyTorch Functional Utilities

The `torch_functional` module provides essential tensor operations and PyTorch-specific utilities used throughout the training pipeline.

### Core Tensor Operations

```mermaid
graph TB
    subgraph "Probability Computation"
        LogProbs["log_probs_from_logits()"]
        FlashAttn["log_probs_from_logits_flash_attn()"]
        CrossEntropy["F.cross_entropy()"]
    end
    
    subgraph "Masked Operations"
        MaskedMean["masked_mean()"]
        MaskedVar["masked_var()"]
        MaskedWhiten["masked_whiten()"]
    end
    
    subgraph "Response Processing"
        ResponseMask["get_response_mask()"]
        EosHandling["EOS Token Processing"]
    end
    
    subgraph "Padding Operations"
        Pad2D["pad_2d_list_to_length()"]
        PadSeq["pad_sequence_to_length()"]
        PostProcess["postprocess_data()"]
    end
    
    LogProbs --> FlashAttn
    LogProbs --> CrossEntropy
    
    MaskedMean --> MaskedVar
    MaskedVar --> MaskedWhiten
    
    ResponseMask --> EosHandling
    
    Pad2D --> PostProcess
    PadSeq --> PostProcess
```

**Log Probability Computation**

The framework provides optimized log probability computation with automatic fallback between Flash Attention and standard PyTorch implementations:

- `log_probs_from_logits()` - Main interface that automatically selects between Flash Attention and PyTorch implementations based on availability
- `log_probs_from_logits_flash_attn()` - Optimized implementation using Flash Attention's cross-entropy kernel with `inplace_backward=True`
- Automatic upcast to FP32 for numerical stability when Flash Attention is unavailable

**Masked Tensor Operations**

Statistical operations on masked tensors are critical for handling variable-length sequences:

- `masked_mean()` - Computes mean while ignoring masked positions, with configurable epsilon for numerical stability
- `masked_var()` - Computes variance with optional Bessel correction for unbiased estimation
- `masked_whiten()` - Standardizes values using masked statistics for normalization

**Response Processing**

The `get_response_mask()` function creates masks for generated responses, setting positions to 0 after the first EOS token. This handles both single EOS token IDs and lists of multiple EOS tokens.

Sources: [verl/utils/torch_functional.py:48-122]()

### Optimization and Scheduling

```mermaid
graph TB
    subgraph "Learning Rate Scheduling"
        ConstantSchedule["get_constant_schedule_with_warmup()"]
        LambdaLR["torch.optim.lr_scheduler.LambdaLR"]
        WarmupLogic["Warmup Lambda Function"]
    end
    
    subgraph "AnyPrecisionAdamW Optimizer"
        APAdamW["AnyPrecisionAdamW"]
        KahanSum["Kahan Summation Buffer"]
        MomentumState["exp_avg (momentum_dtype)"]
        VarianceState["exp_avg_sq (variance_dtype)"]
        CompensationBuffer["compensation (compensation_buffer_dtype)"]
    end
    
    subgraph "Precision Control"
        PrecisionType["PrecisionType.to_dtype()"]
        MixedPrecision["Mixed Precision Training"]
    end
    
    ConstantSchedule --> LambdaLR
    ConstantSchedule --> WarmupLogic
    
    APAdamW --> KahanSum
    APAdamW --> MomentumState
    APAdamW --> VarianceState
    APAdamW --> CompensationBuffer
    
    APAdamW --> PrecisionType
    PrecisionType --> MixedPrecision
```

**Learning Rate Scheduling**

The `get_constant_schedule_with_warmup()` function creates a learning rate scheduler with linear warmup followed by constant learning rate, commonly used in language model fine-tuning.

**AnyPrecisionAdamW Optimizer**

A flexible precision AdamW optimizer implementation that allows independent control over the data types of different optimizer states:

- `momentum_dtype` - Controls precision of momentum buffers (default: bfloat16)
- `variance_dtype` - Controls precision of variance buffers (default: bfloat16)  
- `compensation_buffer_dtype` - Controls precision of Kahan summation buffers (default: bfloat16)
- `use_kahan_summation` - Enables high-precision weight updates through Kahan summation to offset precision reduction

This optimizer enables full BFloat16 training while maintaining numerical stability through high-precision weight updates.

Sources: [verl/utils/torch_functional.py:190-341]()

### Data Processing Pipeline

```mermaid
graph LR
    subgraph "Input Processing"
        RawInputs["Raw Input Lists"]
        Pad2DList["pad_2d_list_to_length()"]
        TensorOutput["Padded Tensors"]
    end
    
    subgraph "Sequence Processing"
        InputSeq["Input Sequences"]
        PadSeq["pad_sequence_to_length()"]
        PostProcess["postprocess_data()"]
        FinalSeq["Final Sequences"]
    end
    
    subgraph "Configuration"
        MaxLength["max_length"]
        PadTokenId["pad_token_id"]
        LeftPad["left_pad"]
        Truncation["truncation: left|right|error"]
    end
    
    RawInputs --> Pad2DList
    Pad2DList --> TensorOutput
    
    InputSeq --> PadSeq
    PadSeq --> PostProcess
    PostProcess --> FinalSeq
    
    MaxLength --> PostProcess
    PadTokenId --> PostProcess
    LeftPad --> PostProcess
    Truncation --> PostProcess
```

The data processing utilities handle sequence padding, truncation, and tensor formatting:

- `pad_2d_list_to_length()` - Converts variable-length lists to fixed-size tensors
- `pad_sequence_to_length()` - Pads tensors to specified length with configurable left/right padding
- `postprocess_data()` - Comprehensive preprocessing that handles `input_ids`, `attention_mask`, and `position_ids` with truncation strategies

Sources: [verl/utils/torch_functional.py:125-188]()

## Python Functional Utilities

The `py_functional` module provides general Python utilities for package management, data structure operations, and development tools.

```mermaid
graph TB
    subgraph "Package Management"
        IsAvailable["is_package_available()"]
        GetVersion["get_package_version()"]
        TransformersCheck["is_transformers_version_greater_than()"]
        LRUCache["@lru_cache decorator"]
    end
    
    subgraph "Dictionary Operations"
        UnionDict["union_two_dict()"]
        AppendDict["append_to_dict()"]
        FlattenDict["flatten_dict()"]
        UnflattenDict["unflatten_dict()"]
    end
    
    subgraph "YAML Processing"
        FloatRepr["float_representer()"]
        SciNotation["is_sci_notation()"]
        ConvertStr["convert_dict_to_str()"]
        YAMLDump["yaml.dump()"]
    end
    
    subgraph "Development Tools"
        TimerContext["timer() context manager"]
        CodeTiming["codetiming.Timer"]
    end
    
    IsAvailable --> LRUCache
    GetVersion --> TransformersCheck
    
    FlattenDict --> UnflattenDict
    UnionDict --> AppendDict
    
    FloatRepr --> SciNotation
    ConvertStr --> YAMLDump
    
    TimerContext --> CodeTiming
```

**Package Management**

Runtime package detection and version checking utilities:

- `is_package_available()` - Cached check for package installation using `importlib.util.find_spec()`
- `get_package_version()` - Retrieves package version using `importlib.metadata.version()` with fallback to "0.0.0"
- `is_transformers_version_greater_than()` - Specific version check for Transformers library compatibility

**Dictionary Operations**

Utilities for nested dictionary manipulation commonly needed in configuration management:

- `union_two_dict()` - Merges dictionaries with conflict detection
- `append_to_dict()` - Appends values to dictionary of lists
- `flatten_dict()` - Converts nested dictionaries to flat structure with separator-delimited keys
- `unflatten_dict()` - Reconstructs nested structure from flattened dictionary

**YAML Processing**

Custom YAML formatting for configuration serialization:

- `float_representer()` - Custom float formatting for YAML output with scientific notation handling
- `is_sci_notation()` - Regex-based detection of scientific notation format
- Automatic registration of custom representers for `float`, `np.float32`, and `np.float64`

Sources: [verl/utils/py_functional.py:32-128]()

## Tokenization Utilities

The tokenization utilities provide standardized interfaces for creating HuggingFace tokenizers and processors with model-specific optimizations.

```mermaid
graph TB
    subgraph "Tokenizer Creation"
        GetTokenizer["get_tokenizer()"]
        AutoTokenizer["AutoTokenizer.from_pretrained()"]
        ChatTemplate["override_chat_template"]
    end
    
    subgraph "Processor Creation"
        GetProcessor["get_processor()"]
        AutoProcessor["AutoProcessor.from_pretrained()"]
        ProcessorCheck["Processor class validation"]
    end
    
    subgraph "Model-Specific Handling"
        GemmaHandling["Gemma EOS token fix"]
        PadTokenFix["Pad token initialization"]
        EOSTokenOverride["EOS token override"]
    end
    
    subgraph "Token Configuration"
        BOSToken["bos_token"]
        EOSToken["eos_token"]
        PadToken["pad_token"]
        TokenIds["token_id mappings"]
    end
    
    GetTokenizer --> AutoTokenizer
    GetTokenizer --> ChatTemplate
    GetTokenizer --> GemmaHandling
    GetTokenizer --> PadTokenFix
    
    GetProcessor --> AutoProcessor
    GetProcessor --> ProcessorCheck
    
    GemmaHandling --> EOSTokenOverride
    PadTokenFix --> EOSToken
    
    GemmaHandling --> BOSToken
    GemmaHandling --> EOSToken
    PadTokenFix --> PadToken
    EOSTokenOverride --> TokenIds
```

**Tokenizer Management**

The `get_tokenizer()` function provides a standardized interface with automatic model-specific optimizations:

- **Gemma Model Handling**: Automatically detects Gemma models (via `bos_token == "<bos>"` and `eos_token == "<eos>"`) and sets `eos_token` to `"<end_of_turn>"` to resolve EOS token ambiguity that can worsen RL performance
- **Pad Token Initialization**: Automatically sets `pad_token` to `eos_token` when `pad_token_id` is None
- **Chat Template Override**: Supports custom chat template injection via `override_chat_template` parameter

**Processor Management**

The `get_processor()` function handles multimodal processors with validation:

- Creates processors using `AutoProcessor.from_pretrained()`
- Validates that returned objects are actual processors (contain "Processor" in class name)
- Returns None for tokenizer-only objects to avoid loading conflicts
- Supports chat template overrides for multimodal conversations

Sources: [verl/utils/tokenizer.py:21-52]()

## Integration with Training Pipeline

```mermaid
graph TB
    subgraph "Training Components"
        PPOActor["DataParallelPPOActor"]
        PPOCritic["DataParallelPPOCritic"]
        vLLMRollout["vLLMRollout"]
        RewardManager["RewardManager"]
    end
    
    subgraph "PyTorch Utilities"
        LogProbs["log_probs_from_logits()"]
        MaskedOps["masked_*() functions"]
        ResponseMask["get_response_mask()"]
        PaddingOps["padding utilities"]
        APAdamW["AnyPrecisionAdamW"]
    end
    
    subgraph "Python Utilities"
        ConfigOps["dictionary operations"]
        PackageCheck["package availability"]
        Timer["timing utilities"]
    end
    
    subgraph "Tokenization"
        Tokenizer["get_tokenizer()"]
        Processor["get_processor()"]
    end
    
    PPOActor --> LogProbs
    PPOActor --> APAdamW
    PPOCritic --> MaskedOps
    vLLMRollout --> ResponseMask
    vLLMRollout --> PaddingOps
    
    PPOActor --> Tokenizer
    vLLMRollout --> Processor
    
    RewardManager --> ConfigOps
    PPOActor --> Timer
    
    style LogProbs fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MaskedOps fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ConfigOps fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The utilities integrate with EasyR1's training pipeline at multiple levels:

**Model Training Integration**
- `log_probs_from_logits()` is used by `DataParallelPPOActor` for policy loss computation
- `AnyPrecisionAdamW` optimizer enables mixed-precision training across distributed workers
- Masked operations support variable-length sequence handling in critic value estimation

**Data Processing Integration**
- Padding utilities prepare batches for distributed training across workers
- Response masking ensures proper sequence termination in generated outputs
- Tokenization utilities standardize model loading across different architectures

**Configuration and Monitoring Integration**
- Dictionary operations support hierarchical configuration management in `PPOConfig`
- Package version checking ensures compatibility across distributed environments
- Timing utilities provide performance monitoring for training components

Sources: [verl/utils/torch_functional.py:1-341](), [verl/utils/py_functional.py:1-128](), [verl/utils/tokenizer.py:1-52]()

---

