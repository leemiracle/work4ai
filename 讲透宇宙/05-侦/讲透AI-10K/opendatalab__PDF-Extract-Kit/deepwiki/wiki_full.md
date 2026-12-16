# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [requirements-cpu.txt](requirements-cpu.txt)
- [requirements.txt](requirements.txt)

</details>



PDF-Extract-Kit is a powerful open-source toolkit designed to efficiently extract high-quality content from complex and diverse PDF documents. It integrates state-of-the-art models for document parsing tasks such as layout detection, formula detection, formula recognition, OCR, and table recognition through a modular architecture. This toolkit enables users to process various document types including academic papers, textbooks, research reports, and financial reports with high accuracy.

For information on how to install and configure the toolkit, see [Installation and Setup](#2).

## Key Features

- **Integration of Leading Document Parsing Models**: Incorporates state-of-the-art models for layout detection, formula detection, formula recognition, OCR, and table recognition.
- **High-Quality Parsing Across Diverse Documents**: Fine-tuned with diverse document annotation data to deliver high-quality results across various complex document types.
- **Modular Design**: The flexible modular design allows users to easily combine and construct various applications by modifying configuration files with minimal code.
- **Comprehensive Evaluation Benchmarks**: Provides diverse and comprehensive PDF evaluation benchmarks, enabling users to choose the most suitable model based on evaluation results.

Sources: [README.md:25-31]()

## System Architecture

PDF-Extract-Kit follows a modular architecture where PDF documents are processed through specialized tasks, producing structured output that can be used for various applications.

**System Architecture Diagram**
```mermaid
graph TD
    subgraph "PDF-Extract-Kit Pipeline"
        PDF["PDF Document"] --> PDFProc["PDF Processor"]
        PDFProc --> Images["Page Images"]
        
        Images --> TaskSystem["Task System"]
        
        subgraph "Task Registry System"
            LDT["LayoutDetectionTask"]
            FDT["FormulaDetectionTask"]
            FRT["FormulaRecognitionTask"]
            OCRT["OCRTask"]
            TRT["TableParsingTask"]
            RO["Reading Order (Coming Soon)"]
        end
        
        TaskSystem --> Results["Structured Results"]
        Results --> Applications["Applications\n(PDF2Markdown, DocQA, etc.)"]
    end
```

Sources: [README.md:23-40]()

## Core Components and Task System

PDF-Extract-Kit organizes document parsing capabilities into distinct tasks, each addressing a specific aspect of document understanding. Each task is implemented as a class that is registered in a central registry for easy access and configuration.

**Task and Model Registry System**
```mermaid
graph TD
    subgraph "Registration System"
        MR["MODEL_REGISTRY"]
        TR["TASK_REGISTRY"]
    end
    
    subgraph "Models"
        LD1["LayoutDetectionYOLO"]
        LD2["LayoutDetectionLayoutlmv3"] 
        FD["FormulaDetectionYOLO"]
        FR["FormulaRecognitionUniMERNet"]
        OCR["OCR_PPOCR"]
        TP["TableParsingStructEqTable"]
    end
    
    LD1 -->|"register('layout_detection_yolo')"| MR
    LD2 -->|"register('layout_detection_layoutlmv3')"| MR
    FD -->|"register('formula_detection_yolo')"| MR
    FR -->|"register('formula_recognition_unimernet')"| MR
    OCR -->|"register('ocr_ppocr')"| MR
    TP -->|"register('table_parsing_struct_eqtable')"| MR
    
    subgraph "Tasks"
        T1["LayoutDetectionTask"] -->|"register('layout_detection')"| TR
        T2["FormulaDetectionTask"] -->|"register('formula_detection')"| TR
        T3["FormulaRecognitionTask"] -->|"register('formula_recognition')"| TR
        T4["OCRTask"] -->|"register('ocr')"| TR
        T5["TableParsingTask"] -->|"register('table_parsing')"| TR
    end
```

Sources: [README.md:40-49]()

### Task Types and Supported Models

The following table summarizes the main tasks supported by PDF-Extract-Kit and their corresponding models:

| **Task Type** | **Description** | **Models** |
|---------------|-----------------|------------|
| **Layout Detection** | Locates different elements in a document: images, tables, text, titles, formulas | `DocLayout-YOLO`, `YOLO-v10`, `LayoutLMv3` |
| **Formula Detection** | Locates formulas in documents: inline and block formulas | `YOLOv8` |
| **Formula Recognition** | Recognizes formula images into LaTeX source code | `UniMERNet` |
| **OCR** | Extracts text content from images (includes location and recognition) | `PaddleOCR` |
| **Table Recognition** | Recognizes table images into corresponding source code (LaTeX/HTML/Markdown) | `PaddleOCR+TableMaster`, `StructEqTable` |
| **Reading Order** | Sorts and concatenates discrete text paragraphs | Coming Soon! |

Sources: [README.md:42-49]()

## Execution Flow

PDF-Extract-Kit provides dedicated scripts and configuration files for each task, allowing flexible execution and integration of tasks into more complex workflows.

**Execution Flow Diagram**
```mermaid
graph LR
    subgraph "Scripts"
        LD_S["layout_detection.py"]
        FD_S["formula_detection.py"]
        FR_S["formula_recognition.py"]
        OCR_S["ocr.py"]
        TR_S["table_parsing.py"]
    end
    
    subgraph "Configs"
        LD_C["layout_detection.yaml"]
        FD_C["formula_detection.yaml"]
        FR_C["formula_recognition.yaml"]
        OCR_C["ocr.yaml"]
        TR_C["table_parsing.yaml"]
    end
    
    LD_S --> LD_C
    FD_S --> FD_C
    FR_S --> FR_C
    OCR_S --> OCR_C
    TR_S --> TR_C
    
    subgraph "Project Integration"
        P2M["pdf2markdown.yaml"]
        RP["run_project.py"]
    end
    
    LD_C -.-> P2M
    FD_C -.-> P2M
    FR_C -.-> P2M
    OCR_C -.-> P2M
    TR_C -.-> P2M
    P2M --> RP
```

Sources: [README.md:89-140]()

## Data Processing Pipeline

The data flow through the processing pipeline illustrates how PDF documents are transformed into structured content:

**Data Flow Diagram**
```mermaid
flowchart TD
    PDF["PDF Document"] --> PDFtoImages["PDF to Images"]
    PDFtoImages --> LayoutDet["Layout Detection"]
    
    LayoutDet --> |"Text Regions"| OCR["OCR"]
    LayoutDet --> |"Formula Regions"| FormulaDet["Formula Detection"]
    LayoutDet --> |"Table Regions"| TableRec["Table Recognition"]
    
    FormulaDet --> FormulaRec["Formula Recognition"]
    
    OCR --> |"Text Content"| Results["Results Assembly"]
    FormulaRec --> |"LaTeX Formulas"| Results
    TableRec --> |"Table Structure"| Results
    
    Results --> Output["Structured Output\n(Markdown/JSON)"]
```

Sources: [README.md:25-36]()

## Applications and Use Cases

PDF-Extract-Kit can be used for various applications, including:

- **PDF to Markdown Conversion**: Converting PDF documents to structured Markdown format
- **Document Q&A**: Building question-answering systems for document understanding
- **Document Translation**: Translating documents while preserving their structure
- **Custom Document Processing Pipelines**: Creating specialized document processing workflows

For users specifically interested in high-quality document content extraction (e.g., converting PDFs to Markdown), the PDF-Extract-Kit team also provides [MinerU](https://github.com/opendatalab/MinerU), which combines the high-quality predictions from PDF-Extract-Kit with specialized engineering optimizations for more convenient and efficient content extraction.

Sources: [README.md:34-36](), [README.md:143-144]()

## Dependencies

PDF-Extract-Kit has the following core dependencies:

- `omegaconf`: For configuration management
- `PyMuPDF`: For PDF processing
- `ultralytics`: For YOLO-based detection models
- `doclayout-yolo`: For layout detection
- `unimernet`: For formula recognition
- `paddlepaddle` and `paddleocr`: For OCR capabilities
- `struct-eqtable`: For table recognition
- `lmdeploy`: For model deployment

Sources: [requirements.txt:1-10](), [requirements-cpu.txt:1-9]()

For detailed instructions on installation, model weights download, and usage, see [Installation and Setup](#2).

For a deeper understanding of the system architecture and component interactions, see [System Architecture](#3).

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_zh-CN.md](README_zh-CN.md)
- [docs/en/get_started/installation.rst](docs/en/get_started/installation.rst)
- [docs/zh_cn/_build/doctrees/get_started/installation.doctree](docs/zh_cn/_build/doctrees/get_started/installation.doctree)
- [docs/zh_cn/_build/doctrees/get_started/pretrained_model.doctree](docs/zh_cn/_build/doctrees/get_started/pretrained_model.doctree)
- [docs/zh_cn/_build/doctrees/get_started/quickstart.doctree](docs/zh_cn/_build/doctrees/get_started/quickstart.doctree)
- [docs/zh_cn/_build/html/_sources/get_started/installation.rst](docs/zh_cn/_build/html/_sources/get_started/installation.rst)
- [docs/zh_cn/_build/html/_sources/get_started/quickstart.rst](docs/zh_cn/_build/html/_sources/get_started/quickstart.rst)
- [docs/zh_cn/_build/html/get_started/installation.html](docs/zh_cn/_build/html/get_started/installation.html)
- [docs/zh_cn/_build/html/get_started/quickstart.html](docs/zh_cn/_build/html/get_started/quickstart.html)
- [docs/zh_cn/_build/html/index.html](docs/zh_cn/_build/html/index.html)
- [docs/zh_cn/get_started/installation.rst](docs/zh_cn/get_started/installation.rst)
- [requirements-cpu.txt](requirements-cpu.txt)
- [requirements.txt](requirements.txt)

</details>



This page provides comprehensive instructions for installing PDF-Extract-Kit and setting up your environment with all necessary dependencies and model weights. For information about the overall system architecture, see [System Architecture](#3).

## 1. System Requirements

Before installing PDF-Extract-Kit, ensure your system meets the following requirements:

| Requirement | Description |
|-------------|-------------|
| Python | Version 3.10 |
| GPU (Optional) | NVIDIA GPU with CUDA support for optimal performance |
| CPU-only | Possible but with reduced performance |
| RAM | Minimum 8GB, 16GB recommended for large PDFs |
| Disk Space | At least 10GB for code, dependencies, and models |

Sources: [requirements.txt](), [requirements-cpu.txt]()

## 2. Installation Process

### 2.1 Installation Overview

Below is the high-level installation flow for PDF-Extract-Kit:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Set Up Environment"]
    B --> C["Install Dependencies"]
    C --> D["Download Model Weights"]
    D --> E["Verification"]
    
    subgraph "Environment Setup"
        B1["Create Conda Environment"]
        B2["Activate Environment"]
    end
    
    subgraph "Install Dependencies"
        C1["GPU Version"]
        C2["CPU Version"]
    end
    
    B --> B1
    B1 --> B2
    
    C --> C1
    C --> C2
```

Sources: [README_zh-CN.md:97-107]()

### 2.2 Environment Setup

PDF-Extract-Kit recommends using a dedicated conda environment with Python 3.10:

```bash
conda create -n pdf-extract-kit-1.0 python=3.10
conda activate pdf-extract-kit-1.0
```

Sources: [README_zh-CN.md:99-101](), [docs/zh_cn/get_started/installation.rst:14-18]()

### 2.3 Installing Dependencies

PDF-Extract-Kit provides two dependency sets depending on your hardware configuration:

#### For GPU Environment (Recommended)

```bash
pip install -r requirements.txt
```

#### For CPU-only Environment

```bash
pip install -r requirements-cpu.txt
```

Sources: [README_zh-CN.md:102-105](), [docs/zh_cn/get_started/installation.rst:22-27]()

#### Special Installation Notes

If you encounter issues installing `doclayout-yolo`, use the following command:

```bash
pip install doclayout-yolo==0.0.2 --extra-index-url=https://pypi.org/simple
```

Sources: [README_zh-CN.md:106-107]()

### 2.4 Dependency Structure

PDF-Extract-Kit's dependencies are organized according to different processing tasks:

```mermaid
flowchart TD
    PDF["PDF-Extract-Kit"] --> Core["Core Dependencies"]
    PDF --> Model["Model-Specific Dependencies"]
    
    subgraph "Core Dependencies"
        Dep1["omegaconf"]
        Dep2["matplotlib"]
        Dep3["PyMuPDF"]
    end
    
    subgraph "Model-Specific Dependencies"
        Task1["Layout Detection"]
        Task2["Formula Detection"]
        Task3["Formula Recognition"]
        Task4["OCR"]
        Task5["Table Recognition"]
    end
    
    Task1 --> LD1["ultralytics>=8.2.85"]
    Task1 --> LD2["doclayout-yolo==0.0.2"]
    
    Task2 --> FD1["ultralytics>=8.2.85"]
    
    Task3 --> FR1["unimernet==0.2.1"]
    
    Task4 --> OCR1["paddlepaddle-gpu/paddlepaddle"]
    Task4 --> OCR2["paddleocr==2.7.3"]
    
    Task5 --> TR1["struct-eqtable"]
```

Sources: [requirements.txt:1-10](), [requirements-cpu.txt:1-9](), [docs/zh_cn/get_started/installation.rst:30-37]()

## 3. Downloading Model Weights

PDF-Extract-Kit requires pre-trained model weights for various tasks. These weights are hosted on both HuggingFace and ModelScope platforms.

### 3.1 Using `snapshot_download` (Recommended)

#### From HuggingFace

```python
from huggingface_hub import snapshot_download

# Download all model weights
snapshot_download(repo_id='opendatalab/pdf-extract-kit-1.0', local_dir='./', max_workers=20)

# Or download only specific model weights (e.g., formula detection)
snapshot_download(repo_id='opendatalab/pdf-extract-kit-1.0', local_dir='./', 
                  allow_patterns='models/MFD/YOLO/*')
```

To improve download speed, you can set:

```bash
export HF_HUB_ENABLE_HF_TRANSFER=1
```

Sources: [docs/zh_cn/_build/doctrees/get_started/pretrained_model.doctree:11-14]()

#### From ModelScope

```python
from modelscope import snapshot_download

# Download all model weights
snapshot_download(model_id='opendatalab/pdf-extract-kit-1.0', cache_dir='./')

# Or download only specific model weights
snapshot_download(model_id='opendatalab/pdf-extract-kit-1.0', cache_dir='./', 
                  allow_patterns='models/MFD/YOLO/*')
```

Sources: [docs/zh_cn/_build/doctrees/get_started/pretrained_model.doctree:34-36]()

### 3.2 Using Git LFS

```bash
git lfs install
# From HuggingFace
git lfs clone https://huggingface.co/opendatalab/pdf-extract-kit-1.0
# From ModelScope
git clone https://www.modelscope.cn/opendatalab/pdf-extract-kit-1.0.git
```

Sources: [docs/zh_cn/_build/doctrees/get_started/pretrained_model.doctree:59-62]()

## 4. Model Weight Organization

After downloading, the model weights will be organized in the following structure:

```mermaid
flowchart TD
    Models["models/"] --> Layout["LayoutDetection/"]
    Models --> MFD["MFD/"]
    Models --> Formula["FormulaRecognition/"]
    Models --> OCR["OCR/"]
    Models --> Table["TableRecognition/"]
    
    Layout --> DocYOLO["DocLayout-YOLO/"]
    Layout --> YOLOv10["YOLOv10/"]
    Layout --> LayoutLMv3["LayoutLMv3/"]
    
    MFD --> YOLO["YOLO/"]
    
    Formula --> UniMERNet["UniMERNet/"]
    
    OCR --> PaddleOCR["PaddleOCR/"]
    
    Table --> TableMaster["PaddleOCR+TableMaster/"]
    Table --> StructEqTable["StructEqTable/"]
```

This organization mirrors the modular task structure of PDF-Extract-Kit, with separate models for each processing task.

Sources: [README_zh-CN.md:42-49]()

## 5. Verification and Basic Usage

After installation and model weight download, verify your setup by running example scripts.

### 5.1 Layout Detection Example

```bash
python scripts/layout_detection.py --config=configs/layout_detection.yaml
```

Results will be saved to the `outputs/layout_detection` directory.

Sources: [README_zh-CN.md:117-120](), [docs/zh_cn/_build/doctrees/get_started/quickstart.doctree:15-20]()

### 5.2 Formula Detection Example

```bash
python scripts/formula_detection.py --config=configs/formula_detection.yaml
```

Results will be saved to the `outputs/formula_detection` directory.

Sources: [README_zh-CN.md:124-125](), [docs/zh_cn/_build/doctrees/get_started/quickstart.doctree:33-35]()

### 5.3 OCR Example

```bash
python scripts/ocr.py --config=configs/ocr.yaml
```

Results will be saved to the `outputs/ocr` directory.

Sources: [README_zh-CN.md:131-134]()

### 5.4 Formula Recognition Example

```bash
python scripts/formula_recognition.py --config=configs/formula_recognition.yaml
```

Results will be saved to the `outputs/formula_recognition` directory.

Sources: [README_zh-CN.md:139-142]()

### 5.5 Table Recognition Example

```bash
python scripts/table_parsing.py --config configs/table_parsing.yaml
```

Results will be saved to the `outputs/table_parsing` directory.

Sources: [README_zh-CN.md:148-150]()

## 6. Troubleshooting

Common issues and solutions:

| Issue | Solution |
|-------|----------|
| CUDA/GPU Issues | Ensure compatible CUDA drivers are installed |
| CPU-only Environment | Use `requirements-cpu.txt` |
| doclayout-yolo Installation | Use `pip install doclayout-yolo==0.0.2 --extra-index-url=https://pypi.org/simple` |
| Slow Model Downloads | Try Git LFS method or set `export HF_HUB_ENABLE_HF_TRANSFER=1` |
| Memory Issues | Close other applications or use a machine with more RAM |

For more detailed information on using each component, see:
- [Layout Detection](#4.1)
- [Formula Detection and Recognition](#4.2)
- [OCR](#4.3)
- [Table Recognition](#4.4)
- [PDF to Markdown Conversion](#5)

Sources: [README_zh-CN.md:104-107]()

---

# Page: System Architecture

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

# Page: Task System and Registry

# Task System and Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pdf_extract_kit/tasks/base_task.py](pdf_extract_kit/tasks/base_task.py)
- [pdf_extract_kit/tasks/formula_detection/models/yolo.py](pdf_extract_kit/tasks/formula_detection/models/yolo.py)
- [pdf_extract_kit/tasks/layout_detection/__init__.py](pdf_extract_kit/tasks/layout_detection/__init__.py)
- [pdf_extract_kit/tasks/table_parsing/__init__.py](pdf_extract_kit/tasks/table_parsing/__init__.py)
- [pdf_extract_kit/tasks/table_parsing/models/struct_eqtable.py](pdf_extract_kit/tasks/table_parsing/models/struct_eqtable.py)
- [pdf_extract_kit/tasks/table_parsing/task.py](pdf_extract_kit/tasks/table_parsing/task.py)

</details>



## Purpose and Scope

This document describes the Task System and Registry architecture in PDF-Extract-Kit. This architecture provides a flexible and extensible framework for registering, discovering, and organizing the various document processing tasks and model implementations. The registry pattern enables dynamic component loading based on configuration, allowing users to easily swap between different model implementations for the same task.

For information about specific tasks like Layout Detection or OCR, see their respective documentation in the [Core Components](#4) section.

## Registry Pattern Overview

PDF-Extract-Kit implements a registry pattern with two main registries:

1. `MODEL_REGISTRY`: Stores and manages all model implementations
2. `TASK_REGISTRY`: Stores and manages all task definitions

These registries enable dynamic loading of components based on configuration, allowing clean separation between task definitions and their specific model implementations.

```mermaid
graph TD
    subgraph "Registry System"
        MR["MODEL_REGISTRY"]
        TR["TASK_REGISTRY"]
    end
    
    subgraph "Task Definitions"
        LDT["LayoutDetectionTask"] --> |"register('layout_detection')"| TR
        FDT["FormulaDetectionTask"] --> |"register('formula_detection')"| TR
        OCRT["OCRTask"] --> |"register('ocr')"| TR
        TPT["TableParsingTask"] --> |"register('table_parsing')"| TR
    end
    
    subgraph "Model Implementations"
        LDY["LayoutDetectionYOLO"] --> |"register('layout_detection_yolo')"| MR
        FDY["FormulaDetectionYOLO"] --> |"register('formula_detection_yolo')"| MR
        TPM["TableParsingStructEqTable"] --> |"register('table_parsing_struct_eqtable')"| MR
    end
    
    C["Configuration"] --> |"specifies task/model"| E["Execution"]
    MR --> |"provides model class"| E
    TR --> |"provides task class"| E
```

Sources: [pdf_extract_kit/registry/registry.py](), [pdf_extract_kit/tasks/layout_detection/__init__.py:1-10](), [pdf_extract_kit/tasks/table_parsing/__init__.py:1-8]()

## Model Registry

The `MODEL_REGISTRY` is a central repository for all model implementations. Models register themselves with unique identifiers using a decorator pattern:

```mermaid
graph TD
    MR["MODEL_REGISTRY"]
    
    subgraph "Model Implementations"
        LDY["LayoutDetectionYOLO"] --> |"register('layout_detection_yolo')"| MR
        FDY["FormulaDetectionYOLO"] --> |"register('formula_detection_yolo')"| MR
        FRU["FormulaRecognitionUniMERNet"] --> |"register('formula_recognition_unimernet')"| MR
        OCRP["OCR_PPOCR"] --> |"register('ocr_ppocr')"| MR
        TRSE["TableParsingStructEqTable"] --> |"register('table_parsing_struct_eqtable')"| MR
    end
```

Each model implementation is responsible for providing a `predict()` method with task-specific functionality. Models are initialized with configuration parameters that control their behavior.

Example model registration:

```python
@MODEL_REGISTRY.register('formula_detection_yolo')
class FormulaDetectionYOLO:
    def __init__(self, config):
        # Initialize model with configuration
        
    def predict(self, images, result_path, image_ids=None):
        # Model-specific implementation
```

Sources: [pdf_extract_kit/tasks/formula_detection/models/yolo.py:12-76](), [pdf_extract_kit/tasks/table_parsing/models/struct_eqtable.py:8-52]()

## Task Registry

The `TASK_REGISTRY` stores all task implementations. Each task represents a specific document processing capability (e.g., layout detection, formula recognition) and manages the execution flow for that capability.

```mermaid
graph TD
    TR["TASK_REGISTRY"]
    
    subgraph "Task Implementations"
        LDT["LayoutDetectionTask"] --> |"register('layout_detection')"| TR
        FDT["FormulaDetectionTask"] --> |"register('formula_detection')"| TR
        FRT["FormulaRecognitionTask"] --> |"register('formula_recognition')"| TR
        OCRT["OCRTask"] --> |"register('ocr')"| TR
        TPT["TableParsingTask"] --> |"register('table_parsing')"| TR
    end
```

Tasks are initialized with a model instance and provide a standardized interface for executing that model on input data.

Example task registration:

```python
@TASK_REGISTRY.register("table_parsing")
class TableParsingTask(BaseTask):
    def __init__(self, model):
        super().__init__(model)

    def predict(self, input_data, result_path, **kwargs):
        images = self.load_images(input_data)
        return self.model.predict(images, result_path, **kwargs)
```

Sources: [pdf_extract_kit/tasks/table_parsing/task.py:5-13]()

## BaseTask Class

All task implementations inherit from the `BaseTask` class, which provides common functionality such as loading images from various sources. This ensures consistent behavior across different task implementations while allowing task-specific customization.

```mermaid
classDiagram
    BaseTask <|-- LayoutDetectionTask
    BaseTask <|-- FormulaDetectionTask
    BaseTask <|-- FormulaRecognitionTask
    BaseTask <|-- OCRTask
    BaseTask <|-- TableParsingTask
    
    class BaseTask {
        +model
        +load_images(input_data)
        +load_pdf_images(input_data)
    }
    
    class LayoutDetectionTask {
        +predict(input_data, result_path)
    }
    
    class TableParsingTask {
        +predict(input_data, result_path)
    }
```

The `BaseTask` class provides:

1. `load_images()`: Loads images from a file or directory path
2. `load_pdf_images()`: Extracts images from PDF files

Task implementations only need to implement their task-specific logic, typically in the `predict()` method.

Sources: [pdf_extract_kit/tasks/base_task.py:5-80]()

## Registration and Instantiation Flow

The following diagram illustrates how models and tasks are registered and instantiated during execution:

```mermaid
sequenceDiagram
    participant Conf as Configuration
    participant MR as MODEL_REGISTRY
    participant TR as TASK_REGISTRY
    participant Model as Model Class
    participant Task as Task Class
    
    Note over MR: During import time
    Note over MR: Models self-register using decorator
    
    Note over TR: During import time
    Note over TR: Tasks self-register using decorator
    
    Note over Conf: During runtime
    Conf->>MR: Get model class by ID (e.g., "table_parsing_struct_eqtable")
    MR-->>Conf: Return model class (TableParsingStructEqTable)
    Conf->>Model: Instantiate with config
    Model-->>Conf: Return model instance
    
    Conf->>TR: Get task class by ID (e.g., "table_parsing")
    TR-->>Conf: Return task class (TableParsingTask)
    Conf->>Task: Instantiate with model instance
    Task-->>Conf: Return task instance
    
    Conf->>Task: Execute predict() method
```

This registration and instantiation flow enables configuration-driven execution, where users can specify which models and tasks to use in YAML files.

Sources: [pdf_extract_kit/tasks/formula_detection/models/yolo.py:12-76](), [pdf_extract_kit/tasks/table_parsing/task.py:5-13]()

## Configuration Example

The registry system enables configuration-driven execution. A typical configuration specifies:

1. Which task to use (e.g., `table_parsing`)
2. Which model implementation to use (e.g., `table_parsing_struct_eqtable`)
3. Model-specific parameters

Example YAML configuration:

```yaml
task: table_parsing
model: table_parsing_struct_eqtable
model_config:
  model_path: models/struct_eqtable/model_weights
  max_new_tokens: 1024
  flash_attn: true
  output_format: latex
```

This configuration instructs the system to:
1. Use the `TableParsingTask` (registered as `table_parsing`)
2. With the `TableParsingStructEqTable` model (registered as `table_parsing_struct_eqtable`)
3. Configured with the specified parameters

Sources: [pdf_extract_kit/tasks/table_parsing/models/struct_eqtable.py:8-52]()

## Adding New Tasks and Models

To extend PDF-Extract-Kit with new tasks or models:

1. **New Task**:
   - Create a new class that inherits from `BaseTask`
   - Register it with `TASK_REGISTRY` using the appropriate decorator
   - Implement the required methods (typically `predict()`)

2. **New Model**:
   - Create a new model class
   - Register it with `MODEL_REGISTRY` using the appropriate decorator
   - Implement the required methods (typically `__init__()` and `predict()`)

The registry system automatically makes these new components available for use in configurations.

## Summary

The Task System and Registry in PDF-Extract-Kit provides:

1. **Modularity**: Tasks and models are defined in separate modules
2. **Extensibility**: New tasks and models can be added without modifying the core system
3. **Configuration-driven execution**: Components can be swapped via configuration
4. **Consistent interface**: The `BaseTask` class ensures a consistent API across all tasks

This architecture is a key enabler of PDF-Extract-Kit's flexibility and adaptability to different document processing needs.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [requirements-cpu.txt](requirements-cpu.txt)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides a technical overview of the core task components within PDF-Extract-Kit. These specialized components work together to extract structured content from PDF documents. For information about how these components are organized in the system architecture, see [System Architecture](#3). For details on the registry system that manages these components, see [Task System and Registry](#3.1).

## Component Overview

PDF-Extract-Kit is organized around several specialized task components, each focused on extracting specific types of content from documents:

```mermaid
graph TD
    subgraph "Core Components"
        LD["Layout Detection"]
        FD["Formula Detection"]
        FR["Formula Recognition"]
        OCR["OCR"]
        TR["Table Recognition"]
        RO["Reading Order (Coming Soon)"]
    end
    
    subgraph "Implementation"
        LD --- LD_S["layout_detection.py"]
        LD --- LD_C["layout_detection.yaml"]
        
        FD --- FD_S["formula_detection.py"]
        FD --- FD_C["formula_detection.yaml"]
        
        FR --- FR_S["formula_recognition.py"]
        FR --- FR_C["formula_recognition.yaml"]
        
        OCR --- OCR_S["ocr.py"]
        OCR --- OCR_C["ocr.yaml"]
        
        TR --- TR_S["table_parsing.py"]
        TR --- TR_C["table_parsing.yaml"]
    end
    
    subgraph "Model Options"
        LD --> LD_M["DocLayout-YOLO<br>YOLO-v10<br>LayoutLMv3"]
        FD --> FD_M["YOLOv8_ft"]
        FR --> FR_M["UniMERNet"]
        OCR --> OCR_M["PaddleOCR"]
        TR --> TR_M["PaddleOCR+TableMaster<br>StructEqTable"]
    end
```

Sources: README.md:40-49, scripts/layout_detection.py, scripts/formula_detection.py, scripts/formula_recognition.py, scripts/ocr.py, scripts/table_parsing.py

## Task Components in Detail

### Layout Detection

The Layout Detection component identifies and classifies different elements in a document, providing the structural foundation for the entire extraction pipeline.

**Available Models:**
- **DocLayout-YOLO** (default): Optimized for accuracy and speed in document layout analysis
- **YOLO-v10**: A fine-tuned YOLO model for document layout detection
- **LayoutLMv3**: A multimodal model combining text and layout information

**Implementation:**
- Script: `scripts/layout_detection.py`
- Configuration: `configs/layout_detection.yaml`
- Dependencies: `doclayout-yolo`, `ultralytics`

**Output:**
- Bounding boxes with classification labels for different document elements (text, tables, formulas, figures, etc.)

**Usage Example:**
```bash
python scripts/layout_detection.py --config=configs/layout_detection.yaml
```

Sources: README.md:44, README.md:109-120, requirements.txt:4-5

### Formula Detection

The Formula Detection component locates mathematical formulas within documents, distinguishing between inline formulas (within text) and block formulas (standalone).

**Available Models:**
- **YOLOv8_ft**: A fine-tuned YOLOv8 model specialized for formula detection

**Implementation:**
- Script: `scripts/formula_detection.py`
- Configuration: `configs/formula_detection.yaml`
- Dependencies: `ultralytics`

**Output:**
- Bounding boxes specifically identifying formula regions

**Usage Example:**
```bash
python scripts/formula_detection.py --config=configs/formula_detection.yaml
```

Sources: README.md:45, README.md:122-127, requirements.txt:4

### Formula Recognition

The Formula Recognition component converts identified formula images into LaTeX code, making mathematical content machine-readable and reusable.

**Available Models:**
- **UniMERNet**: A universal network for real-world mathematical expression recognition

**Implementation:**
- Script: `scripts/formula_recognition.py`
- Configuration: `configs/formula_recognition.yaml`
- Dependencies: `unimernet`

**Output:**
- LaTeX code corresponding to the input formula images

**Usage Example:**
```bash
python scripts/formula_recognition.py --config=configs/formula_recognition.yaml
```

Sources: README.md:46, README.md:138-143, requirements.txt:6

### OCR (Optical Character Recognition)

The OCR component extracts text content from document images, handling both localization and recognition of text.

**Available Models:**
- **PaddleOCR**: A comprehensive OCR toolkit with high accuracy for multiple languages

**Implementation:**
- Script: `scripts/ocr.py`
- Configuration: `configs/ocr.yaml`
- Dependencies: `paddleocr`, `paddlepaddle-gpu` (or `paddlepaddle` for CPU)

**Output:**
- Extracted text with position information

**Usage Example:**
```bash
python scripts/ocr.py --config=configs/ocr.yaml
```

Sources: README.md:47, README.md:130-135, requirements.txt:7-8

### Table Recognition

The Table Recognition component identifies and parses tables within documents, converting table images to structured formats.

**Available Models:**
- **PaddleOCR+TableMaster**: Combines PaddleOCR and TableMaster for table recognition
- **StructEqTable**: High-efficiency toolkit for converting table images to various formats

**Implementation:**
- Script: `scripts/table_parsing.py`
- Configuration: `configs/table_parsing.yaml`
- Dependencies: `struct-eqtable`, `paddleocr`

**Output:**
- Structured table data in LaTeX, HTML, or Markdown format

**Usage Example:**
```bash
python scripts/table_parsing.py --config configs/table_parsing.yaml
```

Sources: README.md:48, README.md:146-151, requirements.txt:9

### Reading Order (Coming Soon)

The Reading Order component will sort and concatenate discrete text paragraphs to determine the correct reading sequence, improving the flow of extracted content.

Sources: README.md:49

## Component Integration and Data Flow

The components in PDF-Extract-Kit work together in a pipeline to process PDF documents:

```mermaid
flowchart TD
    PDF["PDF Document"] --> PDFtoImages["PDF to Images Conversion (PyMuPDF)"]
    PDFtoImages --> LayoutDetection["Layout Detection Task"]
    
    LayoutDetection --> |"Text Regions"| OCR["OCR Task"]
    LayoutDetection --> |"Formula Regions"| FormulaDetection["Formula Detection Task"]
    LayoutDetection --> |"Table Regions"| TableRecognition["Table Parsing Task"]
    
    FormulaDetection --> FormulaRecognition["Formula Recognition Task"]
    
    OCR --> |"Text Content"| ResultsAssembly["Results Assembly"]
    FormulaRecognition --> |"LaTeX Formulas"| ResultsAssembly
    TableRecognition --> |"Structured Tables"| ResultsAssembly
    
    ResultsAssembly --> Output["Structured Output (JSON/Markdown)"]
```

This pipeline illustrates the typical data flow:

1. **PDF Conversion**: PDF documents are converted to images using PyMuPDF
2. **Layout Detection**: Images are analyzed to identify different content regions
3. **Specialized Processing**: Each region type is processed by the appropriate component
4. **Results Assembly**: Outputs from each component are combined into a coherent structure
5. **Output Generation**: The assembled results are formatted as JSON or Markdown

Sources: requirements.txt:3, README.md:25-31

## Configuration System

Each component in PDF-Extract-Kit is configured through dedicated YAML files that control input/output paths, model selection, and processing parameters. The following table summarizes the configuration files for each component:

| Component | Configuration File | Key Parameters |
|-----------|-------------------|----------------|
| Layout Detection | `configs/layout_detection.yaml` | Model type, confidence threshold, classes |
| Formula Detection | `configs/formula_detection.yaml` | Model path, confidence threshold |
| Formula Recognition | `configs/formula_recognition.yaml` | Model path, tokenizer settings |
| OCR | `configs/ocr.yaml` | Language settings, recognition parameters |
| Table Recognition | `configs/table_parsing.yaml` | Model type, output format settings |

For integrated execution, project-level configuration files (e.g., `projects/pdf2markdown.yaml`) can be used to coordinate multiple components through `run_project.py`.

Sources: README.md:109-151

## Model Registry and Loading Mechanism

PDF-Extract-Kit uses a registry pattern to organize and load task implementations and models:

```mermaid
graph TD
    subgraph "Registry System"
        MR["MODEL_REGISTRY"]
        TR["TASK_REGISTRY"]
    end
    
    subgraph "Task Classes"
        LDT["LayoutDetectionTask"] --> |"register('layout_detection')"| TR
        FDT["FormulaDetectionTask"] --> |"register('formula_detection')"| TR
        FRT["FormulaRecognitionTask"] --> |"register('formula_recognition')"| TR
        OCRT["OCRTask"] --> |"register('ocr')"| TR
        TPT["TableParsingTask"] --> |"register('table_parsing')"| TR
    end
    
    subgraph "Model Implementations"
        LDY["LayoutDetectionYOLO"] --> |"register('layout_detection_doclayout_yolo')"| MR
        LDU["LayoutDetectionUltralytics"] --> |"register('layout_detection_yolo')"| MR
        LDL["LayoutDetectionLayoutlmv3"] --> |"register('layout_detection_layoutlmv3')"| MR
        FDY["FormulaDetectionYOLO"] --> |"register('formula_detection_yolo')"| MR
        FRU["FormulaRecognitionUniMERNet"] --> |"register('formula_recognition_unimernet')"| MR
        OCRP["OCR_PPOCR"] --> |"register('ocr_ppocr')"| MR
        TPSE["TableParsingStructEqTable"] --> |"register('table_parsing_struct_eqtable')"| MR
    end
    
    TR --> |"instantiate from config"| TaskInst["Task Instances"]
    MR --> |"instantiate from config"| ModelInst["Model Instances"]
    
    TaskInst --> |"uses"| ModelInst
```

This registry system enables:
- Dynamic loading of tasks and models based on configuration
- Easy extension with new model implementations
- Flexible component swapping without code changes

Sources: Diagram 4 in the provided materials

## Summary

PDF-Extract-Kit's core components provide a comprehensive set of tools for extracting structured content from PDF documents. Each component focuses on a specific aspect of document parsing, and they work together in a pipeline to transform unstructured PDF content into usable formats.

The modular design and registry system allow users to:
1. Use components individually for specific extraction tasks
2. Combine components for end-to-end document processing
3. Configure components through YAML files without code changes
4. Extend the system with new model implementations

For detailed information about installation and setup, see [Installation and Setup](#2). For specific examples of using these components, see [Example Usage](#8).

---

# Page: Layout Detection

# Layout Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/layout_detection.yaml](configs/layout_detection.yaml)
- [configs/layout_detection_layoutlmv3.yaml](configs/layout_detection_layoutlmv3.yaml)
- [configs/layout_detection_yolo.yaml](configs/layout_detection_yolo.yaml)
- [docs/en/algorithm/layout_detection.rst](docs/en/algorithm/layout_detection.rst)
- [docs/zh_cn/_build/doctrees/algorithm/layout_detection.doctree](docs/zh_cn/_build/doctrees/algorithm/layout_detection.doctree)
- [docs/zh_cn/algorithm/layout_detection.rst](docs/zh_cn/algorithm/layout_detection.rst)
- [pdf_extract_kit/tasks/layout_detection/models/layoutlmv3.py](pdf_extract_kit/tasks/layout_detection/models/layoutlmv3.py)
- [pdf_extract_kit/tasks/layout_detection/models/yolo.py](pdf_extract_kit/tasks/layout_detection/models/yolo.py)

</details>



Layout Detection is a foundational component in PDF-Extract-Kit that identifies and localizes different types of regions in a document, such as text blocks, figures, tables, and formulas. It serves as the first step in the document understanding pipeline, enabling subsequent specialized processing for each detected region type.

For information about formula detection and recognition, which builds upon layout detection results, see [Formula Detection and Recognition](#4.2).

## 1. Overview

Layout detection aims to divide a document page into meaningful regions by identifying structural elements like paragraphs, headings, images, tables, and mathematical formulas. This spatial segmentation is crucial for:

1. Directing elements to specialized processors (OCR for text, formula recognition for equations, etc.)
2. Preserving the document's logical structure
3. Enabling accurate content extraction and conversion

Within PDF-Extract-Kit, layout detection results feed into various downstream tasks including OCR, table recognition, and formula recognition as shown below:

```mermaid
flowchart TD
    PDF["PDF Document"] --> PDFImages["PDF to Images"]
    PDFImages --> LayoutDetection["Layout Detection"]
    
    LayoutDetection --> |"Text Regions"| OCR["OCR Processing"]
    LayoutDetection --> |"Formula Regions"| FormulaProcess["Formula Processing"]
    LayoutDetection --> |"Table Regions"| TableProcess["Table Processing"]
    
    OCR --> ContentAssembly["Content Assembly"]
    FormulaProcess --> ContentAssembly
    TableProcess --> ContentAssembly
    
    ContentAssembly --> OutputFormat["Structured Output\n(Markdown/JSON)"]
```

Sources: [docs/en/algorithm/layout_detection.rst:10-11](), [pdf_extract_kit/tasks/layout_detection/models/yolo.py:18-29]()

## 2. Supported Models

PDF-Extract-Kit offers three layout detection models, each with different performance characteristics:

| Model | Description | Speed | Accuracy | Model File |
|-------|-------------|-------|----------|------------|
| DocLayout-YOLO | Improved YOLO-v10 with better generalization and multi-scale detection | Fast | High | doclayout_yolo_ft.pt |
| YOLO-v10 | Base YOLO-v10 model | Fast | Moderate | yolov10l_ft.pt |
| LayoutLMv3 | OCR-aware layout understanding model | Slow | High | layoutlmv3_ft |

### 2.1 Model Implementation

The models are registered in the system using a registry pattern, allowing them to be configured and swapped easily:

```mermaid
classDiagram
    class MODEL_REGISTRY {
        +register(name)
        +get(name)
    }
    
    class LayoutDetectionYOLO {
        +id_to_names: dict
        +model: YOLO/YOLOv10
        +predict(images, result_path, image_ids)
    }
    
    class LayoutDetectionLayoutlmv3 {
        +id_to_names: dict
        +model: Layoutlmv3_Predictor
        +predict(images, result_path, image_ids)
    }
    
    MODEL_REGISTRY -- LayoutDetectionYOLO : registers "layout_detection_yolo"
    MODEL_REGISTRY -- LayoutDetectionLayoutlmv3 : registers "layout_detection_layoutlmv3"
```

Sources: [pdf_extract_kit/tasks/layout_detection/models/yolo.py:8-9](), [pdf_extract_kit/tasks/layout_detection/models/layoutlmv3.py:11-12]()

### 2.2 Detected Element Types

Both models can identify the following document elements:

| Class ID | Element Type | Description |
|----------|--------------|-------------|
| 0 | title | Document and section titles |
| 1 | plain text | Regular text content |
| 2 | abandon | Content to be ignored |
| 3 | figure | Images and diagrams |
| 4 | figure_caption | Captions for figures |
| 5 | table | Tabular data |
| 6 | table_caption | Captions for tables |
| 7 | table_footnote | Footnotes for tables |
| 8 | isolate_formula | Standalone mathematical formulas |
| 9 | formula_caption | Captions for formulas |

Sources: [pdf_extract_kit/tasks/layout_detection/models/yolo.py:18-29](), [pdf_extract_kit/tasks/layout_detection/models/layoutlmv3.py:21-32]()

## 3. Configuration Options

Layout Detection is configured through YAML files. The configuration specifies which model to use and its parameters.

### 3.1 DocLayout-YOLO / YOLO-v10 Configuration

```yaml
inputs: assets/demo/layout_detection
outputs: outputs/layout_detection
tasks:
  layout_detection:
    model: layout_detection_yolo
    model_config:
      img_size: 1024
      conf_thres: 0.25
      iou_thres: 0.45
      model_path: models/Layout/YOLO/doclayout_yolo_ft.pt
      visualize: True
      device: 0
```

Key configuration parameters:
- `inputs`: Path to input file(s)
- `outputs`: Directory for output results
- `model`: Model identifier registered in the system
- `img_size`: Target image size for processing (long edge)
- `conf_thres`: Confidence threshold for detection
- `iou_thres`: IoU threshold for non-maximum suppression
- `model_path`: Path to model weights
- `visualize`: Whether to generate visualization images
- `device`: GPU device ID (0) or CPU ("cpu")

Sources: [configs/layout_detection_yolo.yaml:1-12](), [docs/en/algorithm/layout_detection.rst:90-96]()

### 3.2 LayoutLMv3 Configuration

```yaml
inputs: assets/demo/layout_detection
outputs: outputs/layout_detection
tasks:
  layout_detection:
    model: layout_detection_layoutlmv3
    model_config:
      model_path: models/Layout/LayoutLMv3/model_final.pth
```

LayoutLMv3 requires additional setup steps including installing Detectron2 and enabling its registration code as described in the documentation.

Sources: [configs/layout_detection_layoutlmv3.yaml:1-7](), [docs/en/algorithm/layout_detection.rst:103-136]()

## 4. Input and Output

### 4.1 Input Formats

Layout Detection supports four input formats:

1. Single image file
2. Directory containing only image files
3. Single PDF file
4. Directory containing only PDF files

The input path is specified in the configuration file. For PDF inputs, the script needs to be modified to use `predict_pdfs` instead of `predict_images`.

Sources: [docs/en/algorithm/layout_detection.rst:157-181]()

### 4.2 Output Format

The layout detection process produces the following outputs:

1. **Programmatic Output**: A list of dictionaries containing:
   - Bounding boxes of detected regions
   - Confidence scores
   - Class labels indicating the type of region

2. **Visualization Output** (when enabled):
   - Images with colored bounding boxes showing detected regions
   - Saved in the specified output directory with "_layout.png" suffix

```mermaid
flowchart LR
    subgraph "Input"
        PDFOrImage["PDF or Image"]
    end
    
    subgraph "Layout Detection"
        Detection["LayoutDetectionYOLO/\nLayoutDetectionLayoutlmv3"]
    end
    
    subgraph "Output"
        ProgrammaticOutput["Detections\n- boxes\n- scores\n- classes"]
        VisualOutput["Visualization\n(when enabled)"]
    end
    
    PDFOrImage --> Detection
    Detection --> ProgrammaticOutput
    Detection --> VisualOutput
```

Sources: [pdf_extract_kit/tasks/layout_detection/models/yolo.py:52-95](), [pdf_extract_kit/tasks/layout_detection/models/layoutlmv3.py:36-81]()

## 5. Implementation Details

### 5.1 YOLO Implementation

The YOLO-based layout detection is implemented in the `LayoutDetectionYOLO` class. It handles loading the model (either DocLayout-YOLO or YOLO-v10), processing images, and returning detection results.

Key methods:
- `__init__`: Initializes the model with configuration parameters
- `predict`: Processes a list of images and returns detection results

The detection process:
1. Loads images from the provided path
2. Runs the YOLO model on each image
3. Extracts the bounding boxes, confidence scores, and class labels
4. Applies non-maximum suppression if configured
5. Generates visualization if enabled
6. Returns the detection results

Sources: [pdf_extract_kit/tasks/layout_detection/models/yolo.py:9-95]()

### 5.2 LayoutLMv3 Implementation

The LayoutLMv3-based detection is implemented in the `LayoutDetectionLayoutlmv3` class. It uses the `Layoutlmv3_Predictor` to process images.

The detection process:
1. Loads and converts images to RGB format
2. Runs the LayoutLMv3 model on each image
3. Extracts polygons, scores, and class IDs from the results
4. Converts polygons to bounding boxes
5. Generates visualization if enabled
6. Returns the detection results

Sources: [pdf_extract_kit/tasks/layout_detection/models/layoutlmv3.py:12-81]()

## 6. Usage and Examples

To run layout detection with the default configuration:

```shell
python scripts/layout_detection.py --config configs/layout_detection.yaml
```

To use LayoutLMv3 (after setting it up):

```shell
python scripts/layout_detection.py --config configs/layout_detection_layoutlmv3.yaml
```

### 6.1 Visualizing Results

When visualization is enabled (`visualize: True`), the system generates images with bounding boxes around detected regions, color-coded by type. These visualizations are useful for:

1. Debugging detection issues
2. Understanding document structure
3. Verifying detection quality

For large-scale processing, disabling visualization is recommended to save resources.

Sources: [docs/en/algorithm/layout_detection.rst:183-190]()

### 6.2 Integration with PDF-to-Markdown Pipeline

Layout Detection is typically used as part of the full PDF-to-Markdown conversion pipeline, where it feeds detected regions to specialized processors:

```mermaid
flowchart TD
    PDFDoc["PDF Document"] --> ImageConversion["Convert to Images"]
    ImageConversion --> LayoutDet["Layout Detection"]
    
    LayoutDet --> |"Title & Text\nregions"| OCR["OCR"]
    LayoutDet --> |"Table regions"| TableRec["Table Recognition"]
    LayoutDet --> |"Formula regions"| FormulaDet["Formula Detection"]
    
    FormulaDet --> FormulaRec["Formula Recognition"]
    
    OCR --> Assembly["Result Assembly"]
    TableRec --> Assembly
    FormulaRec --> Assembly
    
    Assembly --> Markdown["Markdown Output"]
```

In this pipeline, layout detection serves as the initial gatekeeper, directing different regions to appropriate specialized processors.

Sources: [docs/en/algorithm/layout_detection.rst:10-11]()

---

# Page: Formula Detection and Recognition

# Formula Detection and Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/launch.json](.vscode/launch.json)
- [README.md](README.md)
- [assets/demo/ocr/ocr_001.png](assets/demo/ocr/ocr_001.png)
- [assets/demo/ocr/ocr_002.png](assets/demo/ocr/ocr_002.png)
- [configs/formula_detection.yaml](configs/formula_detection.yaml)
- [configs/ocr.yaml](configs/ocr.yaml)
- [docs/en/algorithm/formula_detection.rst](docs/en/algorithm/formula_detection.rst)
- [docs/en/algorithm/ocr.rst](docs/en/algorithm/ocr.rst)
- [docs/zh_cn/algorithm/formula_detection.rst](docs/zh_cn/algorithm/formula_detection.rst)
- [docs/zh_cn/algorithm/formula_recognition.rst](docs/zh_cn/algorithm/formula_recognition.rst)
- [docs/zh_cn/algorithm/ocr.rst](docs/zh_cn/algorithm/ocr.rst)
- [pdf_extract_kit/configs/unimernet.yaml](pdf_extract_kit/configs/unimernet.yaml)
- [pdf_extract_kit/tasks/formula_detection/models/yolo.py](pdf_extract_kit/tasks/formula_detection/models/yolo.py)
- [pdf_extract_kit/tasks/layout_detection/__init__.py](pdf_extract_kit/tasks/layout_detection/__init__.py)

</details>



## Purpose and Scope

This page documents the formula detection and recognition components of PDF-Extract-Kit. These components work together to locate and recognize mathematical formulas in PDF documents:

- **Formula Detection**: Identifies and locates mathematical formulas (both inline and block/isolated formulas) within document images
- **Formula Recognition**: Converts detected formula images into LaTeX code that can be rendered in various applications

For information about the general layout detection system that identifies other document elements, see [Layout Detection](#4.1).

## System Architecture

Formula detection and recognition are key modules within the PDF-Extract-Kit processing pipeline. These components typically work in sequence but can also be used independently.

```mermaid
flowchart TD
    subgraph "Formula Processing Pipeline"
        direction LR
        PDF["PDF Document"] --> PDFtoImages["PDF to Images"]
        PDFtoImages --> FormulaDetection["Formula Detection"]
        FormulaDetection --> FormulaRecognition["Formula Recognition"]
        FormulaRecognition --> Results["LaTeX Formulas"]
    end

    subgraph "Models"
        YOLO["FormulaDetectionYOLO\nModel: YOLOv8_ft"]
        UM["FormulaRecognitionUniMERNet\nModel: UniMERNet"]
    end

    FormulaDetection -.-> YOLO
    FormulaRecognition -.-> UM

    subgraph "Registry System"
        MR["MODEL_REGISTRY"]
    end

    YOLO -.->|"register('formula_detection_yolo')"| MR
    UM -.->|"register('formula_recognition_unimernet')"| MR

    style PDF fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Results fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [README.md:42-48](), [pdf_extract_kit/tasks/formula_detection/models/yolo.py:12-12]()

## Formula Detection

The formula detection component identifies mathematical expressions in document images, distinguishing between inline formulas (embedded within text) and isolated/block formulas (displayed on separate lines).

### Model and Implementation

Formula detection uses a fine-tuned YOLOv8 model, which is registered in the system as `formula_detection_yolo`. The model is implemented in the `FormulaDetectionYOLO` class.

```mermaid
classDiagram
    class FormulaDetectionYOLO {
        +id_to_names: dict
        +model: YOLO
        +img_size: int
        +pdf_dpi: int
        +conf_thres: float
        +iou_thres: float
        +visualize: bool
        +device: str
        +batch_size: int
        +predict(images, result_path, image_ids): list
    }
    
    FormulaDetectionYOLO --> YOLO : uses
    MODEL_REGISTRY --> FormulaDetectionYOLO : registers
    
    note for FormulaDetectionYOLO "Registered as 'formula_detection_yolo'\nDetects both inline (id 0) and isolated (id 1) formulas"
```

Sources: [pdf_extract_kit/tasks/formula_detection/models/yolo.py:1-76](), [README.md:45-45]()

The model maps class IDs to formula types:
- Class ID 0: Inline formulas (formulas within text lines)
- Class ID 1: Isolated/block formulas (formulas on separate lines)

### Configuration

Formula detection is configured through a YAML file. Here's a typical configuration:

```yaml
inputs: assets/demo/formula_detection
outputs: outputs/formula_detection
tasks:
  formula_detection:
    model: formula_detection_yolo
    model_config:
      img_size: 1280
      conf_thres: 0.25
      iou_thres: 0.45
      batch_size: 1
      model_path: models/MFD/YOLO/yolo_v8_ft.pt
      visualize: True
```

Key configuration parameters:

| Parameter | Description |
|-----------|-------------|
| `img_size` | Image size for detection (longer side) |
| `conf_thres` | Confidence threshold for detection (0-1) |
| `iou_thres` | IoU threshold for non-maximum suppression |
| `batch_size` | Number of images processed simultaneously |
| `model_path` | Path to model weights |
| `visualize` | Whether to generate visualization images |

Sources: [configs/formula_detection.yaml:1-12](), [docs/en/algorithm/formula_detection.rst:30-52]()

### Usage and Input Types

The formula detection component supports various input formats:
- Single images
- Directories of images
- PDF files
- Directories of PDF files

To run formula detection:

```bash
python scripts/formula_detection.py --config=configs/formula_detection.yaml
```

For PDF inputs, you need to use the `predict_pdfs` method instead of `predict_images`:

```python
# For image detection
detection_results = model_formula_detection.predict_images(input_data, result_path)

# For PDF detection
detection_results = model_formula_detection.predict_pdfs(input_data, result_path)
```

Sources: [docs/en/algorithm/formula_detection.rst:56-82](), [README.md:114-119]()

### Output and Visualization

When `visualize` is enabled, the detected formulas are highlighted in the output images saved to the specified output directory. Each output image is named with a suffix `_MFD.png`.

The detection results contain bounding box coordinates, class information, and confidence scores for each detected formula.

Sources: [pdf_extract_kit/tasks/formula_detection/models/yolo.py:50-75](), [docs/en/algorithm/formula_detection.rst:86-90]()

## Formula Recognition

Once formulas are detected, the formula recognition component converts formula images into LaTeX code that can be rendered by LaTeX engines.

### Model and Implementation

Formula recognition uses UniMERNet (Universal Mathematical Expression Recognition Network), a model designed for diverse formula recognition in real-world scenarios. It can handle complex long formulas, handwritten formulas, and noisy screenshot formulas.

```mermaid
flowchart TD
    subgraph "FormulaRecognitionUniMERNet"
        direction LR
        Input["Formula Image"] --> Preprocessing["Image Preprocessing"]
        Preprocessing --> Model["UniMERNet Model"]
        Model --> PostProcessing["Token Processing"]
        PostProcessing --> Output["LaTeX Code"]
    end
    
    subgraph "UniMERNet Configuration"
        cfg["Model Configuration"]
        tokenizer["Tokenizer"]
        weights["Model Weights"]
    end
    
    cfg -->|"config settings"| Model
    tokenizer -->|"token mapping"| PostProcessing
    weights -->|"loaded weights"| Model
    
    MODEL_REGISTRY -->|"registers"| FormulaRecognitionUniMERNet

    note "Registered as 'formula_recognition_unimernet'" FormulaRecognitionUniMERNet
```

Sources: [README.md:74-76](), [docs/zh_cn/algorithm/formula_recognition.rst:38-42]()

### Configuration

Formula recognition uses a nested configuration with two configuration files:
1. The task configuration file: `configs/formula_recognition.yaml`
2. The model configuration file: `pdf_extract_kit/configs/unimernet.yaml`

Main configuration elements:

```yaml
inputs: assets/demo/formula_recognition
outputs: outputs/formula_recognition
tasks:
  formula_recognition:
    model: formula_recognition_unimernet
    model_config:
      cfg_path: pdf_extract_kit/configs/unimernet.yaml
      model_path: models/MFR/unimernet_tiny
      visualize: False
```

The UniMERNet model configuration specifies architecture details, tokenizer configuration, and image processing parameters:

```yaml
model:
  arch: unimernet
  model_type: unimernet
  model_config:
    model_name: ./models/unimernet_tiny
    max_seq_len: 1536
  load_pretrained: True
  pretrained: './models/unimernet_tiny/pytorch_model.pth'
  tokenizer_config:
    path: ./models/unimernet_tiny
```

Sources: [docs/zh_cn/algorithm/formula_recognition.rst:24-42](), [pdf_extract_kit/configs/unimernet.yaml:1-46]()

### Usage and Input Types

Formula recognition supports:
- Individual formula images
- Document images with corresponding formula regions

To run formula recognition:

```bash
python scripts/formula_recognition.py --config=configs/formula_recognition.yaml
```

Sources: [docs/zh_cn/algorithm/formula_recognition.rst:44-47](), [README.md:128-133]()

## Integration in the PDF Processing Pipeline

Formula detection and recognition typically integrate with other components in the PDF-Extract-Kit processing pipeline:

```mermaid
flowchart TD
    subgraph "PDF Document Processing"
        PDF["PDF Document"] --> PDFtoImages["PDF to Images"]
        PDFtoImages --> LayoutDet["Layout Detection"]
        
        LayoutDet -->|"Text Regions"| OCR["OCR"]
        LayoutDet -->|"Formula Regions"| FormulaDet["Formula Detection"]
        LayoutDet -->|"Table Regions"| TableRec["Table Recognition"]
        
        FormulaDet --> FormulaRec["Formula Recognition"]
        
        OCR -->|"Text Content"| Results["Results Assembly"]
        FormulaRec -->|"LaTeX Formulas"| Results
        TableRec -->|"Table Structure"| Results
        
        Results --> Output["Markdown/JSON Output"]
    end
```

Sources: [README.md:23-36]()

### Typical Workflow

1. Convert PDF documents to images
2. Optionally use layout detection to identify regions containing formulas
3. Apply formula detection to locate precise formula boundaries
4. Send detected formula images to formula recognition
5. Combine recognition results with other extracted content

### Registry and Model Loading System

Both formula detection and recognition components are registered in the system's registry, allowing flexible configuration and component swapping:

```mermaid
flowchart LR
    subgraph "Formula Processing Components"
        FDT["FormulaDetectionTask"]
        FRT["FormulaRecognitionTask"]
    end
    
    subgraph "Models"
        FDY["FormulaDetectionYOLO"]
        FRU["FormulaRecognitionUniMERNet"]
    end

    subgraph "Registry System"
        MR["MODEL_REGISTRY"]
        TR["TASK_REGISTRY"]
    end
    
    FDY -->|"register('formula_detection_yolo')"| MR
    FRU -->|"register('formula_recognition_unimernet')"| MR
    
    FDT -->|"register('formula_detection')"| TR
    FRT -->|"register('formula_recognition')"| TR
    
    FDT -.->|"uses"| FDY
    FRT -.->|"uses"| FRU
```

Sources: [pdf_extract_kit/tasks/formula_detection/models/yolo.py:12-12](), [README.md:42-48]()

## Performance and Limitations

### Strengths

- Formula detection model (YOLOv8_ft) is fine-tuned on diverse documents with both English and Chinese formulas
- UniMERNet is designed for real-world formula recognition, handling complex long formulas, handwritten formulas, and noisy screenshot formulas
- Both components are optimized for performance and accuracy

### Considerations

- Formula detection accuracy depends on image quality and contrast
- Very complex or unusual formulas may have lower recognition accuracy
- Performance may vary depending on document complexity and formula density

Sources: [README.md:70-73](), [README.md:74-76]()

## Further Resources

For more details on implementation and usage:
- [Formula Detection Documentation](docs/en/algorithm/formula_detection.rst)
- [Formula Recognition Documentation](docs/zh_cn/algorithm/formula_recognition.rst)
- [UniMERNet GitHub Repository](https://github.com/opendatalab/UniMERNet)

---

# Page: OCR (Optical Character Recognition)

# OCR (Optical Character Recognition)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/launch.json](.vscode/launch.json)
- [README.md](README.md)
- [assets/demo/ocr/ocr_001.png](assets/demo/ocr/ocr_001.png)
- [assets/demo/ocr/ocr_002.png](assets/demo/ocr/ocr_002.png)
- [configs/formula_detection.yaml](configs/formula_detection.yaml)
- [configs/ocr.yaml](configs/ocr.yaml)
- [docs/en/algorithm/formula_detection.rst](docs/en/algorithm/formula_detection.rst)
- [docs/en/algorithm/ocr.rst](docs/en/algorithm/ocr.rst)
- [docs/zh_cn/algorithm/formula_detection.rst](docs/zh_cn/algorithm/formula_detection.rst)
- [docs/zh_cn/algorithm/formula_recognition.rst](docs/zh_cn/algorithm/formula_recognition.rst)
- [docs/zh_cn/algorithm/ocr.rst](docs/zh_cn/algorithm/ocr.rst)
- [pdf_extract_kit/configs/unimernet.yaml](pdf_extract_kit/configs/unimernet.yaml)

</details>



## Purpose and Scope

This document describes the Optical Character Recognition (OCR) component within PDF-Extract-Kit. OCR is responsible for identifying the positions and contents of all text blocks in document images. It serves as a core component in the PDF content extraction pipeline, enabling the system to extract textual information from images or scanned documents.

For information about layout detection which helps identify regions for OCR processing, see [Layout Detection](#4.1). If you're interested in formula detection and recognition, refer to [Formula Detection and Recognition](#4.2).

## System Overview

OCR functions as a critical task within the PDF-Extract-Kit architecture. It receives input images (either directly or from PDF pages converted to images) and outputs structured text information including both the position and content of text elements. The OCR component is designed to work with multilingual content, supporting both English and Chinese text by default.

### OCR in PDF-Extract-Kit Architecture

```mermaid
flowchart TD
    subgraph "PDF-Extract-Kit"
        Input["PDF Document"] --> PDFtoImages["PDF to Images"]
        PDFtoImages --> LayoutDetection["Layout Detection"]
        
        LayoutDetection --> |"Text Regions"| OCR["OCR_PPOCR"]
        
        OCR --> |"Text Content"| ResultsAssembly["Results Assembly"]
        
        subgraph "Visualization"
            OCR -.-> OCRVis["OCR Visualization"]
        end
        
        ResultsAssembly --> Output["Structured Output"]
    end
```

Sources: [README.md:41-49](), [docs/en/algorithm/ocr.rst:8-9]()

### OCR Component Structure

```mermaid
flowchart LR
    subgraph "OCR Task"
        OCR_Task["OCRTask"] --> |"uses"| OCR_PPOCR["OCR_PPOCR Model"]
        
        OCR_PPOCR --> DetModel["Detection Model\n(ch_PP-OCRv4_det)"]
        OCR_PPOCR --> RecModel["Recognition Model\n(ch_PP-OCRv4_rec)"]
        
        DetModel --> |"detect"| TextRegions["Text Regions"]
        TextRegions --> |"recognize"| RecModel
        RecModel --> |"output"| TextContent["Text Content\nwith Positions"]
    end
```

Sources: [README.md:47](), [configs/ocr.yaml:5-12]()

## OCR Model Implementation

PDF-Extract-Kit's OCR system uses PaddleOCR, an open-source OCR toolkit developed by Baidu. The implementation follows a two-stage process:

1. **Text Detection**: Identifies the regions containing text in an image
2. **Text Recognition**: Converts the detected text regions into machine-readable text

### Model Registration

The OCR model is registered in the system's registry pattern to enable flexible configuration and component swapping:

```mermaid
flowchart LR
    OCRP["OCR_PPOCR"] --> |"register('ocr_ppocr')"| MR["MODEL_REGISTRY"]
    OCRT["OCRTask"] --> |"register('ocr')"| TR["TASK_REGISTRY"]
```

Sources: [README.md:47]()

## Configuration

The OCR component is configured through a YAML file (`configs/ocr.yaml`). Below is the standard configuration with explanations:

```yaml
inputs: assets/demo/ocr          # Input directory containing images/PDFs
outputs: outputs/ocr             # Output directory for results
visualize: True                  # Enable visual results output
tasks:
  ocr:
    model: ocr_ppocr            # Specify the OCR model to use
    model_config:
      lang: ch                   # Language setting (ch supports Chinese & English)
      show_log: True             # Enable logs during processing
      det_model_dir: models/OCR/PaddleOCR/det/ch_PP-OCRv4_det   # Path to detection model
      rec_model_dir: models/OCR/PaddleOCR/rec/ch_PP-OCRv4_rec   # Path to recognition model
      det_db_box_thresh: 0.3     # Confidence threshold for detections
```

Key configuration parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `lang` | Language setting for OCR | `ch` (supports Chinese & English) |
| `show_log` | Display processing logs | `True` |
| `det_model_dir` | Path to detection model | Models will be downloaded if not found |
| `rec_model_dir` | Path to recognition model | Models will be downloaded if not found |
| `det_db_box_thresh` | Confidence threshold for text detection | `0.3` |

Sources: [configs/ocr.yaml:1-12](), [docs/en/algorithm/ocr.rst:25-49]()

## Usage Guide

### Running OCR

To run the OCR component independently:

```bash
python scripts/ocr.py --config=configs/ocr.yaml
```

This command processes the input files specified in the configuration file and generates results in the specified output directory.

Sources: [docs/en/algorithm/ocr.rst:15-19]()

### Supported Input Formats

OCR in PDF-Extract-Kit supports a variety of input formats:

- Single image
- Directory of image files
- Single PDF file
- Directory of PDF files

You can specify the input in the YAML configuration by modifying the `inputs` parameter.

Sources: [docs/en/algorithm/ocr.rst:52-55]()

### Output Format

The OCR component generates outputs in the following formats:

1. **JSON files** containing structured text information including:
   - Text content
   - Position coordinates
   - Confidence scores

2. **Visualization images** (when `visualize` is set to `True`) showing detected text regions with their recognized content

The outputs are stored in the directory specified by the `outputs` parameter in the configuration file.

Sources: [docs/en/algorithm/ocr.rst:58-65]()

## OCR Process Flow

The OCR process follows this sequence of operations:

```mermaid
sequenceDiagram
    participant Input as "Input Image"
    participant Det as "Text Detection"
    participant Rec as "Text Recognition"
    participant Output as "Output Results"
    
    Input->>Det: Image data
    Det->>Det: Detect text regions
    Det->>Rec: Text region coordinates
    Rec->>Rec: Recognize text content
    Rec->>Output: Text with positions
    Output->>Output: Generate JSON output
    
    alt visualize=True
        Output->>Output: Generate visualization
    end
```

Sources: [docs/en/algorithm/ocr.rst:8-9](), [configs/ocr.yaml:3]()

## Integration with Other Components

OCR integrates with other components in PDF-Extract-Kit to create a complete document processing pipeline. The typical workflow involving OCR includes:

```mermaid
flowchart TD
    PDF["PDF Document"] --> PDFtoImage["PDF to Image Conversion"]
    PDFtoImage --> LayoutDetection["Layout Detection Task"]
    
    LayoutDetection --> |"Text Regions"| OCR["OCR Task"]
    LayoutDetection --> |"Formula Regions"| FormulaDetection["Formula Detection Task"]
    LayoutDetection --> |"Table Regions"| TableRecognition["Table Recognition Task"]
    
    OCR --> |"Text Content"| ResultsAssembly["Results Assembly"]
    FormulaDetection --> FormulaRecognition["Formula Recognition Task"]
    FormulaRecognition --> |"LaTeX Formulas"| ResultsAssembly
    TableRecognition --> |"Table Structure"| ResultsAssembly
    
    ResultsAssembly --> FinalOutput["Markdown/JSON Output"]
```

For end-to-end PDF to Markdown conversion that utilizes OCR, see [PDF to Markdown Conversion](#5).

Sources: [README.md:41-49]()

## Performance Considerations

When processing large-scale tasks, it's recommended to disable visualization (set `visualize` to `False`) to reduce memory and disk usage. This is especially important when batch processing multiple documents.

The OCR component will automatically download model weights if they don't exist at the specified paths, which may take some time on the first run.

Sources: [docs/en/algorithm/ocr.rst:63-65]()

## Limitations and Future Work

While the current OCR implementation provides robust text detection and recognition capabilities, it may face challenges with:

- Heavily rotated text
- Low contrast text
- Text with complex backgrounds
- Very small text

Future improvements may include support for more specialized OCR models and additional language support.

Sources: [README.md:145-153]()

---

# Page: Table Recognition

# Table Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/demo/table_parsing/table_001.png](assets/demo/table_parsing/table_001.png)
- [configs/table_parsing.yaml](configs/table_parsing.yaml)
- [docs/en/algorithm/table_recognition.rst](docs/en/algorithm/table_recognition.rst)
- [docs/zh_cn/algorithm/table_recognition.rst](docs/zh_cn/algorithm/table_recognition.rst)
- [pdf_extract_kit/tasks/base_task.py](pdf_extract_kit/tasks/base_task.py)
- [pdf_extract_kit/tasks/table_parsing/__init__.py](pdf_extract_kit/tasks/table_parsing/__init__.py)
- [pdf_extract_kit/tasks/table_parsing/models/struct_eqtable.py](pdf_extract_kit/tasks/table_parsing/models/struct_eqtable.py)
- [pdf_extract_kit/tasks/table_parsing/task.py](pdf_extract_kit/tasks/table_parsing/task.py)

</details>



Table Recognition in PDF-Extract-Kit refers to the process of identifying table structures and content from images, then converting them to structured formats like LaTeX, HTML, or Markdown. This component enables accurate extraction of tabular data from PDF documents, which is critical for preserving information structure.

For information about general document layout detection, see [Layout Detection](#4.1). For information about complete end-to-end PDF processing, see [PDF to Markdown Conversion](#5).

## Overview

The Table Recognition component takes table images as input and produces structured representations of tables as output. It leverages state-of-the-art models to understand complex table structures, including cells, rows, columns, and their content.

```mermaid
flowchart LR
    Input["Table Image"] --> TableRec["Table Recognition Model"]
    TableRec --> Output["Structured Output<br>(LaTeX/HTML/Markdown)"]
    
    subgraph "Process"
        TableRec --> |"1"| CellDetection["Cell Detection"]
        CellDetection --> |"2"| StructureAnalysis["Structure Analysis"]
        StructureAnalysis --> |"3"| ContentRecognition["Content Recognition"]
        ContentRecognition --> |"4"| FormatGeneration["Format Generation"]
    end
```

Sources: [docs/en/algorithm/table_recognition.rst:7-10](https://github.com/opendatalab/PDF-Extract-Kit)

## Architecture

Table Recognition in PDF-Extract-Kit follows the task-model architecture pattern used throughout the system. It consists of two main components:

```mermaid
classDiagram
    class BaseTask {
        +model
        +load_images()
        +load_pdf_images()
    }
    
    class TableParsingTask {
        +predict()
    }
    
    class TableParsingStructEqTable {
        +model_dir
        +max_new_tokens
        +max_time
        +lmdeploy
        +flash_attn
        +batch_size
        +default_format
        +predict()
    }
    
    BaseTask <|-- TableParsingTask
    TableParsingTask --> TableParsingStructEqTable : uses
    
    note for TableParsingTask "Registered as 'table_parsing'\nin TASK_REGISTRY"
    note for TableParsingStructEqTable "Registered as 'table_parsing_struct_eqtable'\nin MODEL_REGISTRY"
```

Sources: [pdf_extract_kit/tasks/table_parsing/task.py:1-13](), [pdf_extract_kit/tasks/table_parsing/models/struct_eqtable.py:1-37]()

The architecture consists of:

1. **TableParsingTask**: Inherits from BaseTask and is registered in TASK_REGISTRY as "table_parsing". It's responsible for loading images and delegating the recognition process to the model.

2. **TableParsingStructEqTable**: The model class registered in MODEL_REGISTRY as "table_parsing_struct_eqtable". It handles the actual table recognition using the StructEqTable model.

## StructEqTable Model

PDF-Extract-Kit currently uses StructEqTable for table recognition. This model is capable of understanding both the structure and content of tables in images.

### Key Features

- Processes both simple and complex tables
- Handles tables with merged cells and multi-level headers
- Recognizes text and equations within table cells
- Supports multiple output formats (LaTeX, HTML, Markdown)
- GPU-accelerated inference for faster processing

### Technical Implementation

The `TableParsingStructEqTable` class initializes and wraps the StructEqTable model with the following parameters:

- **model_dir**: Path to model weights
- **max_new_tokens**: Limits the token generation (default: 1024)
- **max_time**: Maximum runtime in seconds (default: 30)
- **lmdeploy**: Option for accelerated inference with LMDeploy
- **flash_attn**: Flash attention optimization for compatible GPUs
- **batch_size**: Batch processing size (default: 1)
- **default_format**: Default output format (default: "latex")

Sources: [pdf_extract_kit/tasks/table_parsing/models/struct_eqtable.py:8-37]()

## Workflow

```mermaid
sequenceDiagram
    participant User
    participant Script as "table_parsing.py"
    participant Task as "TableParsingTask"
    participant Model as "TableParsingStructEqTable"
    participant StructEqTable as "StructEqTable Model"
    
    User->>Script: Execute with config
    Script->>Task: Initialize with model
    Task->>Model: Initialize
    Model->>StructEqTable: Load model weights
    Script->>Task: Call predict(input_data, result_path)
    Task->>Task: load_images(input_data)
    Task->>Model: predict(images, result_path)
    Model->>StructEqTable: Process images
    StructEqTable-->>Model: Return structured results
    Model-->>Task: Return results
    Task-->>Script: Return results
    Script-->>User: Save results to output path
```

Sources: [pdf_extract_kit/tasks/table_parsing/task.py:10-13](), [pdf_extract_kit/tasks/table_parsing/models/struct_eqtable.py:38-52](), [pdf_extract_kit/tasks/base_task.py:9-40]()

## Configuration

Table recognition can be configured through the YAML configuration file. Here's an example configuration:

```yaml
inputs: assets/demo/table_parsing
outputs: outputs/table_parsing
tasks:
  table_parsing:
    model: table_parsing_struct_eqtable
    model_config:
      model_path: models/TabRec/StructEqTable
      max_new_tokens: 1024
      max_time: 30
      output_format: latex
      lmdeploy: False
      flash_attn: True
```

### Configuration Parameters

| Parameter | Description | Default | Options |
|-----------|-------------|---------|---------|
| `inputs` | Input directory containing table images | - | Directory path |
| `outputs` | Output directory for results | - | Directory path |
| `model` | Model identifier | table_parsing_struct_eqtable | - |
| `model_path` | Path to model weights | models/TabRec/StructEqTable | Directory path |
| `max_new_tokens` | Maximum tokens to generate | 1024 | 1-4096 |
| `max_time` | Maximum runtime in seconds | 30 | Integer |
| `output_format` | Output format for tables | latex | latex, html, markdown |
| `lmdeploy` | Use LMDeploy for acceleration | False | True, False |
| `flash_attn` | Use flash attention | True | True, False |

Sources: [configs/table_parsing.yaml:1-12](), [docs/en/algorithm/table_recognition.rst:21-48]()

## Usage

### Running Table Recognition

You can run the table recognition component using the script:

```bash
python scripts/table_parsing.py --config configs/table_parsing.yaml
```

### Input Support

The table recognition component supports:

1. **Single Table Image**: A single image file containing a table
2. **Multiple Table Images**: A directory containing multiple table image files

The component loads images using the `load_images` method from `BaseTask`, which handles different input scenarios.

Sources: [docs/en/algorithm/table_recognition.rst:14-19](), [docs/en/algorithm/table_recognition.rst:50-54](), [pdf_extract_kit/tasks/base_task.py:9-40]()

## Output Examples

Depending on the specified output format, the table recognition component generates structured table representations:

### LaTeX Output Example

```latex
\begin{tabular}{|c|c|c|}
\hline
Header 1 & Header 2 & Header 3 \\
\hline
Cell 1,1 & Cell 1,2 & Cell 1,3 \\
\hline
Cell 2,1 & Cell 2,2 & Cell 2,3 \\
\hline
\end{tabular}
```

### Integration with Other Components

```mermaid
flowchart TD
    PDF["PDF Document"] --> LayoutDetection["Layout Detection"]
    LayoutDetection --> |"Table Regions"| TableExtraction["Table Extraction"]
    TableExtraction --> TableImages["Table Images"]
    TableImages --> TableRecognition["Table Recognition<br>(TableParsingTask)"]
    TableRecognition --> StructuredTables["Structured Tables<br>(LaTeX/HTML/Markdown)"]
    StructuredTables --> FinalOutput["Final Document Output"]
    
    OCR["OCR"] --> |"Text Content"| FinalOutput
    FormulaRecognition["Formula Recognition"] --> |"Formula Content"| FinalOutput
```

Sources: [pdf_extract_kit/tasks/table_parsing/task.py:5-13]()

## Important Notes

1. **GPU Requirement**: The StructEqTable model only runs on GPU devices.

2. **Parameter Tuning**: For complex tables, you may need to adjust `max_new_tokens` and `max_time` based on table size and complexity.

3. **LMDeploy Acceleration**: For faster inference, you can enable LMDeploy, but it requires installing additional dependencies.

4. **Flash Attention**: Flash attention provides optimization for Ampere architecture GPUs (RTX 30 series, A100, etc.).

Sources: [docs/en/algorithm/table_recognition.rst:55-67]()

## Registry Integration

Table recognition components are registered with the PDF-Extract-Kit registry system:

```mermaid
classDiagram
    class TASK_REGISTRY {
        +register(name)
        +get(name)
    }
    
    class MODEL_REGISTRY {
        +register(name)
        +get(name)
    }
    
    class TableParsingTask {
        +predict()
    }
    
    class TableParsingStructEqTable {
        +predict()
    }
    
    TASK_REGISTRY --> TableParsingTask : registers "table_parsing"
    MODEL_REGISTRY --> TableParsingStructEqTable : registers "table_parsing_struct_eqtable"
```

Sources: [pdf_extract_kit/tasks/table_parsing/task.py:5](), [pdf_extract_kit/tasks/table_parsing/models/struct_eqtable.py:8](), [pdf_extract_kit/tasks/table_parsing/__init__.py:1-7]()

This registry system enables flexible configuration and component swapping, allowing you to integrate table recognition into broader document processing workflows.

---

# Page: PDF to Markdown Conversion

# PDF to Markdown Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/en/project/pdf_extract.rst](docs/en/project/pdf_extract.rst)
- [docs/zh_cn/project/pdf_extract.rst](docs/zh_cn/project/pdf_extract.rst)
- [project/pdf2markdown/configs/pdf2markdown.yaml](project/pdf2markdown/configs/pdf2markdown.yaml)

</details>



## Purpose and Scope

This document explains the PDF to Markdown conversion process in PDF-Extract-Kit, which allows you to transform PDF documents into Markdown format by leveraging the toolkit's various components. The conversion process extracts structured content including text, formulas, tables, and other elements from PDF documents and reassembles them into Markdown files.

This page focuses specifically on the end-to-end process of converting PDFs to Markdown. For detailed information about individual components such as Layout Detection or Formula Recognition, please refer to their respective documentation pages in the [Core Components](#4) section.

## Overview

The PDF to Markdown conversion represents one of the primary practical applications of the PDF-Extract-Kit toolkit. It combines multiple document understanding components to create a comprehensive extraction and transformation pipeline.

```mermaid
flowchart TD
    PDF["PDF Document"] --> PDFProcess["PDF Processing"]
    PDFProcess --> Images["PDF Pages as Images"]
    
    subgraph "Analysis Pipeline"
        Images --> LayoutDet["Layout Detection"]
        LayoutDet --> ContentExtraction["Content Extraction"]
        
        subgraph "Content Extraction"
            OCR["OCR Text Extraction"]
            FD["Formula Detection"]
            TR["Table Recognition"]
            
            FD --> FR["Formula Recognition"]
        end
    end
    
    ContentExtraction --> Result["Structured Output"]
    Result --> Markdown["Markdown Document"]
    
    style PDF stroke-width:2px
    style Markdown stroke-width:2px
```

Sources: [project/pdf2markdown/configs/pdf2markdown.yaml:1-35](), [docs/en/project/pdf_extract.rst:1-30]()

## Configuration

The PDF to Markdown conversion is configured through a YAML file that specifies input/output directories and parameters for each component in the extraction pipeline.

### Sample Configuration

```yaml
inputs: assets/demo/formula_detection
outputs: outputs/pdf2markdown
visualize: True
merge2markdown: True
tasks:
  layout_detection:
    model: layout_detection_yolo
    model_config:
      img_size: 1024
      conf_thres: 0.25
      iou_thres: 0.45
      model_path: models/Layout/YOLO/doclayout_yolo_ft.pt
  formula_detection:
    model: formula_detection_yolo
    model_config:
      img_size: 1280
      conf_thres: 0.25
      iou_thres: 0.45
      batch_size: 1
      model_path: models/MFD/YOLO/yolo_v8_ft.pt
  formula_recognition:
    model: formula_recognition_unimernet
    model_config:
      batch_size: 128
      cfg_path: pdf_extract_kit/configs/unimernet.yaml
      model_path: models/MFR/unimernet_tiny
  ocr:
    model: ocr_ppocr
    model_config:
      lang: ch
      show_log: True
      det_model_dir: models/OCR/PaddleOCR/det/ch_PP-OCRv4_det
      rec_model_dir: models/OCR/PaddleOCR/rec/ch_PP-OCRv4_rec
      det_db_box_thresh: 0.3
```

### Configuration Parameters

| Parameter | Description |
|-----------|-------------|
| `inputs` | Path to input PDF document(s) or directory |
| `outputs` | Directory where the results will be saved |
| `visualize` | When set to `True`, visualization of processing results will be generated |
| `merge2markdown` | When set to `True`, extracted content will be converted to Markdown |
| `tasks` | Configuration for each task in the extraction pipeline |

The `tasks` section specifies which models to use for each component and their corresponding parameters. The primary tasks include:

- Layout Detection
- Formula Detection 
- Formula Recognition
- OCR (Optical Character Recognition)
- Table Recognition (if required)

Sources: [project/pdf2markdown/configs/pdf2markdown.yaml:1-35](), [docs/en/project/pdf_extract.rst:25-65]()

## System Architecture

The PDF to Markdown conversion combines several components in a pipeline architecture. Each component is responsible for a specific aspect of document understanding and content extraction.

```mermaid
flowchart TD
    subgraph "pdf2markdown"
        direction LR
        Config["pdf2markdown.yaml"] --> Project["run_project.py"]
        
        Project --> Task1["LayoutDetectionTask"]
        Project --> Task2["FormulaDetectionTask"]
        Project --> Task3["FormulaRecognitionTask"] 
        Project --> Task4["OCRTask"]
        
        Task1 --> |"layout_detection_yolo"| Model1["LayoutDetectionYOLO"]
        Task2 --> |"formula_detection_yolo"| Model2["FormulaDetectionYOLO"]
        Task3 --> |"formula_recognition_unimernet"| Model3["FormulaRecognitionUniMERNet"]
        Task4 --> |"ocr_ppocr"| Model4["OCR_PPOCR"]
        
        Model1 & Model2 & Model3 & Model4 --> ResultProcessor["ResultProcessor"]
        ResultProcessor --> Markdown["MarkdownOutput"]
    end
    
    style Config stroke-width:2px
    style Project stroke-width:2px
    style Markdown stroke-width:2px
```

The architecture leverages the registry pattern from PDF-Extract-Kit, where tasks and models are registered in the `TASK_REGISTRY` and `MODEL_REGISTRY` respectively. This allows for flexible configuration and component swapping.

Sources: [project/pdf2markdown/configs/pdf2markdown.yaml:1-35](), [docs/en/project/pdf_extract.rst:1-30]()

## Execution Process

### Running the Conversion

To run the PDF to Markdown conversion, execute the following command:

```bash
python project/pdf2markdown/scripts/run_project.py --config project/pdf2markdown/configs/pdf2markdown.yaml
```

This command starts the conversion process using the specified configuration file.

Sources: [docs/en/project/pdf_extract.rst:11-18]()

### Conversion Pipeline

```mermaid
flowchart TD
    Start["Load PDF"] --> PDFProcessing["Convert PDF to Images"]
    PDFProcessing --> LayoutDetection["Layout Detection"]
    
    LayoutDetection --> |"Text Regions"| OCR["OCR"]
    LayoutDetection --> |"Formula Regions"| FormulaDetection["Formula Detection"]
    LayoutDetection --> |"Table Regions"| TableRecognition["Table Recognition"]
    
    FormulaDetection --> FormulaRecognition["Formula Recognition"]
    
    OCR --> |"Extracted Text"| Assembly["Assembly"]
    FormulaRecognition --> |"LaTeX Formula"| Assembly
    TableRecognition --> |"Table Structure"| Assembly
    
    Assembly --> |"merge2markdown=True"| MarkdownGenerator["Markdown Generation"]
    Assembly --> |"merge2markdown=False"| JSONOnly["JSON Output Only"]
    
    MarkdownGenerator --> OutputMarkdown["Markdown File"]
    JSONOnly --> OutputJSON["JSON File"]
    
    style Start stroke-width:2px
    style OutputMarkdown stroke-width:2px
    style OutputJSON stroke-width:2px
```

The conversion process follows these major steps:

1. **PDF Processing**: Convert PDF pages to images
2. **Layout Detection**: Identify different element types in the document (text, formulas, tables, etc.)
3. **Content Extraction**: Process each region according to its type
   - Text regions are processed by OCR
   - Formula regions are detected and recognized to produce LaTeX
   - Table regions are processed to extract structured data
4. **Assembly**: Combine extracted content while preserving document structure
5. **Output Generation**: Output as JSON and optionally as Markdown

Sources: [docs/en/project/pdf_extract.rst:61-65](), [docs/zh_cn/project/pdf_extract.rst:61-65]()

## Input and Output

### Supported Input Types

The PDF to Markdown conversion supports various input formats:
- Single PDF files
- Single image files
- Directories containing PDF files
- Directories containing image files

Sources: [docs/en/project/pdf_extract.rst:68-72]()

### Output Format

#### JSON Output

The primary output is a JSON file with the following structure:

```json
[
    {
        "layout_dets": [
            {
                "category_type": "text",
                "poly": [
                    380.6792698635707,
                    159.85058512958923,
                    765.1419999999998,
                    159.85058512958923,
                    765.1419999999998,
                    192.51073013642917,
                    380.6792698635707,
                    192.51073013642917
                ],
                "text": "this is an example text",
                "score": 0.97
            },
            // More layout detections...
        ], 
        "page_info": {
            "page_no": 0,
            "height": 2339,
            "width": 1654,
        }
    },
    // More pages...
]
```

The JSON output contains:

| Field | Description |
|-------|-------------|
| `layout_dets` | Array of detected elements on a page |
| `category_type` | Type of content (text, formula, table, etc.) |
| `poly` | Polygon coordinates of the content's bounding box |
| `text` | Extracted text content or LaTeX for formulas |
| `score` | Confidence score of detection |
| `page_info` | Information about the page (number, dimensions) |

Sources: [docs/en/project/pdf_extract.rst:76-118]()

#### Markdown Output

If the `merge2markdown` parameter is set to `True`, a Markdown file will also be generated. The Markdown output follows these conventions:

- Regular text is rendered as plain text
- Inline formulas are enclosed in single dollar signs `$...$`
- Block formulas are enclosed in double dollar signs `$$...$$`
- Tables are represented in Markdown table syntax
- Images are referenced using Markdown image syntax

Sources: [docs/en/project/pdf_extract.rst:119-120](), [docs/zh_cn/project/pdf_extract.rst:119-120]()

## Limitations

The current PDF to Markdown conversion in PDF-Extract-Kit has some limitations:

1. It works best with simple single-column text documents
2. The basic reading order follows a top-to-bottom approach
3. For complex layout documents with multi-column text and advanced formatting, the system may not preserve all layout information perfectly

For more complex document layouts and advanced Markdown conversion features, it's recommended to use [MinerU](https://github.com/opendatalab/MinerU), which is built on top of PDF-Extract-Kit and includes specialized engineering optimizations for content extraction.

Sources: [README.md:32-36](), [docs/en/project/pdf_extract.rst:61-65]()

## Example Use Case

```mermaid
sequenceDiagram
    participant User as "User"
    participant System as "PDF-Extract-Kit"
    participant LD as "LayoutDetectionTask"
    participant FD as "FormulaDetectionTask"
    participant FR as "FormulaRecognitionTask"
    participant OCR as "OCRTask"
    participant Output as "OutputProcessor"
    
    User->>System: Invoke with pdf2markdown.yaml
    System->>LD: Process PDF with layout detection
    LD-->>System: Return layout regions
    
    System->>FD: Detect formulas in formula regions
    FD-->>System: Return formula detections
    
    System->>FR: Recognize detected formulas
    FR-->>System: Return LaTeX formulas
    
    System->>OCR: Extract text from text regions
    OCR-->>System: Return extracted text
    
    System->>Output: Assemble all extracted content
    Output->>User: Return JSON result
    
    alt merge2markdown = True
        Output->>User: Also return Markdown file
    end
```

A typical use case involves processing an academic paper or technical document with mathematical content:

1. User configures `pdf2markdown.yaml` to specify input document and model parameters
2. User runs the conversion script
3. The system processes the document through all components
4. Layout detection identifies text regions, formulas, tables, and other elements
5. Each region type is processed by the appropriate component
6. Results are assembled in correct reading order
7. The final output is produced as JSON and optionally as Markdown

Sources: [project/pdf2markdown/configs/pdf2markdown.yaml:1-35](), [docs/en/project/pdf_extract.rst:1-30]()

## Related Resources

For more information on the individual components used in the PDF to Markdown conversion, refer to:

- [Layout Detection](#4.1)
- [Formula Detection and Recognition](#4.2)
- [OCR (Optical Character Recognition)](#4.3)
- [Table Recognition](#4.4)
- [Configuration System](#6)

For more advanced document content extraction capabilities, check out [MinerU](https://github.com/opendatalab/MinerU), which is a specialized tool built on top of PDF-Extract-Kit.

Sources: [README.md:32-36](), [docs/en/project/pdf_extract.rst:61-65]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/layout_detection.yaml](configs/layout_detection.yaml)
- [configs/layout_detection_layoutlmv3.yaml](configs/layout_detection_layoutlmv3.yaml)
- [configs/layout_detection_yolo.yaml](configs/layout_detection_yolo.yaml)
- [configs/ocr.yaml](configs/ocr.yaml)
- [docs/en/algorithm/formula_detection.rst](docs/en/algorithm/formula_detection.rst)
- [docs/en/algorithm/ocr.rst](docs/en/algorithm/ocr.rst)
- [docs/en/project/pdf_extract.rst](docs/en/project/pdf_extract.rst)
- [docs/zh_cn/algorithm/formula_detection.rst](docs/zh_cn/algorithm/formula_detection.rst)
- [docs/zh_cn/algorithm/formula_recognition.rst](docs/zh_cn/algorithm/formula_recognition.rst)
- [docs/zh_cn/algorithm/ocr.rst](docs/zh_cn/algorithm/ocr.rst)
- [docs/zh_cn/project/pdf_extract.rst](docs/zh_cn/project/pdf_extract.rst)
- [project/pdf2markdown/configs/pdf2markdown.yaml](project/pdf2markdown/configs/pdf2markdown.yaml)

</details>



The Configuration System in PDF-Extract-Kit provides a flexible and consistent way to specify inputs, outputs, tasks, models, and their parameters. This page explains how configurations are structured, how to customize them for different use cases, and how the configuration system integrates with the broader architecture.

For information about specific models and their implementation, see [Core Components](#4).

## Overview of Configuration Structure

PDF-Extract-Kit uses YAML files for configuration. These files follow a hierarchical structure that organizes parameters for different components of the toolkit.

```mermaid
flowchart TD
    subgraph "Configuration File Structure"
        root["Configuration Root"] --> inputs["Input Path"]
        root --> outputs["Output Path"]
        root --> visualize["Visualization Toggle"]
        root --> merge2md["Markdown Conversion Toggle"]
        root --> tasks["Tasks"]
        
        tasks --> task1["Task 1 (e.g., layout_detection)"]
        tasks --> task2["Task 2 (e.g., formula_detection)"]
        tasks --> taskN["Task N (...)"]
        
        task1 --> model1["Model Specification"]
        task1 --> modelConfig1["Model Configuration"]
        
        modelConfig1 --> param1["Parameter 1"]
        modelConfig1 --> param2["Parameter 2"]
        modelConfig1 --> paramN["Parameter N"]
    end
```

Sources: [project/pdf2markdown/configs/pdf2markdown.yaml](). [configs/layout_detection_yolo.yaml](). [configs/ocr.yaml]().

## Basic Configuration Parameters

Every configuration file contains several top-level parameters that control the general behavior of the toolkit:

| Parameter | Type | Description |
|-----------|------|-------------|
| `inputs` | String | Path to input data (single file, directory, etc.) |
| `outputs` | String | Directory where results will be saved |
| `visualize` | Boolean | Whether to generate visualizations of results |
| `merge2markdown` | Boolean | Whether to convert results to markdown (only in project config) |
| `tasks` | Object | Specification of tasks to run and their configurations |

Sources: [project/pdf2markdown/configs/pdf2markdown.yaml:1-4](). [docs/en/project/pdf_extract.rst:61-64]().

## Task Configuration

The `tasks` section defines which components of PDF-Extract-Kit to run and how to configure them:

```mermaid
flowchart LR
    subgraph "Registry System"
        TR["TASK_REGISTRY"] --- task1["layout_detection"]
        TR --- task2["formula_detection"]
        TR --- task3["formula_recognition"]
        TR --- task4["ocr"]
        TR --- task5["table_parsing"]
    end
    
    subgraph "Task Configuration"
        config["tasks:"] --> ld["layout_detection:"]
        config --> fd["formula_detection:"]
        config --> fr["formula_recognition:"]
        config --> ocr["ocr:"]
        
        ld --> ldm["model: layout_detection_yolo"]
        ld --> ldmc["model_config: {...}"]
        
        fd --> fdm["model: formula_detection_yolo"]
        fd --> fdmc["model_config: {...}"]
    end
    
    task1 -.-> ld
    task2 -.-> fd
    task3 -.-> fr
    task4 -.-> ocr
```

Sources: [project/pdf2markdown/configs/pdf2markdown.yaml:5-34](). [configs/layout_detection.yaml:3-11]().

Each task configuration requires:

1. **Task identifier**: The name registered in the task registry
2. **Model identifier**: The specific model implementation to use
3. **Model configuration**: Parameters specific to the chosen model

## Model Configuration

Model configurations vary based on the specific model but typically include:

| Common Parameter | Description |
|------------------|-------------|
| `model_path` | Path to model weights or checkpoint |
| `conf_thres` | Confidence threshold for predictions |
| `iou_thres` | IoU threshold for non-maximum suppression |
| `img_size` | Input image size for the model |
| `batch_size` | Number of samples processed simultaneously |
| `visualize` | Whether to visualize this model's results |

Sources: [configs/layout_detection_yolo.yaml:5-11](). [configs/layout_detection_layoutlmv3.yaml:4-7](). [docs/en/algorithm/formula_detection.rst:46-52]().

Example of model-specific parameters:

- For OCR models:
  ```yaml
  model_config:
    lang: ch
    show_log: True
    det_model_dir: models/OCR/PaddleOCR/det/ch_PP-OCRv4_det
    rec_model_dir: models/OCR/PaddleOCR/rec/ch_PP-OCRv4_rec
    det_db_box_thresh: 0.3
  ```

Sources: [configs/ocr.yaml:6-12](). [docs/en/algorithm/ocr.rst:42-49]().

## Configuration Loading and the Registry System

PDF-Extract-Kit uses a registry system to map between configuration identifiers and code implementations. This enables the configuration system to reference models and tasks by name.

```mermaid
flowchart TD
    subgraph "Configuration Loading Process"
        config["YAML Config File"] --> parser["Config Parser"]
        parser --> taskFactory["Task Factory"]
        
        taskFactory --> TR["TASK_REGISTRY"]
        TR --> task["Task Instance"]
        
        task --> modelFactory["Model Factory"] 
        modelFactory --> MR["MODEL_REGISTRY"]
        MR --> model["Model Instance"]
        
        task --> execute["Task Execution"]
    end
    
    subgraph "Registry Contents"
        MR_contents["MODEL_REGISTRY Contents:
        - layout_detection_yolo
        - layout_detection_layoutlmv3
        - formula_detection_yolo
        - formula_recognition_unimernet
        - ocr_ppocr
        - table_parsing_struct_eqtable
        "]
        
        TR_contents["TASK_REGISTRY Contents:
        - layout_detection
        - formula_detection
        - formula_recognition
        - ocr
        - table_parsing
        "]
    end
```

Sources: System architecture diagrams.

## Project-Level Configuration

PDF-Extract-Kit supports project-level configurations that combine multiple tasks. The `pdf2markdown` project is an example that integrates layout detection, formula detection/recognition, OCR, and other tasks to convert PDF documents to markdown.

```yaml
inputs: assets/demo/formula_detection
outputs: outputs/pdf2markdown
visualize: True
merge2markdown: True
tasks:
  layout_detection:
    model: layout_detection_yolo
    model_config:
      img_size: 1024
      conf_thres: 0.25
      iou_thres: 0.45
      model_path: models/Layout/YOLO/doclayout_yolo_ft.pt
  formula_detection:
    model: formula_detection_yolo
    model_config:
      img_size: 1280
      conf_thres: 0.25
      iou_thres: 0.45
      batch_size: 1
      model_path: models/MFD/YOLO/yolo_v8_ft.pt
  formula_recognition:
    model: formula_recognition_unimernet
    model_config:
      batch_size: 128
      cfg_path: pdf_extract_kit/configs/unimernet.yaml
      model_path: models/MFR/unimernet_tiny
  ocr:
    model: ocr_ppocr
    model_config:
      lang: ch
      show_log: True
      det_model_dir: models/OCR/PaddleOCR/det/ch_PP-OCRv4_det
      rec_model_dir: models/OCR/PaddleOCR/rec/ch_PP-OCRv4_rec
      det_db_box_thresh: 0.3
```

Sources: [project/pdf2markdown/configs/pdf2markdown.yaml]().

Project-level configurations can include additional parameters that control the integration of task results, such as `merge2markdown` for converting results to markdown format.

## Configuration to Execution Flow

The following diagram illustrates how configuration settings flow through the execution process:

```mermaid
flowchart LR
    subgraph "Configuration"
        cfg["YAML Config File"]
    end
    
    subgraph "Execution"
        script["run_project.py"]
        task_layout["layout_detection.py"]
        task_formula_det["formula_detection.py"]
        task_formula_rec["formula_recognition.py"]
        task_ocr["ocr.py"]
        
        script --> |"loads"| cfg
        script --> |"executes"| task_layout
        script --> |"executes"| task_formula_det
        script --> |"executes"| task_formula_rec
        script --> |"executes"| task_ocr
        
        cfg -.-> |"configures"| task_layout
        cfg -.-> |"configures"| task_formula_det
        cfg -.-> |"configures"| task_formula_rec
        cfg -.-> |"configures"| task_ocr
    end
    
    subgraph "Results"
        json["JSON Output"]
        md["Markdown Output (optional)"]
        vis["Visualizations (optional)"]
    end
    
    task_layout --> json
    task_formula_det --> json
    task_formula_rec --> json
    task_ocr --> json
    
    json --> |"if merge2markdown=True"| md
    json --> |"if visualize=True"| vis
```

Sources: [docs/en/project/pdf_extract.rst:14-18](). [docs/en/project/pdf_extract.rst:76-119]().

## Common Configuration Patterns

### Task-Only Configuration

For using a single task in isolation:

```yaml
inputs: assets/demo/layout_detection
outputs: outputs/layout_detection
tasks:
  layout_detection:
    model: layout_detection_yolo
    model_config:
      img_size: 1024
      conf_thres: 0.25
      iou_thres: 0.45
      model_path: models/Layout/YOLO/doclayout_yolo_ft.pt
      visualize: True
```

Sources: [configs/layout_detection.yaml]().

### Multi-Task Configuration

For integrating multiple tasks (e.g., pdf2markdown project):

```yaml
inputs: assets/demo/formula_detection
outputs: outputs/pdf2markdown
visualize: True
merge2markdown: True
tasks:
  layout_detection:
    # layout detection configuration
  formula_detection:
    # formula detection configuration
  formula_recognition:
    # formula recognition configuration
  ocr:
    # OCR configuration
```

Sources: [project/pdf2markdown/configs/pdf2markdown.yaml]().

## Input and Output Specifications

The configuration system supports various input formats:

- Single image file
- Directory of image files
- Single PDF file
- Directory of PDF files

Output formats include:

- JSON files containing extracted content
- Markdown files (when `merge2markdown` is enabled)
- Visualization images (when `visualize` is enabled)

Sources: [docs/en/algorithm/formula_detection.rst:56-69](). [docs/en/project/pdf_extract.rst:76-119]().

## Customizing Configurations

To customize configurations for your specific use case:

1. Start with an existing configuration file as a template
2. Adjust input/output paths to point to your data
3. Modify task and model selections based on your requirements
4. Fine-tune model parameters to optimize for your specific documents
5. Enable/disable visualization and markdown conversion as needed

When working with PDFs, ensure that the appropriate prediction method is used in the script (e.g., `predict_pdfs` instead of `predict_images`).

Sources: [docs/en/algorithm/formula_detection.rst:68-81]().

---

# Page: Development Guide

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

# Page: Example Usage

# Example Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/launch.json](.vscode/launch.json)
- [README.md](README.md)
- [assets/demo/ocr/ocr_001.png](assets/demo/ocr/ocr_001.png)
- [assets/demo/ocr/ocr_002.png](assets/demo/ocr/ocr_002.png)
- [configs/formula_detection.yaml](configs/formula_detection.yaml)
- [docs/zh_cn/_build/doctrees/get_started/pretrained_model.doctree](docs/zh_cn/_build/doctrees/get_started/pretrained_model.doctree)
- [docs/zh_cn/_build/doctrees/get_started/quickstart.doctree](docs/zh_cn/_build/doctrees/get_started/quickstart.doctree)
- [docs/zh_cn/_build/html/_sources/get_started/quickstart.rst](docs/zh_cn/_build/html/_sources/get_started/quickstart.rst)
- [docs/zh_cn/_build/html/get_started/quickstart.html](docs/zh_cn/_build/html/get_started/quickstart.html)
- [pdf_extract_kit/configs/unimernet.yaml](pdf_extract_kit/configs/unimernet.yaml)

</details>



This page provides practical examples of how to use PDF-Extract-Kit for various document processing tasks. It demonstrates both basic and advanced usage patterns to help you effectively extract content from PDF documents. For installation instructions and configuration details, see [Installation and Setup](#2).

## Basic Usage Pattern

All tasks in PDF-Extract-Kit follow a similar usage pattern:

1. Configure the task in a YAML file
2. Run the appropriate script, pointing to the configuration file
3. Check the results in the specified output directory

```mermaid
flowchart LR
    Config["Configuration File\n(YAML)"] --> Script["Python Script"]
    Script --> Results["Output Results"]
    
    subgraph "Example Workflow"
        Config
        Script
        Results
    end
```

Sources: [README.md:89-144]()

## Task-Specific Examples

### Layout Detection

Layout detection identifies different elements in a document (text, images, tables, titles, formulas):

```bash
python scripts/layout_detection.py --config=configs/layout_detection.yaml
```

The configuration file specifies inputs, outputs, and model parameters:

```yaml
inputs: assets/demo/layout_detection
outputs: outputs/layout_detection
tasks:
  layout_detection:
    model: layout_detection_doclayout_yolo
    model_config:
      img_size: 1280
      batch_size: 1
      model_path: models/layout_detection/doclayout_yolo.pth
      visualize: True
```

After execution, check the `outputs/layout_detection` directory for the detection results.

PDF-Extract-Kit supports multiple layout detection models: DocLayout-YOLO (default), YOLO-v10, and LayoutLMv3, which can be configured in the YAML file.

Sources: [README.md:108-112](), [docs/zh_cn/_build/html/_sources/get_started/quickstart.rst:9-25]()

### Formula Detection

Formula detection locates mathematical formulas in documents:

```bash
python scripts/formula_detection.py --config=configs/formula_detection.yaml
```

Sample configuration:

```yaml
inputs: assets/demo/formula_detection
outputs: outputs/formula_detection
tasks:
  formula_detection:
    model: formula_detection_yolo
    model_config:
      img_size: 1280
      conf_thres: 0.25
      iou_thres: 0.45
      batch_size: 1
      model_path: models/MFD/YOLO/yolo_v8_ft.pt
      visualize: True
```

Results will be available in `outputs/formula_detection`.

Sources: [README.md:114-118](), [configs/formula_detection.yaml:1-12](), [docs/zh_cn/_build/html/_sources/get_started/quickstart.rst:27-39]()

### OCR (Optical Character Recognition)

OCR extracts text content from document images:

```bash
python scripts/ocr.py --config=configs/ocr.yaml
```

Results will be saved to `outputs/ocr`.

Sources: [README.md:120-124]()

### Formula Recognition

Formula recognition converts detected formula images into LaTeX code:

```bash
python scripts/formula_recognition.py --config=configs/formula_recognition.yaml
```

The system uses the UniMERNet model for formula recognition. Results will be available in `outputs/formula_recognition`.

Sources: [README.md:126-130](), [pdf_extract_kit/configs/unimernet.yaml:1-46]()

### Table Recognition

Table recognition converts table images into structured code formats (LaTeX/HTML/Markdown):

```bash
python scripts/table_parsing.py --config configs/table_parsing.yaml
```

Results will be stored in `outputs/table_parsing`.

Sources: [README.md:132-136]()

## Architecture of Task Execution

The following diagram shows how a typical task executes within the PDF-Extract-Kit framework:

```mermaid
flowchart TD
    Input["Input PDF or Images"] --> TaskScript["Task Script\n(e.g., layout_detection.py)"]
    YAMLConfig["YAML Configuration"] --> TaskScript
    
    TaskScript --> TaskRegistry["TASK_REGISTRY\n(Task Registration System)"]
    TaskRegistry --> TaskInstance["Task Instance\n(e.g., LayoutDetectionTask)"]
    
    TaskInstance --> ModelRegistry["MODEL_REGISTRY\n(Model Registration System)"]
    ModelRegistry --> ModelInstance["Model Instance\n(e.g., LayoutDetectionYOLO)"]
    
    ModelInstance --> Processing["Process Images"]
    Processing --> Results["Output Results"]
    
    subgraph "Execution Flow"
        Input
        YAMLConfig
        TaskScript
        TaskRegistry
        TaskInstance
        ModelRegistry
        ModelInstance
        Processing
        Results
    end
```

Sources: [README.md:89-144]()

## Configuration System

PDF-Extract-Kit uses YAML files for configuration. Each task has its own configuration file that follows a similar structure:

```mermaid
classDiagram
    class ConfigStructure {
        inputs: string
        outputs: string
        tasks: TaskConfig
    }
    
    class TaskConfig {
        task_name: TaskSettings
    }
    
    class TaskSettings {
        model: string
        model_config: ModelConfig
    }
    
    class ModelConfig {
        img_size: int
        batch_size: int
        model_path: string
        visualize: boolean
        other_parameters: any
    }
    
    ConfigStructure --> TaskConfig : contains
    TaskConfig --> TaskSettings : contains
    TaskSettings --> ModelConfig : contains
```

Sources: [configs/formula_detection.yaml:1-12]()

## Advanced Usage: Creating a Pipeline

PDF-Extract-Kit allows you to create pipelines combining multiple tasks. Here's an example of configuring a PDF to Markdown conversion pipeline:

```yaml
# Example pdf2markdown.yaml
inputs: path/to/input
outputs: path/to/output
tasks:
  layout_detection:
    model: layout_detection_doclayout_yolo
    model_config:
      # layout detection settings
  
  formula_detection:
    model: formula_detection_yolo
    model_config:
      # formula detection settings
  
  formula_recognition:
    model: formula_recognition_unimernet
    model_config:
      # formula recognition settings
  
  ocr:
    model: ocr_ppocr
    model_config:
      # OCR settings
  
  table_parsing:
    model: table_parsing_struct_eqtable
    model_config:
      # table parsing settings
```

To run a pipeline project, use:

```bash
python scripts/run_project.py --config=path/to/pdf2markdown.yaml
```

```mermaid
flowchart LR
    PDF["PDF Document"] --> PDFtoImages["Convert PDF to Images"]
    PDFtoImages --> LayoutDet["Layout Detection"]
    
    LayoutDet --> |"Text Regions"| OCR["OCR"]
    LayoutDet --> |"Formula Regions"| FormulaDet["Formula Detection"]
    LayoutDet --> |"Table Regions"| TableRec["Table Recognition"]
    
    FormulaDet --> FormulaRec["Formula Recognition"]
    
    OCR --> |"Text Content"| Assembly["Results Assembly"]
    FormulaRec --> |"LaTeX Formulas"| Assembly
    TableRec --> |"Table Structure"| Assembly
    
    Assembly --> Output["Markdown Output"]
    
    subgraph "PDF to Markdown Pipeline"
        PDF
        PDFtoImages
        LayoutDet
        OCR
        FormulaDet
        FormulaRec
        TableRec
        Assembly
        Output
    end
```

Sources: [README.md:138-144]()

## Model Registration System

PDF-Extract-Kit uses a registry system for managing models and tasks. When using a specific model, it's registered with the `MODEL_REGISTRY` with a unique identifier.

```mermaid
classDiagram
    class MODEL_REGISTRY {
        register(name, model_class)
        get(name)
    }
    
    class TASK_REGISTRY {
        register(name, task_class)
        get(name)
    }
    
    class LayoutDetectionTask {
        model: LayoutDetectionModel
        process_images()
    }
    
    class LayoutDetectionYOLO {
        detect_layout()
    }
    
    class FormulaDetectionTask {
        model: FormulaDetectionModel
        process_images()
    }
    
    class FormulaDetectionYOLO {
        detect_formulas()
    }
    
    TASK_REGISTRY --> LayoutDetectionTask : registers
    TASK_REGISTRY --> FormulaDetectionTask : registers
    MODEL_REGISTRY --> LayoutDetectionYOLO : registers
    MODEL_REGISTRY --> FormulaDetectionYOLO : registers
    
    LayoutDetectionTask --> LayoutDetectionYOLO : uses
    FormulaDetectionTask --> FormulaDetectionYOLO : uses
```

Sources: [README.md:89-144]()

## Customizing Task Execution

You can customize task execution by modifying the configuration files. Common customizations include:

| Configuration Parameter | Description | Example Value |
|-------------------------|-------------|---------------|
| `img_size`              | Size of the input images | `1280` |
| `batch_size`            | Batch size for processing | `1` |
| `model_path`            | Path to the model weights | `models/MFD/YOLO/yolo_v8_ft.pt` |
| `visualize`             | Whether to generate visualization | `True` |
| `conf_thres`            | Confidence threshold for detection | `0.25` |
| `iou_thres`             | IoU threshold for detection | `0.45` |

To use a different model for a task, change the `model` parameter in the configuration file. For example, to use LayoutLMv3 for layout detection instead of the default DocLayout-YOLO:

```yaml
tasks:
  layout_detection:
    model: layout_detection_layoutlmv3
    model_config:
      # LayoutLMv3 specific settings
```

Sources: [configs/formula_detection.yaml:1-12](), [README.md:108-112]()

## Debugging and Visualization

Most tasks support visualization of results by setting `visualize: True` in the configuration. Visualizations are saved in the output directory and can help with debugging and understanding the model's performance.

For layout detection, you'll get images with bounding boxes for different elements. For formula detection, you'll see detected formulas highlighted in the document. OCR results can include text overlay on the original images.

Sources: [README.md:61-68](), [configs/formula_detection.yaml:1-12]()