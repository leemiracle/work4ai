<!-- source: DeepWiki mcp.deepwiki.com · repo salesforce/LAVIS · page 8 Development and Extension · fetched 2026-11-19 -->

# Development and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [evaluate.py](evaluate.py)
- [lavis/common/registry.py](lavis/common/registry.py)
- [lavis/common/vqa_tools/__init__.py](lavis/common/vqa_tools/__init__.py)
- [lavis/common/vqa_tools/vqa.py](lavis/common/vqa_tools/vqa.py)
- [lavis/common/vqa_tools/vqa_eval.py](lavis/common/vqa_tools/vqa_eval.py)
- [lavis/models/vit.py](lavis/models/vit.py)

</details>



This page provides a detailed guide for developers who want to extend and contribute to the LAVIS (LAnguage-VIsion Suite) framework. LAVIS is designed with modularity and extensibility in mind, making it straightforward to add new models, datasets, tasks, and other components.

For information on using existing LAVIS components, see [Getting Started](#2). For details about the core architecture, see [Core Architecture](#3).

## Table of Contents

- [The Registry System](#the-registry-system)
- [Adding New Models](#adding-new-models)
- [Adding New Datasets](#adding-new-datasets)
- [Adding New Tasks](#adding-new-tasks)
- [Adding New Processors](#adding-new-processors)
- [Development Workflow](#development-workflow)
- [Documentation](#documentation)

## The Registry System

The registry system is the foundation of LAVIS's extensibility. It allows dynamic registration and discovery of components such as models, datasets, tasks, and processors. The registry pattern enables a clean separation between component definition and component usage.

```mermaid
classDiagram
    class Registry {
        +mapping: dict
        +register_builder(name)
        +register_model(name)
        +register_task(name)
        +register_processor(name)
        +register_lr_scheduler(name)
        +register_runner(name)
        +get_builder_class(name)
        +get_model_class(name)
        +get_task_class(name)
        +get_processor_class(name)
        +get_lr_scheduler_class(name)
        +get_runner_class(name)
    }

    class ComponentRegistry {
        +builder_name_mapping
        +task_name_mapping
        +processor_name_mapping
        +model_name_mapping
        +lr_scheduler_name_mapping
        +runner_name_mapping
    }

    Registry --> ComponentRegistry: contains

    ComponentRegistry --> "Builders"
    ComponentRegistry --> "Models"
    ComponentRegistry --> "Tasks" 
    ComponentRegistry --> "Processors"
    ComponentRegistry --> "Runners"
    ComponentRegistry --> "LR_Schedulers"
```

**How the Registry Works:**

1. Each component type (models, datasets, tasks, etc.) has its own registry mapping.
2. When you define a new component, you decorate it with the appropriate registration decorator.
3. The component is then registered in the global registry instance.
4. When the system needs a component, it can be retrieved by name from the registry.

Sources: [lavis/common/registry.py:9-329]()

## Adding New Models

LAVIS supports various model architectures like BLIP, BLIP-2, and ALBEF. To add a new model:

```mermaid
flowchart TD
    A["1. Create Model Class"]
    B["2. Inherit from BaseModel"]
    C["3. Implement Required Methods"]
    D["4. Register Model"]
    E["5. Create Model Config"]
    F["6. Test Model"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F

    subgraph "Required Methods"
        C1["__init__(self, cfg)"]
        C2["forward(self, samples)"]
        C3["predict(self, samples)"]
        C4["from_config(cls, cfg)"]
    end

    C --> C1
    C --> C2
    C --> C3
    C --> C4
```

### Step 1: Create a New Model Class

Create a new Python file in the appropriate subdirectory under `lavis/models/`. Your model should inherit from `BaseModel` and implement the required methods.

```python
from lavis.common.registry import registry
from lavis.models.base_model import BaseModel

@registry.register_model("your_model_name")
class YourModel(BaseModel):
    def __init__(self, config):
        super().__init__()
        # Initialize your model components here
        
    def forward(self, samples):
        # Implement the forward pass
        pass
        
    def predict(self, samples):
        # Implement inference logic
        pass
        
    @classmethod
    def from_config(cls, cfg):
        # Create an instance of your model from config
        return cls(cfg)
```

### Step 2: Define Model Configuration

Create a YAML configuration file in `lavis/projects/` directory for your model. This should define architecture parameters, training settings, etc.

### Step 3: Register Your Model

Register your model with the registry using the `@registry.register_model()` decorator. This makes it discoverable by the LAVIS framework.

### Step 4: Create Model Factory Methods

Implement the `from_config` class method that creates an instance of your model from a configuration object.

### Example: Vision Transformer Implementation

Here's a simplified example based on the Vision Transformer implementation in LAVIS:

```python
@registry.register_model("vit")
class VisionTransformerEncoder(VisionTransformer, BaseEncoder):
    @classmethod
    def from_config(cls, cfg, from_pretrained=False):
        vit_type = cfg.get("vit_type", "base")
        image_size = cfg.get("image_size", 384)
        # ... more configuration parsing ...
        
        if vit_type == "base":
            vision_width = 768
            visual_encoder = cls(
                img_size=image_size,
                patch_size=16,
                embed_dim=vision_width,
                depth=12,
                num_heads=12,
                # ... other parameters ...
            )
        # ... handle other types ...
        
        return visual_encoder
```

Sources: [lavis/models/vit.py:457-524]()

## Adding New Datasets

Adding a new dataset to LAVIS involves creating a dataset builder that inherits from `BaseDatasetBuilder` and implementing the required methods.

```mermaid
flowchart TD
    A["1. Create Dataset Builder Class"]
    B["2. Inherit from BaseDatasetBuilder"]
    C["3. Implement Required Methods"]
    D["4. Register Dataset Builder"]
    E["5. Create Dataset Config"]
    F["6. Test Dataset"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F

    subgraph "Required Methods"
        C1["build_datasets(self)"]
        C2["_build_dataset(self, split)"]
        C3["_build_processors(self)"]
        C4["_download_ann(self)"]
        C5["_download_vis(self)"]
    end

    C --> C1
    C --> C2
    C --> C3
    C --> C4
    C --> C5
```

### Step 1: Create a Dataset Builder Class

Create a new Python file in the `lavis/datasets/builders/` directory:

```python
from lavis.common.registry import registry
from lavis.datasets.builders.base_dataset_builder import BaseDatasetBuilder

@registry.register_builder("your_dataset_name")
class YourDatasetBuilder(BaseDatasetBuilder):
    def __init__(self, cfg=None):
        super().__init__(cfg)
        # Set dataset-specific attributes
        
    @classmethod
    def config_path(cls):
        # Return path to the default config file
        return "path/to/your/dataset/config.yaml"
        
    def build_datasets(self):
        # Build and return a dictionary of datasets for different splits
        # Example: {"train": train_dataset, "val": val_dataset, "test": test_dataset}
        pass
        
    def _build_dataset(self, split):
        # Build a specific split of the dataset
        pass
        
    def _build_processors(self):
        # Build and return processors for your dataset
        pass
```

### Step 2: Implement Dataset Classes

Create the actual dataset classes that inherit from PyTorch's `Dataset` class.

### Step 3: Register Your Dataset Builder

Use the `@registry.register_builder()` decorator to register your dataset builder.

### Step 4: Create Dataset Configuration

Define a configuration file for your dataset in the `lavis/configs/datasets/` directory.

## Adding New Tasks

Tasks in LAVIS define how models interact with datasets during training and evaluation. To add a new task:

```mermaid
flowchart TD
    A["1. Create Task Class"]
    B["2. Inherit from BaseTask"]
    C["3. Implement Required Methods"]
    D["4. Register Task"]
    E["5. Create Task Config"]
    F["6. Test Task"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F

    subgraph "Required Methods"
        C1["build_model(self, cfg)"]
        C2["build_datasets(self, cfg)"]
        C3["build_processor(self, cfg)"]
        C4["train_step(self, model, samples)"]
        C5["valid_step(self, model, samples)"]
        C6["before_evaluation(self, model)"]
        C7["after_evaluation(self, val_result)"]
    end

    C --> C1
    C --> C2
    C --> C3
    C --> C4
    C --> C5
    C --> C6
    C --> C7
```

### Step 1: Create a Task Class

Create a new Python file in the `lavis/tasks/` directory:

```python
from lavis.common.registry import registry
from lavis.tasks.base_task import BaseTask

@registry.register_task("your_task_name")
class YourTask(BaseTask):
    def __init__(self, cfg):
        super().__init__()
        # Initialize task-specific attributes
        
    def build_model(self, cfg):
        # Build and return the model for this task
        pass
        
    def build_datasets(self, cfg):
        # Build and return datasets for this task
        pass
        
    def train_step(self, model, samples):
        # Define the training step logic
        pass
        
    def valid_step(self, model, samples):
        # Define the validation step logic
        pass
```

### Step 2: Register Your Task

Register your task with the `@registry.register_task()` decorator.

### Step 3: Create Task Configuration

Define a configuration file for your task in the `lavis/configs/tasks/` directory.

## Adding New Processors

Processors in LAVIS handle data transformation for models. To add a new processor:

```mermaid
flowchart TD
    A["1. Create Processor Class"]
    B["2. Inherit from BaseProcessor"]
    C["3. Implement Required Methods"]
    D["4. Register Processor"]
    E["5. Test Processor"]

    A --> B
    B --> C
    C --> D
    D --> E

    subgraph "Required Methods"
        C1["__init__(self, *args, **kwargs)"]
        C2["__call__(self, item)"]
        C3["from_config(cls, cfg)"]
    end

    C --> C1
    C --> C2
    C --> C3
```

### Step 1: Create a Processor Class

Create a new processor in `lavis/processors/`:

```python
from lavis.common.registry import registry
from lavis.processors.base_processor import BaseProcessor

@registry.register_processor("your_processor_name")
class YourProcessor(BaseProcessor):
    def __init__(self, *args, **kwargs):
        super().__init__()
        # Initialize processor-specific attributes
        
    def __call__(self, item):
        # Define transformation logic
        pass
        
    @classmethod
    def from_config(cls, cfg):
        # Create an instance from config
        return cls(
            # Config parameters
        )
```

### Step 2: Register Your Processor

Register your processor with the `@registry.register_processor()` decorator.

## Development Workflow

LAVIS uses a standardized development workflow with pre-commit hooks to ensure code quality.

### Setting Up the Development Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/salesforce/LAVIS.git
   cd LAVIS
   ```

2. Install development dependencies:
   ```bash
   pip install -e ".[dev]"
   pre-commit install
   ```

### Pre-commit Hooks

LAVIS uses pre-commit hooks to ensure code quality:

1. **Code Formatting**: Uses Black to format code consistently
2. **Linting**: Uses Flake8 to check for syntax errors
3. **Other Checks**: Checks for trailing whitespace, large files, etc.

The pre-commit configuration can be found in `.pre-commit-config.yaml`.

Sources: [.pre-commit-config.yaml:1-27]()

### Testing Your Changes

After implementing your extension:

1. Test your component in isolation
2. Test integration with the existing system
3. Run the full test suite:
   ```bash
   pytest
   ```

### Submitting Changes

1. Create a branch for your changes
2. Make your changes and commit them
3. Ensure all pre-commit hooks pass
4. Submit a pull request to the main repository

## Documentation

Good documentation is essential for any contribution to LAVIS.

### Docstrings

All classes and methods should have clear docstrings following the standard Python docstring format.

### Examples

Provide usage examples for your components:

```python
# Example of using your new model
from lavis.models import load_model_and_preprocess

model, vis_processors, txt_processors = load_model_and_preprocess(
    name="your_model_name", 
    model_type="your_model_type", 
    is_eval=True, 
    device="cuda"
)
```

### Extending the Documentation

When adding new components, consider updating:

1. API documentation
2. Example notebooks
3. Wiki pages

## Extension Architecture

Below is a comprehensive diagram of LAVIS's extension architecture, showing how all components relate to each other:

```mermaid
graph TD
    classDef module fill:#f5f5f5,stroke:#333,stroke-width:1px
    classDef component fill:#f5f5f5,stroke:#333,stroke-width:1px

    User["Developer"]
    Registry["Registry System"]
    
    subgraph "Extension Components"
        Models["Models"]
        Datasets["Datasets"]
        Tasks["Tasks"]
        Processors["Processors"]  
        Runners["Runners"]
    end
    
    User --> Models
    User --> Datasets
    User --> Tasks
    User --> Processors
    User --> Runners
    
    Models --> Registry: "register_model()"
    Datasets --> Registry: "register_builder()"
    Tasks --> Registry: "register_task()"
    Processors --> Registry: "register_processor()"
    Runners --> Registry: "register_runner()"
    
    subgraph "Base Classes"
        BaseModel["BaseModel"]
        BaseDatasetBuilder["BaseDatasetBuilder"]
        BaseTask["BaseTask"]
        BaseProcessor["BaseProcessor"]
        RunnerBase["RunnerBase"]
    end
    
    Models --> BaseModel: "inherits"
    Datasets --> BaseDatasetBuilder: "inherits"
    Tasks --> BaseTask: "inherits"
    Processors --> BaseProcessor: "inherits"
    Runners --> RunnerBase: "inherits"
    
    subgraph "Integration Points"
        Config["Configuration YAMLs"]
        Training["Training Scripts"]
        Evaluation["Evaluation Scripts"]
    end
    
    Models --> Config: "defined in"
    Datasets --> Config: "defined in"
    Tasks --> Config: "defined in"
    
    Registry --> Training: "used by"
    Registry --> Evaluation: "used by"
    
    class Registry,BaseModel,BaseDatasetBuilder,BaseTask,BaseProcessor,RunnerBase module
    class Models,Datasets,Tasks,Processors,Runners,Config,Training,Evaluation component
```

Sources: [lavis/common/registry.py:9-329](), [evaluate.py:1-92]()

## Summary

The extensibility of LAVIS comes from its modular design and registry system. By following the patterns described in this guide, you can extend LAVIS with new components to support your research needs.

Remember to:
1. Inherit from the appropriate base class
2. Register your component with the registry
3. Implement the required methods
4. Create configuration files as needed
5. Test your implementation
6. Document your contribution

For more specific guidance on adding particular types of components, see:
- [Adding New Models](#8.1)
- [Adding New Datasets](#8.2)
- [Documentation](#8.3)

---

