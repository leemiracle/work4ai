<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/EasyEdit · page 6 Model Architecture Support · fetched 2026-11-19 -->

# Model Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.DS_Store](.DS_Store)
- [.github/ISSUE_TEMPLATE/bug-report.yaml](.github/ISSUE_TEMPLATE/bug-report.yaml)
- [.github/ISSUE_TEMPLATE/config.yaml](.github/ISSUE_TEMPLATE/config.yaml)
- [.github/ISSUE_TEMPLATE/feature-report.yaml](.github/ISSUE_TEMPLATE/feature-report.yaml)
- [README.md](README.md)
- [easyeditor/models/ultraedit/ULTRAEDIT.py](easyeditor/models/ultraedit/ULTRAEDIT.py)
- [easyeditor/models/ultraedit/__init__.py](easyeditor/models/ultraedit/__init__.py)
- [easyeditor/models/ultraedit/ultraedit_main.py](easyeditor/models/ultraedit/ultraedit_main.py)
- [figs/FrameWork.png](figs/FrameWork.png)
- [figs/Illustration.png](figs/Illustration.png)
- [figs/logo.png](figs/logo.png)
- [hparams/Steer/caa_hparams/apply_caa.yaml](hparams/Steer/caa_hparams/apply_caa.yaml)
- [hparams/Steer/caa_hparams/generate_caa.yaml](hparams/Steer/caa_hparams/generate_caa.yaml)
- [hparams/Steer/lm_steer_hparams/apply_lm_steer.yaml](hparams/Steer/lm_steer_hparams/apply_lm_steer.yaml)
- [hparams/Steer/merge_hparams/apply_merge_vector.yaml](hparams/Steer/merge_hparams/apply_merge_vector.yaml)
- [hparams/Steer/sae_feature_hparams/apply_sae_feature.yaml](hparams/Steer/sae_feature_hparams/apply_sae_feature.yaml)
- [hparams/Steer/sae_feature_hparams/generate_sae_feature.yaml](hparams/Steer/sae_feature_hparams/generate_sae_feature.yaml)
- [hparams/Steer/sta_hparams/apply_sta.yaml](hparams/Steer/sta_hparams/apply_sta.yaml)
- [hparams/Steer/vector_prompt_hparams/apply_vector_prompt.yaml](hparams/Steer/vector_prompt_hparams/apply_vector_prompt.yaml)
- [steer/models/model_wrapper.py](steer/models/model_wrapper.py)
- [steer/utils/hparams.py](steer/utils/hparams.py)
- [steer/vector_appliers/vector_applier.py](steer/vector_appliers/vector_applier.py)

</details>



This document provides a comprehensive overview of model compatibility within the EasyEdit framework. It details which models are supported by different editing methods, how model loading and tokenization are handled, and provides guidance for adding support for new models.

For information about hyperparameter configuration for specific models, see [Hyperparameter Configuration](#6.2).

## Supported Model Architectures

EasyEdit supports a wide range of language model architectures. The framework is designed to work with popular model families, adapting to their specific requirements and interfaces.

```mermaid
flowchart TD
    subgraph "EasyEdit Model Support"
        Models["Supported Models"]
        Models --> Encoder["Encoder-Decoder Models"]
        Models --> Decoder["Decoder-Only Models"]
        Models --> Multimodal["Multimodal Models"]
        
        Encoder --> T5["T5 Family"]
        
        Decoder --> OpenAIModels["OpenAI Models"]
        Decoder --> LlamaModels["Llama Family"]
        Decoder --> GPTModels["GPT Family"]
        Decoder --> ChineseModels["Chinese LLMs"]
        
        ChineseModels --> Baichuan["Baichuan"]
        ChineseModels --> ChatGLM["ChatGLM"]
        ChineseModels --> InternLM["InternLM"]
        ChineseModels --> Qwen["Qwen/Qwen2"]
        
        GPTModels --> GPT2["GPT-2"]
        GPTModels --> GPTJ["GPT-J"]
        GPTModels --> GPTNEO["GPT-NEO"]
        
        LlamaModels --> Llama["Llama/Llama2"]
        LlamaModels --> Llama3["Llama3"]
        LlamaModels --> Mistral["Mistral"]
        
        Multimodal --> MiniGPT4["MiniGPT-4"]
        Multimodal --> BLIP2["BLIP-2"]
        Multimodal --> LLaVA["LLaVA-OneVision"]
        Multimodal --> QwenVL["Qwen2-VL"]
    end
```

Sources: [README.md:289-311]()), [easyeditor/editors/editor.py:86-129]()

## Method-Model Compatibility Matrix

Not all editing methods are compatible with all model architectures. The following table shows the current compatibility status between editing methods and model families:

| **Method** | T5 | GPT series | LlaMA | Baichuan | ChatGLM | InternLM | Qwen | Mistral |
|:----------:|:--:|:----------:|:-----:|:--------:|:-------:|:--------:|:----:|:-------:|
| FT | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| AdaLoRA | | | ✅ | | ✅ | | | |
| SERAC | ✅ | ✅ | ✅ | | | | | |
| IKE | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| MEND | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| KN | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| ROME | | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| R-ROME | | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| MEMIT | | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| EMMET | | ✅ | ✅ | | | | | |
| GRACE | | ✅ | ✅ | | | | | |
| MELO | | ✅ | | | | | | |
| PMET | | ✅ | ✅ | | | | | |
| InstructEdit | | ✅ | ✅ | | | | | |
| DINM | | ✅ | ✅ | | | | | ✅ |
| WISE | | ✅ | ✅ | ✅ | | | ✅ | |
| Defer | | ✅ | ✅ | | | | | ✅ |
| AlphaEdit | | ✅ | ✅ | | | | | |

For multimodal models, the following methods are supported:

| **Method** | MiniGPT-4 | BLIP-2 | LLaVA-OneVision | Qwen2-VL |
|:----------:|:---------:|:------:|:---------------:|:--------:|
| MEND | ✅ | ✅ | | |
| SERAC | ✅ | ✅ | | |
| IKE | | | ✅ | ✅ |
| LoRA | | | ✅ | ✅ |
| GRACE | | | ✅ | ✅ |
| WISE | | | ✅ | ✅ |

Sources: [README.md:288-323]()), [easyeditor/editors/editor.py:86-129]()

## Model Loading Process

The EasyEdit framework handles different model architectures through a unified interface while accounting for model-specific requirements. The following diagram shows how the `BaseEditor` loads and processes different model types:

```mermaid
flowchart TD
    subgraph ModelInitialization["Model Initialization Process"]
        Init["Constructor Call"] --> ModelCheck["Check Model Type"]
        ModelCheck --> Device["Set Device & dtype"]
        
        Device --> ModelType{"Model Type?"}
        
        ModelType --> T5["T5 Models"]
        ModelType --> GPT["GPT Models"]
        ModelType --> Llama["LLaMA Models"]
        ModelType --> Baichuan["Baichuan Models"]
        ModelType --> ChatGLM["ChatGLM Models"]
        ModelType --> InternLM["InternLM Models"]
        ModelType --> Qwen["Qwen Models"]
        ModelType --> Mistral["Mistral Models"]
        
        T5 --> T5Load["T5ForConditionalGeneration.from_pretrained()"]
        GPT --> GPTLoad["AutoModelForCausalLM.from_pretrained()"]
        Llama --> LlamaLoad["AutoModelForCausalLM.from_pretrained()"]
        Baichuan --> BaichuanLoad["AutoModelForCausalLM.from_pretrained(trust_remote_code=True)"]
        ChatGLM --> ChatGLMLoad["AutoModel.from_pretrained(trust_remote_code=True)"]
        InternLM --> InternLMLoad["AutoModel.from_pretrained(trust_remote_code=True)"]
        Qwen --> QwenLoad["AutoModelForCausalLM.from_pretrained(trust_remote_code=True)"]
        Mistral --> MistralLoad["AutoModelForCausalLM.from_pretrained()"]
        
        T5Load --> TokenizerInit["Initialize Tokenizer"]
        GPTLoad --> TokenizerInit
        LlamaLoad --> TokenizerInit
        BaichuanLoad --> TokenizerInit
        ChatGLMLoad --> TokenizerInit
        InternLMLoad --> TokenizerInit
        QwenLoad --> TokenizerInit
        MistralLoad --> TokenizerInit
        
        TokenizerInit --> TokenizerType{"Tokenizer Type?"}
        
        TokenizerType --> AR["Auto-regressive Models\n(GPT, LLaMA, etc.)"]
        TokenizerType --> ED["Encoder-Decoder\n(T5)"]
        
        AR --> SetPadding["Set padding_side='left'"]
        ED --> EDTokenizer["Standard Tokenizer Setup"]
        
        SetPadding --> FinishInit["Complete Initialization"]
        EDTokenizer --> FinishInit
    end
```

Sources: [easyeditor/editors/editor.py:51-146]()

## Implementation Details

### Model Type Detection

EasyEdit determines which model type to load based on the model name string. The framework checks for specific substrings (e.g., "t5", "llama", "gpt", "baichuan") in the model name to identify the appropriate loading logic:

```mermaid
flowchart TD
    ModelName["Model Name"] --> CheckT5{"Contains 't5'?"}
    CheckT5 -->|Yes| LoadT5["Load as T5"]
    CheckT5 -->|No| CheckChatGLMAPI{"Contains 'chatglm-api'?"}
    
    CheckChatGLMAPI -->|Yes| ReturnNull["Return null model/tokenizer"]
    CheckChatGLMAPI -->|No| CheckGPT35{"Contains 'gpt-3.5'?"}
    
    CheckGPT35 -->|Yes| ReturnNull
    CheckGPT35 -->|No| CheckGPT{"Contains 'gpt'?"}
    
    CheckGPT -->|Yes| LoadGPT["Load as GPT"]
    CheckGPT -->|No| CheckLlama{"Contains 'llama'?"}
    
    CheckLlama -->|Yes| LoadLlama["Load as LLaMA"]
    CheckLlama -->|No| CheckBaichuan{"Contains 'baichuan'?"}
    
    CheckBaichuan -->|Yes| LoadBaichuan["Load as Baichuan"]
    CheckBaichuan -->|No| CheckChatGLM{"Contains 'chatglm'?"}
    
    CheckChatGLM -->|Yes| LoadChatGLM["Load as ChatGLM"]
    CheckChatGLM -->|No| CheckInternLM{"Contains 'internlm'?"}
    
    CheckInternLM -->|Yes| LoadInternLM["Load as InternLM"]
    CheckInternLM -->|No| CheckQwen2{"Contains 'qwen2'?"}
    
    CheckQwen2 -->|Yes| LoadQwen2["Load as Qwen2"]
    CheckQwen2 -->|No| CheckQwen{"Contains 'qwen'?"}
    
    CheckQwen -->|Yes| LoadQwen["Load as Qwen"]
    CheckQwen -->|No| CheckMistral{"Contains 'mistral'?"}
    
    CheckMistral -->|Yes| LoadMistral["Load as Mistral"]
    CheckMistral -->|No| RaiseError["Raise NotImplementedError"]
```

Sources: [easyeditor/editors/editor.py:86-129]()

### Tokenizer Configuration

After loading the model, EasyEdit configures the tokenizer based on the model type and editing method. A key aspect is setting the padding side correctly:

- For autoregressive models (GPT, LLaMA, etc.) used with most editing methods, the padding side is set to 'left'
- For ROME, MEMIT, EMMET, R-ROME, and AlphaEdit methods with LLaMA, Mistral, or Qwen models, the padding side is set to 'right'

This configuration ensures proper token processing during the editing and evaluation stages.

Sources: [easyeditor/editors/editor.py:130-136]()

### Method-Specific Configurations

Different editing methods require specific model configurations. For example:

1. **MEND**: Requires setting specific inner parameters based on the model architecture
2. **LoRA**: Needs to specify target modules for adapters
3. **ROME/MEMIT**: Require specific layer indices for knowledge editing

These configurations are defined in hyperparameter files in the `hparams/` directory.

Sources: [hparams/MEND/llama-7b.yaml:12-21](), [hparams/LoRA/llama-7b.yaml:17](), [hparams/R-ROME/chatglm4-9b.yaml:5-24]()

## Adding Support for New Models

To add support for a new model architecture to EasyEdit, you need to modify several components:

```mermaid
flowchart TD
    subgraph NewModelSupport["Adding Support for a New Model"]
        Start["Start"] --> ModifyEditor["Modify BaseEditor.__init__ in editor.py"]
        ModifyEditor --> CreateHparams["Create hyperparameter files in hparams/ directory"]
        CreateHparams --> TestEditing["Test editing methods with new model"]
        TestEditing --> UpdateDocs["Update documentation in README.md"]
        
        subgraph EditorModifications["Editor.py Modifications"]
            AddModelCond["Add condition to detect model name"]
            AddTokenizer["Add tokenizer loading logic"]
            HandleSpecialTokens["Handle special tokens (pad, eos, etc.)"]
            ConfigurePadding["Configure padding side"]
        end
        
        subgraph HyperparameterFiles["Required Hyperparameter Files"]
            CreateMethodFiles["Create files for each editing method:"]
            MethodFiles["- MEND/new-model.yaml
            - ROME/new-model.yaml
            - LoRA/new-model.yaml
            - etc."]
        end
        
        ModifyEditor --> EditorModifications
        CreateHparams --> HyperparameterFiles
    end
```

### Step-by-Step Process

1. **Modify the BaseEditor initialization**:
   - Add a new condition to detect your model by name
   - Specify how to load the model (usually with AutoModelForCausalLM or AutoModel)
   - Set up the tokenizer with appropriate special tokens

2. **Create hyperparameter files**:
   - For each editing method you want to support, create a YAML file in the corresponding directory
   - Define model-specific parameters like layer indices and target modules
   - Set appropriate learning rates and other hyperparameters

3. **Test compatibility**:
   - Run the model with different editing methods
   - Verify that editing outcomes meet reliability, generalization, and locality requirements

4. **Update documentation**:
   - Add the new model to the compatibility table in README.md

Sources: [easyeditor/editors/editor.py:86-129](), [hparams/MEND/llama-7b.yaml](), [hparams/LoRA/chatglm4-9b.yaml]()

## Common Compatibility Issues

### Version Dependencies

EasyEdit has specific dependency requirements, particularly for the `transformers` library. For example, to use Mistral models, you need transformers version 4.34.0:

```
If you intend to use Mistral, please update the `transformers` library to version 4.34.0 manually. You can use the following code: `pip install transformers==4.34.0`.
```

Sources: [README.md:312-313]()

### Model-Method Conflicts

Not all editing methods work with all models due to architectural differences:

1. **Memory-based methods** like GRACE and WISE have limited compatibility with certain model architectures
2. **Locate-then-edit methods** like ROME and MEMIT require specific knowledge about model internals
3. **Meta-learning methods** like MEND require training on specific model parameters

When extending support to new models, it's important to test each method thoroughly.

Sources: [README.md:288-311]()

### Chinese Models and Remote Code

Chinese LLMs (Baichuan, ChatGLM, InternLM, Qwen) require the `trust_remote_code=True` parameter when loading. This allows the models to use custom code that may be required for their proper functioning.

Sources: [easyeditor/editors/editor.py:103-127]()

## Multimodal Model Support

EasyEdit extends beyond text-only models to support multimodal language models (MLLMs) that can process both text and images:

```mermaid
flowchart TD
    subgraph MultimodalSupport["Multimodal Model Support"]
        MM["Multimodal Models"] --> MiniGPT4["MiniGPT-4"]
        MM --> BLIP2["BLIP-2"]
        MM --> LLaVA["LLaVA-OneVision"]
        MM --> QwenVL["Qwen2-VL"]
        
        subgraph EditMethods["Supported Editing Methods"]
            MEND["MEND"]
            SERAC["SERAC"]
            IKE["IKE"]
            LoRA["LoRA"]
            GRACE["GRACE"]
            WISE["WISE"]
        end
        
        MiniGPT4 --> MEND
        MiniGPT4 --> SERAC
        BLIP2 --> MEND
        BLIP2 --> SERAC
        LLaVA --> IKE
        LLaVA --> LoRA
        LLaVA --> GRACE
        LLaVA --> WISE
        QwenVL --> IKE
        QwenVL --> LoRA
        QwenVL --> GRACE
        QwenVL --> WISE
    end
```

Multimodal editing requires special handling for:
1. Processing image inputs
2. Handling combined image-text representations
3. Evaluating multimodal editing for tasks like VQA and image captioning

The extension to multimodal models is enabled through the `MultimodalEditor` class, which inherits from `BaseEditor` but adds specialized functionality for image processing and multimodal prompts.

Sources: [README.md:314-322](), [hparams/MEND/minigpt4.yaml]()

## QLoRA and Quantization Support

EasyEdit supports parameter-efficient editing through QLoRA (Quantized Low-Rank Adaptation), which enables editing of quantized models:

```mermaid
flowchart TD
    subgraph QLoRASupport["QLoRA Support"]
        Config["QLoRA Configuration"] --> Quantization["Quantization Settings"]
        Quantization --> Bit4["4-bit Quantization"]
        Quantization --> DoubleQuant["Double Quantization"]
        Quantization --> QuantType["Quantization Type"]
        Quantization --> ComputeDType["Compute Dtype (bfloat16)"]
        
        Config --> ModelConfig["Model Configuration"]
        ModelConfig --> DeviceMap["Device Mapping"]
        ModelConfig --> Dtype["Torch Dtype"]
        
        Config --> EditProcess["Editing Process"]
        EditProcess --> ApplyLoRA["Apply LoRA to Quantized Model"]
        EditProcess --> SaveAdapter["Save Adapter Weights"]
        EditProcess --> UnloadAdapter["Unload Adapter After Edit"]
    end
```

QLoRA configuration parameters include:
- `quantization_bit`: Bit precision for quantization (e.g., 4-bit)
- `double_quant`: Whether to use double quantization
- `quant_type`: Quantization type
- Compute datatype (bfloat16)

This enables editing large models with limited GPU memory.

Sources: [easyeditor/editors/editor.py:67-79]()

## Version Requirements

EasyEdit has specific version requirements for its dependencies:

```
transformers==4.46.2
torch==2.0.1
peft==0.7.1
```

These versions ensure compatibility with the supported models and editing methods. For specific models like Mistral, specific versions may be required (transformers==4.34.0).

Sources: [requirements.txt:16-19]()

## Conclusion

Model compatibility in EasyEdit is a core aspect of the framework that enables editing knowledge in a wide range of language models. While not all editing methods work with all models, the framework provides a unified interface that abstracts away many of the differences between model architectures.

When working with EasyEdit, it's important to:
1. Check which editing methods are compatible with your model
2. Use the appropriate hyperparameter files for your model and editing method
3. Be aware of version requirements for dependencies
4. Follow the appropriate steps when adding support for new models

By understanding the model compatibility mechanisms in EasyEdit, you can effectively choose the right editing methods for your specific use case and model architecture.

---

