<!-- source: DeepWiki mcp.deepwiki.com · repo opendatalab/PDF-Extract-Kit · page 8 Example Usage · fetched 2026-11-19 -->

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