<!-- source: DeepWiki mcp.deepwiki.com · repo lllyasviel/ControlNet · page 6 Model Manipulation Tools · fetched 2026-11-19 -->

# Model Manipulation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cldm/model.py](cldm/model.py)
- [tool_transfer_control.py](tool_transfer_control.py)

</details>



This page documents the utilities for manipulating and transferring ControlNet models in the ControlNet repository. These tools allow developers to adapt pre-trained ControlNet models to different base models and add control capabilities to existing Stable Diffusion checkpoints.

For information about training new ControlNet models from scratch, see [Training ControlNet Models](#5).

## Overview of Model Manipulation Tools

ControlNet provides specialized tools that allow you to:

1. Transfer control capabilities from one base model to another
2. Add control capabilities to existing Stable Diffusion models

These utilities are implemented as standalone Python scripts that operate directly on model checkpoints.

```mermaid
flowchart LR
    subgraph "Model Manipulation Tools"
        direction TB
        Transfer["tool_transfer_control.py
        Transfer control between models"]
        AddControl["tool_add_control.py
        Add control to SD models"]
    end

    BaseModel[("Base SD Model
    (e.g., SD 1.5)")] --> Transfer
    ControlModel[("SD with Control
    (e.g., control_sd15_openpose)")] --> Transfer
    TargetModel[("Target SD Model
    (e.g., Anything-v3)")] --> Transfer
    
    Transfer --> NewControlModel[("New ControlNet Model
    (e.g., control_any3_openpose)")]
    
    BaseModel --> AddControl
    AddControl --> NewControl[("New SD Model
    with Control")]
```

Sources: [tool_transfer_control.py:1-60]()

## Transfer Control Tool

The Transfer Control Tool allows you to port control capabilities from one base model to another. For example, you can transfer control from a Stable Diffusion 1.5-based ControlNet to Stable Diffusion 2.1 or to custom models like Anything-v3.

### How It Works

The transfer process uses a clever offset-based approach to adapt the control parameters:

1. It loads three model state dictionaries:
   - The original base model (e.g., SD 1.5)
   - A ControlNet model based on the original base model
   - The target model you want to adapt the control to

2. For each parameter in the ControlNet model:
   - First stage and conditioning stage parameters are directly copied from the target model
   - For control-specific parameters, the tool calculates the difference between the target model and original base model parameters, then applies this offset to the ControlNet parameters
   - Other parameters are directly copied from the ControlNet model

```mermaid
flowchart TD
    subgraph "Transfer Control Process"
        direction TB
        Load["Load State Dictionaries"]
        Process["Process Parameters"]
        Save["Save New Model"]
        
        Load --> |"Get parameters"| Process
        Process --> Save
    end
    
    subgraph "Input Models"
        SD15["SD 1.5 Base Model"]
        SD15Control["SD 1.5 with Control"]
        TargetModel["Target Base Model"]
    end
    
    subgraph "Parameter Processing"
        First["First Stage & Cond Stage
        Direct copy from Target"]
        Control["Control Parameters
        Apply offset: Control + (Target - SD1.5)"]
        Other["Other Parameters
        Direct copy from Control model"]
    end
    
    SD15 --> Load
    SD15Control --> Load
    TargetModel --> Load
    
    Process --> First
    Process --> Control
    Process --> Other
    
    SD15 --> Control
    TargetModel --> Control
    SD15Control --> Control
    
    First --> Save
    Control --> Save
    Other --> Save
    
    Save --> OutputModel["New ControlNet Model"]
```

### Implementation Details

The core logic of the transfer control tool is in the parameter processing stage:

1. For first_stage_model and cond_stage_model parameters:
   ```python
   if is_first_stage or is_cond_stage:
       final_state_dict[key] = input_state_dict[key]
   ```

2. For control parameters:
   ```python
   if is_control:
       sd15_key_name = 'model.diffusion_' + node_name
   else:
       sd15_key_name = key
       
   if sd15_key_name in input_state_dict:
       p_new = p + input_state_dict[sd15_key_name] - sd15_state_dict[sd15_key_name]
   ```

This approach ensures that the control capabilities are properly adapted to the target model's parameter space.

Sources: [tool_transfer_control.py:35-56](), [cldm/model.py:8-21]()

### Usage Example

The tool is configured through file paths at the beginning of the script:

```python
path_sd15 = './models/v1-5-pruned.ckpt'                 # Original base model
path_sd15_with_control = './models/control_sd15_openpose.pth'  # Control model
path_input = './models/anything-v3-full.safetensors'    # Target model
path_output = './models/control_any3_openpose.pth'      # Output path
```

To use the tool:

1. Set the paths to your model files
2. Run the script: `python tool_transfer_control.py`
3. The script will save the new model to the specified output path

Sources: [tool_transfer_control.py:1-4](), [tool_transfer_control.py:58-59]()

## Add Control Tool

While the exact implementation of the Add Control Tool wasn't provided in the code files, based on the repository's structure and naming conventions, this tool likely adds control capabilities to Stable Diffusion models that don't already have ControlNet integration.

### Presumed Functionality

The Add Control Tool likely performs the following operations:

1. Loads a Stable Diffusion model checkpoint
2. Initializes a new ControlNet structure
3. Integrates the ControlNet architecture with the base model
4. Saves the combined model with control capabilities

```mermaid
flowchart TD
    subgraph "Add Control Process"
        direction TB
        Load["Load SD Model"]
        Init["Initialize ControlNet Structure"]
        Integrate["Integrate Control with SD"]
        Save["Save New Model"]
        
        Load --> Init
        Init --> Integrate
        Integrate --> Save
    end
    
    BaseSD["Stable Diffusion Model"] --> Load
    Config["ControlNet Configuration"] --> Init
    
    Save --> OutputModel["SD Model with Control"]
```

### Variants

Based on the repository structure, there appears to be multiple versions of the Add Control Tool, likely for different Stable Diffusion versions:

1. `tool_add_control.py` - Probably for Stable Diffusion 1.x
2. `tool_add_control_sd21.py` - Specifically for Stable Diffusion 2.1

This suggests that the process of adding control capabilities may vary depending on the architecture differences between Stable Diffusion versions.

Sources: (Inferred from repository structure mentioned in the table of contents)

## Best Practices

When using these model manipulation tools, consider the following best practices:

1. **Backup Your Models**: Always keep a backup of your original model files before manipulation.

2. **Model Compatibility**: The transfer control tool works best when the target model is architecturally similar to the source model.

3. **Memory Requirements**: Model manipulation operations can be memory-intensive. Ensure your system has sufficient RAM (16GB+ recommended).

4. **File Formats**: The tools support both `.ckpt` and `.safetensors` formats, with automatic detection based on file extension.

5. **Validation**: After generating a new model, validate its performance with test inferences before using it in production workflows.

## Relationship to Other Components

The model manipulation tools interact with several other components in the ControlNet system:

```mermaid
flowchart LR
    subgraph "ControlNet System"
        ModelTools["Model Manipulation Tools"]
        CoreArch["ControlNet Architecture"]
        Training["Training System"]
        Interfaces["User Interfaces"]
    end
    
    ModelTools -->|"Creates new"| CoreArch
    Training -->|"Produces models for"| ModelTools
    CoreArch -->|"Used by"| Interfaces
    ModelTools -->|"Prepares models for"| Interfaces
```

The tools act as a bridge between the different models and the rest of the ControlNet system, enabling users to adapt and extend control capabilities across different model variants.

Sources: [tool_transfer_control.py:1-60]()

---

