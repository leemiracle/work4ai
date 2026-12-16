<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/WantWords · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)

</details>



This document provides a comprehensive introduction to WantWords, an open-source online reverse dictionary system. Unlike traditional dictionaries that provide definitions for given words, WantWords does the opposite: it returns words that semantically match input descriptions. This page explains the core purpose, functionality, and high-level architecture of the system.

For detailed installation instructions, see [Installation and Setup](#1.3). For deeper technical explanations of the core algorithms, see [Multi-channel Reverse Dictionary Model](#2.1).

## Purpose and Scope

WantWords addresses three key needs:
- Solving the "tip-of-the-tongue" problem (when you know what you want to say but can't recall the specific word)
- Assisting language learners in vocabulary acquisition and retention
- Supporting people with word selection anomia, a neurological condition where individuals can recognize and describe objects but cannot recall their names

The system operates in four language modes:
- Chinese to Chinese (CC)
- English to English (EE)
- Chinese to English (CE)
- English to Chinese (EC)

Sources: [README.md:17-28](), [README_ZH.md:17-28]()

## System Architecture Overview

### High-Level Architecture

```mermaid
graph TD
    subgraph "User Interfaces"
        WebApp["Web Application<br>(wantwords.net)"]
        MiniProgram["Mini Program<br>(Mobile Access)"]
    end
    
    subgraph "Django Backend"
        URLs["URL Router<br>urlpatterns"]
        Views["View Functions<br>ChineseRD/EnglishRD"]
        
        subgraph "Core RD System"
            MRD["Multi-channel RD Model<br>website_RD/scripts"]
            Clustering["K-means Clustering<br>kmeans"]
            TransAPI["Translation API<br>BaiduFanyi"]
        end
        
        subgraph "Data Resources"
            Models["Pretrained Models"]
            WordEmb["Word Embeddings"]
            Definitions["Word Definitions"]
        end
    end
    
    WebApp --> URLs
    MiniProgram --> URLs
    URLs --> Views
    Views --> MRD
    Views --> Clustering
    Views --> TransAPI
    MRD --> Models
    MRD --> WordEmb
    Views --> Definitions
```

The WantWords system consists of multiple interconnected components that work together to provide reverse dictionary functionality. At its core is the Multi-channel Reverse Dictionary Model surrounded by supporting infrastructure for processing user requests, handling translations, and presenting results.

Sources: [README.md:31-35](), [README_ZH.md:31-35]()

### Workflow Diagram

```mermaid
flowchart LR
    subgraph "User Input Processing"
        Input["User Description"] --> LangDetect["Language Mode<br>CC/EE/CE/EC"]
        LangDetect --> PreProc["Preprocessing<br>Tokenization"]
        
        subgraph "Cross-language Processing"
            PreProc --> |"If cross-language"| Trans["Translation<br>BaiduFanyi"]
            Trans --> ModelInput["Model Input"]
        end
        
        PreProc --> |"If monolingual"| ModelInput
    end
    
    subgraph "Core Processing"
        ModelInput --> MRDModel["MultiRD Model<br>4 Channels"]
        MRDModel --> RankedWords["Ranked Word List"]
        RankedWords --> |"If clustering enabled"| Clustering["K-means<br>Clustering"]
        RankedWords --> |"No clustering"| FinalRes["Final Results"]
        Clustering --> FinalRes
    end
    
    subgraph "Result Presentation"
        FinalRes --> Display["Web Display<br>JSON Format"]
        Display --> UserFeedback["User Feedback<br>Collection"]
    end
```

This diagram illustrates how user input flows through the system to generate word suggestions. The process begins with a description in either Chinese or English, processes it through the Multi-channel Reverse Dictionary Model, and returns a ranked list of matching words.

Sources: [README.md:31-35](), [README_ZH.md:31-35]()

## Core Components

### Multi-channel Reverse Dictionary Model

The heart of WantWords is the Multi-channel Reverse Dictionary Model, which employs multiple information channels to comprehensively understand input descriptions and match them with appropriate words:

```mermaid
flowchart TD
    Input["Input Description"] --> Preprocess["Preprocessing"]
    
    Preprocess --> Channel1["Word Embedding<br>Channel"]
    Preprocess --> Channel2["Sememe<br>Channel"]
    Preprocess --> Channel3["POS<br>Channel"]
    Preprocess --> Channel4["Character<br>Channel"]
    
    Channel1 & Channel2 & Channel3 & Channel4 --> Integration["Feature Integration"]
    Integration --> WordRanking["Word Ranking"]
    WordRanking --> Results["Ranked Word List"]
```

Each channel captures different linguistic aspects of the input description to better match it with candidate words. The model was published in AAAI 2020 and forms the foundation of the WantWords system.

Sources: [README.md:38-43](), [README_ZH.md:38-43]()

### Web Application

The WantWords system is deployed as a web application at [wantwords.net](https://wantwords.net/), built on the Django web framework. The application provides a user-friendly interface for entering descriptions and viewing suggested words, with support for switching between different language modes.

### Mini Program

In addition to the web interface, WantWords is available as a Mini Program for mobile access, providing the same core functionality in a more portable format.

Sources: [README.md:11-14](), [README_ZH.md:11-14]()

## Technical Foundation

### Key Technologies

WantWords is built using the following core technologies:

| Component | Technology |
|-----------|------------|
| Web Framework | Django 2.2.5 |
| Deep Learning | PyTorch 1.2.0 |
| NLP Models | pytorch-transformers 1.2.0 |
| Chinese Word Segmentation | THULAC 0.2.0 |
| Machine Learning | scikit-learn 0.22.1 |
| Translation | Baidu Translation API |

Sources: [README.md:50-63](), [README_ZH.md:50-63]()

### Pretrained Models and Data

The system relies on pretrained models and data resources that can be downloaded separately. These resources include word embeddings, definitions, and the trained Multi-channel Reverse Dictionary Model for both Chinese and English.

Sources: [README.md:46-48](), [README_ZH.md:46-48]()

## System Capabilities

WantWords supports four operating modes:

1. **Chinese to Chinese (CC)**: Enter a Chinese description, get Chinese words
2. **English to English (EE)**: Enter an English description, get English words
3. **Chinese to English (CE)**: Enter a Chinese description, get English words
4. **English to Chinese (EC)**: Enter an English description, get Chinese words

The cross-language modes (CE/EC) utilize machine translation to bridge the language gap, enabling users to find words in a target language even when they can only describe the concept in their native language.

For more details on the specific implementation of these functionalities, see [Chinese Reverse Dictionary](#4.1), [English Reverse Dictionary](#4.2), and [Cross-lingual Functionality](#4.3).

## Research Foundation

WantWords is based on academic research published in top NLP conferences:

1. "WantWords: An Open-source Online Reverse Dictionary System" (EMNLP 2020)
2. "Multi-channel Reverse Dictionary Model" (AAAI 2020)

These publications detail the theoretical foundations and empirical validation of the approaches implemented in the system.

Sources: [README.md:65-85](), [README_ZH.md:65-85]()

---

