<!-- source: DeepWiki mcp.deepwiki.com · repo multimodal-art-projection/MAP-NEO · page 2 Matrix Data Pipeline · fetched 2026-11-26 -->

# Matrix Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Matrix/README.md](Matrix/README.md)
- [Matrix/chinese_data_clean_pipeline/chinese_data_pipeline.png](Matrix/chinese_data_clean_pipeline/chinese_data_pipeline.png)
- [Matrix/english_data_clean_pipeline/english_data_pipeline.png](Matrix/english_data_clean_pipeline/english_data_pipeline.png)
- [README.md](README.md)
- [figure/eval_radar.png](figure/eval_radar.png)

</details>



The Matrix Data Pipeline is the comprehensive data processing infrastructure that prepares high-quality training data for the MAP-NEO Large Language Model. It handles the acquisition, cleaning, and conversion of textual data from diverse sources, ensuring that the resulting dataset is suitable for effective model training. This page provides a technical overview of the pipeline architecture, its major components, and how they work together.

For information about the actual model architecture and available checkpoints, see [Model Architecture and Checkpoints](#3).

## Pipeline Overview

The Matrix Data Pipeline consists of three main components:

1. **Data Cleaning Pipelines** - Specialized modules for processing English and Chinese text data
2. **Document Conversion System** - For transforming PDFs and other document formats into clean text
3. **High-Quality Data Acquisition** - Methods for targeted collection of specialized content

```mermaid
flowchart TD
    A["Matrix Data Pipeline"] --> B["Data Acquisition"]
    A --> C["Data Cleaning"]
    A --> D["Document Conversion"]
    
    B --> B1["Common Crawl"]
    B --> B2["High-Quality Sources"]
    B --> B3["Math/K12/Wiki Content"]
    
    C --> C1["English Data Pipeline"]
    C --> C2["Chinese Data Pipeline"]
    
    C1 --> C1A["Filtering"]
    C1 --> C1B["Multi-stage Deduplication"]
    
    C2 --> C2A["Filtering"]
    C2 --> C2B["Multi-stage Deduplication"]
    
    D --> D1["PDF Processing"]
    D --> D2["OCR System"]
    D --> D3["Layout Analysis"]
    D --> D4["Format Conversion"]
    D --> D5["LLM Post-Processing"]
```

*Matrix Data Pipeline Architecture*

Sources: [Matrix/README.md]()

## Data Processing Flow

The data flows through the Matrix pipeline in several stages, with language-specific processing paths for English and Chinese content, and specialized handling for structured documents.

```mermaid
flowchart LR
    A["Raw Data Sources"] --> B["Web Crawls"]
    A --> C["PDFs/Documents"]
    A --> D["Specialized Content"]
    
    B --> E["Language Detection"]
    E --> F["English Processing"]
    E --> G["Chinese Processing"]
    
    C --> H["Document Conversion"]
    
    D --> I["Domain-Specific Extraction"]
    
    F --> J["English Cleaning"]
    G --> K["Chinese Cleaning"]
    H --> L["Structured Text"]
    I --> M["High-Quality Content"]
    
    J --> N["Clean Training Data"]
    K --> N
    L --> N
    M --> N
    
    N --> O["MAP-NEO Training"]
```

*Data Processing Flow through the Matrix Pipeline*

Sources: [README.md]()

## English Data Cleaning Pipeline

The English data cleaning pipeline implements a multi-stage approach to ensure high-quality training data. It consists of filtering and deduplication stages designed to address different types of quality issues and redundancies.

```mermaid
flowchart TD
    A["English Raw Data"] --> B["Filtering"]
    B --> C["Exact Document Deduplication"]
    C --> D["Minhash LSH Deduplication"]
    D --> E["Paragraph Deduplication"]
    E --> F["Exact Substring Deduplication"]
    F --> G["Clean English Data"]
```

*English Data Cleaning Pipeline Flow*

The pipeline addresses quality issues through:

1. **Filtering**: Implements heuristic rules from various sources including RefinedWeb, CCNet, Gopher, and T5 to remove low-quality content
   
2. **Multi-stage Deduplication**:
   - **Exact Document Deduplication**: Removes identical documents
   - **Minhash LSH Deduplication**: Addresses near-duplicate documents
   - **Paragraph Deduplication**: Removes repeated paragraphs across documents
   - **Exact Substring Deduplication**: Eliminates repeated text segments

This comprehensive approach significantly reduces the rate of memorization in the trained model and improves training efficiency.

Sources: [Matrix/README.md]()

## Chinese Data Cleaning Pipeline

The Chinese data cleaning pipeline is specifically tailored to address the unique challenges of Chinese text data. Chinese text requires specialized processing due to linguistic differences and the prevalence of HTML-converted content.

```mermaid
flowchart TD
    A["Chinese Raw Data"] --> B["Specialized Filtering"]
    B --> C["Exact Document Deduplication"]
    C --> D["MinHash Deduplication"]
    D --> E["Similar Line Deduplication"]
    E --> F["Clean Chinese Data"]
```

*Chinese Data Cleaning Pipeline Flow*

Key aspects of the Chinese pipeline include:

1. **Specialized Filtering**:
   - HTML artifact removal
   - Textual inconsistency correction
   - Language-specific rule adjustments
   - Character vs. word distinction handling

2. **Tailored Deduplication**:
   - **Exact Document Deduplication**: Removes identical documents
   - **MinHash Deduplication**: Addresses near-duplicate content
   - **Similar Line Deduplication**: Handles partial repetition at the line level

The pipeline accounts for the unique characteristics of Chinese text, ensuring appropriate tokenization and content assessment methods.

Sources: [Matrix/README.md]()

## High-Quality Data Acquisition

To enhance the quality and domain coverage of the training data, the Matrix pipeline includes methods for targeted acquisition of specialized content. This component focuses on obtaining high-quality data from specific domains, including mathematics, K12 educational content, and encyclopedia articles.

```mermaid
flowchart TD
    A["Common Crawl"] --> B["Domain Detection"]
    B --> C["Quality Filtering"]
    C --> D["Iterative Refinement"]
    D --> E["High-Quality Domain Data"]
    
    F["Target Domains"] --> B
    F --> |"Criteria"| C
    
    G["Math Content"] --> F
    H["K12 Educational"] --> F
    I["Wiki Content"] --> F
```

*High-Quality Data Acquisition Process*

The approach is inspired by DeepSeekMath and implements an iterative pipeline for obtaining domain-specific content from Common Crawl. This ensures comprehensive coverage of specialized knowledge areas that are valuable for a versatile language model.

Sources: [Matrix/README.md]()

## Document Conversion System

A significant component of the Matrix pipeline is the document conversion system, which transforms structured documents (particularly PDFs) into clean text suitable for model training. This system enables the inclusion of high-quality content from academic papers, books, and other formatted documents.

```mermaid
flowchart TD
    A["Document Input"] --> B["Layout Analysis"]
    B --> C["Structure Detection"]
    C --> D["Text Extraction"]
    D --> E["OCR Processing"]
    E --> F["Content Normalization"]
    F --> G["Format Conversion"]
    G --> H["LLM Post-Processing"]
    H --> I["Clean Structured Text"]
    
    J["Multi-thread Processing"] --> |"Coordinates"| A
    J --> |"Manages"| B
    J --> |"Parallelizes"| E
```

*Document Conversion System Architecture*

The document conversion system handles complex tasks including:

1. **Layout Analysis**: Detecting and interpreting document structure
2. **OCR Processing**: Converting image-based text to machine-readable form
3. **Content Normalization**: Standardizing formatting and structure
4. **Format Conversion**: Transforming between document formats
5. **LLM Post-Processing**: Using language models to improve extraction quality

This system enables the inclusion of valuable content from academic publications, textbooks, and other formatted sources that would otherwise be inaccessible for training.

Sources: [README.md]()

## Pipeline Integration with MAP-NEO

The Matrix Data Pipeline is a critical component in the MAP-NEO project ecosystem, providing the clean, high-quality data that powers the model's training. The pipeline outputs processed data that feeds directly into the Megatron-LM-NEO training infrastructure.

```mermaid
flowchart LR
    A["Raw Data"] --> B["Matrix Data Pipeline"]
    B --> C["Processed Training Data"]
    C --> D["Megatron-LM-NEO Training"]
    D --> E["MAP-NEO Base Model"]
    E --> F1["Fine-tuning"]
    E --> F2["Instruction Tuning"]
    F1 --> G1["MAP-NEO SFT Models"]
    F2 --> G2["MAP-NEO Instruct Models"]
```

*Integration with MAP-NEO Training Process*

The Matrix pipeline contributes significantly to the quality of the resulting models by ensuring:

1. **Data Quality**: Removing low-quality content that could negatively impact model performance
2. **Reduced Redundancy**: Eliminating duplicates to improve training efficiency
3. **Domain Coverage**: Including specialized content for better domain-specific capabilities
4. **Multilingual Support**: Providing properly processed data for both English and Chinese

Through this comprehensive data preparation process, the Matrix pipeline enables MAP-NEO to achieve high performance across a wide range of tasks.

Sources: [README.md]()

## Summary

The Matrix Data Pipeline is a sophisticated data processing system designed to prepare high-quality training data for the MAP-NEO Large Language Model. Through its specialized components for English and Chinese text cleaning, document conversion, and targeted data acquisition, it ensures that the training data is clean, diverse, and appropriate for effective model training.

The pipeline's comprehensive approach to data quality ensures that the resulting model exhibits strong performance across various tasks, including reasoning, mathematics, and coding, while minimizing problematic behaviors like memorization.

For more detailed information on specific components of the Matrix pipeline, please refer to:
- [Data Cleaning Pipelines](#2.1)
- [Document Conversion System](#2.2)
- [High-Quality Data Acquisition](#2.3)

Sources: [README.md](), [Matrix/README.md]()

---

