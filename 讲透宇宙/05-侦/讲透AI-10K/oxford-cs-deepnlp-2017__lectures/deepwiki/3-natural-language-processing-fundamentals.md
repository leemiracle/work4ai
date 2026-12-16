<!-- source: DeepWiki mcp.deepwiki.com · repo oxford-cs-deepnlp-2017/lectures · page 3 Natural Language Processing Fundamentals · fetched 2026-11-19 -->

# Natural Language Processing Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Lecture 1a - Introduction.pdf](Lecture 1a - Introduction.pdf)
- [Lecture 2a- Word Level Semantics.pdf](Lecture 2a- Word Level Semantics.pdf)

</details>



## Purpose and Scope

This document provides an overview of core Natural Language Processing (NLP) concepts and techniques covered in the Oxford CS Deep NLP 2017 course. It introduces the foundational NLP processes, representations, and methodologies that serve as building blocks for more advanced topics in the course. 

For specific details on word-level semantics and embedding techniques, see [Word-Level Semantics](#3.1). For language modeling approaches, see [Language Modeling](#3.2). For applications in speech processing that build on these fundamentals, see [Speech Processing](#4).

## Core NLP Pipeline

The NLP pipeline represents the typical flow of processing that transforms raw text into structured representations suitable for computational analysis.

```mermaid
flowchart LR
    A["Raw Text"] --> B["Preprocessing"]
    B --> C["Tokenization"]
    C --> D["Morphological Analysis"]
    D --> E["Syntactic Analysis"]
    E --> F["Semantic Analysis"]
    F --> G["Pragmatic Analysis"]
    
    subgraph "Lower-level Processing"
        B
        C
        D
    end
    
    subgraph "Higher-level Understanding"
        E
        F
        G
    end
```

The NLP pipeline represents a progression from surface-level text analysis to deeper understanding. Lower-level processing focuses on individual words and their forms, while higher-level understanding addresses relationships between words and contextual meaning.

## Text Preprocessing

Before applying NLP algorithms, text typically undergoes several preprocessing steps to normalize the input and remove noise.

| Preprocessing Step | Purpose | Common Techniques |
|-------------------|---------|-------------------|
| Noise Removal | Eliminate irrelevant characters or markup | Regex filtering, HTML tag removal |
| Normalization | Convert text to consistent format | Case folding, accent removal |
| Tokenization | Split text into meaningful units | Word tokenization, sentence boundary detection |
| Stop Word Removal | Remove common words with little meaning | Dictionary-based filtering |
| Stemming/Lemmatization | Reduce words to base forms | Porter stemmer, WordNet lemmatizer |

## Linguistic Annotation

Linguistic annotation adds structured information to text, creating enriched representations that support higher-level analysis.

```mermaid
flowchart TD
    A["Tokenized Text"] --> B["Part-of-Speech Tagging"]
    B --> C["Named Entity Recognition"]
    B --> D["Syntactic Parsing"]
    D --> E["Dependency Parsing"]
    D --> F["Constituency Parsing"]
    B --> G["Coreference Resolution"]
    C --> H["Semantic Role Labeling"]
    E --> H
    F --> H
    G --> H
```

### Part-of-Speech Tagging

Part-of-Speech (POS) tagging assigns grammatical categories to words (noun, verb, adjective, etc.). This fundamental annotation layer supports higher-level analysis.

| Approach | Description | Advantages |
|----------|-------------|------------|
| Rule-based | Uses hand-crafted rules | Interpretable, works with limited data |
| Statistical | Uses probabilistic models (HMMs, CRFs) | Better handling of ambiguity |
| Neural | Uses neural networks | Higher accuracy, less feature engineering |

### Named Entity Recognition

Named Entity Recognition (NER) identifies and classifies named entities in text, such as people, organizations, locations, and dates.

```mermaid
flowchart LR
    A["Text with POS Tags"] --> B["Entity Detection"]
    B --> C["Entity Classification"]
    C --> D["Text with Named Entities"]
    
    subgraph "Entity Types"
        E["Person"]
        F["Organization"]
        G["Location"]
        H["Date/Time"]
        I["Miscellaneous"]
    end
    
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
```

### Syntactic Parsing

Syntactic parsing reveals the grammatical structure of sentences, enabling understanding of relationships between words.

#### Dependency Parsing

Dependency parsing identifies grammatical relationships between words, creating a directed graph structure.

```mermaid
graph TD
    A["ROOT"] --> B["saw"]
    B --> C["I"]
    B --> D["elephant"]
    D --> E["the"]
    D --> F["in"]
    F --> G["pajamas"]
    G --> H["my"]
```

#### Constituency Parsing

Constituency parsing groups words into nested constituents, forming a hierarchical tree structure.

```mermaid
graph TD
    A["S"] --> B["NP"]
    A --> C["VP"]
    B --> D["I"]
    C --> E["V"]
    C --> F["NP"]
    E --> G["saw"]
    F --> H["Det"]
    F --> I["N"]
    F --> J["PP"]
    H --> K["the"]
    I --> L["elephant"]
    J --> M["P"]
    J --> N["NP"]
    M --> O["in"]
    N --> P["Det"]
    N --> Q["N"]
    P --> R["my"]
    Q --> S["pajamas"]
```

## Text Representation

Computational processing requires converting text into numerical representations that algorithms can manipulate.

```mermaid
flowchart LR
    A["Text"] --> B["Vector Representations"]
    B --> C["Sparse Representations"]
    B --> D["Dense Representations"]
    C --> E["One-Hot Encoding"]
    C --> F["Bag of Words"]
    C --> G["TF-IDF"]
    D --> H["Word Embeddings"]
    H --> I["Word2Vec"]
    H --> J["GloVe"]
    H --> K["Contextual Embeddings"]
```

### Bag of Words and TF-IDF

Bag of Words (BoW) represents text as occurrence counts of words, while Term Frequency-Inverse Document Frequency (TF-IDF) weights words based on their importance in a document relative to a corpus.

| Representation | Formula | Advantages | Limitations |
|----------------|---------|------------|-------------|
| Bag of Words | Count(word, document) | Simple, interpretable | Loses word order, sparse |
| TF-IDF | TF(t,d) × IDF(t) | Captures term importance | Still ignores semantics |

### Word Embeddings

Word embeddings map words to dense vector spaces where semantic relationships are preserved. For detailed information on embedding techniques, see [Word-Level Semantics](#3.1).

## Semantic Analysis

Semantic analysis aims to extract meaning from text, moving beyond surface-level features to understand what the text is about.

```mermaid
flowchart TD
    A["Text"] --> B["Lexical Semantics"]
    A --> C["Compositional Semantics"]
    B --> D["Word Sense Disambiguation"]
    B --> E["Semantic Role Labeling"]
    C --> F["Semantic Parsing"]
    C --> G["Entailment Recognition"]
    D --> H["Understanding"]
    E --> H
    F --> H
    G --> H
```

### Semantic Role Labeling

Semantic Role Labeling identifies the semantic relationships between predicates (typically verbs) and their arguments in a sentence.

Example: "John opened the door with a key."
- Predicate: opened
- Agent: John
- Patient: the door
- Instrument: with a key

## Evaluation Metrics in NLP

Evaluation metrics allow quantitative assessment of NLP system performance.

| Task | Metrics | Description |
|------|---------|-------------|
| Classification | Accuracy, Precision, Recall, F1 | Measures of classification correctness |
| Sequence Labeling | Token-level F1, Exact match | Evaluates tagging performance |
| Parsing | Labeled/Unlabeled Attachment Score | Measures parsing accuracy |
| Machine Translation | BLEU, METEOR | Measures translation quality |
| Text Generation | ROUGE, Perplexity | Evaluates generated text quality |

## Bridge to Deep Learning Approaches

Modern NLP increasingly relies on deep learning techniques, which have revolutionized performance across tasks.

```mermaid
flowchart TD
    A["Traditional NLP"] --> B["Feature Engineering"]
    A --> C["Statistical Models"]
    
    D["Deep Learning NLP"] --> E["Representation Learning"]
    D --> F["Neural Architectures"]
    
    B --> G["Hand-crafted Features"]
    C --> H["HMMs/CRFs"]
    C --> I["Statistical Parsing"]
    
    E --> J["Word Embeddings"]
    E --> K["Contextual Representations"]
    F --> L["RNNs/LSTMs"]
    F --> M["Transformer Models"]
    
    G --> N["Integration"]
    H --> N
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N
    
    N --> O["Modern NLP Systems"]
```

The transition from traditional to deep learning approaches in NLP represents a shift from explicit feature engineering to learned representations. For more details on deep neural networks, see [Deep Neural Networks](#2).

## Application Areas

NLP fundamentals support various application areas covered in this course:

```mermaid
flowchart LR
    A["NLP Fundamentals"] --> B["Language Modeling"]
    A --> C["Speech Recognition"]
    A --> D["Text-to-Speech"]
    A --> E["Machine Translation"]
    A --> F["Question Answering"]
    A --> G["Information Extraction"]
    
    B --> C
    B --> D
```

Language modeling is a core application area that builds directly on NLP fundamentals and supports speech technologies. For details on language modeling approaches, see [Language Modeling](#3.2).

## Connection to Course Material

This overview of NLP fundamentals provides the foundation for subsequent topics in the course:

1. **Word-Level Semantics** builds on text representation concepts
2. **Language Modeling** extends semantic analysis to predict words in context
3. **Speech Recognition** applies NLP to transform speech signals into text
4. **Text-to-Speech** uses NLP to generate natural-sounding speech from text

For each of these areas, the fundamental NLP concepts introduced here serve as essential building blocks.

---

