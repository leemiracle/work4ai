<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleOCR · page 9 Legacy Systems Reference · fetched 2026-11-19 -->

# Legacy Systems Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ppocr/utils/dict/table_dict.txt](ppocr/utils/dict/table_dict.txt)
- [ppstructure/README.md](ppstructure/README.md)
- [ppstructure/table/README.md](ppstructure/table/README.md)
- [ppstructure/table/README_ch.md](ppstructure/table/README_ch.md)
- [ppstructure/table/convert_label2html.py](ppstructure/table/convert_label2html.py)
- [ppstructure/table/eval_table.py](ppstructure/table/eval_table.py)
- [ppstructure/table/matcher.py](ppstructure/table/matcher.py)
- [ppstructure/table/predict_structure.py](ppstructure/table/predict_structure.py)
- [ppstructure/table/predict_table.py](ppstructure/table/predict_table.py)
- [ppstructure/table/table_master_match.py](ppstructure/table/table_master_match.py)

</details>



This document provides reference documentation for deprecated PaddleOCR systems that are no longer actively maintained. These systems are documented here to support users maintaining existing deployments and planning migrations to current versions.

**Scope**: This section covers legacy systems including PP-StructureV2 (document parsing), PP-OCRv3 and earlier model versions (v1, v2), and deprecated KIE (Key Information Extraction) capabilities. For current systems, see [PP-OCRv5 and PP-OCRv6 Universal Text Recognition](#2.1), [PP-StructureV3 Document Parsing](#2.3), and [PP-ChatOCRv4 Intelligent Document Understanding](#2.4).

**Maintenance Status**: All legacy systems documented in this section will be removed from the repository at an appropriate time. Users are strongly encouraged to migrate to PaddleOCR 3.x. No bug fixes, updates, or new features will be provided for deprecated systems. 

**Navigation**: This page provides a high-level overview of deprecated systems. Detailed documentation is available in the child subsections:
- [PP-StructureV2 Overview and Deprecation](#9.1) — Second-generation document parsing system architecture, deprecation status, and migration path.
- [PP-StructureV2 Table Recognition Pipeline](#9.2) — Legacy table pipeline (DB + CRNN + SLANet), evaluation metrics, and comparison.
- [Legacy Algorithm Reference](#9.3) — Legacy detection, recognition, and table algorithms and their configuration parameters.

Sources: [ppstructure/README.md:4-16]()

## System Deprecation Timeline

The following timeline illustrates the evolution of PaddleOCR systems from early releases to current architectures, highlighting deprecation milestones.

**PaddleOCR System Evolution and Deprecation**
```mermaid
timeline
    title "PaddleOCR System Evolution and Deprecation"
    section "2020-2021"
        "PP-OCR v1" : "Released 2020"
        "PP-OCR v2" : "Released 2021 : Now deprecated"
    section "2021-2022"
        "PP-Structure v1" : "Released 2021"
        "PP-OCR v3" : "Released 2022 : Now deprecated"
        "PP-Structure v2" : "Released 2022 : Now deprecated"
    section "2023"
        "PP-OCR v4" : "Released 2023 : Legacy support"
    section "2024-2025"
        "PP-OCR v5" : "Released 2024 : Current"
        "PP-Structure v3" : "Released 2024 : Current"
        "PP-ChatOCR v4" : "Released 2024 : Current"
        "PaddleOCR-VL" : "Released 2024 : Current"
```

**Deprecation Status Summary**:
- **Actively Deprecated**: PP-StructureV2, PP-OCRv3, PP-OCRv2, PP-OCRv1, V2 KIE system. [ppstructure/README.md:4-16]()
- **Legacy Support**: PP-OCRv4 (maintenance mode).
- **Current**: PP-OCRv5, PP-StructureV3, PP-ChatOCRv4, PaddleOCR-VL.

Sources: [ppstructure/README.md:2-16]()

## PP-StructureV2 Overview and Deprecation

PP-StructureV2 was the second generation of PaddleOCR's document analysis system. It introduced a modular pipeline for layout analysis, table recognition, and Key Information Extraction (KIE).

**Maintenance Notice**: Maintenance for PP-StructureV2 and its associated KIE capabilities has been discontinued. Users are urged to migrate to **PP-StructureV3** for document parsing and **PP-ChatOCRv4** for KIE. [ppstructure/README.md:4-8](), [ppstructure/README.md:12-16]()

For details on architecture and migration, see [PP-StructureV2 Overview and Deprecation](#9.1).

Sources: [ppstructure/README.md:2-16]()

## PP-StructureV2 Table Recognition Pipeline

The legacy table recognition pipeline in PP-StructureV2 combines text detection, text recognition, and structure extraction modules to convert table images into structured HTML or Excel formats [ppstructure/table/README.md:15-29]().

**Pipeline Architecture**:
1. **Text Detection**: DB model identifies text bounding boxes via `TextDetector` [ppstructure/table/README.md:17-17](), [ppstructure/table/predict_table.py:67-71]().
2. **Text Recognition**: CRNN model recognizes text within detected coordinates via `TextRecognizer` [ppstructure/table/README.md:18-18](), [ppstructure/table/predict_table.py:72-76]().
3. **Structure Prediction**: `SLANet` predicts the table structure and cell coordinates via `TableStructurer` [ppstructure/table/README.md:19-19](), [ppstructure/table/predict_structure.py:71-91]().
4. **Result Merging**: Text and structure are combined via `TableMatch` to generate HTML and Excel outputs [ppstructure/table/README.md:27-28](), [ppstructure/table/predict_table.py:109-112]().

**Table Recognition Pipeline and Code Entities**
```mermaid
graph TD
    Input["Image Input"] --> TableSystem["ppstructure/predict_system.py<br/>StructureSystem"]
    
    subgraph "Table Pipeline Components"
        TableSystem --> TableSys["ppstructure/table/predict_table.py<br/>TableSystem"]
        TableSys --> DB["tools/infer/predict_det.py<br/>TextDetector"]
        TableSys --> CRNN["tools/infer/predict_rec.py<br/>TextRecognizer"]
        TableSys --> SLANet["ppstructure/table/predict_structure.py<br/>TableStructurer"]
    end
    
    DB --> Match["ppstructure/table/matcher.py<br/>TableMatch"]
    CRNN --> Match
    SLANet --> Match
    
    Match --> HTML["HTML Output"]
    Match --> Excel["to_excel()<br/>tablepyxl.document_to_xl"]
```

For details, see [PP-StructureV2 Table Recognition Pipeline](#9.2).

Sources: [ppstructure/table/README.md:15-29](), [ppstructure/table/predict_table.py:58-115](), [ppstructure/table/predict_table.py:150-153](), [ppstructure/table/predict_structure.py:71-117]()

## Legacy Algorithm Reference

This section references algorithms used in older versions of PaddleOCR, including legacy detection models (DB, EAST, SAST, PSE, FCE, PGNet) and recognition models (CRNN, SAR, SRN, SVTR, ABINet).

### Table Recognition Performance Reference
| Algorithm | Task | Accuracy (PubTabNet) | TEDS |
| :--- | :--- | :--- | :--- |
| **SLANet** | Structure + Cell Coords | 76.31% | 95.89% |
| **TableRec-RARE** | Structure + Cell Coords | 71.73% | 93.88% |
| **EDD** | Structure Recognition | - | 88.30% |

Sources: [ppstructure/table/README.md:33-43]()

### Legacy Parameter Mapping

**Legacy System CLI Parameter Mapping**
```mermaid
graph LR
    subgraph "CLI Arguments (ppstructure/utility.py)"
        DetModel["--det_model_dir"]
        RecModel["--rec_model_dir"]
        TableModel["--table_model_dir"]
        TableDict["--table_char_dict_path"]
        MergeSpan["--merge_no_span_structure"]
        Recovery["--recovery"]
    end
    
    subgraph "Code Implementation"
        StructureSystem["ppstructure/predict_system.py<br/>StructureSystem"]
        TableSystem["ppstructure/table/predict_table.py<br/>TableSystem"]
        SLANet["TableStructurer<br/>(Legacy Default)"]
    end
    
    DetModel --> StructureSystem
    RecModel --> StructureSystem
    TableModel --> TableSystem
    TableDict --> TableSystem
    MergeSpan --> SLANet
    Recovery --> StructureSystem
```

**Legacy Usage Example (Table Recognition)**:
Users maintaining legacy systems typically run inference via `predict_table.py`:
```python
# [ppstructure/table/README.md:73-82]()
python3 table/predict_table.py \
    --det_model_dir=inference/PP-OCRv3_mobile_det_infer \
    --rec_model_dir=inference/ch_PP-OCRv3_rec_infer  \
    --table_model_dir=inference/ch_ppstructure_mobile_v2.0_SLANet_infer \
    --rec_char_dict_path=../ppocr/utils/ppocr_keys_v1.txt \
    --table_char_dict_path=../ppocr/utils/dict/table_structure_dict_ch.txt \
    --image_dir=docs/table/table.jpg \
    --output=../output/table
```

For details, see [Legacy Algorithm Reference](#9.3).

Sources: [ppstructure/table/README.md:73-82](), [ppstructure/table/README.md:88-91](), [ppstructure/utility.py:34-42](), [ppstructure/predict_system.py:44-96]()

---

