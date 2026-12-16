<!-- source: DeepWiki mcp.deepwiki.com · repo fighting41love/funNLP · page 8 Traditional NLP Resources · fetched 2026-11-19 -->

# Traditional NLP Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the traditional Natural Language Processing (NLP) resources available in the funNLP repository. These include fundamental tools, datasets, algorithms, and libraries that form the backbone of NLP applications, particularly for Chinese language processing. While Large Language Models (LLMs) have transformed the NLP landscape recently, these traditional resources remain vital for specialized tasks, efficiency considerations, and building domain-specific applications.

For resources related to Large Language Models, please see [Large Language Models (LLMs)](#2).

Sources: [README.md:35-38](https://github.com/fighting41love/funNLP)

## Overview of Traditional NLP Resources

The funNLP repository organizes traditional NLP resources into numerous categories covering the entire pipeline of text processing - from raw data collection to sophisticated analytical tools. These resources support a wide range of NLP tasks including tokenization, entity extraction, sentiment analysis, text generation, and more.

```mermaid
flowchart TD
    Root["Traditional NLP Resources"] --> Corpus["Corpus & Text Data"]
    Root --> Lexical["Lexicons & Tokenization"]
    Root --> Pretrained["Pretrained Models"]
    Root --> Extraction["Information Extraction"]
    Root --> KnowledgeGraph["Knowledge Graphs"]
    Root --> Generation["Text Generation"]
    Root --> Summarization["Text Summarization"]
    Root --> QA["Question Answering"]
    Root --> Correction["Text Correction"]
    Root --> DocProcessing["Document Processing"]
    Root --> TableProcessing["Table Processing"]
    Root --> TextMatching["Text Matching"]
    Root --> DataAug["Text Data Augmentation"]
    Root --> Retrieval["Text Retrieval"]
    Root --> Comprehension["Reading Comprehension"]
    Root --> Sentiment["Sentiment Analysis"]
    Root --> RegExp["Regular Expressions"]
    Root --> Speech["Speech Processing"]
    Root --> Translation["Machine Translation"]
    Root --> Numeric["Numerical Conversion"]
    Root --> Coreference["Coreference Resolution"]
    Root --> Clustering["Text Clustering"]
    Root --> Classification["Text Classification"]
    Root --> Reasoning["Knowledge Reasoning"]
    Root --> Explainable["Explainable NLP"]
    Root --> Adversarial["Text Adversarial Attacks"]
    Root --> Visualization["Text Visualization"]
    Root --> Annotation["Text Annotation Tools"]
```

Sources: [README.md:37-38](https://github.com/fighting41love/funNLP)

## Core Resource Categories

The traditional NLP resources can be conceptualized as a processing pipeline, where each stage builds upon previous ones to provide increasingly sophisticated functionality.

```mermaid
flowchart LR
    subgraph "Foundation Layer"
        Corpus["Corpus & Text Data"]
        Lexical["Lexicons & Tokenization"]
        Pretrained["Pretrained Models"]
    end

    subgraph "Processing Layer"
        Extraction["Information Extraction"]
        Correction["Text Correction"]
        DocProcessing["Document Processing"]
        TableProcessing["Table Processing"]
    end

    subgraph "Analytics Layer"
        KnowledgeGraph["Knowledge Graphs"]
        Sentiment["Sentiment Analysis"]
        Clustering["Text Clustering"]
        Classification["Text Classification"]
    end

    subgraph "Application Layer"
        Generation["Text Generation"]
        Summarization["Text Summarization"]
        QA["Question Answering"]
        TextMatching["Text Matching"]
    end

    Corpus --> Extraction
    Lexical --> Extraction
    Pretrained --> Extraction
    Extraction --> KnowledgeGraph
    KnowledgeGraph --> QA
    Correction --> DocProcessing
    DocProcessing --> Summarization
    TableProcessing --> KnowledgeGraph
    Sentiment --> Generation
    Classification --> QA
    KnowledgeGraph --> Generation
```

Sources: [README.md:37-38](https://github.com/fighting41love/funNLP)

## Corpus and Text Data Resources

The repository contains a rich collection of text corpora, which serve as the foundation for NLP research and applications.

| Corpus Type | Description | Examples |
|-------------|-------------|----------|
| Named Entity | Person names, place names, organization names | Chinese-Names-Corpus, location datasets |
| Linguistic | Multi-language corpora, word vectors | Chinese-Word-Vectors |
| Conversational | Chat data, Q&A pairs | Chinese chatbot corpus, 580M Baidu Zhidao Q&A pairs |
| Domain-specific | Medical, financial, legal, poetry text | Chinese rumor dataset, ancient poetry dataset |
| Multilingual | Cross-lingual parallel corpora | WikiMatrix (85 languages, 1620 language pairs) |
| Emotion/Sentiment | Emotion-labeled text data | Sentiment word values |

Notable corpus resources include:

- Chinese chat corpus with multi-source data from Douban, PTT gossip, TV drama dialogues, and forum replies
- Chinese rumor dataset with JSON-formatted rumor data
- WeChat public account corpus with 3GB of text from web-crawled articles
- 14 million pairs of couplets (parallel poetic sentences)
- Domain-specific corpora for medicine, finance, and law
- THCHS30 Chinese speech dataset from Tsinghua University

Sources: [README.md:340-394](https://github.com/fighting41love/funNLP)

## Lexicons and Tokenization Tools

These resources provide the essential building blocks for text analysis, including word segmentation, part-of-speech tagging, and lexicon-based analysis.

```mermaid
graph TD
    subgraph "Lexical Resources"
        Dictionaries["Chinese Dictionaries"] --> SensitiveWords["Sensitive Words Filter"]
        Dictionaries --> Abbreviations["Chinese Abbreviation Dataset"]
        Dictionaries --> Characters["Character Dictionary"]
        Dictionaries --> Emotion["Emotion Value Lexicon"]
        Dictionaries --> StopWords["Stopwords Lists"]
        Dictionaries --> Domain["Domain Dictionaries"]
    end

    subgraph "Tokenization Tools"
        Segmentation["Word Segmentation"] --> Jieba["jieba"]
        Segmentation --> HanLP["HanLP"]
        Segmentation --> BiLSTM["Bi-LSTM + CRF"]
        Segmentation --> Transformer["Universal Transformer + CRF"]
        Segmentation --> NeroParser["NeroParser (Java)"]
    end

    subgraph "Character Processing"
        CharProcess["Character Processing"] --> Pinyin["Chinese-Pinyin Conversion"]
        CharProcess --> TSConvert["Traditional-Simplified Conversion"]
        CharProcess --> FontFeature["Character Feature Extraction"]
    end

    Dictionaries ---> Segmentation
    Segmentation ---> CharProcess
```

Key resources in this category include:

- **Chinese-English sensitive word filters**: Tools for detecting and filtering sensitive content
- **Name extraction tools**: For extracting Chinese (modern, ancient), Japanese names, titles, and English-to-Chinese name translations
- **Chinese abbreviation datasets**: For processing abbreviated forms (e.g., "全国人大" for "全国人民代表大会")
- **Chinese character decomposition dictionaries**: Breaking down Chinese characters into component parts
- **Word emotional value dictionaries**: Assigning sentiment scores to words
- **Pinyin conversion tools**: Converting Chinese characters to phonetic representation
- **Traditional-Simplified Chinese conversion tools**: For cross-script text processing
- **Specialized dictionaries**: Including IT terms, financial terms, idioms, place names, historical figures, medical terms, food terms, legal terms, automotive terms, and animal terms

Sources: [README.md:396-444](https://github.com/fighting41love/funNLP)

## Pretrained Language Models

The repository includes various traditional pretrained language models that precede the current generation of large language models.

| Model Type | Description | Examples |
|------------|-------------|----------|
| BERT variants | Chinese BERT implementations | BERT Chinese classification, Chinese BERT-BiLSTM-CRF-NER |
| Word embeddings | Vector representations of words | Chinese-Word-Vectors |
| Domain-specific models | Models trained on specific domains | OpenCLaP (civil documents, criminal documents, Baidu Baike) |
| Task-specific models | Models optimized for specific tasks | Chinese reading comprehension models |

Sources: [README.md:447-483](https://github.com/fighting41love/funNLP)

## Information Extraction Tools

These tools enable extraction of structured information from unstructured text, including entities, relationships, and events.

```mermaid
graph TD
    subgraph "Information Extraction Components"
        NER["Named Entity Recognition"] --> TimeTool["Time Extraction"]
        NER --> LocationTool["Location Extraction"]
        NER --> PersonTool["Person Name Extraction"]
        NER --> OrganizationTool["Organization Extraction"]
        NER --> EmailTool["Email/Phone Extraction"]
        
        RE["Relation Extraction"] --> OpenRE["Open Domain Relation"]
        RE --> DistantRE["Distant Supervised Relation"]
        RE --> BertRE["BERT-based Relation Extraction"]
        
        KP["Keyphrase Extraction"] --> PKE["PKE Package"]
        KP --> CKPE["Chinese Keyphrase Extractor"]
        KP --> SIFRank["SIFRank"]
    end

    subgraph "Domain-Specific Extraction"
        MedicalNER["Medical Entity Recognition"]
        ResumeParser["Resume Information Extraction"]
        AddressSegment["Chinese Address Segmentation"]
    end

    NER --> MedicalNER
    NER --> ResumeParser
    NER --> AddressSegment
```

Notable information extraction tools include:

- **Time extraction tools**: Identify and normalize temporal expressions in Chinese text
- **Neural relation extraction**: PyTorch implementations for relationship extraction
- **BERT-based NER**: Entity recognition using BERT or BERT-BiLSTM-CRF architecture
- **Keyphrase extraction packages**: For extracting important phrases from text
- **Medical entity recognition models**: Domain-specific entity extraction for healthcare
- **Address parsers**: For extracting and structuring Chinese address components
- **Resume parsers**: Extract key information from resumes and CVs
- **Triple extraction**: Extract entity-relation-entity triples for knowledge graph construction

Sources: [README.md:484-511](https://github.com/fighting41love/funNLP)

## Knowledge Graph Resources

The repository contains numerous tools and datasets for building, querying, and utilizing knowledge graphs for various domains.

| Knowledge Graph Type | Description | Examples |
|---------------------|-------------|----------|
| Open-domain | General knowledge graphs | XLORE Chinese-English cross-lingual encyclopedia KG |
| Domain-specific | Field-focused knowledge graphs | Medical QA system KG, Legal KG, Military KG |
| Character relationship | Social network graphs | Chinese character relationship KG |
| Media-based | Entertainment knowledge graphs | "One Piece" anime/manga KG |
| Commercial | Product and service KGs | JD product knowledge graph |
| Event-based | Events and causality graphs | Event triple extraction |
| Abstract | Conceptual knowledge graphs | Abstract knowledge graph (500K entities) |

Key knowledge graph resources include:

- **XLORE Chinese-English cross-lingual encyclopedia KG**: Integrates Baidu, Chinese Wikipedia, and English Wikipedia
- **Document graph generation tools**: Automatic generation of document knowledge graphs
- **Medical domain QA systems**: Based on medical knowledge graphs
- **Chinese character relationship KG**: Relationships between Chinese historical/fictional characters
- **AmpliGraph**: Python library for knowledge graph representation learning
- **Domain-specific knowledge graphs**: For military equipment, securities/stocks, medicine, and e-commerce
- **Causality relation graphs**: For causal event extraction and reasoning
- **Large-scale Chinese knowledge graph data**: With 1.4 billion entities

Sources: [README.md:515-552](https://github.com/fighting41love/funNLP)

## Other Traditional NLP Components

### Text Generation

The repository includes various text generation tools, from template-based to neural approaches:

- **Texar**: Toolkit for text generation and beyond
- **Text generation control models**: For controlled text generation
- **Automatic couplet generation**: Models that generate traditional Chinese poetic couplets
- **Comment generation systems**: Generate comments from article titles
- **SQL generation from natural language**: English-to-SQL generation tools
- **SimBERT**: BERT model integrating retrieval and generation
- **GPT-2 based text augmentation**: For specific topic text generation

Sources: [README.md:554-577](https://github.com/fighting41love/funNLP)

### Text Summarization

Tools for automatically generating concise summaries of longer texts:

- **Chinese text summarization**: Extractive summarization and keyword extraction
- **Resume automatic summarization**: Based on named entity recognition
- **TextTeaser**: Text auto-summarization library (English only)
- **BERT-based extractive summarization**: Using latest language models
- **Comprehensive text summarization guide**: Using deep learning for text summarization

Sources: [README.md:579-589](https://github.com/fighting41love/funNLP)

### Question Answering Systems

Resources for building systems that can answer questions based on knowledge bases or text:

- **Chinese chatbots**: Trainable on custom datasets for smart customer service, Q&A, etc.
- **Task-oriented dialogue systems**: For specific task completion
- **ConvLab**: Open-source multi-domain end-to-end dialogue system platform
- **Financial-legal domain chatbots**: Domain-specific conversational agents
- **Medical dialogue systems**: With 1.1M medical consultations and 4M doctor-patient conversations
- **Song-based QA chatbot**: Based on knowledge base of 140,000 songs

Sources: [README.md:591-623](https://github.com/fighting41love/funNLP)

### Text Correction

Tools for detecting and correcting errors in text:

- **Chinese text error detection**: Code modules for Chinese text correction
- **English spelling check libraries**: PySpellChecker
- **GitHub Typo Corpus**: Large-scale multi-language spelling/grammar error dataset
- **BertPunc**: BERT-based punctuation restoration model
- **Chinese writing proofreading tools**: For automated text review and correction

Sources: [README.md:625-637](https://github.com/fighting41love/funNLP)

### Document and Table Processing

Tools for handling documents and extracting structured information from them:

- **PyLaia**: Deep learning toolkit for handwritten document analysis
- **Document search engines**: Free document search tools
- **PDF information extraction**: Tools for automatically extracting PDF content
- **Table detection and rebuilding**: Using unet for document table detection
- **PDF table parsing tools**: Convert PDF tables to pandas dataframes
- **Table question answering**: Finding answers within tabular data

Sources: [README.md:679-718](https://github.com/fighting41love/funNLP)

## Integration of Traditional NLP Components

Traditional NLP resources can be integrated to create comprehensive text processing pipelines. The diagram below illustrates how different components work together to process Chinese text data:

```mermaid
flowchart LR
    subgraph "Text Input"
        RawText["Raw Text"]
    end

    subgraph "Preprocessing"
        Tokenization["Word Segmentation
        (jieba, HanLP)"]
        POS["Part-of-Speech Tagging"]
        NER["Named Entity Recognition"]
    end

    subgraph "Feature Extraction"
        WordVectors["Word Embeddings"]
        SyntaxParsing["Dependency Parsing"]
        SemanticsExtraction["Semantic Role Labeling"]
    end

    subgraph "Applications"
        Classification["Text Classification"]
        KG["Knowledge Graph Construction"]
        Generation["Text Generation"]
        QA["Question Answering"]
        Summarization["Text Summarization"]
    end

    RawText --> Tokenization
    Tokenization --> POS
    POS --> NER
    Tokenization --> WordVectors
    POS --> SyntaxParsing
    NER --> SemanticsExtraction
    WordVectors --> Classification
    SyntaxParsing --> KG
    SemanticsExtraction --> KG
    WordVectors --> Generation
    KG --> QA
    NER --> Summarization
    SyntaxParsing --> Summarization
```

Sources: [README.md:396-637](https://github.com/fighting41love/funNLP)

## Comprehensive Tools and Libraries

The repository includes several comprehensive NLP toolkits that integrate multiple functionalities:

| Tool | Description | Main Features |
|------|-------------|--------------|
| jieba | Chinese word segmentation tool | Segmentation, keyword extraction, part-of-speech tagging |
| HanLP | Java-based Chinese NLP toolkit | Segmentation, NER, parsing, classification |
| nlp4han | Chinese NLP toolkit | Sentence breaking, segmentation, POS tagging, chunking, parsing, NER |
| StanfordNLP | Pure Python NLP package | Multi-language support, complete NLP pipeline |
| Texthero | Efficient text processing package | Preprocessing, keyword extraction, NER, vector space analysis, visualization |
| JioNLP | Comprehensive Chinese NLP toolkit | Multiple text processing functionalities |
| Macadam | TensorFlow/Keras-based NLP toolkit | Text classification, sequence labeling, relation extraction |

Sources: [README.md:891-917](https://github.com/fighting41love/funNLP)

## Industry-Specific Applications

Traditional NLP resources in the repository are also organized by industry applications:

### Financial NLP

- **Financial negative information detection**: BDCI2019 competition solutions
- **Financial investment data extraction tools**: Open-source data extraction for investments
- **Financial domain chatbots**: Based on financial text processing
- **Small-scale financial knowledge graph**: Demonstration of financial KG construction flow

Sources: [README.md:975-983](https://github.com/fighting41love/funNLP)

### Medical NLP

- **Chinese medical NLP public resources**: Comprehensive collection
- **Medical text mining with spaCy**: Information extraction from medical texts
- **Medical entity recognition models**: Including dictionaries and corpus annotations
- **Medical knowledge graph QA systems**: Question answering based on medical knowledge graphs
- **Chinese medical dialogue datasets**: For training medical conversational systems
- **COVID-19 related data**: Chinese medical dialogues about COVID-19 and other pneumonia types

Sources: [README.md:985-996](https://github.com/fighting41love/funNLP)

### Legal NLP

- **Blackstone**: spaCy pipeline and NLP models for unstructured legal texts
- **Legal intelligence literature resources**: Comprehensive list
- **Legal domain chatbots**: Conversational agents for legal consultation
- **Crime knowledge graph assistant**: Including crime knowledge graph with 856 items, crime prediction based on 2.8M crime records, legal Q&A based on 200K legal Q&A pairs

Sources: [README.md:998-1006](https://github.com/fighting41love/funNLP)

## Conclusion

The traditional NLP resources in the funNLP repository provide a comprehensive toolkit for processing, analyzing, and generating Chinese text. While large language models have transformed many NLP applications, these traditional resources remain valuable for specific tasks, efficiency considerations, and building specialized systems. The modular nature of these resources allows developers to combine them in flexible ways to create custom NLP pipelines tailored to specific requirements.

---

