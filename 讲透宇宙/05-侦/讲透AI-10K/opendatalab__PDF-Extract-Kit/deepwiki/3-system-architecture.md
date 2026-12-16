<!-- source: DeepWiki mcp.deepwiki.com · repo opendatalab/PDF-Extract-Kit · page 3 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/en/project/pdf_extract.rst](docs/en/project/pdf_extract.rst)
- [docs/zh_cn/project/pdf_extract.rst](docs/zh_cn/project/pdf_extract.rst)
- [project/pdf2markdown/configs/pdf2markdown.yaml](project/pdf2markdown/configs/pdf2markdown.yaml)

</details>



## Purpose and Scope

This document describes the overall architecture, component organization, and data flow within PDF-Extract-Kit. It focuses on explaining how the various components interact with each other, how the modular design is implemented, and how data flows through the system. For specific details about individual components and their usage, please refer to [Core Components](#4). For installation instructions, see [Installation and Setup](#2).

## Overall System Architecture

PDF-Extract-Kit employs a modular, task-based architecture designed for flexibility and extensibility. The system is organized around specialized tasks for document processing, with a registry pattern enabling dynamic model loading and configuration.

```mermaid
graph TD
    subgraph "PDF-Extract-Kit Architecture"
        Input["PDF Document / Images"] --> PDFtoImage["PDF to Images Conversion"]
        PDFtoImage --> TaskSystem["Task System"]
        
        subgraph "Task System"
            Registry["Model & Task Registry"]
            
            subgraph "Tasks"
                LD["Layout Detection"]
                FD["Formula Detection"]
                FR["Formula Recognition"]
                OCR["OCR (Text Recognition)"]
                TR["Table Recognition"]
                RO["Reading Order (Future)"]
            end
            
            Registry --> Tasks
        end
        
        TaskSystem --> Results["Extracted Results"]
        Results --> Output["Output Format (JSON/Markdown)"]
        
        Config["YAML Configuration"] --> TaskSystem
    end
```

The architecture consists of the following main components:

1. **Input Processing**: Converts PDF documents to images for processing
2. **Registry System**: Maintains registries for models and tasks
3. **Task System**: Specialized components for different document processing tasks
4. **Configuration System**: YAML-based configuration for flexible setup
5. **Output Processing**: Assembles results into structured formats (JSON, Markdown)

Sources: [README.md:23-36](), [project/pdf2markdown/configs/pdf2markdown.yaml:1-35]()

## Data Flow

The data flow through PDF-Extract-Kit follows a sequential pipeline pattern, where each task processes the document and contributes to the final extracted content.

```mermaid
flowchart LR
    subgraph "Input Processing"
        PDF["PDF Document"] --> PDFConverter["PDF to Images"]
        PDFConverter --> Pages["Page Images"]
    end
    
    subgraph "Task Processing"
        Pages --> LayoutDetection["Layout Detection"]
        
        LayoutDetection --> |"Text Regions"| OCRProcess["OCR Processing"]
        LayoutDetection --> |"Formula Regions"| FormulaDetection["Formula Detection"]
        LayoutDetection --> |"Table Regions"| TableRecognition["Table Recognition"]
        
        FormulaDetection --> FormulaRecognition["Formula Recognition"]
    end
    
    subgraph "Result Assembly"
        OCRProcess --> |"Text Content"| ResultAssembly["Result Assembly"]
        FormulaRecognition --> |"LaTeX Formulas"| ResultAssembly
        TableRecognition --> |"Table Structure"| ResultAssembly
        
        ResultAssembly --> JSONOutput["JSON Output"]
        ResultAssembly --> |"Optional"| MarkdownOutput["Markdown Output"]
    end
```

Key steps in the data flow:

1. PDF documents are converted to page images
2. Layout detection identifies different regions (text, formulas, tables)
3. Specialized tasks process each region type:
   - OCR extracts text from text regions
   - Formula detection and recognition convert formulas to LaTeX
   - Table recognition converts tables to structured formats
4. Results are assembled into a structured JSON output
5. Optionally, results can be converted to Markdown format

Sources: [docs/en/project/pdf_extract.rst:77-119](), [docs/zh_cn/project/pdf_extract.rst:77-119]()

## Registry and Task System

The core architectural pattern in PDF-Extract-Kit is the registry system, which enables modular composition of the pipeline through a flexible registration mechanism.

```mermaid
classDiagram
    class MODEL_REGISTRY {
        +dict registry
        +register(name, model_cls)
        +get(name)
    }
    
    class TASK_REGISTRY {
        +dict registry
        +register(name, task_cls)
        +get(name)
    }
    
    class BaseTask {
        +__init__(model, config)
        +run(input)
    }
    
    class BaseModel {
        +__init__(config)
        +forward(input)
    }
    
    class LayoutDetectionTask {
        +run(image)
    }
    
    class FormulaDetectionTask {
        +run(image, layout_info)
    }
    
    class OCRTask {
        +run(image, layout_info)
    }
    
    class FormulaRecognitionTask {
        +run(formula_images)
    }
    
    class TableParsingTask {
        +run(table_images)
    }
    
    BaseTask <|-- LayoutDetectionTask
    BaseTask <|-- FormulaDetectionTask
    BaseTask <|-- OCRTask
    BaseTask <|-- FormulaRecognitionTask
    BaseTask <|-- TableParsingTask
    
    MODEL_REGISTRY --> BaseModel : "registers"
    TASK_REGISTRY --> BaseTask : "registers"
```

The registry system consists of:

1. **MODEL_REGISTRY**: Stores model classes by name, allowing dynamic loading
2. **TASK_REGISTRY**: Stores task classes by name, enabling task-based pipeline composition
3. **BaseTask/BaseModel**: Base classes that define the interface for tasks and models
4. **Specialized Tasks**: Implementations for specific document processing functions

This architecture allows for easy swapping of models for each task through configuration files, without changing the code. Each task follows a consistent interface pattern, making the system extensible.

Sources: [README.md:40-50]()

## Configuration and Project Integration

PDF-Extract-Kit uses a YAML-based configuration system to define task pipelines and model parameters. This allows flexible composition of different processing pipelines without code changes.

```mermaid
graph TD
    subgraph "Configuration System"
        ProjectConfig["Project Configuration (pdf2markdown.yaml)"]
        
        subgraph "Task Configurations"
            LayoutConfig["layout_detection.yaml"]
            FormulaDetConfig["formula_detection.yaml"]
            FormulaRecConfig["formula_recognition.yaml"]
            OCRConfig["ocr.yaml"]
            TableConfig["table_parsing.yaml"]
        end
        
        subgraph "Model Parameters"
            ModelPaths["Model Paths"]
            Thresholds["Detection Thresholds"]
            BatchSizes["Batch Sizes"]
            ImgSizes["Image Sizes"]
        end
        
        ProjectConfig --> TaskConfigurations
        TaskConfigurations --> ModelParameters
    end
    
    RunProject["run_project.py"] --> ProjectConfig
    TaskConfigurations --> TaskScripts
    
    subgraph "Task Scripts"
        LayoutScript["layout_detection.py"]
        FormulaDetScript["formula_detection.py"]
        FormulaRecScript["formula_recognition.py"]
        OCRScript["ocr.py"]
        TableScript["table_parsing.py"]
    end
```

The configuration system includes:

1. **Project Configuration**: Defines the entire pipeline for a specific application (e.g., PDF to Markdown)
2. **Task Configurations**: Individual configurations for each task
3. **Model Parameters**: Specific parameters for model behavior

A project configuration (e.g., pdf2markdown.yaml) specifies:
- Input and output paths
- Visualization options
- Markdown conversion options
- Task sequence and models to use for each task
- Model-specific parameters

Example project configuration structure:

```yaml
inputs: [input path]
outputs: [output path]
visualize: [True/False]
merge2markdown: [True/False]
tasks:
  layout_detection:
    model: [model name]
    model_config:
      [model parameters]
  formula_detection:
    model: [model name]
    model_config:
      [model parameters]
  # Additional tasks...
```

Sources: [project/pdf2markdown/configs/pdf2markdown.yaml:1-35](), [docs/en/project/pdf_extract.rst:24-65]()

## Pipeline Implementation and Execution

The pipeline execution is managed through project scripts that load configurations, initialize tasks, and orchestrate the processing flow.

```mermaid
sequenceDiagram
    participant RP as "run_project.py"
    participant Registry as "Registry System"
    participant LD as "Layout Detection"
    participant FD as "Formula Detection"
    participant FR as "Formula Recognition"
    participant OCR as "OCR"
    participant TR as "Table Recognition"
    participant Output as "Result Assembly"
    
    RP->>Registry: Load tasks from config
    RP->>RP: Load PDF/images
    
    loop For each page
        RP->>LD: Process page
        LD-->>RP: Return layout regions
        
        RP->>FD: Process formula regions
        FD-->>RP: Return detected formulas
        
        RP->>FR: Recognize formulas
        FR-->>RP: Return LaTeX code
        
        RP->>OCR: Process text regions
        OCR-->>RP: Return extracted text
        
        RP->>TR: Process table regions
        TR-->>RP: Return table structure
        
        RP->>Output: Assemble page results
    end
    
    RP->>Output: Combine all pages
    RP->>Output: Generate JSON output
    
    alt merge2markdown is True
        RP->>Output: Convert to Markdown
    end
```

The execution flow:

1. The project script loads configuration and initializes task instances
2. PDF documents are converted to images
3. Each page is processed through the task pipeline
4. Results from all tasks are assembled into a structured output
5. Final output is saved as JSON and optionally as Markdown

The JSON output format follows a structured schema that includes:
- Page information (number, dimensions)
- Layout detection results
- Text content from OCR
- Formulas in LaTeX format
- Table structures

Sources: [docs/en/project/pdf_extract.rst:11-22](), [docs/zh_cn/project/pdf_extract.rst:11-22]()

## Supported Models and Tasks

PDF-Extract-Kit integrates several state-of-the-art models for different document processing tasks. The modular design allows models to be swapped or updated without changing the overall architecture.

| Task Type | Description | Supported Models |
|-----------|-------------|-----------------|
| Layout Detection | Locates document elements (text, tables, formulas, etc.) | DocLayout-YOLO, YOLO-v10, LayoutLMv3 |
| Formula Detection | Identifies formulas in documents | YOLOv8 |
| Formula Recognition | Converts formula images to LaTeX | UniMERNet |
| OCR | Extracts text content | PaddleOCR |
| Table Recognition | Converts tables to structured formats | PaddleOCR+TableMaster, StructEqTable |
| Reading Order | Sorts text paragraphs logically | Coming soon |

Each model is registered with the system and can be selected through configuration, allowing users to choose the most appropriate model for their specific needs.

Sources: [README.md:40-50]()

## Extension and Customization

The modular architecture of PDF-Extract-Kit allows for extension and customization in several ways:

1. **Adding new models**: New models can be added by implementing the base model interface and registering with the MODEL_REGISTRY
2. **Adding new tasks**: New document processing tasks can be added by implementing the BaseTask interface and registering with the TASK_REGISTRY
3. **Custom pipelines**: Custom processing pipelines can be defined through YAML configuration without changing code
4. **Parameter tuning**: Model behavior can be fine-tuned through configuration parameters

This flexibility enables PDF-Extract-Kit to be adapted for various document processing needs while maintaining a consistent architecture.

Sources: [README.md:35-39]()

---

