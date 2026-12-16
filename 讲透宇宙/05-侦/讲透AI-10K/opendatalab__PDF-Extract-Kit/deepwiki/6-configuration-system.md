<!-- source: DeepWiki mcp.deepwiki.com · repo opendatalab/PDF-Extract-Kit · page 6 Configuration System · fetched 2026-11-19 -->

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

