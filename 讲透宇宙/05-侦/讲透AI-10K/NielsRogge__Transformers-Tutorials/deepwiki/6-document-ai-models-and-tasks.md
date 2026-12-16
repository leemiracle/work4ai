<!-- source: DeepWiki mcp.deepwiki.com · repo NielsRogge/Transformers-Tutorials · page 6 Document AI Models and Tasks · fetched 2026-11-19 -->

# Document AI Models and Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LayoutLMv2/FUNSD/Fine_tuning_LayoutLMv2ForTokenClassification_on_FUNSD.ipynb](LayoutLMv2/FUNSD/Fine_tuning_LayoutLMv2ForTokenClassification_on_FUNSD.ipynb)
- [LayoutLMv2/RVL-CDIP/Fine_tuning_LayoutLMv2ForSequenceClassification_on_RVL_CDIP.ipynb](LayoutLMv2/RVL-CDIP/Fine_tuning_LayoutLMv2ForSequenceClassification_on_RVL_CDIP.ipynb)
- [README.md](README.md)

</details>



This page provides an overview of Document AI models and tasks available in the Transformers-Tutorials repository. Document AI refers to AI systems designed to understand, analyze, and extract information from document images, including text, layout, tables, and other visual elements. These models extend beyond simple OCR to understand document structure and semantic relationships between elements.

For text-only NLP tasks like question answering or text classification, see [NLP Models and Tasks](#4). For vision-related tasks that don't involve document understanding, see [Vision Models and Tasks](#5).

## Document AI Model Architectures

The repository contains tutorials for several document understanding model families that combine text, layout, and visual information in different ways:

```mermaid
flowchart TD
    subgraph "Document AI Model Families"
        LayoutLM["LayoutLM Family Models"] --> LayoutLMv1["LayoutLM"]
        LayoutLM --> LayoutLMv2["LayoutLMv2"]
        LayoutLM --> LayoutLMv3["LayoutLMv3"]
        LayoutLM --> LayoutXLM["LayoutXLM"]
        
        TabularModels["Tabular Understanding Models"] --> TAPAS["TAPAS"]
        TabularModels --> TableTr["Table Transformer"]
        
        DocumentEncoders["Document Encoder-Decoders"] --> Donut["Donut"]
        DocumentEncoders --> TrOCR["TrOCR"]
        
        HTMLModels["HTML/Markup Models"] --> MarkupLM["MarkupLM"]
        
        OtherDocModels["Other Document Models"] --> DiT["DiT"]
    end
    
    LayoutLMv1 --> layoutlmText["Text + Layout"]
    LayoutLMv2 --> layoutlmv2Text["Text + Layout + Vision"]
    LayoutLMv3 --> layoutlmv3Text["Text + Layout + Vision (Unified)"]
    LayoutXLM --> layoutxlmText["Text + Layout + Vision (Multilingual)"]
    
    TAPAS --> tapasProps["Table Structure + Text"]
    Donut --> donutProps["Vision to Text Generation"]
    TrOCR --> trocrProps["Vision to Text for OCR"]
    MarkupLM --> markupProps["HTML/XML Structure + Text"]
```

Sources: [README.md:63-81]()

## Key Document Understanding Tasks

The repository demonstrates how to use transformer models for various document understanding tasks:

```mermaid
flowchart LR
    subgraph "Document AI Tasks"
        docclass["Document Classification"]
        tokclass["Form Understanding/Token Classification"]
        docqa["Document QA"]
        tableqa["Table Question Answering"]
        factverif["Table Fact Verification"]
        docparse["Document Parsing/Information Extraction"]
        ocr["Optical Character Recognition"]
        webpage["Web Page Understanding"]
    end
    
    subgraph "Model Implementations"
        layoutlm["LayoutLMForSequenceClassification"]
        layoutlmtoken["LayoutLMForTokenClassification"]
        layoutlmv2seq["LayoutLMv2ForSequenceClassification"]
        layoutlmv2token["LayoutLMv2ForTokenClassification"]
        layoutlmv2qa["LayoutLMv2ForQuestionAnswering"]
        layoutlmv3["LayoutLMv3ForTokenClassification"]
        layoutxlm["LayoutXLMForTokenClassification"]
        tapasqa["TapasForQuestionAnswering"]
        tapasclass["TapasForSequenceClassification"]
        donutgen["DonutProcessor + VisionEncoderDecoder"]
        trocr["TrOCRProcessor + VisionEncoderDecoder"]
        markuplm["MarkupLMForQuestionAnswering"]
    end
    
    docclass --> layoutlm & layoutlmv2seq
    tokclass --> layoutlmtoken & layoutlmv2token & layoutlmv3 & layoutxlm
    docqa --> layoutlmv2qa
    tableqa --> tapasqa
    factverif --> tapasclass
    docparse --> donutgen
    ocr --> trocr
    webpage --> markuplm
```

Sources: [README.md:63-81](), [README.md:105-114]()

## Document AI Model Capabilities

The Document AI models in the repository differ in their capabilities and modalities they can process:

| Model | Text | Layout | Visual | Language Support | Key Use Cases |
|-------|------|--------|--------|-----------------|---------------|
| LayoutLM | ✓ | ✓ | ✗ | English | Document classification, form understanding |
| LayoutLMv2 | ✓ | ✓ | ✓ | English | Document classification, form understanding, DocVQA |
| LayoutLMv3 | ✓ | ✓ | ✓ | English | Form understanding with better visual features |
| LayoutXLM | ✓ | ✓ | ✓ | Multilingual | Cross-lingual document understanding |
| TAPAS | ✓ | Table structure | ✗ | English | Table QA, fact verification |
| Donut | ✓ | ✓ | ✓ | Multilingual | Document parsing, DocVQA, document classification |
| TrOCR | ✓ | ✗ | ✓ | Various | Optical character recognition |
| MarkupLM | ✓ | HTML/XML structure | ✗ | English | Web page understanding |

Sources: [README.md:63-82]()

## Document Data Processing Pipeline

Document AI models require specialized preprocessing to handle the multimodal nature of document data:

```mermaid
flowchart TD
    doc["Document Image"] --> ocr["OCR Engine (e.g., Tesseract)"]
    doc --> imgproc["Image Preprocessing"]
    
    ocr --> words["OCR Output (words + bounding boxes)"]
    words --> normalize["Text Normalization"]
    words --> layoutfeats["Layout Features Extraction"]
    
    imgproc --> resize["Resize/Normalize Image"]
    resize --> visual["Visual Features"]
    
    normalize --> tokens["Tokenization"]
    layoutfeats --> bbox["Normalized Bounding Boxes"]
    
    tokens --> input_ids["input_ids"]
    tokens --> attention_mask["attention_mask"]
    tokens --> token_type_ids["token_type_ids"]
    bbox --> bbox_inputs["bbox coordinates"]
    visual --> pixel_values["pixel_values"]
    
    subgraph "Model Input Tensors"
        input_ids
        attention_mask  
        token_type_ids
        bbox_inputs
        pixel_values
    end
    
    subgraph "Document Processors"
        processor["DocumentProcessor 
        (e.g., LayoutLMv2Processor)"]
    end
    
    doc --> processor
    processor --> input_ids & attention_mask & token_type_ids & bbox_inputs & pixel_values
```

Sources: [README.md:171-235]()

## LayoutLM Family Models

The LayoutLM family represents the core document understanding models in the repository, incorporating textual, layout, and visual features:

### Model Evolution

```mermaid
flowchart LR
    layoutlm["LayoutLM (v1)"] --> layoutlmv2["LayoutLMv2"]
    layoutlmv2 --> layoutlmv3["LayoutLMv3"]
    layoutlmv2 --> layoutxlm["LayoutXLM"]
    
    subgraph "Feature Incorporation"
        direction TB
        textf["Text Features"]
        layoutf["Layout Features"]
        visualf["Visual Features"]
    end
    
    layoutlm --- textf & layoutf
    layoutlmv2 --- textf & layoutf & visualf
    layoutlmv3 --- textf & layoutf & visualf
    layoutxlm --- textf & layoutf & visualf
```

### Example Tasks

1. **Document Classification (RVL-CDIP)**
   - Task: Classify document images into categories (e.g., letter, form, invoice)
   - Model: `LayoutLMv2ForSequenceClassification`
   - Dataset: RVL-CDIP (16k document images across categories)

2. **Form Understanding (FUNSD)**
   - Task: Extract and classify form elements (question, answer, header, other)
   - Model: `LayoutLMv2ForTokenClassification`
   - Dataset: FUNSD (annotated form images with labeled fields)

3. **Document Visual Question Answering (DocVQA)**
   - Task: Answer questions about document content
   - Model: `LayoutLMv2ForQuestionAnswering`
   - Dataset: DocVQA (questions and answers about document images)

Sources: [LayoutLMv2/RVL-CDIP/Fine_tuning_LayoutLMv2ForSequenceClassification_on_RVL_CDIP.ipynb](), [LayoutLMv2/FUNSD/Fine_tuning_LayoutLMv2ForTokenClassification_on_FUNSD.ipynb](), [README.md:63-76]()

## Table Understanding Models

The repository includes models specialized for understanding tabular data in documents:

### TAPAS

TAPAS is a table-based model that extends BERT with:
- Table structure awareness
- Table cell selection mechanisms
- Aggregate operations for numerical reasoning

Supported tasks:
1. **Table Question Answering (SQA)**
   - Example: "What was the total score for the home team?"
   - Model: `TapasForQuestionAnswering`

2. **Table Fact Verification (TabFact)**
   - Task: Determine if a statement about a table is true/false
   - Model: `TapasForSequenceClassification`

### Table Transformer

A model for detecting tables in documents and recognizing their structure:
- Table detection: Locating tables in document images
- Table structure recognition: Identifying rows, columns, and cells

Sources: [README.md:105-109]()

## Document Visual Question Answering and Parsing

Several models in the repository support extracting structured information from documents:

### Donut

Donut uses an encoder-decoder architecture:
- Vision encoder: Processes document images
- Text decoder: Generates structured output (JSON/XML)

Supported tasks:
1. **Document Classification**
   - Generate document type classification
   
2. **Document Parsing (CORD)**
   - Extract structured information from receipts/invoices
   
3. **Document Visual Question Answering**
   - Answer questions about document content

### TrOCR

TrOCR is specialized for optical character recognition:
- Vision Transformer encoder
- Text Transformer decoder
- Handles printed and handwritten text

Sources: [README.md:43-47](), [README.md:110-114]()

## Fine-tuning Process for Document AI Models

The repository demonstrates the fine-tuning process for document AI models following this general workflow:

```mermaid
flowchart LR
    subgraph "Document AI Fine-tuning Pipeline"
        data["Dataset Preparation"] --> proc["Document Processing"]
        proc --> dataloaders["Dataset & DataLoaders"]
        dataloaders --> model["Initialize Pre-trained Model"]
        model --> train["Training Loop"]
        train --> eval["Evaluation"]
    end
    
    subgraph "Key Components"
        direction TB
        processor["DocumentProcessor
        (e.g., LayoutLMv2Processor)"]
        
        modelsub["Document Models
        (e.g., LayoutLMv2ForTokenClassification)"]
        
        training["Training Methods
        - Native PyTorch
        - HuggingFace Trainer
        - PyTorch Lightning"]
    end
    
    proc --- processor
    model --- modelsub
    train --- training
```

### Data Processing for Document AI

Document AI models require specialized preprocessing to handle:
1. Text tokenization
2. Layout/positional information normalization
3. Image preprocessing

The repository uses document processors (e.g., `LayoutLMv2Processor`) that combine:
- A tokenizer for text
- A feature extractor for images
- Bounding box normalization

Example of preparing inputs:

```python
# Document processors handle text, layout, and images
processor = LayoutLMv2Processor.from_pretrained("microsoft/layoutlmv2-base-uncased")

# Process document image with OCR text and bounding boxes
encoding = processor(
    image=image,
    words=words,
    boxes=boxes,
    truncation=True,
    padding="max_length",
    max_length=512,
    return_tensors="pt"
)

# Encoding contains all required model inputs
inputs = {
    "input_ids": encoding.input_ids,
    "attention_mask": encoding.attention_mask,
    "token_type_ids": encoding.token_type_ids,
    "bbox": encoding.bbox,
    "pixel_values": encoding.pixel_values,
}
```

Sources: [README.md:171-235]()

## Practical Considerations

### Datasets

Common document understanding datasets used in the tutorials:
- **RVL-CDIP**: Document classification (16 classes)
- **FUNSD**: Form understanding with labeled semantic entities
- **CORD**: Receipt parsing with hierarchical field extraction
- **DocVQA**: Question answering on document images
- **SQA/TabFact**: Table question answering and fact verification

### Training Approaches

The repository demonstrates different training frameworks:
1. **Native PyTorch**: Full control over training loop
2. **HuggingFace Trainer**: Simplified training API
3. **PyTorch Lightning**: Structured, scalable training

### Performance Optimization

Key considerations for document AI models:
- Memory usage (document images require significant memory)
- Batch size limitations (often smaller than text-only models)
- Input truncation strategies (documents can be very long)
- Preprocessing efficiency (OCR can be a bottleneck)

Sources: [README.md:246-300]()

## Integration with Hugging Face Ecosystem

The document AI models integrate with the wider Hugging Face ecosystem:

```mermaid
flowchart TD
    subgraph "HuggingFace Components"
        trans["🤗 Transformers"]
        datasets["🤗 Datasets"]
        tok["🤗 Tokenizers"]
        accel["🤗 Accelerate"]
        hub["🤗 Model Hub"]
    end
    
    subgraph "Document AI Components"
        docmodels["Document AI Models
        - LayoutLM Family
        - TAPAS
        - Donut
        - TrOCR"]
        
        processors["Document Processors
        - LayoutLMProcessor
        - LayoutLMv2Processor
        - DonutProcessor
        - TrOCRProcessor"]
        
        pipelines["Document Pipelines
        - DocumentQuestionAnswering
        - TableQuestionAnswering
        - ImageToText"]
    end
    
    trans --> docmodels & processors & pipelines
    datasets --> docdata["Document Datasets"]
    tok --> processors
    docmodels --> hub
    accel --> doctrain["Document Model Training"]
```

Sources: [README.md:3-9](), [README.md:142-167]()

## Summary

Document AI models in the Transformers-Tutorials repository demonstrate how to leverage transformer architectures for understanding documents that contain text, layout, and visual elements. These models extend traditional NLP to incorporate spatial and visual information essential for document understanding tasks.

The tutorials provide practical examples of fine-tuning and using these models for tasks including document classification, form understanding, document QA, table understanding, and document parsing. The implementation approaches follow common patterns seen throughout the repository, with special consideration for the multimodal nature of document data.

---

