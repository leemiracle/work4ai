<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/SALMONN · page 3 Configuration System · fetched 2026-12-09 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.py](config.py)
- [configs/config.yaml](configs/config.yaml)
- [configs/decode_config.yaml](configs/decode_config.yaml)
- [video_salmonn/config/test.yaml](video_salmonn/config/test.yaml)
- [video_salmonn/example.json](video_salmonn/example.json)
- [video_salmonn/example_video.json](video_salmonn/example_video.json)
- [video_salmonn/model/openllama.py](video_salmonn/model/openllama.py)
- [video_salmonn/requirements.txt](video_salmonn/requirements.txt)

</details>



The SALMONN (Speech Audio Language Music Open Neural Network) Configuration System provides a framework for defining, managing, and accessing model parameters, decoding settings, and runtime behavior. This document explains the structure of configuration files, how they are loaded and processed, and the key parameters that control SALMONN's behavior.

For information about the prompting system that works alongside the configuration system, see [Prompting System](#4).

## Configuration Overview

```mermaid
flowchart TD
    subgraph "Configuration Files"
        A["configs/config.yaml"] -->|Main settings| D[Configuration Object]
        B["configs/decode_config.yaml"] -->|Inference settings| D
        C["video_salmonn/config/test.yaml"] -->|Test settings| D
    end
    
    subgraph "Configuration Processing"
        D -->|Loaded by| E["Config Class"]
        F["Command Line Arguments"] -->|Override| E
    end
    
    subgraph "Configuration Usage"
        E -->|Used by| G["Model Initialization"]
        E -->|Controls| H["Training Parameters"]
        E -->|Defines| I["Inference Behavior"]
    end
    
    classDef file stroke:#333,stroke-width:1px;
    classDef process stroke:#333,stroke-width:1px;
    class A,B,C file;
    class D,E,F,G,H,I process;
```

Sources: [configs/config.yaml](), [configs/decode_config.yaml](), [video_salmonn/config/test.yaml](), [config.py]()

## Configuration File Structure

SALMONN uses YAML files for configuration, with hierarchical settings organized by functional areas. The system supports three primary configuration files:

### Main Configuration (config.yaml)

The primary configuration file defines settings for model architecture, datasets, and training execution:

```mermaid
flowchart LR
    subgraph "config.yaml"
        A["model"] -->|Defines| A1["Model Paths"]
        A -->|Configures| A2["Q-Former Settings"]
        A -->|Sets| A3["LoRA Parameters"]
        A -->|Manages| A4["Prompting"]
        
        B["datasets"] -->|Specifies| B1["Data Paths"]
        
        C["run"] -->|Controls| C1["Training Settings"]
        C -->|Defines| C2["Optimization"]
        C -->|Manages| C3["Distributed Training"]
    end
```

Sources: [configs/config.yaml]()

Key sections in the main configuration:

1. **Model Section**: Defines model paths, component settings, and architectural choices
   ```
   model:
     llama_path: Path to LLaMA model
     whisper_path: Path to Whisper model
     beats_path: Path to BEATs model
     use_speech_Qformer: Enable/disable speech Q-Former
     lora: Enable/disable LoRA fine-tuning
     lora_rank, lora_alpha, lora_dropout: LoRA parameters
   ```

2. **Datasets Section**: Contains paths to training, validation, and test data
   ```
   datasets:
     train_ann_path: Path to training annotations
     valid_ann_path: Path to validation annotations
     test_ann_path: Path to test annotations
   ```

3. **Run Section**: Defines training procedures, logging, and optimization strategies
   ```
   run:
     seed: Random seed for reproducibility
     output_dir: Output directory for logs and checkpoints
     batch_size_train: Training batch size
     batch_size_eval: Evaluation batch size
     optims: Learning rate, warmup steps, etc.
   ```

### Decode Configuration (decode_config.yaml)

A specialized configuration for inference/decoding with text generation parameters:

```mermaid
flowchart LR
    subgraph "decode_config.yaml"
        A["model"] -->|Defines| A1["Model Paths"]
        A -->|Controls| A2["Component Freezing"]
        A -->|Configures| A3["Q-Former Settings"]
        A -->|Sets| A4["LoRA Parameters"]
        
        B["generate"] -->|Controls| B1["Generation Length"]
        B -->|Defines| B2["Beam Search"]
        B -->|Sets| B3["Sampling Parameters"]
    end
```

Sources: [configs/decode_config.yaml]()

The generation-specific parameters include:

```
generate:
  max_new_tokens: Maximum number of tokens to generate
  num_beams: Number of beams for beam search
  do_sample: Whether to use sampling
  temperature: Sampling temperature
  top_p: Top-p sampling parameter
  repetition_penalty: Penalty for repeating tokens
```

### Test Configuration (test.yaml)

Configuration used specifically for the Video SALMONN extension:

```
model: openllama_peft
vicuna_ckpt_path: Path to Vicuna checkpoint
delta_ckpt_path: Path to fine-tuned delta weights
use_lora: "true"
qformer: "true"
use_whisper: "true"
use_blip: "true"
```

Sources: [video_salmonn/config/test.yaml]()

## Configuration Loading System

The configuration system in SALMONN uses the `Config` class to load YAML files and process command-line overrides.

```mermaid
classDiagram
    class Config {
        +config: dict
        +args: ArgumentParser args
        +__init__(args)
        -_build_opt_list(opts)
        -_convert_to_dot_list(opts)
        +pretty_print()
        -_convert_node_to_json(node)
        +to_dict()
    }
    
    Config --> "OmegaConf" : uses
    Config --> "JSON" : for printing
```

Sources: [config.py]()

### Loading Process

1. The `Config` class loads a YAML configuration file specified by `cfg_path`
2. Command-line options provided in `args.options` are converted to a dot list format
3. OmegaConf merges the base config with command-line overrides
4. The resulting configuration is accessible as a hierarchical dictionary

Key methods include:

- `_build_opt_list()`: Processes command-line options into OmegaConf format
- `pretty_print()`: Displays the configuration in a readable JSON format
- `to_dict()`: Converts the configuration to a standard Python dictionary

### Command-line Overrides

SALMONN allows overriding configuration values from the command line using a dot notation:

```
python train.py --cfg_path configs/config.yaml --options model.lora_rank=16 model.lora_alpha=32 run.batch_size_train=16
```

This capability enables quick experimentation without modifying configuration files.

Sources: [config.py:31-47]()

## Model Configuration Usage

The configuration parameters directly influence the behavior of the SALMONN model during initialization and processing.

```mermaid
flowchart TD
    subgraph "Configuration Parameters"
        A["model.llama_path"] -->|LLaMA Location| M["LlamaForCausalLM"]
        B["model.whisper_path"] -->|Whisper Location| W["WhisperModel"]
        C["model.beats_path"] -->|BEATs Location| B["BEATs Model"]
        D["model.lora"] -->|LoRA Settings| L["LoRA Configuration"]
        E["model.use_speech_Qformer"] -->|Q-Former Toggle| Q["Speech Q-Former"]
        F["model.num_speech_query_token"] -->|Query Count| Q
        G["generate.max_new_tokens"] -->|Output Length| I["Generation Process"]
        H["generate.num_beams"] -->|Beam Search| I
    end
    
    subgraph "SALMONN Model"
        M -->|Text Generation| S["SALMONN Model"]
        W -->|Audio Processing| S
        B -->|Audio Features| S
        L -->|Fine-tuning| S
        Q -->|Modality Alignment| S
        I -->|Text Output| S
    end
```

Sources: [video_salmonn/model/openllama.py:135-542]()

### Model Initialization

The `OpenLLAMAPEFTModel` class in SALMONN accepts configuration parameters as a dictionary during initialization. Key parameters include:

1. **Model Paths**:
   - `vicuna_ckpt_path`: Path to the LLaMA/Vicuna language model
   - `imagebind_ckpt_path`: Path to the ImageBind model (for visual processing)
   - `delta_ckpt_path`: Path to fine-tuned model weights

2. **Component Toggles**:
   - `use_whisper`: Enable Whisper for audio processing
   - `use_beats`: Enable BEATs for audio processing
   - `use_blip`: Enable BLIP for image processing
   - `use_lora`: Enable LoRA for parameter-efficient fine-tuning

3. **Q-Former Settings**:
   - `qformer`: Enable Q-Former for modality alignment
   - `speech_qformer`: Enable a separate Q-Former for speech
   - `num_video_query`: Number of query tokens for video Q-Former
   - `num_speech_query`: Number of query tokens for speech Q-Former

4. **Processing Parameters**:
   - `second_per_frame`: Timing parameter for processing
   - `second_stride`: Stride parameter for processing windows
   - `video_window_size`: Size of video processing windows

Sources: [video_salmonn/model/openllama.py:136-182](), [video_salmonn/model/openllama.py:270-298]()

### LoRA Configuration

Low-Rank Adaptation (LoRA) parameters are particularly important for fine-tuning:

```python
peft_config = LoraConfig(
    task_type=TaskType.CAUSAL_LM, 
    inference_mode=False, 
    r=self.args.get('yu_lora_r', 8),
    lora_alpha=self.args.get('yu_lora_alpha', 32),
    lora_dropout=self.args.get('yu_lora_dropout', 0.1),
    target_modules=self.args.get("lora_target_modules", ['q_proj', 'v_proj']),
)
```

Sources: [video_salmonn/model/openllama.py:273-281]()

## Configuration for Inference

During inference, the decode configuration controls text generation behavior:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `max_new_tokens` | Maximum length of generated text | 200 |
| `num_beams` | Number of beams for beam search | 4 |
| `do_sample` | Whether to use sampling | False |
| `temperature` | Controls randomness (higher = more random) | 1.0 |
| `top_p` | Nucleus sampling parameter | 0.9 |
| `repetition_penalty` | Discourages repetition | 1.0 |

Sources: [configs/decode_config.yaml:50-58]()

## Example Configuration Files

### Basic config.yaml

```yaml
model:
  llama_path: "/path/to/llama"
  whisper_path: "/path/to/whisper"
  beats_path: "/path/to/beats"
  use_speech_Qformer: True
  num_speech_query_token: 1
  lora: True
  lora_rank: 8

run:
  batch_size_train: 8
  optims:
    init_lr: 3e-5
```

### Basic decode_config.yaml

```yaml
model:
  llama_path: "/path/to/llama"
  whisper_path: "/path/to/whisper"
  ckpt: "/path/to/finetuned/model"
  
generate:
  max_new_tokens: 200
  num_beams: 4
  temperature: 0.7
```

## Configuration Relationships to Model Architecture

The configuration system directly controls how the different components of SALMONN interact with each other:

```mermaid
flowchart TD
    subgraph "Configuration Controls"
        C1["model.use_whisper"] -->|Controls| E1["Audio Encoder Selection"]
        C2["model.use_beats"] -->|Controls| E1
        C3["model.use_speech_Qformer"] -->|Controls| Q["Q-Former Structure"]
        C4["model.lora"] -->|Controls| L["Fine-tuning Approach"]
        C5["model.num_speech_query_token"] -->|Sets| Q2["Query Token Count"]
        C6["model.second_per_window"] -->|Controls| W["Processing Window"]
    end
    
    subgraph "SALMONN Architecture"
        E1 -->|Processes| A["Audio Input"]
        A -->|Features| F["Audio Features"]
        F -->|Input to| Q
        Q -->|Aligned Features| P["LLaMA Projection"]
        P -->|Input to| LLM["LLaMA/Vicuna LLM"]
        L -->|Modifies| LLM
        Q2 -->|Configures| Q
        W -->|Defines| F
        LLM -->|Generates| O["Text Output"]
    end
```

Sources: [video_salmonn/model/openllama.py:246-267](), [video_salmonn/model/openllama.py:297-332]()

## Related Files and Examples

The configuration system interacts with example files to define input and output formats:

- `example.json`: Defines image and audio inputs with conversation structure
- `example_video.json`: Defines video and audio inputs with conversation structure

These example files are used in conjunction with the configuration system to specify how inputs should be formatted and processed.

Sources: [video_salmonn/example.json](), [video_salmonn/example_video.json]()

## Best Practices

1. **Model Paths**: Always provide absolute paths to model checkpoints
2. **Component Selection**: Choose appropriate audio processing components (Whisper, BEATs) based on your task
3. **Q-Former Settings**: Adjust query token counts based on input complexity
4. **LoRA Parameters**: Tune `lora_rank` and `lora_alpha` for optimal fine-tuning results
5. **Generation Parameters**: Adjust based on the specific task requirements (coherence vs. creativity)

## Summary

The SALMONN configuration system provides a flexible and powerful way to control model behavior through hierarchical YAML files with command-line override capabilities. Understanding this system is essential for effectively using, training, and deploying SALMONN for speech, audio, and multimodal understanding tasks.

---

