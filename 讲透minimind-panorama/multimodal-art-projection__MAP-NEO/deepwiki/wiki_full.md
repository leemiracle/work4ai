# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figure/eval_radar.png](figure/eval_radar.png)

</details>



This page provides a comprehensive introduction to the MAP-NEO project, a fully open-sourced Large Language Model (LLM) ecosystem. It presents the purpose, key components, and primary features of the MAP-NEO system, offering a foundation for understanding the more detailed discussions in subsequent pages.

For specific information about the Matrix Data Pipeline, see [Matrix Data Pipeline](#2). For model architecture details, see [Model Architecture and Checkpoints](#3).

## Project Purpose

MAP-NEO is a fully transparent large language model trained from scratch on 4.5T English and Chinese tokens. The project aims to achieve complete transparency in the LLM training process by releasing:

- The final and intermediate model checkpoints
- A self-trained tokenizer
- The pre-training corpus
- An efficient and stable optimized pre-training codebase

The model delivers performance comparable to LLaMA2 7B, with particular strengths in reasoning, mathematics, and coding tasks.

Sources: [README.md:1-36]()

## System Architecture

The MAP-NEO system consists of three primary components:

1. **Matrix Data Pipeline**: Processes and prepares training data
2. **Megatron-LM-NEO**: Provides the training infrastructure 
3. **MAP-NEO Models**: The resulting language models in various sizes and configurations

The following diagram illustrates the high-level architecture of the MAP-NEO system:

### MAP-NEO System Overview

```mermaid
flowchart TD
    subgraph "MAP-NEO System"
        A["MAP-NEO Models"] --- B["Matrix Data Pipeline"]
        A --- C["Megatron-LM-NEO"]
        
        B --- D["Document Conversion System"]
        B --- E["Data Cleaning Pipelines"]
        B --- F["High-Quality Data Acquisition"]
        
        E --- E1["English Pipeline"]
        E --- E2["Chinese Pipeline"]
        
        A --- G["Model Variants"]
        G --- G1["7B Series (Base/Instruct/SFT)"]
        G --- G2["2B Base"]
        G --- G3["Scaling Law Models (980M/460M/250M)"]
    end
```

Sources: [README.md:48-66]()

## Matrix Data Pipeline

The Matrix Data Pipeline is responsible for preparing high-quality training data for the MAP-NEO models. It includes specialized processing for different types of content:

### Matrix Pipeline Components

```mermaid
flowchart TD
    A["Matrix Data Pipeline"] --- B["English Data Cleaning"]
    A --- C["Chinese Data Cleaning"]
    A --- D["Document Conversion"]
    A --- E["High-Quality Data Acquisition"]
    
    B --- B1["Filtering"]
    B --- B2["Deduplication"]
    
    C --- C1["Filtering"]
    C --- C2["Language-Specific Processing"]
    
    D --- D1["multi_thread_process_to_doc.py"]
    D --- D2["OCR and Layout Analysis"]
    D --- D3["Format Conversion"]
    D --- D4["LLM Post-Processing"]
```

The Matrix pipeline processes both English and Chinese text data through specialized cleaning pipelines that handle filtering and deduplication. It also includes a document conversion system that transforms PDFs and other document formats into high-quality training data using OCR, layout analysis, and LLM-based post-processing.

For detailed information about each component of the Matrix pipeline, see:
- [Data Cleaning Pipelines](#2.1)
- [Document Conversion System](#2.2)
- [High-Quality Data Acquisition](#2.3)

## Model Architecture and Variants

MAP-NEO is available in multiple sizes and variants to accommodate different use cases:

| Model Name | Parameters | Description |
|------------|------------|-------------|
| MAP-NEO 7B Base | 7 Billion | Foundation model trained on 4.5T tokens |
| MAP-NEO 7B Instruct | 7 Billion | Instruction-tuned variant of the base model |
| MAP-NEO 7B SFT | 7 Billion | Supervised fine-tuned variant |
| MAP-NEO 2B Base | 2 Billion | Smaller general-purpose model |
| MAP-NEO Scaling Law Models | 980M/460M/250M | Models of decreasing size for scaling law research |

### Model Lineage

```mermaid
flowchart LR
    A["Raw Data"] --> B["Matrix Data Pipeline"]
    B --> C["Processed Training Data"]
    C --> D["Megatron-LM-NEO Training"]
    D --> E["MAP-NEO 7B Base"]
    
    E --> F1["Instruction Tuning"]
    E --> F2["Supervised Fine-Tuning"]
    
    F1 --> G1["MAP-NEO 7B Instruct"]
    F2 --> G2["MAP-NEO 7B SFT"]
    
    D --> H["MAP-NEO 2B Base"]
    D --> I["Scaling Law Models"]
    I --> I1["980M Model"]
    I --> I2["460M Model"]
    I --> I3["250M Model"]
```

The base models are trained using the Megatron-LM-NEO framework, with some models further fine-tuned for instruction following or specific tasks. For detailed information about the models, see [Model Architecture and Checkpoints](#3).

Sources: [README.md:48-66]()

## Key Features and Capabilities

MAP-NEO offers several distinctive features that set it apart:

1. **Full Transparency**: Complete release of pretraining data, data processing pipeline, training scripts, and alignment code
2. **Bilingual Proficiency**: Strong capabilities in both English and Chinese
3. **Specialized Task Performance**: Particularly strong in reasoning, mathematics, and coding tasks
4. **Research Support**: Release of intermediate checkpoints and scaling law models to support LLM research
5. **Comprehensive Documentation**: Detailed explanation of the entire model development process

### Performance Evaluation

Based on evaluation results mentioned in the README, MAP-NEO 7B models demonstrate performance comparable to LLaMA2 7B across various benchmarks, with particular strengths in certain domains.

Sources: [README.md:38-47]()

## Repository Structure

The MAP-NEO repository contains:

1. **Model Checkpoints**: Final and intermediate model weights
2. **Matrix Data Pipeline**: Code for data preparation and processing
3. **Training Scripts**: Based on the Megatron-LM-NEO framework
4. **Documentation**: Comprehensive explanations of the system components

The repository follows an open-source approach, making all components available under the MIT License.

Sources: [README.md:67-68]()

## Getting Started

For information on how to download the models, set up the environment, and use MAP-NEO, see the [Getting Started](#5) section.

---

# Page: Matrix Data Pipeline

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

# Page: Data Cleaning Pipelines

# Data Cleaning Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Matrix/README.md](Matrix/README.md)
- [Matrix/chinese_data_clean_pipeline/chinese_data_pipeline.png](Matrix/chinese_data_clean_pipeline/chinese_data_pipeline.png)
- [Matrix/english_data_clean_pipeline/english_data_pipeline.png](Matrix/english_data_clean_pipeline/english_data_pipeline.png)

</details>



## Purpose and Scope

This document provides an overview of the data cleaning pipelines within the Matrix Data Pipeline system of MAP-NEO. These pipelines are responsible for filtering low-quality data and removing duplicates from large-scale training datasets. The document covers the general architecture, filtering strategies, and deduplication techniques used across different language-specific implementations.

For specific implementation details of language-specific pipelines, see:
- [English Data Cleaning](#2.1.1)
- [Chinese Data Cleaning](#2.1.2)

Sources: [Matrix/README.md:3-15]()

## General Architecture

The data cleaning pipelines in MAP-NEO follow a sequential processing approach with two primary stages: filtering and multi-step deduplication. Each language-specific pipeline implements these stages with customizations to address language-specific challenges.

### Pipeline Flow Diagram

```mermaid
flowchart TD
    A["Raw Dataset"] --> B["Filtering"]
    B --> C["Exact Document Deduplication"]
    C --> D["Minhash LSH Deduplication"]
    D --> E["Fine-grained Deduplication"] 
    E --> F["Clean Dataset"]
    
    subgraph "Stage 1: Filtering"
        B
    end
    
    subgraph "Stage 2: Multi-step Deduplication"
        C
        D
        E
    end
    
    E -.-> E1["Paragraph Deduplication"]
    E -.-> E2["Exact Substring Deduplication"]
    E -.-> E3["Similar Line Deduplication"]
```

Sources: [Matrix/README.md:4-7](), [Matrix/README.md:11-13](), [Matrix/README.md:17-19](), [Matrix/README.md:24-25]()

## Filtering Strategies

The filtering stage aims to identify and remove poor-quality data that could degrade model pre-training performance. Both English and Chinese pipelines implement filtering but with different rule sets tailored to their specific language characteristics.

### Common Filtering Techniques

```mermaid
graph TD
    A["Raw Text Data"] --> B["Filtering System"]
    B --> C["Clean Data"]
    
    B --> F1["Heuristic Rules"]
    B --> F2["Quality Thresholds"]
    B --> F3["Language-specific Checks"]
    
    F1 --> R1["Word/Character Ratio"]
    F1 --> R2["Symbol Density"]
    F1 --> R3["Content Length"]
    
    F2 --> Q1["Text Coherence"]
    F2 --> Q2["Content Quality"]
    
    F3 --> L1["Language Detection"]
    F3 --> L2["Script Consistency"]
```

Filtering rules are inspired by methodologies from various sources, including RefinedWeb, CCNet, Gopher, and T5, adapted to the specific requirements of MAP-NEO.

Sources: [Matrix/README.md:8-9](), [Matrix/README.md:20-21]()

## Deduplication Techniques

Deduplication is critical for reducing the rate of emitted memorizations and improving training efficiency. The pipelines address different types of duplicates using a multi-stage approach.

### Types of Duplicates Addressed

1. **Exact duplicates**: Complete document-level duplication
2. **Near duplicates**: Similar documents with minor variations
3. **Partial duplicates**: Duplicated sections within otherwise distinct documents

### Deduplication Methods

```mermaid
flowchart TD
    A["Document Collection"] --> B["Exact Document Deduplication"]
    B --> C["Minhash LSH Deduplication"]
    
    subgraph "English Pipeline Additional Steps"
        C --> D1["Paragraph Deduplication"]
        D1 --> E1["Exact Substring Deduplication"]
    end
    
    subgraph "Chinese Pipeline Additional Steps"
        C --> D2["Similar Line Deduplication"]
    end
    
    E1 --> F1["Clean English Dataset"]
    D2 --> F2["Clean Chinese Dataset"]
```

#### Deduplication Components

| Technique | Purpose | Application |
|-----------|---------|-------------|
| Exact Document Deduplication | Remove identical documents | Both pipelines |
| Minhash LSH Deduplication | Remove near-duplicate documents | Both pipelines |
| Paragraph Deduplication | Remove repeated paragraphs | English pipeline |
| Exact Substring Deduplication | Remove common text fragments | English pipeline |
| Similar Line Deduplication | Remove repeated lines with minor variations | Chinese pipeline |

Sources: [Matrix/README.md:11-13](), [Matrix/README.md:24-24]()

## Implementation Strategies

The data cleaning pipelines are designed to handle large-scale datasets efficiently. Each pipeline consists of a series of processing steps applied sequentially to the input data.

### General Implementation Structure

```mermaid
classDiagram
    class DataCleaningPipeline {
        +run(input_data)
        +filter(documents)
        +deduplicate(documents)
        +save_results(cleaned_data)
    }
    
    class FilteringComponent {
        +apply_rules(document)
        +check_quality(document)
        +language_specific_checks(document)
    }
    
    class DeduplicationComponent {
        +exact_dedup(documents)
        +minhash_dedup(documents)
        +fine_grained_dedup(documents)
    }
    
    DataCleaningPipeline --> FilteringComponent : uses
    DataCleaningPipeline --> DeduplicationComponent : uses
```

### Language-Specific Customization

Each language pipeline customizes the filtering rules and deduplication techniques to address specific challenges:

- **English Pipeline**: Focuses on comprehensive multi-level deduplication, including paragraph and substring detection
- **Chinese Pipeline**: Addresses character/word distinctions and HTML artifacts common in Chinese datasets

Sources: [Matrix/README.md:3-15](), [Matrix/README.md:16-24]()

## Integration with Overall Data Pipeline

The data cleaning pipelines are a critical component of the larger Matrix Data Pipeline, which prepares training data for the MAP-NEO model.

```mermaid
flowchart TD
    A["Data Sources"] --> B["English Data"]
    A --> C["Chinese Data"]
    
    B --> D["English Cleaning Pipeline"]
    C --> E["Chinese Cleaning Pipeline"]
    
    D --> F["Clean English Data"]
    E --> G["Clean Chinese Data"]
    
    F --> H["Combined Training Data"]
    G --> H
    
    H --> I["MAP-NEO Training"]
```

The outputs of these pipelines feed directly into the model training process, highlighting the importance of effective data cleaning for high-quality language model development.

Sources: [Matrix/README.md:1-25]()

## Conclusion

The data cleaning pipelines form a foundational component of the MAP-NEO data processing system. By implementing tailored filtering and multi-stage deduplication, these pipelines ensure that training data is of high quality and free from problematic repetition, which is essential for developing robust large language models.

For specific implementation details, refer to the language-specific documentation:
- [English Data Cleaning](#2.1.1)
- [Chinese Data Cleaning](#2.1.2)

Sources: [Matrix/README.md:1-25]()

---

# Page: English Data Cleaning

# English Data Cleaning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Matrix/README.md](Matrix/README.md)
- [Matrix/chinese_data_clean_pipeline/chinese_data_pipeline.png](Matrix/chinese_data_clean_pipeline/chinese_data_pipeline.png)
- [Matrix/english_data_clean_pipeline/english_data_pipeline.png](Matrix/english_data_clean_pipeline/english_data_pipeline.png)

</details>



This document details the specific filtering and deduplication methods used for processing English text data in the Matrix data pipeline. The English data cleaning pipeline is a critical component of the MAP-NEO project's data preparation process, focusing on improving the quality of English language training data through systematic filtering and multi-stage deduplication.

For information about Chinese data cleaning processes, see [Chinese Data Cleaning](#2.1.2).

## Overview

The English data cleaning pipeline processes raw English text data through a series of filtering and deduplication steps to produce high-quality training data. The primary goal is to remove low-quality content and eliminate redundancies, which can significantly improve model training efficiency and reduce the likelihood of memorization in the resulting model.

### Pipeline Architecture

**English Data Cleaning Pipeline Flow**

```mermaid
flowchart TD
    A["Raw English Data"] --> B["Filtering"]
    B --> C["Exact Document Deduplication"]
    C --> D["Minhash LSH Deduplication"]
    D --> E["Paragraph Deduplication"]
    E --> F["Exact Substring Deduplication"]
    F --> G["Clean English Data"]
    G --> H["Model Training"]

    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
```

Sources: [Matrix/README.md:3-13]()

## Filtering Process

The filtering stage applies heuristic rules to identify and remove low-quality web page content. This step is crucial as open-source datasets often contain significant amounts of poor-quality data that can degrade model performance.

### Filtering Rules

The English data cleaning pipeline incorporates filtering methodologies from several established sources:

- **RefinedWeb**: Web content quality assessment techniques
- **CCNet**: Content cleanliness metrics and filtering approaches
- **Gopher**: Quality filtering rules applied during model training
- **T5**: Text preprocessing standards for transformer models

These rules aim to identify and filter out common issues in web-scraped content such as:

- Boilerplate text
- Machine-generated content
- Content with excessive HTML artifacts
- Pages with poor language quality
- Content with excessive special characters or formatting issues
- Pages with abnormal text density or distribution

Sources: [Matrix/README.md:8-9]()

## Deduplication Techniques

Deduplication is essential for reducing memorization effects and improving training efficiency. The English data cleaning pipeline implements a multi-stage deduplication approach to handle different types of repetitive content.

**Deduplication Process Components**

```mermaid
flowchart LR
    subgraph "Deduplication Process"
        A["Exact Document\nDeduplication"] --> B["Minhash LSH\nDeduplication"]
        B --> C["Paragraph\nDeduplication"]
        C --> D["Exact Substring\nDeduplication"]
    end

    E["Exact Duplicates"] --> A
    F["Near Duplicates"] --> B
    G["Partial Text\nDuplication"] --> C
    H["Embedded\nDuplicate Content"] --> D
    
    A --> I["Removed\nExact Duplicates"]
    B --> J["Removed\nNear Duplicates"]
    C --> K["Deduplicated\nParagraphs"]
    D --> L["Clean Text\nwithout Substrings"]

    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
    style J fill:white,stroke:black
    style K fill:white,stroke:black
    style L fill:white,stroke:black
```

Sources: [Matrix/README.md:11-13]()

### Exact Document Deduplication

This first stage of deduplication identifies and removes documents that are exact duplicates of each other. The process typically involves:

1. Computing a hash for each document
2. Comparing hashes to identify identical documents
3. Removing duplicates, keeping only one instance of each document

Exact document deduplication is computationally efficient but only addresses the most obvious form of duplication.

### Minhash LSH Deduplication

To handle near-duplicates (documents that are very similar but not identical), the pipeline employs Minhash Locality-Sensitive Hashing (LSH):

1. Each document is converted into a set of smaller units (e.g., n-grams)
2. Minhash functions generate compact signatures of these sets
3. LSH techniques group similar signatures into buckets
4. Documents in the same bucket are compared to identify near-duplicates
5. From each cluster of similar documents, only one representative is retained

This technique is particularly effective at identifying documents that differ only by small edits, formatting, or minor content changes.

### Paragraph Deduplication

Even after document-level deduplication, duplicate paragraphs may exist across different documents. The paragraph deduplication step:

1. Extracts individual paragraphs from remaining documents
2. Applies similar hashing techniques at the paragraph level
3. Identifies and removes duplicate paragraphs across the corpus

This helps address situations where specific content is copied across otherwise different documents.

### Exact Substring Deduplication

The final deduplication stage targets duplicate substrings that might not align with paragraph boundaries:

1. Identifies long repeated substrings across documents
2. Applies efficient string matching algorithms to detect these repetitions
3. Removes or reduces these repeated substrings to maintain content integrity while eliminating unnecessary repetition

This step is particularly important for handling templated content where only parts of documents are duplicated.

Sources: [Matrix/README.md:11-13]()

## Relationship to Data Pipeline

The English data cleaning pipeline is a key component of the broader Matrix Data Pipeline. It works in parallel with the Chinese data cleaning pipeline and feeds into the model training process.

**Position in Overall Data Architecture**

```mermaid
flowchart TD
    A["Data Sources"] --> B["English Data"]
    A --> C["Chinese Data"]
    A --> D["Document Data"]
    
    B --> E["English Cleaning Pipeline"]
    C --> F["Chinese Cleaning Pipeline"]
    D --> G["Document Conversion System"]
    
    subgraph "English Cleaning Pipeline"
        E1["Filter"] --> E2["Exact Doc Deduplication"]
        E2 --> E3["Minhash LSH Deduplication"]
        E3 --> E4["Paragraph Deduplication"]
        E4 --> E5["Substring Deduplication"]
    end
    
    E5 --> H["Clean English Data"]
    F --> I["Clean Chinese Data"]
    G --> J["Structured Documents"]
    
    H --> K["Combined Training Data"] 
    I --> K
    J --> K
    
    K --> L["MAP-NEO Model Training"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
    style J fill:white,stroke:black
    style K fill:white,stroke:black
    style L fill:white,stroke:black
    style E1 fill:white,stroke:black
    style E2 fill:white,stroke:black
    style E3 fill:white,stroke:black
    style E4 fill:white,stroke:black
    style E5 fill:white,stroke:black
```

Sources: [Matrix/README.md:3-13]()

## Technical Implementation Notes

The English data cleaning pipeline implementation focuses on efficiency and scalability to handle large-scale web corpora. Key implementation aspects include:

1. **Memory efficiency**: Processing is designed to handle large datasets that exceed available RAM
2. **Parallelization**: Major processing steps are parallelized to maximize throughput
3. **Incremental processing**: The pipeline can process data in chunks, allowing for handling extremely large datasets
4. **Configurable thresholds**: Filtering and deduplication parameters can be adjusted based on dataset characteristics

## Key Benefits

The comprehensive English data cleaning approach provides several advantages for model training:

| Benefit | Description |
|---------|-------------|
| Improved model quality | Removing low-quality content leads to better training examples |
| Reduced memorization | Eliminating duplicates decreases the likelihood of model memorization |
| Training efficiency | Smaller, cleaner datasets reduce training time and computational costs |
| Better generalization | Models trained on deduplicated data tend to generalize better |
| Reduced contamination | Filtering helps remove toxic or inappropriate content |

## Comparison with Chinese Data Cleaning

While the English and Chinese data cleaning pipelines share similar goals, they implement different techniques optimized for each language:

| Aspect | English Pipeline | Chinese Pipeline |
|--------|-----------------|------------------|
| Character encoding | Focused on ASCII/Unicode issues | Handles CJK character encoding complexities |
| Tokenization | Word-based approaches | Character-based approaches |
| HTML artifacts | Standard web cleaning | Specialized for Chinese web conventions |
| Near-duplicate detection | Minhash LSH | MinHash plus similar line deduplication |
| Language-specific issues | English grammatical structures | Chinese text coherence and conventions |

For detailed information on the Chinese data cleaning approach, see [Chinese Data Cleaning](#2.1.2).

Sources: [Matrix/README.md:16-24]()

## Future Improvements

The English data cleaning pipeline is designed to be extensible and can be enhanced with additional techniques such as:

- Semantic deduplication using embeddings
- Domain-specific filtering rules for specialized content
- Adaptive thresholds based on data characteristics
- Integration with language quality models for better filtering
- Additional content quality metrics beyond basic heuristics

As the MAP-NEO project evolves, these enhancements may be incorporated to further improve data quality.

Sources: [Matrix/README.md:3-13]()

---

# Page: Chinese Data Cleaning

# Chinese Data Cleaning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Matrix/README.md](Matrix/README.md)
- [Matrix/chinese_data_clean_pipeline/chinese_data_pipeline.png](Matrix/chinese_data_clean_pipeline/chinese_data_pipeline.png)
- [Matrix/english_data_clean_pipeline/english_data_pipeline.png](Matrix/english_data_clean_pipeline/english_data_pipeline.png)

</details>



## Purpose and Scope

This document details the specialized data cleaning pipeline for Chinese text in the MAP-NEO project. The Chinese Data Cleaning pipeline is a critical component of the Matrix Data Pipeline that prepares high-quality Chinese text data for training the MAP-NEO Language Model. Due to the unique linguistic characteristics of Chinese text and the specific challenges in processing Chinese web data, this pipeline implements specialized filtering and deduplication methods distinct from those used for English text (for information about English data cleaning, see [English Data Cleaning](#2.1.1)).

Sources: [Matrix/README.md:16-24]()

## Overview of the Chinese Data Cleaning Pipeline

The Chinese data cleaning pipeline consists of two main stages: Filtering and Deduplication. Each stage addresses specific quality concerns related to Chinese text data, with techniques optimized for the linguistic characteristics of Chinese.

```mermaid
flowchart TD
    A["Raw Chinese Data"] --> B["Filtering"]
    B --> C["Exact Document Deduplication"]
    C --> D["MinHash Deduplication"]
    D --> E["Similar Line Deduplication"]
    E --> F["Clean Chinese Data"]
    
    style A stroke-width:2px
    style F stroke-width:2px
```

**Diagram: Chinese Data Cleaning Pipeline Overview**

Sources: [Matrix/README.md:16-24](), [Matrix/chinese_data_clean_pipeline/chinese_data_pipeline.png]()

## Filtering Stage

The filtering stage of the pipeline is specifically designed to address unique challenges in Chinese text data. Unlike English data cleaning, Chinese filtering requires special consideration of language characteristics and common issues in Chinese web content.

### Key Filtering Features

1. **HTML Artifact Removal**: Due to the large proportion of HTML-converted data in Chinese datasets, the pipeline intensively focuses on eliminating HTML-related artifacts.

2. **Textual Consistency Correction**: The pipeline identifies and rectifies common inconsistencies in Chinese text.

3. **Language-Specific Adaptations**: The filtering rules distinguish between 'characters' and 'words' in Chinese texts, adapting tokenization methods accordingly.

4. **Threshold Adjustment**: Through targeted sampling of Chinese documents, the pipeline continually reassesses and adjusts filtering thresholds to ensure their suitability for Chinese text characteristics.

```mermaid
flowchart TD
    A["Raw Chinese Text"] --> B["HTML Artifact Removal"]
    B --> C["Textual Consistency Correction"]
    C --> D["Character/Word Analysis"]
    D --> E["Quality Threshold Application"]
    E --> F["Filtered Chinese Text"]
    
    subgraph "Language-Specific Processing"
        C
        D
    end
```

**Diagram: Chinese Text Filtering Process**

Sources: [Matrix/README.md:20-21]()

## Deduplication Stage

After filtering, the Chinese data cleaning pipeline applies a three-step deduplication process to eliminate redundancies and ensure data diversity. This process is tailored to efficiently handle the specific patterns of duplication common in Chinese text.

### Deduplication Methods

1. **Exact Document Deduplication**: Removes documents that are identical at the character level.

2. **MinHash Deduplication**: Uses MinHash Locality-Sensitive Hashing (LSH) to identify and remove near-duplicate documents.

3. **Similar Line Deduplication**: A specialized technique for Chinese text that identifies and removes similar lines within documents, addressing partial duplications.

```mermaid
flowchart TD
    A["Filtered Chinese Text"] --> B["Exact Document Deduplication"]
    B --> B1["Hash Generation"]
    B1 --> B2["Duplicate Detection"]
    B2 --> B3["Removal of Exact Duplicates"]
    
    B3 --> C["MinHash Deduplication"]
    C --> C1["MinHash Signature Creation"]
    C1 --> C2["LSH Banding"]
    C2 --> C3["Near-Duplicate Detection"]
    C3 --> C4["Removal of Near-Duplicates"]
    
    C4 --> D["Similar Line Deduplication"]
    D --> D1["Line-Level Segmentation"]
    D1 --> D2["Line Similarity Calculation"]
    D2 --> D3["Line-Level Deduplication"]
    D3 --> E["Deduplicated Chinese Text"]
```

**Diagram: Chinese Text Deduplication Process**

Sources: [Matrix/README.md:23-24]()

## Comparison to English Data Cleaning

The Chinese data cleaning pipeline differs from the English pipeline in several key aspects, reflecting the different linguistic properties and common data quality issues in Chinese text.

| Aspect | Chinese Data Cleaning | English Data Cleaning |
|--------|------------------------|------------------------|
| **Filtering Focus** | HTML artifacts, textual consistency | Quality metrics, language detection |
| **Tokenization** | Character/word distinction | Word-based tokenization |
| **Deduplication Methods** | Exact Document, MinHash, Similar Line | Exact Document, MinHash LSH, Paragraph, Exact Substring |
| **Language-Specific Challenges** | Character encoding, word segmentation | Boilerplate content, low-quality text |

Sources: [Matrix/README.md:4-13](), [Matrix/README.md:16-24]()

## Integration with the Matrix Data Pipeline

The Chinese data cleaning pipeline is one of the core components of the Matrix Data Pipeline, processing Chinese text data in parallel with the English data cleaning pipeline and document conversion systems.

```mermaid
flowchart TD
    A["Matrix Data Pipeline"] --> B["English Data Cleaning"]
    A --> C["Chinese Data Cleaning"]
    A --> D["Document Conversion"]
    
    C --> C1["Chinese Filtering"]
    C1 --> C2["Chinese Deduplication"]
    C2 --> E["Clean Data"]
    
    B --> E
    D --> E
    
    E --> F["MAP-NEO Model Training"]
```

**Diagram: Chinese Data Cleaning in the Matrix Pipeline**

Sources: [Matrix/README.md:1-27]()

## Implementation Details

The Chinese data cleaning pipeline is implemented with dedicated modules for each stage of processing, allowing for efficient and accurate handling of Chinese text data.

### Process Flow

1. **Input Data Loading**: Raw Chinese text data is loaded into the pipeline.
2. **Filtering**: Language-specific filtering rules are applied to remove low-quality content.
3. **Deduplication**: The three-step deduplication process removes redundant information.
4. **Output Generation**: Clean, high-quality Chinese text is produced for model training.

```mermaid
sequenceDiagram
    participant RD as "Raw Data"
    participant F as "Filtering Module"
    participant DD as "Exact Document Deduplication"
    participant MD as "MinHash Deduplication"
    participant SL as "Similar Line Deduplication"
    participant CD as "Clean Data"
    
    RD->>F: Input raw Chinese text
    F->>DD: Pass filtered text
    DD->>MD: Pass exact-deduplicated text
    MD->>SL: Pass MinHash-deduplicated text
    SL->>CD: Output final clean text
```

**Diagram: Chinese Data Cleaning Process Flow**

Sources: [Matrix/README.md:16-24]()

## Key Differences from English Pipeline

The specialized nature of the Chinese data cleaning pipeline reflects the unique challenges in processing Chinese text:

1. **HTML Artifact Handling**: More intensive focus on HTML-related issues due to the prevalence of HTML-converted data in Chinese datasets.

2. **Textual Consistency**: Special attention to issues specific to Chinese text representation and encoding.

3. **Deduplication Approach**: The Similar Line Deduplication method is specifically optimized for Chinese text patterns, replacing the Paragraph and Exact Substring deduplication used in the English pipeline.

4. **Character vs. Word Processing**: Adaptation of tokenization and analysis methods to account for the character-based nature of Chinese writing.

Sources: [Matrix/README.md:20-24]()

## Conclusion

The Chinese data cleaning pipeline is a specialized component of the Matrix Data Pipeline, designed to address the unique challenges of processing Chinese text data. Through its tailored filtering rules and deduplication methods, it ensures high-quality Chinese training data for the MAP-NEO model, contributing to the model's robust bilingual capabilities.

Sources: [Matrix/README.md:16-24]()

---

# Page: Document Conversion System

# Document Conversion System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Matrix/document-convert/readme.md](Matrix/document-convert/readme.md)
- [Matrix/document-convert/utils.py](Matrix/document-convert/utils.py)

</details>



The Document Conversion System is a specialized component of the Matrix Data Pipeline that transforms PDFs and scanned images into structured text formats suitable for LLM training. This system addresses the challenge of extracting high-quality content from documents with diverse layouts and formats, converting them into machine-readable markdown-like text while preserving their semantic structure.

For information about the broader data processing pipeline, see [Matrix Data Pipeline](#2).

## System Architecture

The Document Conversion System combines multiple technologies to handle the complexities of document processing, including OCR (Optical Character Recognition), layout analysis, and LLM-based post-processing.

```mermaid
flowchart TD
    subgraph "document_convert"
        A["multi_thread_process_to_doc.py"] --> B["Document Processing"]
        B --> C["Layout Analysis"]
        B --> D["OCR Processing"]
        B --> E["Format Conversion"]
        
        C --> C1["Structure Detection"]
        C --> C2["Table Detection"]
        
        D --> D1["Text Recognition"]
        D --> D2["Formula Recognition"]
        
        E --> E1["Markdown Generation"]
        E --> E2["DOCX Conversion"]
        E --> E3["XLSX Conversion"]
        
        F["Post-Processing"] --> F1["LLM Quality Improvement"]
        F --> F2["AsyncLLMQueryHandler"]
        
        B --> F
    end
    
    G[PDFs & Scanned Documents] --> A
    A --> H["Structured Text Output"]
```

The system is designed to efficiently process documents through a pipeline of specialized components, with multithreading to improve performance.

Sources: [Matrix/document-convert/readme.md:3-10]()

## Processing Pipeline

The Document Conversion System employs a sequential processing pipeline that handles different aspects of document conversion:

```mermaid
sequenceDiagram
    participant PDF as "PDF/Image Input"
    participant MT as "multi_thread_process_to_doc.py"
    participant LA as "Layout Analysis"
    participant OCR as "OCR Engine"
    participant FC as "Format Converter"
    participant LLM as "LLM Post-processor"
    participant OUT as "Output (MD/DOCX/XLSX)"
    
    PDF->>MT: Input document
    MT->>LA: Analyze document layout
    LA->>MT: Structure information
    MT->>OCR: Process document regions
    OCR->>MT: Extracted text
    MT->>FC: Convert to target format
    FC->>LLM: Raw converted document
    LLM->>OUT: Enhanced document
```

This pipeline handles documents page by page, with each stage building upon the results of the previous one. The use of multithreading allows for parallel processing of different document regions.

Sources: [Matrix/document-convert/readme.md:8-9](), [Matrix/document-convert/utils.py:1392-1414]()

## Key Components

### 1. Document Loading and Preprocessing

The system begins by loading documents using PyMuPDF (fitz) for PDFs or OpenCV for images. For PDFs, each page is converted to an image representation for further processing.

```python
def read_image(image_file) -> list:
    if os.path.basename(image_file)[-3:] == 'pdf':
        imgs = []
        with fitz.open(image_file) as pdf:
            for pg in range(0, pdf.page_count):
                page = pdf[pg]
                mat = fitz.Matrix(2, 2)
                pm = page.get_pixmap(matrix=mat, alpha=False)
                # ...processing continues
```

Sources: [Matrix/document-convert/utils.py:1392-1414]()

### 2. Layout Analysis

Layout analysis identifies different structural elements in the document, including:
- Text blocks
- Tables
- Figures/images
- Headers/titles
- Lists

The system uses a combination of computer vision techniques to detect and classify these elements, with specialized handling for each type.

Sources: [Matrix/document-convert/utils.py:799-864]()

### 3. OCR Processing

For text extraction, the system employs OCR capabilities to convert image-based text into machine-readable content. It uses a pipeline consisting of:

1. Text detection: Identifies regions that contain text
2. Text recognition: Converts detected text regions into characters
3. Post-processing: Refines the extracted text

The OCR implementation uses ONNX Runtime for efficient inference:

```mermaid
flowchart LR
    A["Image Input"] --> B["Text Detection"]
    B --> C["Text Recognition"]
    C --> D["Post-processing"]
    D --> E["Extracted Text"]
    
    subgraph "OCR Pipeline"
        B
        C
        D
    end
```

Sources: [Matrix/document-convert/utils.py:65-145](), [Matrix/document-convert/utils.py:1294-1327]()

### 4. Format Conversion

After extracting content from the document, the system converts it into various output formats:

#### Markdown

The `MarkdownDocument` class handles conversion to Markdown format, preserving document structure:

```python
class MarkdownDocument:
    def __init__(self):
        self.content = ""

    def add_figure(self, figure=None):
        if figure:
            self.content += f"![](<{figure}>)\n\n"
        
    def add_table(self, table=None):
        self.content += f"{table}\n\n"
```

Sources: [Matrix/document-convert/utils.py:1329-1364](), [Matrix/document-convert/utils.py:1367-1391]()

#### DOCX

The system can convert HTML tables and document structures to Microsoft Word format using the `HtmlToDocx` class:

```python
def convert_info_docx(img, res, save_folder, img_name):
    doc = Document()
    # ... configuration
    for i, region in enumerate(res):
        if region['type'].lower() == 'figure':
            # Handle figures
        elif region['type'].lower() == 'table':
            # Handle tables
        elif region['type'].lower() == 'title':
            # Handle titles
        else:
            # Handle text
```

Sources: [Matrix/document-convert/utils.py:875-936](), [Matrix/document-convert/utils.py:1058-1236]()

#### XLSX

For table data, the system can convert HTML tables to Excel format:

```python
def to_excel(html_table, excel_path):
    document_to_xl(html_table, excel_path)
```

Sources: [Matrix/document-convert/utils.py:632-793](), [Matrix/document-convert/utils.py:1451-1452]()

### 5. Multiprocessing Implementation

The system uses multiprocessing to improve performance, as referenced in the main script `multi_thread_process_to_doc.py`:

```shell
python multi_thread_process_to_doc.py <pdf-path> --process-num 8
```

This approach allows the system to process multiple document pages or regions concurrently.

Sources: [Matrix/document-convert/readme.md:26-29]()

## Installation and Setup

The Document Conversion System requires several dependencies:

```shell
pip install -r requirements.txt
python -m pip install fastdeploy-gpu-python -f https://www.paddlepaddle.org.cn/whl/fastdeploy.html
```

The system also uses pre-trained models that can be downloaded and extracted automatically.

Sources: [Matrix/document-convert/readme.md:14-20](), [Matrix/document-convert/utils.py:147-165]()

## Usage Guide

### Basic Usage

To convert a PDF to a structured document format:

```shell
python multi_thread_process_to_doc.py <pdf-path> --process-num 8
```

### Visualizing Layout

To visualize the layout detection results:

```shell
python multi_thread_process_to_doc.py <pdf-path> --process-num 8 --visualize-layout
```

### Docker Deployment

The system can be deployed using Docker with the provided Dockerfile.

Sources: [Matrix/document-convert/readme.md:22-41]()

## Integration with Matrix Data Pipeline

The Document Conversion System is a crucial component in the broader Matrix Data Pipeline, enabling the processing of document-based data for LLM training.

```mermaid
flowchart TD
    subgraph "Matrix Data Pipeline"
        A["Data Acquisition"]
        B["Data Cleaning"]
        C["Document Conversion System"]
        D["Training Data Generation"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> D
    D --> E["MAP-NEO Training"]
    
    C --> C1["multi_thread_process_to_doc.py"]
    C --> C2["OCR and Layout Analysis"]
    C --> C3["Format Conversion"]
    C --> C4["LLM Post-Processing"]
```

The Document Conversion System processes PDF and image-based content, which is then combined with text data from other cleaning pipelines to form the complete training dataset for the MAP-NEO model.

Sources: [Matrix/document-convert/readme.md:3-7]()

## Leveraged Technologies

The Document Conversion System builds upon several open-source solutions:

| Technology | Contribution |
|------------|--------------|
| PaddleOCR | Text detection and recognition |
| Pix2Text | Formula recognition |
| RapidOCR | Optimized OCR processing |
| Marker | Document structure analysis |

Sources: [Matrix/document-convert/readme.md:47-51]()

## Technical Considerations

### Performance Optimization

The system incorporates several optimizations:
- Multithreaded processing to utilize multiple CPU cores
- GPU acceleration through fastdeploy
- Optimized model inference with ONNX Runtime

### Memory Management

When using GPU acceleration, the system may require memory tuning to avoid OOM (Out of Memory) errors:

```
If a GPU OOM (Out of Memory) error occurs, you may consider suitably decreasing the <process-num>.
```

Sources: [Matrix/document-convert/readme.md:29-30]()

## Future Development

Planned improvements to the system include:
- Enhanced post-processing module
- Refined markdown generation
- Integration with qwen-long for OCR result correction

Sources: [Matrix/document-convert/readme.md:36-45]()

---

# Page: Multi-thread Processing Pipeline

# Multi-thread Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Matrix/document-convert/multi_thread_process_to_doc.py](Matrix/document-convert/multi_thread_process_to_doc.py)
- [Matrix/document-convert/readme.md](Matrix/document-convert/readme.md)

</details>



## Purpose and Scope

This document describes the multi-thread processing pipeline within the MAP-NEO document conversion system. This pipeline is responsible for transforming PDF documents and scanned images into structured formats suitable for LLM training, using parallel processing techniques to improve efficiency. The pipeline handles layout analysis, text extraction, table detection, formula recognition, and optional LLM-based post-processing.

For information about the overall Document Conversion System, see [Document Conversion System](#2.2). For details on OCR and Layout Analysis specifically, see [OCR and Layout Analysis](#2.2.2).

Sources: [Matrix/document-convert/readme.md:3-9]()

## System Architecture

### High-Level Pipeline Architecture

```mermaid
flowchart TD
    subgraph "multi_thread_process_to_doc.py"
        A["PDF Input"] --> B["Process Pool"]
        B --> |"Initialize Models"| C["Layout Detection"]
        C --> D["Element Processing"]
        D --> E["Text Recognition"]
        D --> F["Table Processing"]
        D --> G["Formula Recognition"]
        H["Optional LLM Post-Processing"] --> I["Output Generation"]
        E --> I
        F --> I
        G --> I
        I --> J["Markdown/DOCX Output"]
    end
```

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:5-16](), [Matrix/document-convert/readme.md:7-8]()

The multi-thread processing pipeline leverages parallel computing to efficiently process PDF documents. It uses Python's `multiprocessing.Pool` to distribute work across multiple processes, each handling a separate PDF document concurrently.

## Core Components

### Components and Responsibilities

```mermaid
flowchart LR
    subgraph "Pipeline Components"
        A["load_model()"] --> |"Initializes"| B["layout_model"]
        A --> |"Initializes"| C["det_model/rec_model"]
        A --> |"Initializes"| D["table_structurer"]
        A --> |"Initializes"| E["Analyzer"]
        
        F["process_predict()"] --> |"Uses"| B
        F --> |"Uses"| C
        F --> |"Uses"| D
        F --> |"Uses"| E
        
        F --> G["text_system()"]
        F --> H["AsyncLLMQueryHandler"]
        
        I["Pool.map()"] --> |"Invokes"| F
    end
```

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:34-152](), [Matrix/document-convert/multi_thread_process_to_doc.py:180-337]()

The pipeline consists of several key components:

1. **Model Loading Subsystem**: Initializes all required models in each process
   - Layout detection model
   - Text detection model
   - Text recognition model
   - Table analysis model
   - Formula recognition model

2. **Image Processing Functions**: Processes images extracted from PDFs
   - Layout analysis to identify document elements
   - Text detection and recognition
   - Table detection and structure extraction
   - Formula recognition

3. **Post-Processing Components**: Formats and enhances the extracted content
   - Optional LLM-based text correction
   - Conversion to markdown/DOCX output

## Processing Workflow

### Detailed Processing Flow

```mermaid
sequenceDiagram
    participant MC as "Main Process"
    participant PP as "Process Pool"
    participant WP as "Worker Process"
    participant LD as "Layout Detector"
    participant TR as "Text Recognizer"
    participant TA as "Table Analyzer"
    participant FR as "Formula Recognizer"
    participant LLM as "LLM Post-Processor"
    
    MC->>PP: Initialize with process_num
    MC->>PP: Load models in each process
    MC->>PP: Map PDFs to processes
    PP->>WP: process_predict(pdf_info)
    WP->>WP: Read images from PDF
    loop For each image
        WP->>LD: Detect layout elements
        LD-->>WP: Return layout results
        loop For each layout region
            WP->>WP: Extract region ROI
            alt is table region
                WP->>TA: Process table structure
                WP->>TR: Recognize text in table
                TA-->>WP: Return table structure
                TR-->>WP: Return text results
                WP->>WP: Match text with structure
            else is text/title/other region
                WP->>FR: Check for formulas
                alt contains formulas
                    FR-->>WP: Return formula text
                    WP->>TR: Recognize remaining text
                else no formulas
                    WP->>TR: Recognize all text
                end
                TR-->>WP: Return text results
            end
        end
    end
    opt post_process enabled
        WP->>LLM: Send for post-processing
        LLM-->>WP: Return improved text
    end
    WP->>WP: Convert to markdown/DOCX
    WP-->>MC: Return processing results
```

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:180-337](), [Matrix/document-convert/multi_thread_process_to_doc.py:405-412]()

## Implementation Details

### Multiprocessing Implementation

The pipeline utilizes Python's `multiprocessing.Pool` to create multiple worker processes. Each process independently loads all required models and processes assigned PDF documents. This approach allows for efficient parallel processing across multiple CPU cores and GPU devices.

Key implementation aspects:

1. A process pool is initialized with a specified number of worker processes
2. Each worker process loads all required models during initialization
3. PDF documents are distributed among the worker processes
4. Each process handles the entire conversion pipeline for its assigned documents

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:405-412]()

### Model Loading and Initialization

The `load_model()` function initializes all required models in each worker process:

```mermaid
flowchart TB
    subgraph "load_model()"
        A["Layout Model"] --> |"PP-StructureV2Layout"| B["layout_model"]
        C["Detection Model"] --> |"DBDetector"| D["det_model"]
        E["Recognition Model"] --> |"Recognizer"| F["rec_model"]
        G["Table Detection"] --> |"table()"| H["table_structurer"]
        I["Formula Recognition"] --> |"Latex2Text"| J["Analyzer"]
    end
```

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:34-152]()

The function configures models with appropriate runtime options, including:
- GPU device selection
- Threading parameters
- Batch size settings
- Model-specific thresholds and parameters

### Document Processing Pipeline

The main processing function, `process_predict()`, handles the complete document conversion workflow:

1. **Image Reading**: Extracts images from the PDF document
2. **Layout Analysis**: Identifies different elements in each page (text, titles, tables, figures)
3. **Element Processing**: Processes each detected element based on its type:
   - Tables are processed by the table analyzer
   - Text regions are processed by the OCR system
   - Formulas are processed by the formula recognizer
4. **Result Collection**: Aggregates results from all elements and pages
5. **Post-Processing**: Optionally enhances text quality using LLM-based correction
6. **Output Generation**: Converts the structured results to markdown or DOCX format

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:180-337]()

### Table Processing

For table regions, the pipeline performs specialized processing:

1. Table structure analysis using `table_structurer`
2. Text detection and recognition within the table region
3. Matching recognized text with the detected table structure
4. Generating HTML representation of the table

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:206-227]()

### Text and Formula Processing

For text regions, the pipeline:

1. Checks for mathematical formulas using `Analyzer.recognize_by_cnstd()`
2. Processes any detected formulas
3. Performs text recognition on the remaining content
4. Sorts and combines the results

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:229-299]()

### LLM Post-Processing

When enabled, the pipeline uses an LLM to improve the quality of extracted text:

1. Creates an `AsyncLLMQueryHandler` instance
2. Processes extracted text using asynchronous LLM queries
3. Replaces original text with improved versions from the LLM

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:329-332](), [Matrix/document-convert/readme.md:36-36]()

## Usage and Configuration

### Command-Line Interface

The pipeline is executed through a command-line interface with various configuration options:

| Argument | Default | Description |
|----------|---------|-------------|
| `root_path` | (required) | Path to the folder containing PDF files |
| `--process-num` | 4 | Number of processes to use |
| `--layout-model-path` | models/picodet_lcnet_x1_0_fgd_layout_cdla_infer | Path to the layout model |
| `--det-path` | models/ch_PP-OCRv4_det_infer | Path to the detection model |
| `--rec-path` | models/ch_PP-OCRv4_rec_infer | Path to the recognition model |
| `--formula-path` | models/latex_rec.pth | Path to the LaTeX recognition model |
| `--anay-path` | models/mfd.pt | Path to the analysis model |
| `--rec-bs` | 16 | Recognition batch size |
| `--post-process` | False | Enable LLM post-processing |
| `--save-intermediate` | False | Save intermediate files during processing |
| `--visualize-layout` | False | Save layout visualization files |

Example usage:
```
python multi_thread_process_to_doc.py /path/to/pdfs --process-num 8 --post-process
```

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:344-390](), [Matrix/document-convert/readme.md:22-35]()

### Optimizing Performance

The performance of the pipeline can be tuned by adjusting several parameters:

1. **Process Count**: Increase or decrease the number of worker processes based on available CPU cores
2. **Recognition Batch Size**: Adjust the batch size for text recognition to balance memory usage and throughput
3. **GPU Resources**: The pipeline uses GPU acceleration when available, and performance scales with GPU capabilities

If GPU memory issues occur, reducing the process count can help prevent out-of-memory errors.

Sources: [Matrix/document-convert/readme.md:28-29]()

## Integration with Document Conversion System

The multi-thread processing pipeline is a core component of the larger document conversion system, which transforms various document formats into structured text suitable for LLM training. This pipeline specifically handles the parallel processing aspect, enabling efficient conversion of large document collections.

Sources: [Matrix/document-convert/readme.md:3-9]()

---

# Page: OCR and Layout Analysis

# OCR and Layout Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Matrix/document-convert/multi_thread_process_to_doc.py](Matrix/document-convert/multi_thread_process_to_doc.py)
- [Matrix/document-convert/tools/visualize.py](Matrix/document-convert/tools/visualize.py)
- [Matrix/document-convert/utils.py](Matrix/document-convert/utils.py)

</details>



This document details the OCR (Optical Character Recognition) and Layout Analysis components in the MAP-NEO document conversion system. These components are responsible for extracting text from images and PDFs while preserving the document's structural information. For the overall document conversion pipeline, see [Document Conversion System](#2.2), and for post-processing of extracted content, see [LLM Post-Processing](#2.2.4).

## System Architecture Overview

The OCR and Layout Analysis system in MAP-NEO consists of several integrated components that work together to extract structured content from documents.

```mermaid
flowchart TD
    A["Input Document"] --> B["Layout Analysis"]
    B --> C["Structure Detection"]
    B --> D["Region Classification"]
    
    A --> E["Text Detection"]
    E --> F["Text Recognition"]
    
    C --> G["Region Processing"]
    D --> G
    F --> G
    
    G --> H1["Text Processing"]
    G --> H2["Table Processing"]
    G --> H3["Formula Recognition"]
    G --> H4["Figure Detection"]
    
    H1 --> I["Structured Document"]
    H2 --> I
    H3 --> I
    H4 --> I
```

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:34-152](), [Matrix/document-convert/utils.py:65-145]()

## Core Components

### Layout Detection Model

The system uses a PicoDet LCNet model for document layout analysis, capable of identifying different structural elements in a document.

```mermaid
flowchart LR
    A["Document Image"] --> B["layout_model"]
    B --> C["Region Classification"]
    C --> D1["text regions"]
    C --> D2["title regions"]
    C --> D3["list regions"]
    C --> D4["table regions"]
    C --> D5["figure regions"]
    
    subgraph "layout_labels"
        D1
        D2
        D3
        D4
        D5
        D6["equation regions"] 
        D7["header regions"]
        D8["footer regions"]
        D9["reference regions"]
        D10["figure_caption regions"]
    end
```

The system supports both a 5-class and 10-class layout detection model:
- 5-class model: text, title, list, table, figure
- 10-class model: text, title, figure, figure_caption, table, table_caption, header, footer, reference, equation

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:44-50]()

### Text Detection and Recognition

The system employs the PP-OCRv3/v4 models for text detection and recognition:

```mermaid
flowchart TD
    A["Image Region"] --> B["det_model (DBDetector)"]
    B --> C["Detected Text Boxes"]
    C --> D["rec_model (Recognizer)"]
    D --> E["Recognized Text with Confidence Scores"]
    
    subgraph "text_system"
        B
        C
        D
    end
    
    subgraph "ppocr (PP-OCRv3/v4)"
        B
        D
    end
```

The text detection component uses a DB (Differentiable Binarization) detector model that identifies regions containing text, while the recognition component converts these detected regions into actual text.

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:86-141](), [Matrix/document-convert/multi_thread_process_to_doc.py:155-164]()

## OCR Process Flow

```mermaid
sequenceDiagram
    participant I as "Input Document"
    participant L as "Layout Analysis"
    participant D as "Text Detector"
    participant R as "Text Recognizer"
    participant T as "Table Processor"
    participant F as "Formula Detector"
    participant O as "Output"
    
    I->>L: document image
    L->>L: detect layout regions
    
    loop For each region
        alt Table Region
            L->>T: process table structure
            L->>D: detect text in table
            D->>R: process text boxes
            T->>T: match structure with text
        else Formula Region
            L->>F: formula recognition
            F->>F: convert to readable text
        else Text/Title/List Region
            L->>D: detect text
            D->>R: recognize text
        end
    end
    
    L->>O: sorted layout with text
    O->>O: generate structured output
```

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:180-307]()

## Layout Analysis Details

The layout analysis system classifies document regions into different categories:

1. **Text** - Regular paragraph content
2. **Title** - Headings and subheadings
3. **List** - Bulleted or numbered lists
4. **Table** - Structured data in tabular format
5. **Figure** - Images, charts, or diagrams

In the extended model, additional categories include:
- **Figure Caption** - Text describing figures
- **Table Caption** - Text describing tables
- **Header** - Page headers
- **Footer** - Page footers
- **Reference** - Citations and references
- **Equation** - Mathematical formulas

After classifying regions, the system processes each type differently:

| Region Type | Processing Method |
|-------------|------------------|
| Text/Title/List | Standard OCR with text detection and recognition |
| Table | Table structure detection + OCR for cell content |
| Figure | Image extraction |
| Equation | Formula recognition using specialized models |

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:186-192](), [Matrix/document-convert/multi_thread_process_to_doc.py:197-298]()

## Text Processing

The text detection and recognition process follows these steps:

1. **Text Detection**: The DBDetector model identifies text regions and outputs bounding boxes
2. **Box Sorting**: Detected boxes are sorted from top to bottom, left to right using `sorted_boxes`
3. **Text Recognition**: Each detected region is processed by the recognizer to extract text
4. **Filtering**: Results below a confidence threshold are filtered out

```python
def text_system(img, thre = 0.5):
    result = ppocr.predict(img)
    bbox = []
    rec = []
    for i in range(len(result.rec_scores)):
        if result.rec_scores[i] > thre:
            bbox.append(np.reshape(result.boxes[i], (4, 2)))
            rec.append((result.text[i],result.rec_scores[i]))
    return bbox, rec, time.time() - time1
```

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:155-164](), [Matrix/document-convert/utils.py:42-63]()

## Table Detection and Processing

Tables undergo specialized processing:

```mermaid
flowchart TD
    A["Table Region"] --> B["table_structurer"]
    B --> C["Cell Structure Detection"]
    A --> D["text_system"]
    D --> E["Table Text Detection"]
    
    C --> F["Match"]
    E --> F
    F --> G["HTML Table"]
    
    subgraph "Table Structure Analysis"
        B
        C
        F
    end
```

The table detection process:

1. Identifies the table structure (rows, columns, cells)
2. Detects text within the table cells
3. Matches text to the appropriate cells
4. Converts the result to HTML format

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:206-227](), [Matrix/document-convert/utils.py:591-634]()

## Formula Recognition

For mathematical formulas and equations, the system uses a specialized Latex2Text component:

```mermaid
flowchart LR
    A["Document Region"] --> B["Analyzer (Latex2Text)"]
    B --> C["Formula Detection"]
    C --> D["MFD Output"]
    D --> E["Latex Text"]
    
    B --> F["Regular OCR"]
    F --> G["Regular Text"]
    
    E --> H["Sorted Combined Output"]
    G --> H
```

The system can recognize mathematical formulas and convert them to LaTeX text, which is then integrated with the regular text content.

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:235-299](), [Matrix/document-convert/multi_thread_process_to_doc.py:152]()

## Output Processing

After extracting all content, the system:

1. Sorts extracted regions according to their layout positions
2. Optionally performs post-processing using LLMs (see [LLM Post-Processing](#2.2.4))
3. Generates structured output formats (markdown, DOCX)

```mermaid
flowchart TD
    A["Extracted Regions"] --> B["sorted_layout_boxes"]
    B --> C["Post-processing"]
    C --> D1["convert_info_md"]
    C --> D2["convert_info_docx"]
    
    D1 --> E["Markdown Output"]
    D2 --> F["DOCX Output"]
```

The `sorted_layout_boxes` function organizes document elements according to their spatial positioning, handling both single-column and multi-column layouts.

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:313-332](), [Matrix/document-convert/utils.py:799-864](), [Matrix/document-convert/utils.py:1329-1364]()

## Components Implementation Details

### OrtInferSession

The system uses ONNX Runtime for model inference through the `OrtInferSession` class, which provides:

- CPU/GPU execution provider selection
- Model optimization
- Input/output name management
- Character list management for recognition models

```python
# Configuration example for ONNX Runtime session
sess_opt = SessionOptions()
sess_opt.log_severity_level = 4
sess_opt.enable_cpu_mem_arena = False
sess_opt.graph_optimization_level = GraphOptimizationLevel.ORT_ENABLE_ALL
```

Sources: [Matrix/document-convert/utils.py:65-145]()

### Image Processing

The OCR system includes utilities for image manipulation:

- `LoadImage` class for loading and converting images from various sources
- `get_rotate_crop_image` function for cropping and rotating detected text regions
- `get_minarea_rect_crop` function for minimal area rectangle-based cropping

These utilities ensure that text regions are properly normalized before being sent to the recognition model.

Sources: [Matrix/document-convert/utils.py:168-257](), [Matrix/document-convert/utils.py:1237-1293]()

## Integration with Multi-threaded Processing Pipeline

The OCR and Layout Analysis system is integrated into the multi-threaded document processing pipeline, allowing efficient processing of multiple documents:

```mermaid
flowchart TD
    A["Input Documents"] --> B["Pool of Workers"]
    
    subgraph "Worker Process"
        C["load_model"]
        D["process_predict"]
        E["Layout Analysis"]
        F["OCR Processing"]
        G["Table Processing"]
        H["Formula Recognition"]
    end
    
    B --> C
    C --> D
    D --> E
    D --> F
    D --> G
    D --> H
    
    D --> I["Output Documents"]
```

The multi-threaded architecture enables parallel processing of documents, with each worker process handling the complete OCR and layout analysis pipeline for a single document.

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:406-413]()

## Visualization Support

For debugging and verification purposes, the system includes visualization capabilities:

- `draw_ocr` function for visualizing detected text regions
- `draw_ocr_box_txt` function for detailed visualization of text boxes
- Color-coded visualization of different region types

These visualization tools help in debugging and verifying the OCR and layout analysis results.

Sources: [Matrix/document-convert/tools/visualize.py:132-173](), [Matrix/document-convert/multi_thread_process_to_doc.py:316-321]()

## Configuration and Customization

The OCR and Layout Analysis system can be configured through command-line arguments:

- Model paths for layout, detection, recognition, and formula models
- Batch size for recognition
- Post-processing options
- Visualization options

This flexibility allows adaptation to different document types and processing requirements.

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:346-357]()

---

# Page: Format Conversion

# Format Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Matrix/document-convert/requirements.txt](Matrix/document-convert/requirements.txt)
- [Matrix/document-convert/utils.py](Matrix/document-convert/utils.py)

</details>



## Overview

The Format Conversion module is a core component of the MAP-NEO Document Conversion System that transforms documents from one format to another. This system enables the pipeline to convert various document types (PDF, HTML, images) into structured formats suitable for training the MAP-NEO Large Language Model, including Markdown, DOCX, and XLSX files.

For information about the overall document conversion pipeline, see [Document Conversion System](#2.2), and for details on OCR and layout analysis that happens before format conversion, see [OCR and Layout Analysis](#2.2.2).

Sources: [Matrix/document-convert/utils.py:1329-1364](), [Matrix/document-convert/utils.py:1367-1390]()

## Supported Format Conversions

The module supports the following conversion paths:

```mermaid
graph TD
    A["PDF Document"] --> |"OCR & Layout Analysis"| B["Structured Content"]
    B --> C["Markdown (.md)"]
    B --> D["Word Document (.docx)"]
    B --> E["Excel Spreadsheet (.xlsx)"]
    
    F["HTML Content"] --> |"Table Extraction"| G["HTML Tables"]
    G --> E
    G --> D
    
    H["Images with Text"] --> |"OCR Processing"| B
```

Sources: [Matrix/document-convert/utils.py:875-941](), [Matrix/document-convert/utils.py:1367-1390](), [Matrix/document-convert/utils.py:692-717]()

## Key Components

The Format Conversion module consists of several specialized converters and utility classes that handle different aspects of document transformation:

```mermaid
classDiagram
    class "MarkdownDocument" {
        +content: string
        +add_figure()
        +add_table()
        +add_title()
        +add_text()
        +add_bullet_list()
        +save()
    }
    
    class "HtmlToDocx" {
        +table_style
        +paragraph_style
        +handle_table()
        +add_html_to_cell()
    }
    
    class "Element" {
        +element
        +style_dict
        +style()
    }
    
    class "Table" {
        +head: TableHead
        +body: TableBody
    }
    
    Element <|-- Table
    Element <|-- TableHead
    Element <|-- TableBody
    Element <|-- TableRow
    Element <|-- TableCell
    
    class "document_to_workbook()" {
        <<function>>
    }
    
    class "document_to_xl()" {
        <<function>>
    }
    
    class "convert_info_docx()" {
        <<function>>
    }
    
    class "convert_info_md()" {
        <<function>>
    }
```

Sources: [Matrix/document-convert/utils.py:554-586](), [Matrix/document-convert/utils.py:1058-1236](), [Matrix/document-convert/utils.py:1329-1364]()

### Markdown Conversion

The `MarkdownDocument` class provides a programmatic way to generate Markdown files from structured content. It supports adding various elements like figures, tables, headings, and text blocks to build a complete Markdown document.

```mermaid
sequenceDiagram
    participant "Structured Data" as SD
    participant "convert_info_md()" as CIM
    participant "MarkdownDocument" as MD
    participant "Markdown File" as MF
    
    SD->>CIM: Input structured content
    CIM->>MD: Create new document
    
    loop For each region in content
        alt region is figure
            CIM->>MD: add_figure()
        else region is table
            CIM->>MD: add_table()
        else region is text
            CIM->>MD: add_text()
        else region is title
            CIM->>MD: add_title()
        else region is list
            CIM->>MD: add_bullet_list()
        end
    end
    
    CIM->>MD: save()
    MD->>MF: Write to file
```

Sources: [Matrix/document-convert/utils.py:1329-1364](), [Matrix/document-convert/utils.py:1367-1390]()

### HTML to Excel Conversion

The system can convert HTML tables to Excel spreadsheets, preserving table structure and styling:

```mermaid
sequenceDiagram
    participant "HTML Document" as HTML
    participant "Premailer" as PR
    participant "get_Tables()" as GT
    participant "Table" as TB
    participant "document_to_workbook()" as DTW
    participant "Excel Workbook" as XL
    
    HTML->>PR: Inline CSS styles
    PR->>GT: Extract tables
    GT->>TB: Create Table objects
    TB->>DTW: Convert tables to sheets
    DTW->>XL: Generate workbook
```

The HTML to Excel conversion uses a hierarchy of classes to represent HTML table elements:

| Class | Purpose |
|-------|---------|
| `Element` | Base class for HTML elements with styling |
| `Table` | Represents an HTML table with head and body |
| `TableHead` | Represents the `<thead>` element |
| `TableBody` | Represents the `<tbody>` element |
| `TableRow` | Represents a `<tr>` element |
| `TableCell` | Represents `<td>` or `<th>` elements |

Sources: [Matrix/document-convert/utils.py:554-797](), [Matrix/document-convert/utils.py:632-637](), [Matrix/document-convert/utils.py:692-717]()

### HTML to DOCX Conversion

The `HtmlToDocx` class is a specialized HTML parser that converts HTML content to Word documents:

```mermaid
sequenceDiagram
    participant "HTML Content" as HTML
    participant "HtmlToDocx" as HTD
    participant "BeautifulSoup" as BS
    participant "Document" as DOC
    
    HTML->>HTD: Parse HTML
    HTD->>BS: Clean HTML (optional)
    
    loop For each HTML element
        alt element is table
            HTD->>HTD: handle_table()
            HTD->>DOC: add_table()
        else element is paragraph
            HTD->>DOC: add_paragraph()
        else element is list
            HTD->>DOC: add_paragraph() with formatting
        end
    end
    
    HTD->>DOC: Apply styles
```

The `handle_table()` method processes HTML tables recursively, handling nested tables and preserving cell merging and styling information.

Sources: [Matrix/document-convert/utils.py:1058-1236](), [Matrix/document-convert/utils.py:875-941]()

### Structured Content to Document Conversion

The system provides functions to convert the structured content (extracted by OCR and layout analysis) into various document formats:

1. `convert_info_docx()`: Converts structured content to a Word document
2. `convert_info_md()`: Converts structured content to a Markdown document
3. `to_excel()`: Converts HTML tables to Excel spreadsheets

```mermaid
graph TD
    A["Structured Content"] --> B{"Region Type?"}
    
    B -->|"Figure"| C["Add Image"]
    B -->|"Table"| D["Add Table"]
    B -->|"Text"| E["Add Text"]
    B -->|"Title"| F["Add Heading"]
    B -->|"List"| G["Add Bullet List"]
    
    C --> H["Output Document"]
    D --> H
    E --> H
    F --> H
    G --> H
```

Sources: [Matrix/document-convert/utils.py:875-941](), [Matrix/document-convert/utils.py:1367-1390](), [Matrix/document-convert/utils.py:1451-1452]()

## Implementation Details

### Excel Styling System

The Excel conversion maintains styling information from the source HTML:

1. CSS styles are parsed and converted to Excel styles using the `StyleDict` class
2. Font properties, cell alignment, borders, and fills are preserved
3. The `style_dict_to_named_style()` function converts CSS styles to Excel named styles

The system handles special cell types like currency, percentages, and dates with appropriate number formatting.

Sources: [Matrix/document-convert/utils.py:447-499](), [Matrix/document-convert/utils.py:502-550]()

### Markdown Document Construction

The `MarkdownDocument` class provides the following methods to build Markdown content:

- `add_figure()`: Adds an image with optional path
- `add_table()`: Adds an HTML table
- `add_title()`: Adds a heading with specified level (1-6)
- `add_text()`: Adds a paragraph of text
- `add_bullet_list()`: Adds a bulleted list of items
- `save()`: Writes the Markdown content to a file

Sources: [Matrix/document-convert/utils.py:1329-1364]()

### Document Saving

The conversion results are saved to the filesystem with appropriate file extensions:

```mermaid
graph TD
    A["Conversion Result"] --> B["save_structure_res()"]
    
    B --> C["Excel Files (.xlsx)"]
    B --> D["Markdown Files (.md)"]
    B --> E["Word Documents (.docx)"]
    B --> F["JSON Metadata (.txt)"]
    B --> G["Extracted Images (.jpg)"]
```

The `save_structure_res()` function handles saving both the structured data and any associated images extracted from the document.

Sources: [Matrix/document-convert/utils.py:1415-1450]()

## Dependencies

The Format Conversion module relies on several external libraries:

| Library | Purpose |
|---------|---------|
| python-docx | Word document creation and manipulation |
| openpyxl | Excel spreadsheet creation and manipulation |
| PyMuPDF (fitz) | PDF reading and processing |
| BeautifulSoup4 | HTML parsing and manipulation |
| lxml | XML/HTML processing |
| premailer | CSS style inlining for HTML |

These dependencies are specified in the project's requirements file.

Sources: [Matrix/document-convert/requirements.txt:1-37]()

## Integration with Document Conversion Pipeline

The Format Conversion module acts as the final stage in the document conversion pipeline:

```mermaid
flowchart LR
    A["PDF/Image Input"] --> B["OCR Processing"]
    B --> C["Layout Analysis"]
    C --> D["Structured Content"]
    D --> E["Format Conversion"]
    
    E --> F["Markdown (.md)"]
    E --> G["Word (.docx)"]
    E --> H["Excel (.xlsx)"]
    
    F --> I["Training Data"]
    G --> I
    H --> I
    
    I --> J["MAP-NEO LLM"]
```

By converting documents into these standardized formats, the Format Conversion module enables the MAP-NEO training pipeline to efficiently process diverse document types and incorporate their content into the language model training.

Sources: [Matrix/document-convert/utils.py:1367-1390](), [Matrix/document-convert/utils.py:875-941](), [Matrix/document-convert/utils.py:1451-1452]()

---

# Page: LLM Post-Processing

# LLM Post-Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Matrix/document-convert/multi_thread_process_to_doc.py](Matrix/document-convert/multi_thread_process_to_doc.py)
- [Matrix/document-convert/tools/llm_post_process.py](Matrix/document-convert/tools/llm_post_process.py)

</details>



## Introduction and Purpose

The LLM Post-Processing component serves as the final refinement stage in the MAP-NEO document conversion pipeline. After documents undergo OCR, layout analysis, and content extraction, the resulting text often contains recognition errors, formatting issues, and structural problems. This component leverages Large Language Models to clean and improve the extracted text by:

1. Correcting OCR recognition errors (e.g., misrecognized characters)
2. Fixing formatting issues (improper line breaks, spaces)
3. Enhancing the semantic coherence of extracted text
4. Maintaining the original language and meaning

For information about the overall document conversion process, see [Document Conversion System](#2.2).

Sources: [Matrix/document-convert/tools/llm_post_process.py:8-38](), [Matrix/document-convert/multi_thread_process_to_doc.py:329-331]()

## Architecture and Integration

### System Architecture

```mermaid
graph TD
    A["DocumentConversionPipeline"] --> B["OCRProcessing"]
    B --> C["LayoutAnalysis"]
    C --> D["TextExtraction"]
    D --> E["PostProcessCheck"]
    E -->|"post_process=True"| F["AsyncLLMQueryHandler"]
    E -->|"post_process=False"| G["SkipLLMProcessing"]
    F --> H["thread_pool_executor_for_async"]
    H --> I["async_process_queries"]
    I --> J["async_query_openai"]
    J --> K["ExternalLLMAPI(qwen-long)"]
    K --> J
    J --> I
    I --> H
    H --> F
    F --> L["convert_info_md"]
    G --> L
```

The diagram shows how LLM Post-Processing is integrated into the document conversion pipeline. The integration occurs at line 329 in `multi_thread_process_to_doc.py`, where the system checks if post-processing is enabled before applying it to the extracted content.

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:329-331](), [Matrix/document-convert/tools/llm_post_process.py:40-71]()

## Implementation Details

### AsyncLLMQueryHandler Class

The core implementation is the `AsyncLLMQueryHandler` class in `llm_post_process.py`:

```mermaid
classDiagram
    class AsyncLLMQueryHandler {
        -api_key: str
        -aclient: AsyncOpenAI
        +__init__(api_key)
        +async_query_openai(query, prompt, **kwargs): str
        +async_process_queries(queries, **kwargs): list
    }
    
    class thread_pool_executor_for_async {
        +function(async_func, *args, **kwargs): result
    }
    
    AsyncLLMQueryHandler --> thread_pool_executor_for_async: "uses for parallel processing"
```

Key methods of the `AsyncLLMQueryHandler` class:

1. `__init__`: Initializes the handler with an API key and sets up the AsyncOpenAI client
2. `async_query_openai`: Sends a single query to the external LLM API with a specified prompt
3. `async_process_queries`: Processes multiple queries in parallel using asyncio.gather

The handler uses AsyncOpenAI to interact with the "qwen-long" model through the DashScope API compatibility layer.

Sources: [Matrix/document-convert/tools/llm_post_process.py:40-78]()

### Prompts and Processing

The system defines three specialized prompts to guide the LLM's text improvement process:

| Prompt | Purpose | Code Location |
|--------|---------|---------------|
| `chinese_prompt` | For correcting Chinese text | [Matrix/document-convert/tools/llm_post_process.py:8-9]() |
| `english_prompt` | For correcting English text | [Matrix/document-convert/tools/llm_post_process.py:9-10]() |
| `pdf_convert_prompt` | For converting PDF content to Markdown | [Matrix/document-convert/tools/llm_post_process.py:12-38]() |

These prompts instruct the LLM to focus on specific correction tasks:
- Correcting OCR errors (spelling mistakes, grammatical errors)
- Fixing formatting issues (spaces, line breaks)
- Ensuring semantic coherence
- Preserving the original language and meaning

Sources: [Matrix/document-convert/tools/llm_post_process.py:8-38](), [Matrix/document-convert/tools/llm_post_process.py:45-70]()

### Integration in Document Conversion Pipeline

The LLM Post-Processing is integrated at the final stage of the document conversion pipeline:

```python
if post_process:
    handler = AsyncLLMQueryHandler()
    results = thread_pool_executor_for_async(handler.async_process_queries, all_res)
```

The `thread_pool_executor_for_async` function uses a ThreadPoolExecutor to run the asynchronous processing function in a separate thread, allowing the main thread to continue while waiting for API responses.

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:329-331](), [Matrix/document-convert/tools/llm_post_process.py:98-101]()

## Data Flow Process

```mermaid
sequenceDiagram
    participant PDF as "PDFDocument"
    participant Process as "process_predict()"
    participant OCR as "OCR/LayoutProcessing"
    participant Handler as "AsyncLLMQueryHandler"
    participant LLM as "ExternalLLMAPI(qwen-long)"
    participant Output as "OutputGeneration"
    
    PDF->>Process: Input document
    Process->>OCR: Extract text and structure
    OCR->>Process: Return all_res (extracted content)
    alt post_process is True
        Process->>Handler: Initialize handler
        Process->>Handler: Pass all_res to thread_pool_executor_for_async
        Handler->>Handler: Process queries in parallel
        loop For each text segment
            Handler->>LLM: Send async_query_openai request
            LLM->>Handler: Return improved text
        end
        Handler->>Process: Return processed results
    end
    Process->>Output: Generate final document (convert_info_md)
```

This sequence diagram illustrates the complete data flow through the LLM Post-Processing system when enabled.

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:180-333](), [Matrix/document-convert/tools/llm_post_process.py:72-78]()

## Configuration and Setup

The LLM Post-Processing can be enabled using the `--post-process` command-line argument when running the document conversion script:

```
python multi_thread_process_to_doc.py /path/to/documents --post-process
```

Requirements for successful operation:
1. Environment variables must be set:
   - `app_id`: Application ID for API authentication
   - `api_key`: API key for authentication

2. Validation process (lines 374-391 in `multi_thread_process_to_doc.py`):
   - Checks if both environment variables exist
   - If valid, enables post-processing with `init_app_id()`
   - If invalid, disables post-processing with a warning message

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:355](), [Matrix/document-convert/multi_thread_process_to_doc.py:374-391]()

## Example Use Case

Consider a document with a table and OCR-recognized text:

Original OCR text:
```
lntroduction to ML Algorithms
Algor1thm    Appl1cation    Advantage
Random F0rest    Class1fication    Handles non-l1near data
SVM    Regre ssion    Works w3ll with high dimensi0ns
```

After LLM Post-Processing:
```
Introduction to ML Algorithms

| Algorithm | Application | Advantage |
| --- | --- | --- |
| Random Forest | Classification | Handles non-linear data |
| SVM | Regression | Works well with high dimensions |
```

This example demonstrates how the LLM Post-Processing corrects OCR errors, improves formatting, and converts unstructured text to properly formatted Markdown.

Sources: [Matrix/document-convert/tools/llm_post_process.py:8-38]()

## Related Pages

- [Document Conversion System](#2.2)
- [OCR and Layout Analysis](#2.2.2)
- [Format Conversion](#2.2.3)

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Matrix/document-convert/Dockerfile](Matrix/document-convert/Dockerfile)
- [Matrix/document-convert/requirements.txt](Matrix/document-convert/requirements.txt)

</details>



This document explains how to deploy and run the Document Conversion System using Docker. The deployment process focuses on setting up the necessary environment with all required dependencies to execute the document conversion pipeline efficiently. For details about the document conversion process itself, see [Document Conversion System](#2.2) and its related subsections like [Multi-thread Processing Pipeline](#2.2.1) and [OCR and Layout Analysis](#2.2.2).

## System Requirements

Before deploying the Document Conversion System, ensure your environment meets the following requirements:

- A CUDA-compatible GPU with at least 8GB of memory
- NVIDIA drivers supporting CUDA 11.2
- Docker installed with NVIDIA container toolkit
- Sufficient disk space (at least 20GB) for the Docker image and processed documents

Sources: [Matrix/document-convert/Dockerfile:1-7]()

## Deployment Architecture

The Document Conversion System is containerized using Docker to ensure consistent execution environment across different deployments. The container includes all necessary dependencies including PaddlePaddle, PyTorch, and various document processing libraries.

```mermaid
flowchart TD
    subgraph "Document Conversion System Docker Container"
        A["PaddlePaddle Base Image"] --> B["System Dependencies"]
        B --> C["Python Dependencies"]
        C --> D["PyTorch with CUDA"]
        D --> E["FastDeploy GPU"]
        
        F["Document Conversion Components"] --> G["multi_thread_process_to_doc.py"]
        F --> H["OCR and Layout Analysis"]
        F --> I["Format Conversion"]
        F --> J["LLM Post-Processing"]
    end
    
    K["Input Documents"] --> F
    F --> L["Processed Documents"]
```

The container runs on top of the PaddlePaddle base image with CUDA support, which provides the foundation for the OCR capabilities. Additional Python dependencies and PyTorch are installed to support various document processing tasks.

Sources: [Matrix/document-convert/Dockerfile:1-7](), [Matrix/document-convert/requirements.txt:1-38]()

## Docker Container Setup

### Dockerfile Overview

The Document Conversion System uses a Dockerfile that:
1. Starts from a PaddlePaddle GPU base image with CUDA 11.2 support
2. Sets up a workspace and copies the necessary files
3. Installs system dependencies for visual processing
4. Installs Python packages from requirements.txt
5. Configures PyTorch with CUDA support
6. Installs FastDeploy for accelerated inference

```mermaid
flowchart LR
    A["Dockerfile"] --> B["Base Image Selection"]
    B --> C["System Dependencies"]
    C --> D["Python Requirements"]
    D --> E["GPU Libraries"]
    E --> F["Final Container"]
```

Sources: [Matrix/document-convert/Dockerfile:1-7]()

### Building the Docker Image

To build the Docker image:

```bash
cd Matrix/document-convert
docker build -t document-convert .
```

This process may take several minutes as it installs all required dependencies.

Sources: [Matrix/document-convert/Dockerfile:1-7]()

## Running the Container

Once built, you can run the document conversion system with the following command:

```bash
docker run --gpus all -v /path/to/input/documents:/workspace/input \
-v /path/to/output:/workspace/output \
document-convert python multi_thread_process_to_doc.py \
--input_dir /workspace/input \
--output_dir /workspace/output
```

This command:
- Enables GPU access with `--gpus all`
- Mounts input and output directories from the host system
- Runs the multi-threaded document processing script

Sources: [Matrix/document-convert/Dockerfile:1-7]()

## Dependencies

The Document Conversion System relies on numerous libraries for document processing, OCR, and machine learning capabilities:

| Category | Key Dependencies |
|----------|------------------|
| Document Processing | PyMuPDF, python_docx, openpyxl |
| Image Processing | opencv_python, Pillow, Shapely |
| OCR & Layout | fastdeploy-gpu-python, cnstd |
| ML & Inference | torch, transformers, onnxruntime_gpu |
| LaTeX Support | timm, albumentations |
| API Integration | wenxin-api, dashscope |

Particularly important are the GPU-accelerated components that enable efficient document processing:
- CUDA 11.2 with cuDNN 8.2
- PyTorch 1.10.1 with CUDA support
- fastdeploy-gpu-python for accelerated inference

Sources: [Matrix/document-convert/requirements.txt:1-38]()

## Integration with Document Conversion Pipeline

The deployed Docker container provides the runtime environment for the entire document conversion pipeline, which consists of multiple stages as shown below:

```mermaid
flowchart TD
    A["Input Documents"] --> B["Document Conversion Container"]
    
    subgraph "Document Conversion Pipeline"
        B --> C["Layout Analysis"]
        C --> D["OCR Processing"]
        D --> E["Format Conversion"]
        E --> F["LLM Post-Processing"]
    end
    
    F --> G["Processed Output"]
```

The container orchestrates the execution of these components through the multi-threaded processing script, utilizing GPU acceleration where applicable.

Sources: [Matrix/document-convert/Dockerfile:1-7](), [Matrix/document-convert/requirements.txt:1-38]()

## Configuration Options

The document conversion pipeline can be configured through command-line arguments to the main processing script. Common configuration options include:

- Input and output directory paths
- Number of processing threads
- OCR model selection
- Post-processing options

Detailed configuration options can be found in the multi-thread processing script documentation in [Multi-thread Processing Pipeline](#2.2.1).

## Troubleshooting

### Common Issues

1. **GPU Memory Issues**: If you encounter GPU out-of-memory errors, try reducing batch sizes or processing fewer documents simultaneously.

2. **Missing Dependencies**: Ensure all dependencies are correctly installed. The requirements.txt file includes a comment about manually installing fastdeploy-gpu-python:
   ```
   # please also do the following
   # python -m pip install fastdeploy-gpu-python -f https://www.paddlepaddle.org.cn/whl/fastdeploy.html
   ```
   This is already handled by the Dockerfile but may be needed if you're running outside Docker.

3. **CUDA Compatibility**: Ensure your NVIDIA drivers are compatible with CUDA 11.2 as specified in the Dockerfile.

Sources: [Matrix/document-convert/requirements.txt:20-21]()

## Performance Considerations

The document conversion system is designed to leverage GPU acceleration for computationally intensive tasks such as OCR and layout analysis. For optimal performance:

- Use a GPU with sufficient memory (16GB+ recommended for processing large documents)
- Adjust thread count based on your CPU and memory availability
- Consider batch processing for large document collections

The multi-threaded architecture allows for efficient parallel processing of documents, significantly reducing overall conversion time compared to sequential processing.

---

# Page: High-Quality Data Acquisition

# High-Quality Data Acquisition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Matrix/README.md](Matrix/README.md)
- [Matrix/chinese_data_clean_pipeline/chinese_data_pipeline.png](Matrix/chinese_data_clean_pipeline/chinese_data_pipeline.png)
- [Matrix/english_data_clean_pipeline/english_data_pipeline.png](Matrix/english_data_clean_pipeline/english_data_pipeline.png)

</details>



This page documents the high-quality data acquisition component of the Matrix Data Pipeline in MAP-NEO. It focuses on the specialized methods used to acquire domain-specific, high-quality training data from web sources like Common Crawl, with particular emphasis on mathematics, K-12 educational content, and wiki reference materials. For information about general data cleaning processes, see [Data Cleaning Pipelines](#2.1).

## Overview and Purpose

The high-quality data acquisition module addresses a critical challenge in language model training: obtaining sufficient quantities of specialized, high-quality content in domains that require precise knowledge representation. While general web crawls provide broad coverage, they often lack depth in technical domains or contain noisy, low-quality content.

This component implements an iterative pipeline for obtaining domain-specific data from Common Crawl and other web sources, inspired by techniques used in the DeepSeekMath project.

Sources: [Matrix/README.md:26-28]()

## System Architecture

### Position in the Matrix Data Pipeline

The high-quality data acquisition component is a specialized subsystem of the Matrix Data Pipeline, working alongside other data acquisition and processing components.

```mermaid
graph TD
    A["Matrix Data Pipeline"] --> B["Data Acquisition"]
    A --> C["Data Cleaning"]
    A --> D["Document Conversion"]
    
    B --> B1["Common Crawl Processing"]
    B --> B2["High-Quality Data Acquisition"]
    B --> B3["General Web Content"]
    
    B2 --> B2A["Math Content Acquisition"]
    B2 --> B2B["K12 Educational Content"]
    B2 --> B2C["Wiki Reference Content"]
    
    C --> C1["English Data Cleaning"]
    C --> C2["Chinese Data Cleaning"]
    
    B2A --> C
    B2B --> C
    B2C --> C
```

This diagram shows how the high-quality data acquisition component fits within the broader Matrix Data Pipeline architecture. The specialized content it collects feeds into the appropriate data cleaning pipelines based on language.

Sources: [Matrix/README.md:26-28]()

## Iterative Acquisition Methodology

The high-quality data acquisition process follows an iterative pipeline methodology inspired by the approach used in the DeepSeekMath project for collecting mathematical content.

```mermaid
flowchart LR
    A["Common Crawl"] --> B["Domain URL Pattern Matching"]
    B --> C["Content Extraction"]
    C --> D["Quality Assessment"]
    D --> E["Domain-Specific Filtering"]
    E --> F["Iterative Refinement"]
    F -->|"Feedback Loop"| B
    F --> G["High-Quality Domain Corpus"]
    G --> H1["Math Dataset"]
    G --> H2["K12 Dataset"]
    G --> H3["Wiki Dataset"]
```

The iterative nature of this pipeline allows for continuous refinement of the acquisition process based on quality assessment and domain-specific requirements.

Sources: [Matrix/README.md:26-28]()

## Target Domains

The high-quality data acquisition module focuses on three primary domains:

### Mathematics Content

Mathematics content requires specialized handling due to the presence of formulas, equations, and precise notation. The acquisition process targets websites with high concentrations of mathematical content, including research papers, educational resources, and specialized forums.

### K-12 Educational Content

K-12 educational content provides fundamental knowledge across various subjects. The acquisition process focuses on extracting structured educational materials covering core K-12 subjects, ensuring accuracy, age-appropriateness, and instructional integrity.

### Wiki Reference Content

Wiki-style reference content offers comprehensive, well-structured information on a wide range of topics. The acquisition process prioritizes sources with high-quality, factual information, extracting structured content including articles, definitions, and references.

Sources: [Matrix/README.md:26-28]()

## Implementation Approach

The high-quality data acquisition process uses Common Crawl as its primary data source and applies specialized filtering and extraction techniques for each target domain.

### Common Crawl Processing

Common Crawl is a publicly available web crawl dataset containing petabytes of web content. The high-quality data acquisition pipeline:

1. Identifies URLs likely to contain high-quality content in target domains
2. Extracts and processes content from these URLs
3. Applies domain-specific filtering and quality assessment
4. Formats content for inclusion in training datasets

### Quality Assessment Criteria

Quality assessment is a critical component of the acquisition process. While specific criteria may vary by domain, common quality indicators include:

| Quality Dimension | Assessment Criteria |
|-------------------|---------------------|
| Content Relevance | Domain-specific terminology, topics, and knowledge areas |
| Content Accuracy | Correctness of information, formulas, and facts |
| Content Structure | Well-organized, coherent presentation of information |
| Content Completeness | Comprehensive coverage of topics within the domain |
| Content Clarity | Clear, understandable explanations and descriptions |

Sources: [Matrix/README.md:26-28]()

## Integration with Data Processing Pipeline

The high-quality data acquired through this process is integrated with the broader Matrix Data Pipeline through the following workflow:

```mermaid
sequenceDiagram
    participant CC as "Common Crawl"
    participant HQDA as "High-Quality Data Acquisition"
    participant EDP as "English Data Processing"
    participant CDP as "Chinese Data Processing"
    participant TP as "Training Pipeline"
    
    CC->>HQDA: Raw web data
    HQDA->>HQDA: Domain filtering & quality assessment
    HQDA->>HQDA: Content extraction & processing
    HQDA->>EDP: English domain-specific content
    HQDA->>CDP: Chinese domain-specific content
    EDP->>TP: Cleaned English content
    CDP->>TP: Cleaned Chinese content
```

This sequence diagram illustrates how high-quality domain-specific content flows from Common Crawl through the specialized acquisition process, into language-specific data cleaning pipelines, and ultimately into the training pipeline.

Sources: [Matrix/README.md:26-28]()

## Usage Example

While specific implementation details are contained in the `get_high_quality_data` directory, the general approach for utilizing this component involves:

1. Configuring domain-specific URL patterns and extraction rules
2. Setting quality thresholds and assessment criteria
3. Defining output formats and storage locations
4. Executing the iterative acquisition pipeline
5. Monitoring quality metrics and refining the process

The resulting high-quality, domain-specific datasets are then integrated into the broader training corpus for the MAP-NEO model.

Sources: [Matrix/README.md:26-28]()

## Related Components

- [Matrix Data Pipeline](#2) - The overall data processing infrastructure
- [Data Cleaning Pipelines](#2.1) - General approach to data cleaning
- [English Data Cleaning](#2.1.1) - Processing for English text data
- [Chinese Data Cleaning](#2.1.2) - Processing for Chinese text data
- [Document Conversion System](#2.2) - Processing for structured documents

---

# Page: Model Architecture and Checkpoints

# Model Architecture and Checkpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figure/eval_radar.png](figure/eval_radar.png)

</details>



This document provides a comprehensive overview of the MAP-NEO language model architecture and the various model checkpoints available in the repository. For information about the data processing pipeline used to prepare training data, see [Matrix Data Pipeline](#2).

## Model Architecture Overview

MAP-NEO is a transformer-based large language model trained from scratch on 4.5T English and Chinese tokens. The architecture follows modern LLM design principles with optimizations for bilingual performance and efficiency.

```mermaid
graph TD
    subgraph "MAP-NEO_Architecture"
        A["Input Embedding Layer"] --> B["Transformer Blocks"]
        B --> C["Output Layer"]
        
        subgraph "Transformer_Block"
            D["Self-Attention"] --> E["Feed Forward Network"]
            E --> F["Layer Normalization"]
        end
    end
    
    subgraph "Tokenization"
        T1["Input Text"] --> T2["Tokenizer"]
        T2 --> T3["Token IDs"]
        T3 --> A
    end
    
    subgraph "Model_Variants"
        C --> V1["MAP-NEO 7B Series"]
        C --> V2["MAP-NEO 2B Series"]
        C --> V3["Scaling Law Models"]
    end
```

MAP-NEO employs a decoder-only transformer architecture similar to models like LLaMA2. The model processes tokenized text through multiple transformer blocks, each containing self-attention mechanisms and feed-forward networks. The architecture is scaled to different parameter counts (7B, 2B, and smaller) to study scaling laws and provide options for different deployment scenarios.

Sources: README.md

## Model Family and Variants

MAP-NEO consists of multiple model variants, forming a comprehensive model family that caters to different use cases and computational constraints.

```mermaid
graph TD
    A["MAP-NEO Model Family"] --> B["MAP-NEO 7B Series"]
    A --> C["MAP-NEO 2B Series"]
    A --> D["Scaling Law Models"]
    
    B --> B1["MAP-NEO 7B Base"]
    B --> B2["MAP-NEO 7B Instruct"]
    B --> B3["MAP-NEO 7B SFT"]
    B --> B4["MAP-NEO 7B Intermediate Checkpoints"]
    B --> B5["MAP-NEO 7B Decay"]
    
    C --> C1["MAP-NEO 2B Base"]
    
    D --> D1["MAP-NEO 980M"]
    D --> D2["MAP-NEO 460M"]
    D --> D3["MAP-NEO 250M"]
```

The model variants differ in their parameter count, training objectives, and fine-tuning approaches. The base models are pre-trained on the general corpus, while instruct and SFT variants are fine-tuned for following instructions and specific tasks.

Sources: README.md

### MAP-NEO 7B Series

The MAP-NEO 7B series represents the flagship models with approximately 7 billion parameters. These models demonstrate performance comparable to LLaMA2 7B while excelling in bilingual (English and Chinese) tasks.

| Model Variant | Description | Parameters | Training Objective |
|---------------|-------------|------------|-------------------|
| MAP-NEO 7B Base | Foundation model trained on 4.5T tokens | ~7B | Next token prediction |
| MAP-NEO 7B Instruct | Fine-tuned for instruction following | ~7B | Instruction following |
| MAP-NEO 7B SFT | Supervised fine-tuned for specific tasks | ~7B | Task-specific optimization |
| MAP-NEO 7B Intermediate | Checkpoints captured during training | ~7B | Training progression study |
| MAP-NEO 7B Decay | Models with learning rate decay variations | ~7B | Training optimization study |

The MAP-NEO 7B Base serves as the foundation model, while the Instruct and SFT variants are specialized for different use cases. The intermediate checkpoints provide valuable resources for studying the progression of model learning during training.

Sources: README.md

### MAP-NEO 2B and Scaling Law Models

To study scaling laws and provide lighter alternatives for resource-constrained environments, MAP-NEO includes smaller model variants with fewer parameters.

| Model Variant | Description | Parameters | Key Characteristics |
|---------------|-------------|------------|---------------------|
| MAP-NEO 2B Base | Medium-sized foundation model | ~2B | Balance of performance and efficiency |
| MAP-NEO 980M | Scaling law study model | ~980M | Performance at sub-1B scale |
| MAP-NEO 460M | Scaling law study model | ~460M | Efficiency-optimized model |
| MAP-NEO 250M | Scaling law study model | ~250M | Minimal viable parameter count |

These smaller models are particularly useful for deployment scenarios with limited computational resources or for studying how model performance scales with parameter count.

Sources: README.md

## Model Performance

The MAP-NEO 7B series demonstrates strong performance across various benchmarks, especially in challenging tasks like reasoning, mathematics, and coding. The models show comparable performance to LLaMA2 7B while excelling in bilingual capabilities.

```mermaid
graph LR
    subgraph "Performance_Categories"
        A["Reasoning Tasks"]
        B["Mathematical Problems"]
        C["Coding Challenges"]
        D["Multilingual Capabilities"]
    end
    
    subgraph "Model_Performance"
        M1["MAP-NEO 7B Base"]
        M2["MAP-NEO 7B Instruct"]
        M3["MAP-NEO 7B SFT"]
    end
    
    M1 --> A
    M1 --> D
    M2 --> A
    M2 --> B
    M2 --> C
    M2 --> D
    M3 --> B
    M3 --> C
```

The evaluation results show that MAP-NEO models perform well across diverse tasks, with specialized variants showing particular strengths in their target domains.

Sources: README.md

## Available Checkpoints

All MAP-NEO model checkpoints are publicly available and can be accessed through Hugging Face. These checkpoints can be used for both research and commercial purposes under the terms specified in the license.

| Model Variant | Hugging Face Repository | Use Case |
|---------------|-------------------------|----------|
| MAP-NEO 7B Base | [m-a-p/neo_7b](https://huggingface.co/m-a-p/neo_7b) | General purpose applications |
| MAP-NEO 7B Instruct | [m-a-p/neo_7b_instruct_v0.1](https://huggingface.co/m-a-p/neo_7b_instruct_v0.1) | Instruction-following assistants |
| MAP-NEO 7B SFT | [m-a-p/neo_7b_sft_v0.1](https://huggingface.co/m-a-p/neo_7b_sft_v0.1) | Task-specific applications |
| MAP-NEO 7B Intermediate | [m-a-p/neo_7b_intermediate](https://huggingface.co/m-a-p/neo_7b_intermediate) | Research on training progression |
| MAP-NEO 7B Decay | [m-a-p/neo_7b_decay](https://huggingface.co/m-a-p/neo_7b_decay) | Research on learning rate strategies |
| MAP-NEO 2B Base | [m-a-p/neo_2b_general](https://huggingface.co/m-a-p/neo_2b_general) | Resource-efficient applications |
| MAP-NEO 980M | [m-a-p/neo_scalinglaw_980M](https://huggingface.co/m-a-p/neo_scalinglaw_980M) | Scaling law research, edge devices |
| MAP-NEO 460M | [m-a-p/neo_scalinglaw_460M](https://huggingface.co/m-a-p/neo_scalinglaw_460M) | Scaling law research, edge devices |
| MAP-NEO 250M | [m-a-p/neo_scalinglaw_250M](https://huggingface.co/m-a-p/neo_scalinglaw_250M) | Scaling law research, edge devices |

Sources: README.md

## Checkpoint Usage and Integration

The MAP-NEO model checkpoints are compatible with the Hugging Face Transformers library, making it straightforward to load and use these models in various applications.

```mermaid
graph TD
    A["Hugging Face Transformers"] --> B["Load MAP-NEO Checkpoint"]
    B --> C["Model Initialization"]
    C --> D["Text Generation"]
    C --> E["Fine-tuning"]
    
    subgraph "Usage_Scenarios"
        D --> F["Direct Inference"]
        D --> G["API Integration"]
        E --> H["Domain Adaptation"]
        E --> I["Task-specific Training"]
    end
```

The checkpoints can be used for direct inference, integrated into applications via APIs, or further fine-tuned for domain-specific tasks. For more detailed information on using the models in practical applications, see the [Getting Started](#5) page.

Sources: README.md

## Relationship with Training Infrastructure

The MAP-NEO models were trained using the Megatron-LM-NEO infrastructure, which is included as a submodule in the repository. This training framework enables efficient large-scale distributed training of transformer models.

```mermaid
graph TD
    A["Matrix Data Pipeline"] --> B["Processed Training Data"]
    B --> C["Megatron-LM-NEO"]
    C --> D["Model Training"]
    D --> E["MAP-NEO Checkpoints"]
    
    subgraph "Megatron-LM-NEO"
        F["Distributed Training"]
        G["Model Parallelism"]
        H["Training Optimization"]
    end
    
    C --- F
    C --- G
    C --- H
```

The Megatron-LM-NEO framework provides the distributed training capabilities necessary for efficiently training large language models. For more details on the training infrastructure, see the [Megatron-LM-NEO](#4) page.

Sources: README.md

## Model Download and Usage

To use the MAP-NEO models, you can download the checkpoints from Hugging Face and load them using the Transformers library:

```python
from transformers import AutoTokenizer, AutoModelForCausalLM

# Load the model and tokenizer
model_name = "m-a-p/neo_7b"  # or any other MAP-NEO checkpoint
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name)

# Generate text
input_text = "The universe is"
input_ids = tokenizer.encode(input_text, return_tensors="pt")
output = model.generate(input_ids, max_length=100)
generated_text = tokenizer.decode(output[0], skip_special_tokens=True)
print(generated_text)
```

For more detailed instructions on how to get started with the MAP-NEO models, please refer to the [Getting Started](#5) page.

Sources: README.md

---

# Page: MAP-NEO 7B Models

# MAP-NEO 7B Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figure/eval_radar.png](figure/eval_radar.png)

</details>



## Purpose and Scope

This document provides detailed information about the MAP-NEO 7B series of large language models. It covers the base, instruction-tuned, and SFT variants of the 7B parameter models, their technical specifications, performance characteristics, and usage guidelines. For information about smaller model variants such as MAP-NEO 2B and scaling law models, see [MAP-NEO 2B and Scaling Law Models](#3.2).

Sources: [README.md:1-67]()

## Overview of MAP-NEO 7B Series

The MAP-NEO 7B series represents the flagship models in the MAP-NEO family. These models are trained from scratch on 4.5T tokens of English and Chinese data processed through the Matrix Data Pipeline. The 7B parameter models deliver performance comparable to LLaMA2 7B, with particular strengths in reasoning, mathematics, and coding tasks.

### Model Variants

The MAP-NEO 7B series includes the following main variants:

| Model Variant | Description | HuggingFace Link |
|---------------|-------------|------------------|
| MAP-NEO 7B Base | Foundation model with 7B parameters | m-a-p/neo_7b |
| MAP-NEO 7B Instruct | Instruction-tuned version for better following user instructions | m-a-p/neo_7b_instruct_v0.1 |
| MAP-NEO 7B SFT | Supervised fine-tuned variant for improved performance on specific tasks | m-a-p/neo_7b_sft_v0.1 |

Additional specialized checkpoints are also available:
- MAP-NEO 7B intermediate: Intermediate training checkpoints
- MAP-NEO 7B decay: Learning rate decay variant

Sources: [README.md:49-66]()

## Model Architecture and Variants

The diagram below illustrates the relationship between the different MAP-NEO 7B model variants and their development progression:

```mermaid
flowchart TD
    A["MAP-NEO 7B Base"] --> B["MAP-NEO 7B Instruct"]
    A --> C["MAP-NEO 7B SFT"]
    
    subgraph "Base Model"
        A
    end
    
    subgraph "Instruction-tuned Models"
        B
    end
    
    subgraph "Task-specific Models"
        C
    end
    
    D["Intermediate Checkpoints"] -.-> A
    E["Decay Checkpoints"] -.-> A
```

### MAP-NEO 7B Base

The MAP-NEO 7B Base model serves as the foundation for all other 7B variants. It is the direct result of pretraining on the 4.5T token dataset and possesses strong general capabilities for both English and Chinese language understanding and generation.

Key characteristics:
- 7 billion parameters
- Transformer-based architecture
- Bilingual (English and Chinese) capabilities
- No instruction tuning or task-specific optimization

### MAP-NEO 7B Instruct

The MAP-NEO 7B Instruct model is derived from the Base model through instruction tuning. This process enhances the model's ability to follow user instructions and generate more helpful, accurate, and harmless responses.

Key improvements over the Base model:
- Better instruction following
- Improved response formatting
- Enhanced helpfulness in conversational contexts

### MAP-NEO 7B SFT

The MAP-NEO 7B SFT (Supervised Fine-Tuned) variant is optimized for performance on specific downstream tasks. This model has undergone supervised fine-tuning to enhance capabilities in areas such as reasoning, mathematics, and coding.

Key strengths:
- Enhanced reasoning capabilities
- Improved mathematical problem-solving
- Better code generation and understanding
- Task-specific optimizations

Sources: [README.md:38-47]()

## Training Pipeline and Model Development

The following diagram illustrates the training and development pipeline for the MAP-NEO 7B models, showing how data flows through the system to produce the different model variants:

```mermaid
flowchart LR
    A["Raw Data"] --> B["Matrix Data Pipeline"]
    B --> C["Processed Training Data"]
    C --> D["Megatron-LM-NEO Training"]
    D --> E["MAP-NEO 7B Base"]
    
    E --> F1["Instruction Tuning"]
    E --> F2["Supervised Fine-tuning"]
    
    F1 --> G1["MAP-NEO 7B Instruct"]
    F2 --> G2["MAP-NEO 7B SFT"]
    
    subgraph "Data Processing"
        A
        B
        C
    end
    
    subgraph "Pre-training"
        D
        E
    end
    
    subgraph "Fine-tuning"
        F1
        F2
        G1
        G2
    end
```

The MAP-NEO 7B models are trained using the following general process:

1. Raw data collection from diverse sources
2. Data processing through the Matrix Data Pipeline (see [Matrix Data Pipeline](#2))
3. Pretraining using the Megatron-LM-NEO framework (see [Megatron-LM-NEO](#4))
4. Creation of the MAP-NEO 7B Base model
5. Development of specialized variants through instruction tuning and supervised fine-tuning

Sources: [README.md:49-66]()

## Performance and Capabilities

The MAP-NEO 7B models have been evaluated on various benchmarks spanning reasoning, mathematics, coding, and general knowledge. The performance profile is illustrated in the radar chart mentioned in the README.

Key performance highlights:
- Performance comparable to LLaMA2 7B across most benchmarks
- Strong capabilities in reasoning tasks
- Exceptional performance in mathematics compared to similarly sized models
- Competitive coding abilities
- Balanced bilingual performance in both English and Chinese

### Evaluation Results

The MAP-NEO 7B models were evaluated against other similarly sized models across multiple benchmarks. The models demonstrate competitive performance, particularly in challenging domains like reasoning, mathematics, and coding.

For detailed evaluation results across specific benchmarks, refer to the project homepage referenced in the README.

Sources: [README.md:38-47]()

## Model Access and Integration

The MAP-NEO 7B models are publicly available on HuggingFace under the m-a-p organization. The models can be accessed and used with standard HuggingFace transformers library methods.

### Using MAP-NEO 7B with Transformers

Basic usage example for loading and inferencing with MAP-NEO 7B models:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load the model and tokenizer
model_name = "m-a-p/neo_7b"  # or "m-a-p/neo_7b_instruct_v0.1", "m-a-p/neo_7b_sft_v0.1"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name)

# Generate text
inputs = tokenizer("MAP-NEO is", return_tensors="pt")
outputs = model.generate(**inputs, max_length=50)
print(tokenizer.decode(outputs[0], skip_special_tokens=True))
```

For more detailed usage instructions and integration examples, refer to the [Getting Started](#5) section.

Sources: [README.md:49-66]()

## Relationship to Other MAP-NEO Components

The following diagram illustrates how the MAP-NEO 7B models fit into the broader MAP-NEO ecosystem:

```mermaid
graph TD
    A["MAP-NEO Project"] --> B["MAP-NEO Models"]
    A --> C["Matrix Data Pipeline"]
    A --> D["Megatron-LM-NEO"]
    
    B --> E["MAP-NEO 7B Series"]
    B --> F["MAP-NEO 2B & Scaling Law Models"]
    
    E --> G1["MAP-NEO 7B Base"]
    E --> G2["MAP-NEO 7B Instruct"]
    E --> G3["MAP-NEO 7B SFT"]
    E --> G4["Intermediate/Decay Checkpoints"]
    
    C --> H1["Data Cleaning"]
    C --> H2["Document Conversion"]
    C --> H3["High-Quality Data Acquisition"]
    
    D --> I1["Training Infrastructure"]
    D --> I2["Model Architecture"]
    
    H1 -.-> G1
    H2 -.-> G1
    H3 -.-> G1
    
    I1 -.-> G1
    I2 -.-> G1
```

The MAP-NEO 7B models rely on:

1. **Matrix Data Pipeline**: Provides the processed, high-quality data used for training the models
2. **Megatron-LM-NEO**: Supplies the training infrastructure and implements the model architecture
3. **Base Model Development**: Forms the foundation for specialized variants through further tuning

The 7B models represent the primary models in the MAP-NEO family, with smaller variants available for different use cases and research purposes.

Sources: [README.md:1-67]()

## License and Usage Guidelines

The MAP-NEO 7B models are released under the MIT License, allowing for both academic and commercial use. When using these models, proper attribution should be provided by citing the MAP-NEO paper as specified in the README.

For further details on licensing and usage restrictions, refer to the License section in the README.

Sources: [README.md:67-78]()

---

# Page: MAP-NEO 2B and Scaling Law Models

# MAP-NEO 2B and Scaling Law Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figure/eval_radar.png](figure/eval_radar.png)

</details>



## Introduction

This document covers the technical specifications and implementation details of the MAP-NEO 2B model and the Scaling Law models (980M, 460M, and 250M). These models are systematically scaled-down variants of the MAP-NEO architecture, designed to empirically validate neural scaling laws and provide efficient deployment options for resource-constrained environments. For information about the larger MAP-NEO 7B models, see [MAP-NEO 7B Models](#3.1).

Sources: [README.md:61-65]()

## Model Architecture and Specifications

The MAP-NEO 2B and Scaling Law models maintain the core transformer architecture while systematically reducing key dimensions. These models share the same tokenizer and general architectural principles as the 7B model, differing primarily in scale.

### Architecture Diagram

```mermaid
graph TD
    A["MAP_NEO_ModelFamily"] --> B["TransformerBasedArchitecture"]
    
    B --> C["ModelParameters"]
    C --> D["MAP_NEO_7B (7 billion parameters)"]
    C --> E["MAP_NEO_2B (2 billion parameters)"]
    C --> F["ScalingLawSeries"]
    F --> G["MAP_NEO_980M (980 million parameters)"]
    F --> H["MAP_NEO_460M (460 million parameters)"]
    F --> I["MAP_NEO_250M (250 million parameters)"]
    
    B --> J["SharedTokenizer"]
    J --> J1["tokenizer.encode()"]
    J --> J2["tokenizer.decode()"]
    
    B --> K["ModelInterfaces"]
    K --> K1["AutoModelForCausalLM"]
    K --> K2["model.generate()"]
    
    B --> L["ArchitecturalDimensions"]
    L --> M["num_hidden_layers"]
    L --> N["hidden_size"]
    L --> O["num_attention_heads"] 
    L --> P["intermediate_size"]
```

Sources: [README.md:61-65]()

### Parameter Specifications

While specific architecture details are not provided in the repository documentation, the following table outlines the parameter counts for each model in the series:

| Model | Parameters | Available on Hugging Face |
|-------|------------|---------------------------|
| MAP-NEO 7B | 7 billion | Yes (`m-a-p/neo_7b`) |
| MAP-NEO 2B | 2 billion | Yes (`m-a-p/neo_2b_general`) |
| MAP-NEO 980M | 980 million | Yes (`m-a-p/neo_scalinglaw_980M`) |
| MAP-NEO 460M | 460 million | Yes (`m-a-p/neo_scalinglaw_460M`) |
| MAP-NEO 250M | 250 million | Yes (`m-a-p/neo_scalinglaw_250M`) |

Sources: [README.md:61-65]()

## Neural Scaling Laws Implementation

The MAP-NEO Scaling Law series provides empirical data points to validate theoretical neural scaling laws. By creating models at strategic parameter counts, the project enables quantitative analysis of how performance scales with model size across various tasks.

### Scaling Law Research Diagram

```mermaid
flowchart LR
    A["NeuralScalingLaws"] --> B["ModelImplementations"]
    B --> C["MAP_NEO_250M"]
    B --> D["MAP_NEO_460M"] 
    B --> E["MAP_NEO_980M"]
    B --> F["MAP_NEO_2B"]
    B --> G["MAP_NEO_7B"]
    
    A --> H["PerformanceMetrics"]
    H --> I["loss_vs_parameters"]
    H --> J["capability_emergence"]
    H --> K["compute_efficiency"]
    
    L["DeploymentScenarios"] --> M["ModelSelection"]
    M --> C
    M --> D
    M --> E
    M --> F
    M --> G
    
    L --> N["ResourceConstraints"]
    N --> O["memory_requirements"]
    N --> P["inference_latency"]
    N --> Q["storage_footprint"]
```

Sources: [README.md:61-65]()

Neural scaling laws generally follow a power-law relationship of the form:

```
L(N) ≈ C * N^α
```

Where:
- L(N) is the expected loss for a model with N parameters
- C is a constant
- α is the scaling exponent (typically negative, often in the range of -0.07 to -0.1)

The MAP-NEO scaling law series provides discrete data points to verify this relationship empirically across different parameter scales and task types.

## Training Methodology

All MAP-NEO models were trained on the same 4.5T token dataset consisting of English and Chinese text, processed through the Matrix data pipeline. This consistent approach to training data ensures that performance differences can be attributed primarily to model scale rather than data differences.

### Training Data Processing

The models utilize the Matrix data processing pipeline, which includes specialized components for cleaning and preparing text data. For detailed information on this pipeline, see [Matrix Data Pipeline](#2).

### Training Infrastructure

The training infrastructure uses Megatron-LM-NEO, which provides optimized implementations for training transformer models of various sizes. For more information on the training system, see [Megatron-LM-NEO](#4).

Sources: [README.md:4-5]()

## Deployment Considerations

Different model sizes are optimized for different deployment scenarios, allowing developers to balance performance requirements against computational constraints:

| Model | Primary Deployment Scenarios | Relative Inference Speed | Relative Memory Usage |
|-------|------------------------------|--------------------------|------------------------|
| MAP-NEO 2B | Edge servers, local deployment, medium-resource environments | Moderate | Moderate |
| MAP-NEO 980M | Resource-constrained servers, high-end edge devices | Higher | Lower |
| MAP-NEO 460M | Mobile applications, embedded systems with GPU | Fast | Low |
| MAP-NEO 250M | Highly constrained environments, proof-of-concept deployments | Fastest | Minimal |

Sources: [README.md:61-65]()

## Model Access and Usage

All models are available on Hugging Face and can be integrated using the standard transformers library API.

### Hugging Face Repositories

| Model | Hugging Face Repository |
|-------|------------------------|
| MAP-NEO 2B Base | `m-a-p/neo_2b_general` |
| MAP-NEO Scaling Law 980M | `m-a-p/neo_scalinglaw_980M` |
| MAP-NEO Scaling Law 460M | `m-a-p/neo_scalinglaw_460M` |
| MAP-NEO Scaling Law 250M | `m-a-p/neo_scalinglaw_250M` |

Sources: [README.md:61-65]()

### Integration Example

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load any MAP-NEO model
model_name = "m-a-p/neo_2b_general"  # Or any other MAP-NEO model
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name)

# Generate text
input_text = "The MAP-NEO language model can"
input_ids = tokenizer.encode(input_text, return_tensors="pt")
generation_output = model.generate(
    input_ids,
    max_length=100,
    temperature=0.7,
    top_p=0.9,
    do_sample=True
)
generated_text = tokenizer.decode(generation_output[0], skip_special_tokens=True)
print(generated_text)
```

For more comprehensive usage instructions and examples, see [Getting Started](#5).

Sources: [README.md:61-65]()

---

# Page: Megatron-LM-NEO

# Megatron-LM-NEO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [figure/eval_radar.png](figure/eval_radar.png)

</details>



## Purpose and Scope

Megatron-LM-NEO is the core training infrastructure used for pretraining, fine-tuning, and optimization of the MAP-NEO language models. This document describes the architecture, components, and usage of the Megatron-LM-NEO framework, which is a customized fork of NVIDIA's Megatron-LM framework specifically optimized for the MAP-NEO model series. 

For information about the overall MAP-NEO project, see [Overview](#1). For details about the data processing pipeline that prepares training data, see [Matrix Data Pipeline](#2).

## Overview and Architecture

Megatron-LM-NEO serves as the distributed training framework that enables efficient pretraining of MAP-NEO models at scale. It provides the infrastructure for model parallel training, data preprocessing, optimization routines, and checkpoint management.

```mermaid
graph TD
    A["Megatron-LM-NEO"] --> B["Training Infrastructure"]
    A --> C["Model Architecture"]
    A --> D["Training Scripts"]

    B --> B1["Distributed Training"]
    B --> B2["Model Parallelism"]
    B --> B3["Data Parallelism"]
    B --> B4["Pipeline Parallelism"]

    C --> C1["Transformer Architecture"]
    C --> C2["Tokenization"]
    C --> C3["Loss Functions"]
    
    D --> D1["Pretraining Scripts"]
    D --> D2["Fine-tuning Scripts"]
    D --> D3["Evaluation Scripts"]
    D --> D4["Checkpoint Management"]
```

Sources: `.gitmodules`

## Integration with MAP-NEO System

Megatron-LM-NEO integrates with the broader MAP-NEO ecosystem by consuming processed data from the Matrix Data Pipeline and producing trained model checkpoints that can be used for various downstream applications.

```mermaid
flowchart LR
    A["Matrix Data Pipeline"] --> B["Processed Training Data"]
    B --> C["Megatron-LM-NEO"]
    C --> D["Training Process"]
    D --> E["Model Checkpoints"]
    E --> F1["MAP-NEO 7B Base"]
    E --> F2["MAP-NEO 7B Instruct"]
    E --> F3["MAP-NEO 7B SFT"]
    E --> F4["MAP-NEO 2B Base"]
    E --> F5["Scaling Law Models"]
    
    C --> G["Training Configuration"]
    G --> G1["Model Config"]
    G --> G2["Training Hyperparameters"]
    G --> G3["Distributed Settings"]
```

Sources: `.gitmodules`, `README.md`

## Key Components

### Distributed Training Infrastructure

Megatron-LM-NEO implements several parallelism strategies to efficiently train large language models across multiple GPUs and nodes:

| Parallelism Type | Description | Purpose |
|-----------------|-------------|---------|
| Model Parallelism | Splits model parameters across multiple devices | Enables training larger models than would fit on a single GPU |
| Data Parallelism | Each device processes different batches of data | Increases throughput by utilizing multiple GPUs in parallel |
| Pipeline Parallelism | Different layers of the model run on different devices | Optimizes memory usage and communication overhead |
| Tensor Parallelism | Splits individual tensors across devices | Distributes computation for large matrix operations |

### Model Architecture Components

The framework provides implementations of transformer-based architectures with optimizations for pretraining large language models:

1. **Transformer Blocks**: Optimized implementation of transformer architecture
2. **Tokenization**: Custom tokenizer for handling English and Chinese text
3. **Position Embeddings**: Supports various position embedding schemes
4. **Activation Functions**: Implements common activation functions like GeLU, SwiGLU
5. **Normalization**: Layer normalization with optional parameters

### Training Workflow

```mermaid
flowchart TD
    A["Data Preparation"] --> B["Tokenized Training Data"]
    B --> C["Megatron-LM-NEO Training"]
    C --> D["Pretraining Loop"]
    D --> E["Checkpointing"]
    D --> D1["Forward Pass"]
    D1 --> D2["Loss Computation"]
    D2 --> D3["Backward Pass"]
    D3 --> D4["Optimizer Step"]
    D4 --> D

    E --> F["Model Evaluation"]
    F --> G["Fine-tuning"]

    subgraph "Megatron-LM-NEO"
        C
        D
        D1
        D2
        D3
        D4
        E
    end
```

Sources: `README.md`

## Optimizations and Features

Megatron-LM-NEO includes several optimizations specifically implemented for the MAP-NEO project:

1. **Memory Efficiency**:
   - Gradient checkpointing
   - Mixed precision training
   - Optimizer state sharding

2. **Performance Optimizations**:
   - Flash Attention
   - Fused kernels for common operations
   - Optimized communication patterns for distributed training

3. **Training Stability**:
   - Learning rate scheduling
   - Gradient clipping
   - Weight decay management
   - Warm-up strategies

4. **Checkpoint Management**:
   - Distributed checkpoint saving and loading
   - Efficient state synchronization
   - Support for resuming training from intermediate checkpoints

## Hardware Requirements and Scaling

The Megatron-LM-NEO framework is designed to scale from single GPU setups to large multi-node clusters. The MAP-NEO models were trained using this infrastructure with varying hardware configurations:

| Model | Parameters | Hardware Configuration |
|-------|------------|------------------------|
| MAP-NEO 7B | 7 billion | Multi-node GPU cluster |
| MAP-NEO 2B | 2 billion | Multi-GPU server |
| Scaling Law Models | 250M - 980M | Smaller GPU configurations |

## Training Pipeline

```mermaid
graph TD
    A["Training Data"] --> B["Megatron-LM-NEO"]
    B --> C["Training Process"]
    
    C --> C1["Data Loading"]
    C1 --> C2["Preprocessing"]
    C2 --> C3["Model Forward Pass"]
    C3 --> C4["Loss Computation"]
    C4 --> C5["Backward Pass"]
    C5 --> C6["Optimizer Step"]
    C6 --> C7["Gradient Synchronization"]
    C7 --> C1
    
    C --> D["Periodic Operations"]
    D --> D1["Checkpointing"]
    D --> D2["Evaluation"]
    D --> D3["Logging and Monitoring"]
    
    B --> E["Configuration"]
    E --> E1["Model Configuration"]
    E --> E2["Training Hyperparameters"]
    E --> E3["Distributed Training Settings"]
```

Sources: `README.md`

## Integration with Model Variations

The Megatron-LM-NEO framework supports training various model architectures and sizes within the MAP-NEO ecosystem:

```mermaid
graph TD
    A["Megatron-LM-NEO"] --> B["Base Model Training"]
    A --> C["Fine-tuning"]
    
    B --> B1["MAP-NEO 7B Base"]
    B --> B2["MAP-NEO 2B Base"]
    B --> B3["Scaling Law Models"]
    
    C --> C1["Instruction Tuning"]
    C --> C2["SFT"]
    
    C1 --> D1["MAP-NEO 7B Instruct"]
    C2 --> D2["MAP-NEO 7B SFT"]
```

Sources: `README.md`

## Conclusion

Megatron-LM-NEO is a crucial component of the MAP-NEO project, providing the distributed training infrastructure necessary for training large language models. It builds upon NVIDIA's Megatron-LM framework with customizations and optimizations specific to the MAP-NEO model architecture and training methodology. The framework enables efficient pretraining and fine-tuning of models across various parameter scales, from smaller 250M parameter models to the full 7B parameter models.

By integrating with the Matrix Data Pipeline, Megatron-LM-NEO completes the full training pipeline from raw data to production-ready language models, enabling the creation of the various MAP-NEO model checkpoints available for research and application.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Matrix/document-convert/Dockerfile](Matrix/document-convert/Dockerfile)
- [README.md](README.md)
- [figure/eval_radar.png](figure/eval_radar.png)

</details>



This guide provides step-by-step instructions for setting up and using the MAP-NEO Large Language Model. You'll learn how to download pre-trained models, set up the necessary environment, and run basic inference. For information about the Matrix Data Pipeline, see [Matrix Data Pipeline](#2).

## System Requirements

To effectively use MAP-NEO models, you'll need:

- Python 3.8 or later
- Sufficient RAM (at least 16GB for 7B models)
- CUDA-compatible GPU with 16GB+ VRAM for optimal performance (though CPU inference is possible)
- PyTorch 1.10 or later

## Model Availability

MAP-NEO provides several model variants on HuggingFace:

| Model | Description | HuggingFace Path |
|-------|-------------|------------------|
| MAP-NEO 7B Base | Base model | m-a-p/neo_7b |
| MAP-NEO 7B Instruct | Instruction-tuned | m-a-p/neo_7b_instruct_v0.1 |
| MAP-NEO 7B SFT | SFT-tuned | m-a-p/neo_7b_sft_v0.1 |
| MAP-NEO 2B Base | Smaller base model | m-a-p/neo_2b_general |
| Scaling Law Models | 980M, 460M, 250M variants | m-a-p/neo_scalinglaw_* |

Sources: [README.md:49-66]()

## Environment Setup

### Setting Up Python Environment

```bash
# Create a virtual environment
python -m venv map-neo-env

# Activate the environment
# On Windows
map-neo-env\Scripts\activate
# On Unix or MacOS
source map-neo-env/bin/activate

# Install dependencies
pip install torch transformers accelerate
```

For GPU support, install the CUDA-compatible PyTorch version:

```bash
# For CUDA 11.7
pip install torch --index-url https://download.pytorch.org/whl/cu117
```

## Using MAP-NEO Models

The diagram below illustrates the typical workflow for using MAP-NEO models:

```mermaid
graph TD
    A["Choose MAP-NEO Model"] --> B["Load Model & Tokenizer"]
    B --> C["Prepare Input"]
    C --> D["Generate Text"]
    D --> E["Process Output"]

    A --> A1["m-a-p/neo_7b"]
    A --> A2["m-a-p/neo_7b_instruct_v0.1"]
    A --> A3["m-a-p/neo_7b_sft_v0.1"]
    A --> A4["m-a-p/neo_2b_general"]
```

Sources: [README.md:49-66]()

### Loading and Inference with Transformers

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load model and tokenizer
model_name = "m-a-p/neo_7b"  # Choose your preferred variant
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype="auto",  # Automatically select precision
    device_map="auto"    # Automatically use available devices
)

# Prepare input
prompt = "Explain the concept of neural networks in simple terms."
inputs = tokenizer(prompt, return_tensors="pt").to(model.device)

# Generate text
outputs = model.generate(
    inputs.input_ids,
    max_length=200,
    temperature=0.7,
    top_p=0.9,
    do_sample=True
)

# Process output
generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(generated_text)
```

## Detailed Model Loading Process

The following diagram shows the code entities and process flow when loading and using a MAP-NEO model:

```mermaid
graph TD
    A["User Code"] --> B["from transformers import AutoTokenizer, AutoModelForCausalLM"]
    B --> C["tokenizer = AutoTokenizer.from_pretrained('m-a-p/neo_7b')"]
    B --> D["model = AutoModelForCausalLM.from_pretrained('m-a-p/neo_7b')"]
    C --> E["MAP-NEO Tokenizer"]
    D --> F["MAP-NEO Model"]
    E --> G["inputs = tokenizer(text, return_tensors='pt')"]
    G --> H["Tokenized Input IDs"]
    H --> I["outputs = model.generate(inputs.input_ids)"]
    I --> J["Generated Token IDs"]
    J --> K["result = tokenizer.decode(outputs[0])"]
    K --> L["Final Generated Text"]
```

Sources: [README.md:49-66]()

## Using the Instruction-Tuned Model

For tasks requiring instruction following, use the MAP-NEO Instruct model:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load the instruction-tuned model
model_name = "m-a-p/neo_7b_instruct_v0.1"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype="auto",
    device_map="auto"
)

# Format your instruction prompt
instruction = "Explain the theory of relativity in simple terms."
prompt = f"<human>: {instruction}\n<assistant>:"

inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
outputs = model.generate(
    inputs.input_ids,
    max_length=512,
    temperature=0.7,
    top_p=0.9,
    do_sample=True
)

response = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(response)
```

## Document Conversion System

For users who need to convert documents as part of the Matrix data pipeline, MAP-NEO provides a Docker-based document conversion system:

```mermaid
graph TD
    A["Matrix/document-convert/Dockerfile"] --> B["Build Docker Image"]
    B --> C["docker build -t map-neo-doc-convert ."]
    C --> D["Run Container"]
    D --> E["docker run -it --gpus all -v /input:/workspace/input -v /output:/workspace/output map-neo-doc-convert"]
    E --> F["Document Processing Pipeline"]
    F --> G["PDF Processing"]
    F --> H["OCR Processing"]
    F --> I["Layout Analysis"]
    G --> J["Structured Document Data"]
    H --> J
    I --> J
```

Sources: [Matrix/document-convert/Dockerfile:1-7]()

### Setting Up the Document Conversion System

1. Navigate to the document conversion directory:
   ```bash
   cd Matrix/document-convert
   ```

2. Build the Docker image:
   ```bash
   docker build -t map-neo-doc-convert .
   ```

3. Run the container with appropriate volume mounts:
   ```bash
   docker run -it --gpus all \
     -v /path/to/input/documents:/workspace/input \
     -v /path/to/output/directory:/workspace/output \
     map-neo-doc-convert
   ```

For more detailed information about the document conversion system, see [Document Conversion System](#2.2).

Sources: [Matrix/document-convert/Dockerfile:1-7]()

## Optimizing Performance

### Memory Optimization

For systems with limited VRAM:

1. Use smaller model variants (e.g., MAP-NEO 2B instead of 7B)
2. Enable model offloading:
   ```python
   from accelerate import infer_auto_device_map
   
   device_map = infer_auto_device_map(
       model, 
       max_memory={0: "4GiB", "cpu": "16GiB"}
   )
   
   model = AutoModelForCausalLM.from_pretrained(
       model_name,
       device_map=device_map,
       torch_dtype=torch.float16  # Lower precision
   )
   ```

3. Use quantized versions if available (8-bit or 4-bit):
   ```python
   model = AutoModelForCausalLM.from_pretrained(
       model_name,
       load_in_8bit=True,  # Or load_in_4bit=True
       device_map="auto"
   )
   ```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Out of memory errors | Reduce batch size, use smaller model, enable offloading or quantization |
| Slow inference | Ensure GPU is being used, reduce `max_length`, use `torch.compile()` for PyTorch 2.0+ |
| Installation problems | Check PyTorch/CUDA compatibility, resolve dependency conflicts |
| Generation issues | Try different temperature/top_p settings, ensure proper prompt formatting |

## Community Support

For additional help or questions, join our community:
- Discord: [MAP-NEO Discord](https://discord.com/invite/qeRsjRdRHf)
- WeChat: See QR code in README

Sources: [README.md:80-94]()