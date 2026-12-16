<!-- source: DeepWiki mcp.deepwiki.com · repo opendatalab/PDF-Extract-Kit · page 7 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.readthedocs.yaml](.readthedocs.yaml)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [assets/demo/layout_detection/financial_report.png](assets/demo/layout_detection/financial_report.png)
- [assets/demo/layout_detection/fuzzy_scan.png](assets/demo/layout_detection/fuzzy_scan.png)
- [assets/demo/layout_detection/slides.png](assets/demo/layout_detection/slides.png)
- [assets/readme/layout_example.png](assets/readme/layout_example.png)
- [assets/readme/mfd_example.png](assets/readme/mfd_example.png)
- [docs/en/.readthedocs.yaml](docs/en/.readthedocs.yaml)
- [docs/zh_cn/.readthedocs.yaml](docs/zh_cn/.readthedocs.yaml)
- [docs/zh_cn/conf.py](docs/zh_cn/conf.py)

</details>



This guide is intended for developers who want to contribute to or extend the PDF-Extract-Kit toolkit. It covers the architecture, implementation patterns, and step-by-step instructions for adding new components to the system. For information about using PDF-Extract-Kit, please refer to the [Installation and Setup](#2) and [Example Usage](#8) guides.

## Repository Structure

PDF-Extract-Kit follows a modular architecture with a clear separation of concerns. Here's the high-level structure of the repository:

```
PDF-Extract-Kit/
├── pdf_extract_kit/       # Core implementation package
│   ├── tasks/            # Task implementation classes
│   ├── models/           # Model implementation classes
│   ├── registry.py       # Registration system
│   └── utils/            # Utility functions
├── configs/              # Configuration files for each task
├── scripts/              # Entry point scripts for each task
├── projects/             # Project definitions
└── data/                 # Sample data
```

Sources: [README.md:89-104]()

## System Architecture

The architecture of PDF-Extract-Kit is designed to be modular and extensible. It follows a registry pattern, where tasks and models are registered centrally, allowing for flexible configuration and component swapping.

### Task and Model Organization

PDF-Extract-Kit organizes its functionality around *tasks* (like layout detection or OCR) and *models* that implement these tasks.

```mermaid
graph TD
    subgraph "Task and Model Organization"
        Task[("Task Base Class")]
        Task --> TaskA["LayoutDetectionTask"]
        Task --> TaskB["FormulaDetectionTask"]
        Task --> TaskC["OCRTask"]
        Task --> TaskD["TableParsingTask"]
        
        Model[("Model Base Class")]
        Model --> ModelA1["LayoutDetectionYOLO"]
        Model --> ModelA2["LayoutDetectionLayoutlmv3"]
        Model --> ModelB1["FormulaDetectionYOLO"]
        Model --> ModelC1["OCR_PPOCR"]
        Model --> ModelD1["TableParsingStructEqTable"]
        
        TaskA --- ModelA1
        TaskA --- ModelA2
        TaskB --- ModelB1
        TaskC --- ModelC1
        TaskD --- ModelD1
    end
```

Sources: [README.md:42-49]()

### Registry System

The registry system is a core architectural feature of PDF-Extract-Kit. It uses a centralized approach to register and manage tasks and models, enabling dynamic loading and configuration at runtime.

```mermaid
graph TD
    subgraph "Registration System"
        MR["MODEL_REGISTRY"]
        TR["TASK_REGISTRY"]
    end
    
    subgraph "Models"
        LDY["LayoutDetectionYOLO"]
        LDL["LayoutDetectionLayoutlmv3"]
        FDY["FormulaDetectionYOLO"]
        FRU["FormulaRecognitionUniMERNet"]
        OCRP["OCR_PPOCR"]
        TRSE["TableParsingStructEqTable"]
    end
    
    LDY --> |"register('layout_detection_yolo')"| MR
    LDL --> |"register('layout_detection_layoutlmv3')"| MR
    FDY --> |"register('formula_detection_yolo')"| MR
    FRU --> |"register('formula_recognition_unimernet')"| MR
    OCRP --> |"register('ocr_ppocr')"| MR
    TRSE --> |"register('table_parsing_struct_eqtable')"| MR
    
    subgraph "Tasks"
        LDT["LayoutDetectionTask"] --> |"register('layout_detection')"| TR
        FDT["FormulaDetectionTask"] --> |"register('formula_detection')"| TR
        FRT["FormulaRecognitionTask"] --> |"register('formula_recognition')"| TR
        OCRT["OCRTask"] --> |"register('ocr')"| TR
        TRT["TableParsingTask"] --> |"register('table_parsing')"| TR
    end
```

Sources: [README.md:110-145]()

### Execution Flow

The execution flow in PDF-Extract-Kit follows a pattern where scripts invoke tasks, which in turn use models to process data. Configuration files define the parameters for both tasks and models.

```mermaid
flowchart LR
    subgraph "Execution Flow"
        Script["Script (e.g., layout_detection.py)"] --> Config["Config (e.g., layout_detection.yaml)"]
        Config --> TaskClass["Task Class (e.g., LayoutDetectionTask)"]
        TaskClass --> ModelClass["Model Class (e.g., LayoutDetectionYOLO)"]
        ModelClass --> Process["Process PDF/Images"]
        Process --> Results["Results"]
    end
```

Sources: [README.md:108-122]()

## Adding New Models

A key strength of PDF-Extract-Kit is its extensibility. You can add new models to implement existing tasks or to improve performance on specific types of documents.

### Model Implementation Process

To add a new model, follow these steps:

```mermaid
flowchart TD
    subgraph "Model Implementation Process"
        A["1. Create Model Class"] --> B["2. Implement Required Methods"]
        B --> C["3. Register Model with MODEL_REGISTRY"]
        C --> D["4. Update Configuration Files"]
        D --> E["5. Test the Model"]
    end
```

### Step 1: Create Model Class

Create a new model class that inherits from the appropriate base class for your task. For example, to add a new layout detection model:

```python
# Example path: pdf_extract_kit/models/layout_detection/new_model.py
from pdf_extract_kit.models.layout_detection.base import LayoutDetectionModel

class NewLayoutDetectionModel(LayoutDetectionModel):
    def __init__(self, config):
        super().__init__(config)
        # Initialize your model
```

### Step 2: Implement Required Methods

Implement the required methods for your model. Each task type has a specific interface that models must implement:

```python
def predict(self, images):
    # Implement prediction logic
    return results
```

### Step 3: Register the Model

Register your model with the `MODEL_REGISTRY`:

```python
from pdf_extract_kit.registry import register_model

@register_model('layout_detection_new_model')
class NewLayoutDetectionModel(LayoutDetectionModel):
    # Model implementation
```

### Step 4: Update Configuration Files

Create or update configuration files to use your new model:

```yaml
# configs/layout_detection_new_model.yaml
task: layout_detection
model: layout_detection_new_model
model_params:
  # Your model-specific parameters
```

## Adding New Tasks

You can extend PDF-Extract-Kit with entirely new task types to address additional document processing needs.

### Task Implementation Process

To add a new task, follow these steps:

```mermaid
flowchart TD
    subgraph "Task Implementation Process"
        A["1. Create Task Class"] --> B["2. Implement Required Methods"]
        B --> C["3. Register Task with TASK_REGISTRY"]
        C --> D["4. Create Model Implementations"]
        D --> E["5. Create Configuration Files"]
        E --> F["6. Add Script for the Task"]
        F --> G["7. Test the Task"]
    end
```

### Step 1: Create Task Class

Create a new task class that inherits from the base task class:

```python
# Example path: pdf_extract_kit/tasks/new_task.py
from pdf_extract_kit.tasks.base import Task

class NewTask(Task):
    def __init__(self, config):
        super().__init__(config)
        # Initialize your task
```

### Step 2: Implement Required Methods

Implement the required methods for your task:

```python
def run(self, input_data):
    # Implement task logic
    model = self.get_model()
    results = model.predict(input_data)
    return results
```

### Step 3: Register the Task

Register your task with the `TASK_REGISTRY`:

```python
from pdf_extract_kit.registry import register_task

@register_task('new_task')
class NewTask(Task):
    # Task implementation
```

### Step 4: Create Model Implementations

Create at least one model implementation for your task:

```python
# Example path: pdf_extract_kit/models/new_task/model.py
from pdf_extract_kit.models.base import Model
from pdf_extract_kit.registry import register_model

@register_model('new_task_model')
class NewTaskModel(Model):
    # Model implementation
```

### Step 5: Create Configuration Files

Create configuration files for your task:

```yaml
# configs/new_task.yaml
task: new_task
model: new_task_model
model_params:
  # Your model-specific parameters
```

### Step 6: Add Script for the Task

Create a script to run your task:

```python
# scripts/new_task.py
from pdf_extract_kit.tasks import get_task
import argparse

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--config', type=str, required=True)
    args = parser.parse_args()
    
    task = get_task(args.config)
    task.run(input_data)

if __name__ == '__main__':
    main()
```

## Configuration System

PDF-Extract-Kit uses a YAML-based configuration system to define task and model parameters.

### Configuration Structure

Each task has a corresponding configuration file with the following structure:

```yaml
# Example configuration file
task: layout_detection  # Task type
model: layout_detection_yolo  # Model to use
model_params:  # Model-specific parameters
  param1: value1
  param2: value2
input:  # Input configuration
  pdf_path: path/to/pdf
  # Other input parameters
output:  # Output configuration
  output_dir: path/to/output
  # Other output parameters
```

### Project Configuration

You can combine multiple tasks into a project using a project configuration file:

```yaml
# Example project configuration
name: pdf2markdown
tasks:
  - task: layout_detection
    config: configs/layout_detection.yaml
  - task: ocr
    config: configs/ocr.yaml
  - task: formula_detection
    config: configs/formula_detection.yaml
  # Additional tasks
output:
  output_dir: path/to/output
```

Sources: [README.md:102-122]()

## Development Workflow

The following diagram illustrates the typical development workflow for contributing to PDF-Extract-Kit:

```mermaid
flowchart TD
    subgraph "Development Workflow"
        A["1. Setup Development Environment"] --> B["2. Fork Repository"]
        B --> C["3. Create Feature Branch"]
        C --> D["4. Implement Changes"]
        D --> E["5. Write Tests"]
        E --> F["6. Run Tests"]
        F --> G["7. Submit Pull Request"]
    end
```

### Setup Development Environment

```bash
# Clone the repository
git clone https://github.com/opendatalab/PDF-Extract-Kit.git
cd PDF-Extract-Kit

# Create and activate virtual environment
conda create -n pdf-extract-kit-dev python=3.10
conda activate pdf-extract-kit-dev

# Install dependencies
pip install -r requirements.txt
```

### Testing

Before submitting a pull request, make sure your changes pass all tests:

```bash
# Run tests
python -m unittest discover tests
```

## Best Practices

When developing for PDF-Extract-Kit, follow these best practices:

1. **Modular Design**: Keep components isolated and maintainable.
2. **Type Annotations**: Use Python type annotations to improve code readability and enable static type checking.
3. **Documentation**: Document your code with docstrings and add comments where necessary.
4. **Error Handling**: Implement robust error handling to provide helpful error messages.
5. **Configuration**: Make models and tasks configurable through YAML files.
6. **Testing**: Write unit tests for new functionality.

## Debugging Tips

Here are some tips for debugging issues in PDF-Extract-Kit:

1. **Logging**: Use the logging module to add debug information:

```python
import logging
logging.debug("Processing file: %s", file_path)
```

2. **Step-by-Step Execution**: Break down complex operations into smaller steps and verify outputs at each step.

3. **Configuration Validation**: Validate configuration files before processing to catch errors early.

4. **Input/Output Inspection**: Inspect input and output at each stage of the pipeline.

## Common Extension Points

The most common extension points in PDF-Extract-Kit are:

1. **New Models**: Implementing new models for existing tasks (e.g., a new layout detection model).
2. **Model Enhancements**: Improving existing models for better performance or additional features.
3. **New Tasks**: Adding entirely new task types for PDF processing.
4. **Utility Functions**: Adding new utility functions or enhancing existing ones.
5. **Project Templates**: Creating new project templates for specific use cases.

## Conclusion

This development guide provides an overview of the architecture and extension points of PDF-Extract-Kit. By following the patterns and best practices described here, you can contribute to the project effectively or extend it for your specific needs.

Remember that PDF-Extract-Kit is designed to be a powerful toolkit for high-quality PDF content extraction. When adding new features, focus on maintaining the high quality standards and modularity that make the toolkit useful and maintainable.

Sources: [README.md:36-38](), [README.md:151-153]()

---

