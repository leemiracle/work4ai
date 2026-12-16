<!-- source: DeepWiki mcp.deepwiki.com · repo multimodal-art-projection/MAP-NEO · extra page Chinese Data Cleaning · fetched 2026-11-26 -->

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

