<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenDelta · page 7 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/unittest/must_try.py](examples/unittest/must_try.py)
- [examples/unittest/test_accelerate.py](examples/unittest/test_accelerate.py)
- [examples/unittest/test_half_precision.py](examples/unittest/test_half_precision.py)
- [examples/unittest/test_main.py](examples/unittest/test_main.py)
- [examples/unittest/user_defined.py](examples/unittest/user_defined.py)

</details>



This page covers advanced usage patterns and techniques for the OpenDelta framework. We explore sophisticated use cases that go beyond basic delta tuning, including custom model handling, advanced configurations, and development workflows. For basic usage of OpenDelta, please refer to [Basic Usage](#6.1).

## Working with Custom and Nested Models

OpenDelta supports working with custom model architectures and nested models, which is particularly useful when you have complex model structures or when integrating with existing codebases.

### Custom Model Architectures

When working with custom model architectures that contain pre-trained language models, you can still apply delta tuning methods by properly addressing the modules to be modified.

```mermaid
classDiagram
    class WrappedModel {
        +inner
        +forward()
    }

    class NestedModel {
        +inner
        +forward()
    }

    class BackboneModel {
        +encoder
        +decoder
        +forward()
    }

    WrappedModel --> NestedModel : contains
    NestedModel --> BackboneModel : contains
    
    class AutoDeltaModel {
        +from_config()
        +freeze_module()
        +log()
    }

    AutoDeltaModel --> WrappedModel : modifies
```

**Example**: Creating and using a wrapped model with OpenDelta:

1. Define a custom wrapper around your pre-trained model
2. Apply delta tuning methods to the wrapped model
3. Configure modified modules path to reach through the nested structure

The example below demonstrates a doubly-nested model structure with LoRA applied to it:

```python
class WrappedModel(nn.Module):
  def __init__(self, inner_model):
    super().__init__()
    self.inner = inner_model
  def forward(self, *args, **kwargs):
    return self.inner(*args, **kwargs)

wrapped_model = WrappedModel(WrappedModel(t5))

delta_config = AutoDeltaConfig.from_dict({"delta_type":"lora"})
delta = AutoDeltaModel.from_config(delta_config, backbone_model=wrapped_model)
```

OpenDelta intelligently traverses the model structure to locate and modify the appropriate modules.

Sources: [examples/unittest/must_try.py:44-64]()

### Working with Multiple Models

You can apply delta tuning to architectures that contain multiple pre-trained models. This is useful for ensemble models or models that use multiple encoders/decoders.

```mermaid
flowchart LR
    subgraph "Multiple Model Structure"
        A["MyModel"] --> B["model_a"]
        A --> C["model_b"]
        
        B --> D["encoder_a"]
        B --> E["decoder_a"]
        
        C --> F["encoder_b"]
        C --> G["decoder_b"]
        
        H["AutoDeltaModel"] --> A
    end
```

The test code demonstrates applying delta tuning to a custom model that contains two backbone models:

```python
class Mymodel(nn.Module):
    def __init__(self, a, b):
        super().__init__()
        self.a = a
        self.b = b

model = Mymodel(model1, model2)
delta_config = AutoDeltaConfig.from_dict(delta_config_dict)
delta_model = AutoDeltaModel.from_config(delta_config, backbone_model=model)
```

OpenDelta can properly handle these complex structures for both training and saving/loading operations.

Sources: [examples/unittest/user_defined.py:62-88]()

## Advanced Delta Configuration

OpenDelta provides flexible options for configuring delta models beyond the defaults.

### Targeted Module Modification

You can precisely target specific modules to apply delta tuning, instead of using the default module selection. This is useful for:

1. Fine-grained control over which parts of the model are modified
2. Reducing the number of trainable parameters 
3. Targeting performance bottlenecks

```mermaid
flowchart TD
    A["AutoDeltaConfig"] --> B["'modified_modules' specification"]
    
    B --> C["Regex module selection"]
    B --> D["Layer number targeting"]
    B --> E["Module type targeting"]
    
    C --> F["[r]decoder.*DenseReluDense"]
    D --> G["decoder.*(20|21|22|23)"]
    E --> H["*.attention.*"]
    
    I["Delta Parameters"] --> J["hyperparameters"]
    J --> K["lora_r: rank size"]
    J --> L["bottleneck_dim: adapter size"]
    J --> M["delta_type: method selection"]
```

**Example**: Targeting specific decoder layers with a custom LoRA rank:

```python
delta_config = AutoDeltaConfig.from_dict({
    "delta_type": "lora", 
    "modified_modules": ["[r]decoder.*((20)|(21)|(22)|(23)).*DenseReluDense\\.wi"], 
    "lora_r": 5
})
delta = AutoDeltaModel.from_config(delta_config, backbone_model=model)
```

This configuration applies LoRA only to the feed-forward networks in the last four layers of the decoder, with a rank of 5.

Sources: [examples/unittest/must_try.py:66-71]()

### Method-Specific Configuration Options

Each delta tuning method has specific configuration parameters that can be adjusted:

| Delta Method | Key Parameters | Description |
|--------------|----------------|-------------|
| LoRA | `lora_r`, `lora_alpha` | Rank and scaling factor for low-rank matrices |
| Adapter | `bottleneck_dim`, `adapter_design` | Size of bottleneck and adapter architecture |
| Prefix | `prefix_length`, `prefix_dropout` | Length of prefix and dropout rate |
| BitFit | `modified_modules` | Which bias parameters to train |
| Soft Prompt | `soft_prompt_length` | Number of soft tokens to add |
| Compacter | `low_rank_w`, `low_rank_rank` | Parameters for hypercomplex multiplication |

By adjusting these parameters, you can control the trade-off between model performance and parameter efficiency.

Sources: [examples/unittest/user_defined.py:16-43]()

## Development and Testing Patterns

OpenDelta includes utilities to support development and testing of delta models.

### Unit Testing Framework

The OpenDelta unit testing framework allows you to systematically test delta models with different configurations and model architectures.

```mermaid
flowchart TD
    A["UnitTest Class"] --> B["Test Cases"]
    A --> C["Delta Configurations"]
    
    B --> D["unitTest0: Basic Visualization"]
    B --> E["unitTest1: Save/Load Testing"]
    
    C --> F["lora_config"]
    C --> G["bitfit_config"]
    C --> H["adapter_config"]
    C --> I["Other configs..."]
    
    J["Test Runner"] --> A
    J --> K["Model Initialization"]
    K --> L["AutoModel.from_pretrained()"]
```

The unit testing framework provides:

1. A structured way to test different delta configurations
2. Visualization of model structure before and after delta application
3. Testing of save/load functionality
4. Testing with custom model architectures

You can extend the existing test cases or add new ones to test specific aspects of your delta implementation.

Sources: [examples/unittest/user_defined.py:12-102]()

### Optimizer Inspection

When developing with OpenDelta, it's often crucial to verify that only the delta parameters are being optimized. OpenDelta provides utilities to inspect the optimizer state:

```python
from opendelta.utils.inspect import inspect_optimizer_statistics
optimizer = AdamW(model.parameters(), lr=3e-3)
inspect_optimizer_statistics(optimizer)
```

This function outputs statistics about the optimized parameters, allowing you to verify:
- Total number of parameters being optimized
- Percentage of parameters being optimized relative to the full model
- Distribution of parameters across different modules

Sources: [examples/unittest/must_try.py:74-80]()

## Visualization and Inspection Tools

OpenDelta provides tools for visualizing and inspecting models, which is particularly useful for debugging and understanding model structure.

### Structure Graph Visualization

The `Visualization` class generates graphical representations of model structures before and after applying delta tuning methods.

```mermaid
flowchart TD
    A["Visualization Class"] --> B["structure_graph()"]
    B --> C["Model Structure Visualization"]
    
    D["Before Delta Application"] --> E["Full Model Graph"] 
    F["After Delta Application"] --> G["Model Graph with Delta Modules"]
    
    H["Delta.log()"] --> I["Text-based Module Structure Log"]
```

**Example usage:**
```python
from opendelta import Visualization
# Visualize before modification
Visualization(model).structure_graph()
# Apply delta model
delta_model = AutoDeltaModel.from_config(delta_config, backbone_model=model)
# Visualize after modification
Visualization(model).structure_graph()
# Alternative text-based logging
delta_model.log()
```

This visualization helps you understand:
1. How the model structure changes after applying delta tuning
2. Where the delta modules are inserted in the model
3. The hierarchical structure of complex models

Sources: [examples/unittest/user_defined.py:49-61](), [examples/unittest/must_try.py:18](), [examples/unittest/must_try.py:69-71]()

## Performance Optimization

While applying delta tuning methods already improves efficiency by reducing the number of trainable parameters, OpenDelta supports additional performance optimization techniques.

### Accelerator Integration

OpenDelta can be integrated with acceleration frameworks like Accelerate for distributed training and HuggingFace's TrainingArguments for optimized training loops.

Typical integration points include:
- Initializing accelerator before creating delta models
- Using accelerator's device placement
- Properly preparing models for various distributed training setups

Sources: [examples/unittest/test_accelerate.py]()

### Half-Precision Training

Delta tuning can be combined with half-precision training (FP16/BF16) to further reduce memory usage and improve training speed.

Key considerations for half-precision training with delta models:
- Converting delta models to half-precision
- Handling precision-sensitive operations
- Balancing performance and numerical stability

Sources: [examples/unittest/test_half_precision.py]()

## Conclusion

Advanced usage of OpenDelta enables sophisticated model adaptation scenarios beyond basic delta tuning. By combining custom model architectures, targeted module modification, and performance optimization techniques, you can develop highly efficient solutions for specific use cases.

For more detailed information on visualization and inspection capabilities, refer to [Visualization & Inspection](#7.1). For more in-depth information about development practices and testing, see [Unit Testing & Development](#7.2).

---

