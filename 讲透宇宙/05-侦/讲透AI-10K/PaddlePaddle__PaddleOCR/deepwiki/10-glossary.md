<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleOCR · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.lycheeignore](.lycheeignore)
- [README.md](README.md)
- [deploy/README.md](deploy/README.md)
- [deploy/README_ch.md](deploy/README_ch.md)
- [docs/FAQ.en.md](docs/FAQ.en.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/community/community_contribution.md](docs/community/community_contribution.md)
- [docs/datasets/datasets.en.md](docs/datasets/datasets.en.md)
- [docs/datasets/datasets.md](docs/datasets/datasets.md)
- [docs/datasets/ocr_datasets.en.md](docs/datasets/ocr_datasets.en.md)
- [docs/datasets/vertical_and_multilingual_datasets.en.md](docs/datasets/vertical_and_multilingual_datasets.en.md)
- [docs/datasets/vertical_and_multilingual_datasets.md](docs/datasets/vertical_and_multilingual_datasets.md)
- [docs/index.en.md](docs/index.en.md)
- [docs/index.md](docs/index.md)
- [mkdocs.yml](mkdocs.yml)
- [ppocr/data/imaug/__init__.py](ppocr/data/imaug/__init__.py)
- [ppocr/data/imaug/label_ops.py](ppocr/data/imaug/label_ops.py)
- [ppocr/data/imaug/rec_img_aug.py](ppocr/data/imaug/rec_img_aug.py)
- [ppocr/losses/__init__.py](ppocr/losses/__init__.py)
- [ppocr/modeling/backbones/__init__.py](ppocr/modeling/backbones/__init__.py)
- [ppocr/modeling/heads/__init__.py](ppocr/modeling/heads/__init__.py)
- [ppocr/postprocess/__init__.py](ppocr/postprocess/__init__.py)
- [ppocr/postprocess/rec_postprocess.py](ppocr/postprocess/rec_postprocess.py)
- [ppocr/utils/save_load.py](ppocr/utils/save_load.py)
- [readme/README_ar.md](readme/README_ar.md)
- [readme/README_cn.md](readme/README_cn.md)
- [readme/README_es.md](readme/README_es.md)
- [readme/README_fr.md](readme/README_fr.md)
- [readme/README_ja.md](readme/README_ja.md)
- [readme/README_ko.md](readme/README_ko.md)
- [readme/README_ru.md](readme/README_ru.md)
- [readme/README_tcn.md](readme/README_tcn.md)
- [tools/eval.py](tools/eval.py)
- [tools/export_model.py](tools/export_model.py)
- [tools/infer_det.py](tools/infer_det.py)
- [tools/infer_rec.py](tools/infer_rec.py)
- [tools/program.py](tools/program.py)
- [tools/train.py](tools/train.py)

</details>



This wiki page provides technical definitions, architectural explanations, domain concepts, abbreviations, and codebase-specific jargon for the PaddleOCR engine, complete with code pointers and system mappings.

---

## Purpose and Scope

The purpose of this glossary is to establish a shared technical vocabulary for developers, researchers, and engineers working with or contributing to the PaddleOCR codebase. It links high-level domain concepts (such as OCR pipelines, VLM models, and compression techniques) directly to their implementation files, configuration parameters, and execution scripts within the repository.

Sources: [README.md:1-69](), [tools/program.py:44-73]()

---

## Core Pipeline Concepts

### TextSystem
The high-level orchestration class that manages the end-to-end OCR inference pipeline. It coordinates the data flow between detection, optional classification (angle correction), and recognition modules.

*   **Implementation**: Defined in `tools/infer/predict_system.py`.
*   **Data Flow**:
    1.  `TextDetector` identifies text regions (bounding boxes).
    2.  Sub-images are extracted and aligned.
    3.  `TextClassifier` (optional) determines orientation (0 or 180 degrees).
    4.  `TextRecognizer` converts cropped images into text strings.
*   **Key Function**: `__call__(img, cls=True)` orchestrates the execution logic.

Sources: [README.md:35-55](), [tools/program.py:44-73]()

### PP-OCRv6 & PP-OCRv5
Generations of PaddleOCR's universal text recognition pipeline. PP-OCRv6 is the latest version featuring the **PPLCNetV4** backbone.

*   **PP-OCRv6 Highlights**: Supports 50 languages in a single model (Chinese, English, Japanese, and 46 Latin languages) [README.md:47](). It offers three tiers: `tiny`, `small`, and `medium` [README.md:78]().
*   **Detection**: Uses algorithms like **DB (Differentiable Binarization)** with **RepLKFPN** [mkdocs.yml:1-178]().
*   **Recognition**: Utilizes **SVTR** (Single-line Visual Text Recognition) variants.
*   **Performance**: PP-OCRv6 medium achieves +4.6% detection and +5.1% recognition accuracy over PP-OCRv5 [README.md:49]().

Sources: [README.md:47-78](), [mkdocs.yml:1-178]()

### PaddleOCR-VL
A Vision-Language Model (VLM) based document parsing solution. Unlike traditional pipeline-based OCR, it uses a unified multimodal architecture to recognize text, tables, formulas, and charts simultaneously.

*   **Architecture**: Composed of a **NaViT**-style dynamic resolution visual encoder and the **ERNIE-4.5** language model [README.md:40]().
*   **Capabilities**: Supports multiple languages and achieves 96.3% accuracy on **OmniDocBench** v1.6 [README.md:40]().
*   **Deployment**: Supports backends like `vLLM`, `SGLang`, and `MLX-VLM` [mkdocs.yml:81-178]().

Sources: [README.md:40](), [mkdocs.yml:81-178]()

### PP-StructureV3
The document analysis pipeline designed for structured information extraction. It handles layout analysis, table recognition, and document element parsing.

*   **Components**: Includes layout detection and table recognition modules [mkdocs.yml:81-178]().
*   **Features**: Supports reading order recovery and conversion to Markdown/JSON [README.md:41]().

Sources: [README.md:41](), [mkdocs.yml:81-178]()

### PP-ChatOCRv4
An intelligent document understanding pipeline that combines Hybrid LLM + MLLM + OCR architectures, integrating **ERNIE** for precise key information extraction and vector retrieval.

*   **Implementation**: Document understanding and RAG integration modules [README.md:32](), [docs/index.en.md:41]().

Sources: [README.md:32](), [docs/index.en.md:41]()

### HPD-Parsing
A lightweight vision-language model designed for high-throughput document parsing.
*   **Paradigm**: Uses hierarchical parallel decoding and **Progressive Multi-Token Prediction (P-MTP)** [README.md:66]().
*   **Throughput**: Achieves peak throughput of 4,752 tokens/s on public benchmarks [README.md:66]().

Sources: [README.md:65-66]()

---

## Technical Terminology & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **PaddleX** | Unified development toolkit integrating PaddleOCR models and pipelines. | [README.md:1-69]() |
| **PPLCNetV4** | Unified lightweight backbone architecture introduced in PP-OCRv6. | [README.md:24]() |
| **RepLKFPN** | Re-parameterized Large Kernel FPN used in modern detection networks. | [mkdocs.yml:1-178]() |
| **DB (Differentiable Binarization)** | A text detection algorithm that performs binarization within the network. | [ppocr/data/imaug/label_ops.py:49-80]() |
| **CRNN** | Convolutional Recurrent Neural Network; a classic baseline for sequence recognition. | [tools/eval.py:35-178]() |
| **SVTR** | Single-line Visual Text Recognition; a transformer-based recognition model. | [tools/eval.py:84-94]() |
| **SLANet / SLANeXt** | Structure-Line Alignment Network; used for high-precision table structure recognition. | [mkdocs.yml:81-178]() |
| **CTC** | Connectionist Temporal Classification; a loss function used for sequence alignment without explicit alignment. | [ppocr/postprocess/rec_postprocess.py:144-180]() |
| **TPS** | Thin Plate Spline; a spatial transformation module used to rectify curved text. | [tools/eval.py:84-94]() |
| **TEDS** | Tree Edit Distance-based Similarity; the primary evaluation metric for table recognition. | [mkdocs.yml:81-178]() |
| **KIE (SER/RE)** | Key Information Extraction. **SER**: Semantic Entity Recognition; **RE**: Relation Extraction. | [ppocr/utils/save_load.py:66-108]() |
| **AMP** | Automatic Mixed Precision training. Configured via `use_amp` in global training settings. | [tools/eval.py:131-153]() |
| **EMA** | Exponential Moving Average of model weights used during training for stability. | [ppocr/utils/save_load.py:166-181]() |
| **TIPC** | Test Intelligence Project Control; the standard cross-platform test and benchmarking framework. | [mkdocs.yml:81-178]() |
| **HPI** | High-Performance Inference. Refers to optimizations like TensorRT integration and dynamic shape handling. | [mkdocs.yml:81-178]() |
| **OmniDocBench** | A benchmark suite for evaluating document parsing models, particularly VLMs. | [README.md:40]() |
| **NaViT** | Native Vision Transformer; a dynamic resolution visual encoder architecture used in PaddleOCR-VL. | [README.md:40]() |
| **ERNIE** | Enhanced Representation through kNowledge IntEgration; foundational LLM family integrated for chat and understanding. | [README.md:40]() |
| **VLM / MLLM** | Vision-Language Model / Multimodal Large Language Model. | [README.md:40]() |
| **MCP** | Model Context Protocol; server protocol integration for AI Agent applications. | [mkdocs.yml:81-178]() |
| **LMDB** | Lightning Memory-Mapped Database; format used for high-speed training data disk access. | [tools/program.py:44-73]() |
| **FPN** | Feature Pyramid Network; modular component used for multi-scale feature fusion. | [tools/train.py:31-46]() |
| **PP-TableMagic** | Advanced table recognition model module used in PP-StructureV3. | [mkdocs.yml:81-178]() |
| **UVDoc** | High-precision text image unwarping model module. | [mkdocs.yml:81-178]() |
| **imaug** | Internal data augmentation package containing data transformation operators. | [ppocr/data/imaug/label_ops.py:1-48]() |
| **PaddleSlim** | Model compression toolkit used for quantization (PACT) and pruning (FPGM). | [README.md:1-69]() |
| **PACT** | Parameterized Clipping Activation for quantization-aware training. | [README.md:1-69]() |
| **FPGM** | Filter Pruning via Geometric Median for model pruning. | [README.md:1-69]() |
| **Paddle2ONNX** | Official conversion tool for exporting PaddlePaddle models to ONNX runtime format. | [mkdocs.yml:81-178]() |
| **P-MTP** | Progressive Multi-Token Prediction paradigm used in high-throughput document parsing (HPD-Parsing). | [README.md:66]() |

Sources: [README.md:40-112](), [tools/eval.py:35-178](), [mkdocs.yml:81-178](), [ppocr/utils/save_load.py:66-181](), [ppocr/data/imaug/label_ops.py:1-80]()

---

## Code Entity Space Mapping

### Pipeline Architecture
The following diagram maps high-level system names to internal code modules and classes used for inference and model building.

**Diagram: Pipeline Logic to Code Entity Mapping**
```mermaid
graph TD
    subgraph Natural_Language_Space
        PPOCR["PP-OCRv6_Pipeline"]
        PPSTR["PP-StructureV3_Pipeline"]
        PPOVL["PaddleOCR-VL"]
        HPDP["HPD-Parsing"]
    end

    subgraph Code_Entity_Space
        PPOCR --> DET_HEAD["ppocr/data/imaug/label_ops.py:DetLabelEncode"]
        PPOCR --> REC_BACKBONE["tools/train.py:main"]
        
        PPSTR --> LAYOUT_MODEL["mkdocs.yml:mkdocs"]
        PPSTR --> TABLE_MODEL["tools/eval.py:main"]
        
        PPOVL --> VLM_ARCH["README.md:PaddleOCR-VL"]
        HPDP --> P_MTP["README.md:HPD-Parsing"]
    end
```
Sources: [README.md:40-66](), [tools/train.py:31-46](), [tools/eval.py:35-178](), [mkdocs.yml:81-178]()

### Training Lifecycle
The training system is driven by `tools/program.py` and `tools/train.py`, managing the execution workflow from configuration loading to optimization.

**Diagram: Training Workflow Architecture and Code Entities**
```mermaid
graph LR
    subgraph Configuration_Input
        YML["YAML_Config"]
    end

    subgraph Execution_Engine
        YML --> LOAD_CONFIG["tools/program.py:load_config"]
        LOAD_CONFIG --> BUILD_MODEL["tools/train.py:main"]
        LOAD_CONFIG --> BUILD_DATALOADER["tools/program.py:check_device"]
        LOAD_CONFIG --> BUILD_LOSS["tools/train.py:main"]
        LOAD_CONFIG --> BUILD_OPTIMIZER["tools/train.py:main"]
        
        BUILD_MODEL --> TRAIN_FUNC["tools/train.py:main"]
        BUILD_DATALOADER --> TRAIN_FUNC
        BUILD_LOSS --> TRAIN_FUNC
        BUILD_OPTIMIZER --> TRAIN_FUNC
        
        TRAIN_FUNC --> SAVE_MODEL["ppocr/utils/save_load.py:load_model"]
        TRAIN_FUNC --> EXPORT_MODEL["tools/export_model.py:main"]
    end
```
Sources: [tools/program.py:44-115](), [tools/train.py:31-46](), [ppocr/utils/save_load.py:66-69](), [tools/export_model.py:28-37]()

---

## Data & Processing Concepts

### Label Encoding
The codebase uses dedicated encoder classes to transform raw bounding box coordinates and text strings into training tensors:
*   **Detection**: `DetLabelEncode` parses JSON points and transcriptions, handling polygon expansion and NaN coordinate masking [ppocr/data/imaug/label_ops.py:49-80]().
*   **Recognition**: `CTCLabelEncode` maps text strings to character index sequences using a dictionary, adding a blank token for CTC loss [ppocr/data/imaug/label_ops.py:173-196]().
*   **Classification**: `ClsLabelEncode` maps discrete orientation string labels to integer indices [ppocr/data/imaug/label_ops.py:36-46]().

Sources: [ppocr/data/imaug/label_ops.py:36-196]()

### Dictionary & Decoding
*   **BaseRecLabelDecode**: Base class for converting model output classification indices back into readable text strings, handling case normalization and Arabic script inversion [ppocr/postprocess/rec_postprocess.py:23-52]().
*   **character_dict_path**: Configuration parameter specifying the path to the character set text file. Defaults to basic lowercase letters and digits if omitted [ppocr/postprocess/rec_postprocess.py:26](), [ppocr/data/imaug/label_ops.py:120-127]().

Sources: [ppocr/postprocess/rec_postprocess.py:23-52](), [ppocr/data/imaug/label_ops.py:120-127]()

### Inference Configuration
*   **utility.py**: Contains argument parsers and initialization functions which define the parameter space for inference engines.

Sources: [tools/program.py:44-73]()