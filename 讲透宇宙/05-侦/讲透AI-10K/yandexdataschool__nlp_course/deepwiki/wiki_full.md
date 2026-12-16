# Page: NLP Course Overview

# NLP Course Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a technical overview of the Yandex School of Data Analysis (YSDA) Natural Language Processing course repository. It describes the educational structure, repository organization, and learning progression of the course materials. This repository contains a comprehensive curriculum covering the spectrum of modern NLP techniques, from foundational concepts to advanced language models.

For detailed information about specific course components, please refer to:
- [Core NLP Fundamentals](#2) for foundational techniques (weeks 1-4)
- [Advanced NLP Techniques](#3) for cutting-edge methods (weeks 5-8)
- [Special Topics](#4) for supplementary specialized content
- [Development Environment](#5) for technical setup information

## Repository Structure

The repository follows a consistent organizational pattern with separate directories for each week's content:

```mermaid
graph TD
    A["nlp_course (Repository Root)"] --> B["README.md (Syllabus)"]
    A --> W1["week01_embeddings/"]
    A --> W2["week02_classification/"]
    A --> W3["week03_lm/"]
    A --> W4["week04_seq2seq/"]
    A --> W5["week05_transfer/"]
    A --> W6["week06_llm/"]
    A --> W7["week07_peft/"]
    A --> W8["week08_rlhf/"]
    A --> E1["week_extra/domain_adaptation/"]
    A --> W10["week10_efficiency/"]
    A --> E2["week_extra/retrieval/"]
    
    W1 --> W1A["README.md"]
    W1 --> W1B["Seminar_*.ipynb"]
    W1 --> W1C["Homework_*.ipynb"]
    
    W2 --> W2A["README.md"]
    W2 --> W2B["Seminar_*.ipynb"]
    W2 --> W2C["Homework_*.ipynb"]
    
    subgraph "Standard Weekly Structure"
        W1A["README.md"]
        W1B["Seminar Notebooks"]
        W1C["Homework Notebooks"]
    end
```

Sources: [README.md:1-56]()

## Educational Curriculum

The course is organized into three main sections, each with specific learning objectives and technical content:

### Course Content Organization

```mermaid
graph TD
    A["NLP Course Content"] --> F["Core Fundamentals (Weeks 1-4)"]
    A --> G["Advanced Techniques (Weeks 5-8)"]
    A --> H["Special Topics"]
    
    F --> W1["week01_embeddings: Word Embeddings"]
    F --> W2["week02_classification: Text Classification"]
    F --> W3["week03_lm: Language Modeling"]
    F --> W4["week04_seq2seq: Seq2Seq & Attention"]
    
    G --> W5["week05_transfer: Transfer Learning"]
    G --> W6["week06_llm: LLMs & Prompting"]
    G --> W7["week07_peft: Parameter-Efficient Fine-Tuning"]
    G --> W8["week08_rlhf: RLHF"]
    
    H --> W9["week_extra/domain_adaptation: Domain Adaptation"]
    H --> W10["week10_efficiency: Efficient Inference"]
    H --> W11["week_extra/retrieval: Retrieval Augmentation"]
    
    W1 --> W1T["Word2Vec, GloVe, Distributional Semantics"]
    W2 --> W2T["Naive Bayes, CNNs, RNNs"]
    W3 --> W3T["N-grams, Neural LMs"]
    W4 --> W4T["Encoder-Decoder, Transformers"]
    W5 --> W5T["BERT, GPT, ELMo"]
    W6 --> W6T["Scaling Laws, Prompting"]
    W7 --> W7T["Architecture Evolution, PEFT Methods"]
    W8 --> W8T["Model Alignment, ChatGPT Case Study"]
    W9 --> W9T["Reweighting, Adversarial Adaptation"]
    W10 --> W10T["Quantization, Compression"]
    W11 --> W11T["RAG, RETRO, Knowledge Integration"]
```

Sources: [README.md:9-56]()

### Technical Progression Path

The course follows a carefully designed progression where each technical concept builds upon previous ones:

```mermaid
flowchart LR
    W1["week01_embeddings: Word Representations"] --> W2["week02_classification: Classification Models"]
    W1 --> W3["week03_lm: Language Models"]
    W2 & W3 --> W4["week04_seq2seq: Sequence Transduction"]
    W4 --> W5["week05_transfer: Pre-trained Models"]
    W5 --> W6["week06_llm: Large Language Models"]
    W6 --> W7["week07_peft: Efficient Adaptation"]
    W6 --> W8["week08_rlhf: Model Alignment"]
    W5 -.-> W9["week_extra/domain_adaptation: Cross-Domain Transfer"]
    W6 -.-> W10["week10_efficiency: Model Compression"]
    W6 -.-> W11["week_extra/retrieval: Knowledge Integration"]
```

Sources: [README.md:9-56]()

## Weekly Material Components

Each week's directory contains a standardized set of educational materials:

```mermaid
graph TD
    A["Weekly Directory"] --> B["README.md"]
    A --> C["Seminar_*.ipynb"]
    A --> D["Homework_*.ipynb"]
    
    B --> B1["Topic Description"]
    B --> B2["Learning Objectives"]
    B --> B3["Material References"]
    
    C --> C1["Theoretical Background"]
    C --> C2["Code Examples"]
    C --> C3["Practice Exercises"]
    
    D --> D1["Problem Statement"]
    D --> D2["Implementation Tasks"]
    D --> D3["Evaluation Methods"]
    
    C2 --> C2A["PyTorch Implementations"]
    C2 --> C2B["TensorFlow Implementations"]
```

Sources: [README.md:9-64]()

### Material Types

1. **README.md**: Each week contains a README file with topic descriptions, learning objectives, and references to external resources including interactive lecture materials at [lena-voita.github.io](https://lena-voita.github.io/nlp_course.html).

2. **Seminar Notebooks**: Jupyter notebooks containing theoretical explanations, code implementations, and practical exercises. Many notebooks provide implementations in both PyTorch and TensorFlow frameworks.

3. **Homework Assignments**: Programming tasks designed to reinforce concepts learned in lectures and seminars, with clear evaluation criteria.

## Course Topics and Applications

The course covers a comprehensive range of NLP topics and their practical applications:

| Week | Directory | Key Techniques | Primary Applications |
|------|-----------|---------------|----------------------|
| 1 | week01_embeddings | Word2Vec, GloVe, Count-based methods | Semantic similarity, Machine translation |
| 2 | week02_classification | Naive Bayes, CNNs, RNNs | Sentiment analysis, Salary prediction |
| 3 | week03_lm | N-grams, Neural LMs, Weight tying | Text generation, Scientific text modeling |
| 4 | week04_seq2seq | Encoder-decoder, Attention, Transformer | Machine translation, Sequence transduction |
| 5 | week05_transfer | ELMo, BERT, GPT, Adaptors | Task-specific fine-tuning |
| 6 | week06_llm | Scaling laws, Emergent abilities, Prompting | In-context learning, Zero-shot capabilities |
| 7 | week07_peft | Architecture evolution, PEFT methods | Efficient model adaptation |
| 8 | week08_rlhf | Reward modeling, Policy optimization | Instruction following, Alignment |
| 9 | week_extra/domain_adaptation | Domain reweighting, Adversarial adaptation | Cross-domain NER |
| 10 | week10_efficiency | RTN, GPTQ quantization | Model compression, Deployment |
| 11 | week_extra/retrieval | RAG, RETRO | Knowledge-intensive QA |

Sources: [README.md:9-56]()

## Implementation Framework Support

The course materials provide implementation examples in multiple deep learning frameworks to accommodate different preferences:

| Framework | Support Level | Example Directories |
|-----------|--------------|---------------------|
| PyTorch | Primary | All weekly directories |
| TensorFlow | Secondary | Multiple seminar notebooks |

This multi-framework approach ensures students can work with their preferred tools while learning the core NLP concepts.

## Course Contributors

The YSDA NLP course is developed and maintained by a team of experts:

- Course author: Elena Voita
- Lecturers: Mikhail Diskin, Ignat Romanov, Ruslan Svirschevski
- Course administrator: Valentina Broner
- Additional contributors: Boris Kovarsky, David Talbot, Sergey Gubanov, Just Heuristic
- Community contributors: 30+ volunteers who have refined course materials

Sources: [README.md:57-64]()

## Version Information

The repository contains the 2024 version of the course. Materials from previous years are available in separate branches of the repository.

Sources: [README.md:1-4]()

---

# Page: Core NLP Fundamentals

# Core NLP Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the fundamental Natural Language Processing (NLP) techniques covered in the first part of the YSDA NLP course. These fundamentals establish the technical foundation required before advancing to more complex topics such as transfer learning and large language models (covered in [Advanced NLP Techniques](#3)).

The Core NLP Fundamentals span four critical areas that constitute the building blocks of modern NLP systems:
- Word Embeddings
- Text Classification
- Language Modeling
- Sequence-to-Sequence Models with Attention

These topics follow a logical progression from understanding words to processing complete sentences and generating text, forming the essential knowledge base for any NLP practitioner.

Sources: [README.md:8-27]()

## Fundamental NLP Pathway

The following diagram illustrates the progression of core NLP fundamentals and how they relate to each other:

```mermaid
flowchart LR
    subgraph "Word Representations"
        W1["Word Embeddings"]
    end

    subgraph "Text Understanding"
        W2["Text Classification"]
    end

    subgraph "Generative Models"
        W3["Language Modeling"]
    end

    subgraph "Translation & Transformation"
        W4["Seq2Seq & Attention"]
    end

    W1 -->|"Feature inputs"| W2
    W1 -->|"Token representations"| W3
    W2 -->|"Classification techniques"| W4
    W3 -->|"Probabilistic generation"| W4
```

Sources: [README.md:9-27]()

## Weekly Curriculum Structure

Each topic within the Core NLP Fundamentals is structured as a weekly module that combines theoretical foundations with practical implementation:

| Week | Topic | Lecture Focus | Practical Component | Application |
|------|-------|---------------|---------------------|-------------|
| 1 | Word Embeddings | Distributional semantics, Word2Vec, GloVe | Playing with embeddings | Embedding-based machine translation |
| 2 | Text Classification | Classical & neural approaches | CNN text classification | Statistical & neural classification |
| 3 | Language Modeling | N-gram models, neural language models | Building N-gram LM from scratch | Neural LMs & smoothing techniques |
| 4 | Seq2seq & Attention | Encoder-decoder, attention mechanisms, transformer | Basic sequence-to-sequence model | Machine translation with attention |

Sources: [README.md:9-27]()

## Word Embeddings (Week 1)

Word embeddings are dense vector representations of words that capture semantic relationships. This module covers multiple approaches to generating these representations and evaluating their quality.

### Key Techniques and Concepts

```mermaid
flowchart TD
    WE["Word Embeddings"]
    WE --> CB["Count-based Methods"]
    WE --> NN["Neural Methods"]
    WE --> EVAL["Evaluation"]
    
    CB --> DS["Distributional Semantics"]
    
    NN --> W2V["Word2Vec"]
    NN --> G["GloVe"]
    
    EVAL --> INT["Intrinsic Evaluation"]
    EVAL --> EXT["Extrinsic Evaluation"]
    
    W2V --> CBOW["Continuous Bag of Words"]
    W2V --> SG["Skip-gram"]
    
    G --> CM["Count Matrix"]
    G --> LV["Learn Vectors"]
```

### Learning Objectives

- Understand distributional semantics principles
- Differentiate between count-based and prediction-based embedding methods
- Implement and evaluate Word2Vec and GloVe models
- Apply word embeddings to practical tasks like machine translation

### Practical Applications

The practical component focuses on using word embeddings as the foundation for an embedding-based machine translation system. This represents a direct application of vector space models to a complex NLP task.

Sources: [README.md:9-12]()

## Text Classification (Week 2)

Text classification is a fundamental NLP task that involves assigning predefined categories to text documents. This module covers both traditional machine learning approaches and neural network-based methods.

### Classification Framework

```mermaid
flowchart LR
    T["Text Input"] --> FE["Feature Extractor"]
    FE --> C["Classifier"]
    C --> L["Label Output"]
    
    subgraph "Feature Extractors"
        BOW["Bag of Words"]
        TF["TF-IDF"]
        WE["Word Embeddings"]
        CNN["CNN Features"]
        RNN["RNN Features"]
    end
    
    subgraph "Classifiers"
        NB["Naive Bayes"]
        LR["Logistic Regression/MaxEnt"]
        SVM["Support Vector Machines"]
        NN["Neural Networks"]
    end
```

### Neural Architectures for Classification

```mermaid
flowchart TD
    subgraph "Neural Network Models"
        CNN["Convolutional Models"]
        RNN["Recurrent Models"]
    end
    
    CNN --> F["Filters"]
    CNN --> P["Pooling"]
    CNN --> FC["Fully Connected"]
    
    RNN --> LSTM["LSTM Units"]
    RNN --> GRU["GRU Units"]
    RNN --> ATT["Attention"]
```

### Learning Objectives

- Understand the general framework of feature extraction and classification
- Implement classical approaches (Naive Bayes, Logistic Regression, SVM)
- Design and train neural network models for text classification
- Apply techniques for data augmentation and model interpretability

### Practical Applications

The seminar focuses on text classification using convolutional neural networks, while the homework involves implementing both statistical and neural approaches for comparative analysis.

Sources: [README.md:14-17]()

## Language Modeling (Week 3)

Language modeling is the task of predicting the next word or token in a sequence, forming the backbone of many generative NLP applications. This module covers both traditional n-gram approaches and modern neural methods.

### Language Model Framework

```mermaid
flowchart TD
    LM["Language Models"]
    LM --> NG["N-gram Models"]
    LM --> NLM["Neural Language Models"]
    LM --> EVAL["Evaluation"]
    
    NG --> CP["Conditional Probability"]
    NG --> SM["Smoothing Techniques"]
    
    NLM --> RNN["Recurrent Models"]
    NLM --> CNN["Convolutional Models"]
    NLM --> WT["Weight Tying"]
    
    EVAL --> PP["Perplexity"]
    EVAL --> BLEU["BLEU Score"]
```

### Language Model Architecture Comparison

| Model Type | Context Window | Parameters | Advantages | Limitations |
|------------|----------------|------------|------------|-------------|
| N-gram | Fixed (N-1) words | Count tables | Simple, interpretable | Sparse data, limited context |
| Feed-forward NN | Fixed window | Dense layers | Fast training | Limited context |
| RNN-based | Unlimited | Recurrent layers | Captures long dependencies | Training challenges |
| CNN-based | Fixed but large | Convolutional filters | Parallel processing | Fixed context window |

### Learning Objectives

- Understand the left-to-right language modeling framework
- Implement n-gram language models with various smoothing techniques
- Design neural language models using recurrent and convolutional architectures
- Evaluate language models using appropriate metrics
- Apply weight tying and other optimization techniques

### Practical Applications

Students build an n-gram language model from scratch in the seminar and explore neural language models and smoothing techniques in the homework assignments.

Sources: [README.md:19-22]()

## Sequence-to-Sequence Models (Week 4)

Sequence-to-sequence (Seq2seq) models convert one sequence to another, such as translating between languages. This module introduces the encoder-decoder framework and attention mechanisms, culminating in the transformer architecture.

### Seq2seq Architecture

```mermaid
flowchart LR
    input["Input Sequence"] --> enc["Encoder"]
    enc --> rep["Representation"]
    rep --> dec["Decoder"]
    dec --> output["Output Sequence"]
    
    subgraph "Attention Mechanism"
        rep --> score["Score Function"]
        score --> weights["Attention Weights"]
        weights --> context["Context Vector"]
        context --> dec
    end
```

### Transformer Architecture

```mermaid
flowchart TD
    input["Input"] --> embed["Embedding + Positional Encoding"]
    embed --> sa1["Self-Attention"]
    sa1 --> ff1["Feed Forward"]
    ff1 --> enc["Encoder Output"]
    
    target["Target (Shifted)"] --> tembed["Embedding + Positional Encoding"]
    tembed --> msa["Masked Self-Attention"]
    msa --> mha["Multi-Head Attention"]
    enc --> mha
    mha --> ff2["Feed Forward"]
    ff2 --> output["Output Probabilities"]
    
    subgraph "Multi-Head Attention Detail"
        q["Query"] 
        k["Key"]
        v["Value"]
        q & k & v --> ah["Attention Heads"]
        ah --> concat["Concatenate"]
        concat --> proj["Projection"]
    end
```

### Attention Types

| Attention Type | Description | Use Case |
|----------------|-------------|----------|
| General Attention | Links encoder states to decoder states | Machine translation |
| Self-Attention | Relates positions within a sequence | Contextual representation |
| Masked Self-Attention | Prevents looking at future tokens | Autoregressive generation |
| Multi-Head Attention | Multiple attention mechanisms in parallel | Captures different relationships |

### Learning Objectives

- Understand the encoder-decoder framework and training process
- Implement beam search and other inference techniques
- Design and apply various attention mechanisms
- Comprehend the transformer architecture components
- Learn subword segmentation techniques like BPE
- Analyze attention heads and linguistic structures

### Practical Applications

The seminar involves building a basic sequence-to-sequence model, while the homework focuses on implementing machine translation with attention mechanisms.

Sources: [README.md:24-27]()

## Integration with Advanced Topics

The core NLP fundamentals provide the necessary foundation for understanding and implementing more advanced techniques covered later in the curriculum.

```mermaid
flowchart TB
    subgraph "Core NLP Fundamentals"
        WE["Word Embeddings"]
        TC["Text Classification"]
        LM["Language Modeling"]
        S2S["Seq2seq & Attention"]
    end
    
    subgraph "Advanced NLP Techniques"
        TL["Transfer Learning"]
        LLM["Large Language Models"]
        PEFT["Parameter-Efficient Fine-Tuning"]
        RLHF["Reinforcement Learning from Human Feedback"]
    end
    
    subgraph "Special Topics"
        DA["Domain Adaptation"]
        EI["Efficient Inference"]
        RAG["Retrieval Augmented Generation"]
    end
    
    WE --> TL
    TC --> TL
    LM --> LLM
    S2S --> LLM
    
    TL --> PEFT
    LLM --> PEFT
    LLM --> RLHF
    
    TL --> DA
    LLM --> EI
    LLM --> RAG
```

This progression illustrates how mastering core NLP fundamentals is essential for working with advanced techniques such as large language models and their optimization methods.

Sources: [README.md:8-56]()

## Implementation Environment

All practical components of the Core NLP Fundamentals are implemented in Python, primarily using PyTorch and TensorFlow frameworks as indicated in the repository structure.

### Technologies Used

- **Programming Languages**: Python
- **Deep Learning Frameworks**: PyTorch, TensorFlow 
- **Development Environment**: Jupyter Notebooks

Weekly materials are organized in dedicated folders (week01_embeddings, week02_classification, etc.) containing lecture slides, seminar notebooks, and homework assignments.

Sources: [README.md:3-4]()

---

# Page: Word Embeddings

# Word Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [week01_embeddings/README.md](week01_embeddings/README.md)
- [week01_embeddings/fairy_tale.txt](week01_embeddings/fairy_tale.txt)
- [week01_embeddings/homework.ipynb](week01_embeddings/homework.ipynb)
- [week01_embeddings/seminar.ipynb](week01_embeddings/seminar.ipynb)
- [week01_embeddings/ukr_rus.test.txt](week01_embeddings/ukr_rus.test.txt)
- [week01_embeddings/ukr_rus.train.txt](week01_embeddings/ukr_rus.train.txt)

</details>



This page documents the word embeddings component of the NLP course, which forms the foundation for many natural language processing tasks. Word embeddings are vector representations of words that capture semantic meaning and relationships, enabling computers to process text mathematically. This material corresponds to Week 1 of the course and serves as a prerequisite for subsequent topics like [Text Classification](#2.2) and [Language Modeling](#2.3).

## Conceptual Overview

Word embeddings are dense vector representations of words in a continuous vector space, where semantically similar words are mapped to nearby points. Unlike sparse one-hot encodings, embeddings capture meaningful relationships between words through their relative positions in the vector space.

### Word Embedding Types and Properties

| Type | Method | Dimensions | Key Features |
|------|--------|------------|--------------|
| Count-based | Co-occurrence matrices, LSA | Variable | Based on word statistics, older approach |
| Predictive (Word2Vec) | Skip-gram, CBOW | Typically 100-300 | Neural network-based, captures analogies |
| GloVe | Matrix factorization | Typically 100-300 | Combines count and prediction approaches |
| FastText | Character n-grams | Typically 100-300 | Handles out-of-vocabulary words |

### Embedding Space Properties

Word embeddings exhibit several useful properties:

- **Similarity**: Similar words have vectors with high cosine similarity
- **Analogy relationships**: Vector arithmetic works (king - man + woman ≈ queen)
- **Dimensionality reduction**: High-dimensional embeddings can be visualized in 2D/3D
- **Cross-lingual mapping**: Embeddings from different languages can be aligned

Word Embedding Process Diagram:

```mermaid
graph LR
    TextCorpus["\"Text Corpus\""] --> Tokenization["\"Tokenization\""]
    Tokenization --> TrainingMethod["\"Training Method (Word2Vec/GloVe)\""]
    TrainingMethod --> WordVectors["\"Word Vectors\""]
    WordVectors --> Applications["\"Applications (Classification, Translation, etc.)\""]
```

Sources: [README.md:9-12](), [week01_embeddings/README.md:1-18]()

## Seminar Materials Overview

The seminar notebook guides students through practical exercises with word embeddings using Python libraries like `gensim` and visualization tools.

### Seminar Workflow

```mermaid
graph TD
    DataLoad["\"Load Quora Dataset\""] --> Tokenize["\"Tokenize with NLTK\""] 
    Tokenize --> TrainModel["\"Train Word2Vec Model (gensim)\""]
    TrainModel --> PretrainedModel["\"Load Pre-trained GloVe Model\""]
    PretrainedModel --> Viz["\"Visualization (PCA/t-SNE)\""]
    PretrainedModel --> PhraseEmbed["\"Phrase Embedding Creation\""]
    PhraseEmbed --> SimilaritySearch["\"Similar Question Search Engine\""]
```

The seminar covers:

1. **Data preprocessing**: Tokenization of the Quora questions dataset using NLTK
2. **Model training**: Training a Word2Vec model with `gensim.models.Word2Vec`
3. **Pre-trained embeddings**: Loading pre-trained embeddings with `gensim.downloader`
4. **Visualization**: Using PCA and t-SNE to visualize word relationships
5. **Phrase embeddings**: Averaging word vectors to represent short phrases
6. **Applications**: Building a simple similar question search engine

Key code components include:
- Word2Vec model initialization: [week01_embeddings/seminar.ipynb:121-125]()
- Pre-trained model loading: [week01_embeddings/seminar.ipynb:174]()
- Phrase embedding creation: [week01_embeddings/seminar.ipynb:386-401]()
- Similarity search function: [week01_embeddings/seminar.ipynb:505-513]()

Sources: [week01_embeddings/seminar.ipynb:7-14](), [week01_embeddings/seminar.ipynb:108-114](), [week01_embeddings/seminar.ipynb:162-175](), [week01_embeddings/seminar.ipynb:332-336](), [week01_embeddings/seminar.ipynb:369-377](), [week01_embeddings/seminar.ipynb:482-483]()

## Homework: Multilingual Embedding-based Machine Translation

The homework assignment focuses on unsupervised machine translation using word embeddings, specifically translating between Ukrainian and Russian without parallel corpora.

### Translation System Architecture

```mermaid
graph LR
    UkrainianWord["\"Ukrainian Word\""] --> UkrEmbedding["\"Ukrainian Embedding (uk_emb)\""]
    UkrEmbedding --> Transformation["\"Linear Transformation (W)\""]
    Transformation --> RussianEmbedding["\"Russian Embedding Space (ru_emb)\""]
    RussianEmbedding --> NearestNeighbor["\"Nearest Neighbor Search\""]
    NearestNeighbor --> RussianWord["\"Russian Word\""]
    
    TrainingPairs["\"Ukrainian-Russian Word Pairs\""] --> LearnTransform["\"learn_transform() Function\""]
    LearnTransform --> Transformation
```

The homework involves:

1. **Data loading**: Loading pre-trained Ukrainian and Russian word embeddings
2. **Embedding space mapping**: Learning a linear transformation between embedding spaces
3. **Procrustes problem**: Finding the optimal orthogonal transformation matrix
4. **Evaluation**: Measuring translation quality with precision@k metrics
5. **Translation system**: Building a complete Ukrainian-to-Russian translator

Key functions in the homework:
- `load_word_pairs()`: Loads Ukrainian-Russian word pairs
- `precision()`: Evaluates translation quality
- `learn_transform()`: Learns the optimal mapping between embedding spaces
- `translate()`: Translates Ukrainian text to Russian

Sources: [week01_embeddings/homework.ipynb:7-19](), [week01_embeddings/homework.ipynb:101-104](), [week01_embeddings/homework.ipynb:216-225](), [week01_embeddings/homework.ipynb:250-257](), [week01_embeddings/homework.ipynb:376-383](), [week01_embeddings/homework.ipynb:441-453]()

## Mathematical Foundation

### Word2Vec Training

Word2Vec uses two main architectures:
- **Skip-gram**: Predicts context words given a target word
- **CBOW (Continuous Bag of Words)**: Predicts target word given context words

The objective function for Skip-gram maximizes the probability of context words given a target word:

```
J(θ) = 1/T ∑_(t=1)^T ∑_(j=-c)^c log P(w_(t+j)|w_t)
```

where c is the context window size, T is the number of tokens, and P is computed using softmax.

### Embedding Space Mapping

The course teaches embedding space alignment through the Procrustes problem:

```
W* = argmin_W ||WX - Y||_F
```

where X and Y are matrices of source and target language word embeddings, respectively, and W is the transformation matrix. When W is constrained to be orthogonal, the solution can be found using Singular Value Decomposition (SVD).

Sources: [week01_embeddings/homework.ipynb:216-225](), [week01_embeddings/homework.ipynb:366-368]()

## Visualization Techniques

### Dimensionality Reduction for Embedding Visualization

```mermaid
graph TD
    WordVectors["\"Word Vectors (100-300D)\""] --> PCA["\"PCA (Principal Component Analysis)\""]
    WordVectors --> TSNE["\"t-SNE\""]
    PCA --> TwoDimVectors["\"2D Vectors\""]
    TSNE --> TwoDimVectors
    TwoDimVectors --> Visualization["\"Interactive Visualization (Bokeh)\""]
```

The course teaches two main approaches for visualizing high-dimensional embeddings:

1. **PCA (Principal Component Analysis)**:
   - Linear dimensionality reduction focusing on variance
   - Fast but may miss complex non-linear relationships
   - Implementation in seminar: [week01_embeddings/seminar.ipynb:264-270]()

2. **t-SNE (t-distributed Stochastic Neighbor Embedding)**:
   - Non-linear dimensionality reduction focusing on maintaining local relationships
   - Better for visualizing clusters but computationally expensive
   - Implementation in seminar: [week01_embeddings/seminar.ipynb:346-350]()

The visualization is performed using Bokeh, an interactive plotting library, with the `draw_vectors()` function: [week01_embeddings/seminar.ipynb:303-314]()

Sources: [week01_embeddings/seminar.ipynb:237-253](), [week01_embeddings/seminar.ipynb:333-345](), [week01_embeddings/seminar.ipynb:323-326]()

## Course Resources

The course provides various resources for learning about word embeddings:

### Lecture Materials

- Lecture slides: [week01_embeddings/README.md:2]()
- Video lectures:
  - Course videos: [week01_embeddings/README.md:3]()
  - Stanford CS224N videos: [week01_embeddings/README.md:4]()

### Additional Resources

- Interactive lecture blog: [week01_embeddings/README.md:17]()
- Additional reading materials on:
  - Hierarchical & sampled softmax: [week01_embeddings/README.md:25]()
  - Negative sampling: [week01_embeddings/README.md:26]()
  - GloVe project: [week01_embeddings/README.md:27]()
  - FastText: [week01_embeddings/README.md:28]()

Sources: [week01_embeddings/README.md:1-29](), [README.md:9-12]()

## Integration with Other Course Components

Word embeddings form the foundation for many downstream NLP tasks covered in subsequent weeks of the course:

```mermaid
graph TD
    WordEmbeddings["\"Word Embeddings (Week 1)\""] --> TextClassification["\"Text Classification (Week 2)\""]
    WordEmbeddings --> LanguageModeling["\"Language Modeling (Week 3)\""]
    TextClassification --> Seq2Seq["\"Sequence-to-Sequence Models (Week 4)\""]
    LanguageModeling --> Seq2Seq
    WordEmbeddings --> TransferLearning["\"Transfer Learning (Week 5)\""]
    TransferLearning --> LLMs["\"Large Language Models (Week 6+)\""]
```

The embedding concepts introduced in this section are built upon throughout the course:
- Word vectors are used as features in [Text Classification](#2.2)
- Contextual word embeddings are introduced in [Transfer Learning](#3.1)
- Advanced embedding techniques are explored in later sections on large language models

Sources: [README.md:9-45]()

---

# Page: Text Classification

# Text Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [week02_classification/README.md](week02_classification/README.md)
- [week02_classification/comments.tsv](week02_classification/comments.tsv)
- [week02_classification/homework_part1.ipynb](week02_classification/homework_part1.ipynb)
- [week02_classification/homework_part2.ipynb](week02_classification/homework_part2.ipynb)
- [week02_classification/seminar.ipynb](week02_classification/seminar.ipynb)
- [week02_classification/seminar_tf2.ipynb](week02_classification/seminar_tf2.ipynb)

</details>



This page documents the text classification module in the NLP course repository. It introduces techniques for classifying text into predefined categories, covering both traditional statistical approaches and modern neural network-based methods. The module implements two main classification tasks: toxic comment classification and salary prediction from job descriptions. For word embedding techniques used in these implementations, see [Word Embeddings](#2.1).

## Overview

Text classification is the task of assigning predefined categories to text documents. This module explores fundamental approaches through both theoretical foundations and practical implementations. It covers:

- Classical approaches: Naive Bayes, Maximum Entropy (Logistic Regression), and SVM
- Neural approaches: Convolutional neural networks for text
- Feature extraction methods: Bag-of-words, TF-IDF, word embeddings
- Practical implementation techniques and model evaluation

Sources:
- [week02_classification/README.md:1-17]()
- [README.md:14-17]()

## Classification Tasks Implemented

The module implements two main classification tasks:

### Toxic Comment Classification

The first homework task focuses on identifying toxic comments in social media. This binary classification problem implements:

1. Text preprocessing and tokenization
2. Feature representation using bag-of-words and TF-IDF
3. Implementation of Naive Bayes classifier from scratch
4. Application of Logistic Regression with scikit-learn
5. Word embedding-based classification using pre-trained embeddings

```mermaid
graph TD
    A["Raw Social Media Comments"] --> B["preprocess() Tokenization"]
    B --> C["Feature Extraction"]
    C --> D1["text_to_bow() - Bag of Words"]
    C --> D2["TF-IDF Features"]
    C --> D3["vectorize_sum() - Word Embeddings"]
    D1 --> E1["BinaryNaiveBayes Class"]
    D1 --> E2["LogisticRegression"]
    D3 --> E3["Embedding-based Classification"]
    E1 --> F["Toxic/Normal Prediction"]
    E2 --> F
    E3 --> F
```

The task uses a dataset of social media comments labeled as toxic or normal, implementing multiple approaches to compare their effectiveness in detecting harmful content.

Sources:
- [week02_classification/homework_part1.ipynb:18-24]()
- [week02_classification/homework_part1.ipynb:132-141]()
- [week02_classification/homework_part1.ipynb:281-323]()

### Salary Prediction

The seminar and second homework part focus on predicting salaries from job postings. This regression task demonstrates:

1. Processing text from job titles and descriptions
2. Building a vocabulary from tokenized text
3. Encoding categorical features
4. Designing multi-input neural networks 
5. Training with batch processing
6. Explaining model predictions

```mermaid
graph TD
    A1["Title Text"] --> B1["as_matrix() - Tokenized Indices"]
    A2["FullDescription Text"] --> B2["as_matrix() - Tokenized Indices"]
    A3["Category, Company, etc."] --> B3["categorical_vectorizer.transform()"]
    
    B1 --> C1["SalaryPredictor - Title Branch"]
    B2 --> C2["SalaryPredictor - Description Branch"]
    B3 --> C3["SalaryPredictor - Categorical Branch"]
    
    C1 --> D["Feature Concatenation"]
    C2 --> D
    C3 --> D
    
    D --> E["Dense Layers"]
    E --> F["Log1pSalary Prediction"]
```

This task demonstrates how to build complex neural network architectures that process multiple input types (text and categorical features) to predict a continuous value.

Sources:
- [week02_classification/seminar.ipynb:7-19]()
- [week02_classification/seminar.ipynb:433-477]()
- [week02_classification/homework_part2.ipynb:7-14]()

## Key Techniques

### Text Preprocessing

Both classification tasks implement several preprocessing steps before modeling:

1. **Tokenization**: Splitting text into tokens using NLTK's tokenizers
2. **Vocabulary building**: Creating a dictionary of tokens that occur with sufficient frequency
3. **Token indexing**: Mapping tokens to integer indices for model input
4. **Matrix conversion**: Creating fixed-length numerical representations

| Preprocessing Step | Implementation | Purpose |
|-------------------|----------------|---------|
| Lowercasing | `text.lower()` | Normalize text case |
| Tokenization | `tokenizer.tokenize(text)` | Split text into tokens |
| Vocabulary Building | `token_counts = Counter()` | Count token frequencies |
| Index Mapping | `token_to_id = dict(...)` | Convert tokens to indices |
| Matrix Conversion | `as_matrix(sequences)` | Create numerical matrices |

Sources:
- [week02_classification/seminar.ipynb:132-138]()
- [week02_classification/seminar.ipynb:184-202]()
- [week02_classification/seminar.ipynb:301-316]()

### Feature Representation

The module implements three main approaches for representing text features:

#### Bag-of-Words (BoW)

The most basic approach counts word occurrences in documents using the `text_to_bow` function. This creates sparse vector representations where each dimension corresponds to a word in the vocabulary.

#### TF-IDF

This technique weights word counts by their importance in a document relative to the corpus:

```
TF-IDF(word) = (Count of word in document / Total words in document) × log(Total documents / Documents containing word)
```

The implementation enhances the simple bag-of-words approach by giving more weight to distinctive terms.

#### Word Embeddings

For more advanced representation, the `vectorize_sum` function uses pre-trained word vectors (fasttext-wiki-news-subwords-300) to convert text into dense numerical vectors.

```mermaid
graph TD
    A["Raw Text"] --> B["Tokenization"]
    B --> C["Feature Representation"]
    
    C --> D1["text_to_bow()"]
    C --> D2["TF-IDF Implementation"]
    C --> D3["vectorize_sum()"]
    
    D1 --> E1["Statistical Models (X_train_bow)"]
    D2 --> E1
    D3 --> E2["Neural Models (X_train_wv)"]
    
    E1 --> F1["BinaryNaiveBayes/LogisticRegression"]
    E2 --> F2["SalaryPredictor Neural Network"]
```

Sources:
- [week02_classification/seminar.ipynb:227-248]()
- [week02_classification/homework_part1.ipynb:233-240]()
- [week02_classification/homework_part1.ipynb:453-468]()
- [week02_classification/homework_part1.ipynb:553-567]()

### Model Architectures

#### Statistical Models

The module implements and uses two main statistical approaches:

1. **Naive Bayes**: A probabilistic classifier based on Bayes' theorem, implemented from scratch in the `BinaryNaiveBayes` class. The implementation calculates:
   - Prior probabilities of each class
   - Conditional probabilities of features given each class
   - Posterior probabilities using Bayes' rule

2. **Logistic Regression**: A linear model using scikit-learn's `LogisticRegression` class, which learns weights for each feature to predict class probabilities.

Sources:
- [week02_classification/homework_part1.ipynb:281-323]()
- [week02_classification/homework_part1.ipynb:419-422]()

#### Neural Network Models

The primary neural architecture is the `SalaryPredictor` class, which implements a multi-input model:

```mermaid
graph TD
    A["SalaryPredictor Class"] 
    A --> B1["Title Branch"]
    A --> B2["Description Branch"]
    A --> B3["Categorical Branch"]
    
    B1 --> C1["Embedding Layer"]
    B1 --> C2["Conv1D Layers"]
    B1 --> C3["Pooling Layer"]
    
    B2 --> D1["Embedding Layer"]
    B2 --> D2["Conv1D Layers"]
    B2 --> D3["Pooling Layer"]
    
    B3 --> E["Dense Layer"]
    
    C3 --> F["Feature Concatenation"]
    D3 --> F
    E --> F
    
    F --> G["Dense Layers"]
    G --> H["Salary Prediction Output"]
```

The architecture processes three different input types:
- Job title text through an embedding + CNN branch
- Job description text through another embedding + CNN branch
- Categorical features through a dense layer

These features are then concatenated and processed through final dense layers to predict the logarithm of salary.

Sources:
- [week02_classification/seminar.ipynb:466-477]()
- [week02_classification/seminar.ipynb:489-502]()

## Model Training and Evaluation

The implementation uses:

1. **Batch processing**: The `iterate_minibatches` function creates mini-batches for stochastic gradient descent
2. **Training monitoring**: The `print_metrics` function calculates mean squared and mean absolute error
3. **Data handling**: Train-test splitting with sklearn's `train_test_split`

The toxic comment classifier is evaluated using ROC AUC score, while the salary predictor uses mean absolute error (MAE) as the primary metric.

Sources:
- [week02_classification/seminar.ipynb:520-533]()
- [week02_classification/seminar.ipynb:562-576]()

## Model Interpretation

A key feature is the ability to interpret model predictions to understand which words influence the classification/regression outcome:

- The `explain` function computes the effect of each word on predictions by replacing words with "UNK" token
- The `draw_html` function visualizes word importance with a color scale

This allows for understanding which words have the most impact on predictions, providing valuable insights into model behavior.

```
explain(model, sample, col_name='Title') -> [(token, importance), ...]
```

Sources:
- [week02_classification/seminar.ipynb:614-643]()
- [week02_classification/seminar.ipynb:651-673]()

## Advanced Techniques (Homework Extension)

The second homework part encourages experimentation with more advanced techniques:

1. **CNN architecture improvements**:
   - Dropout and Batch Normalization layers
   - Parallel convolutional layers
   - Deeper networks with more parameters

2. **Advanced pooling strategies**:
   - Max and average pooling
   - Softmax-weighted pooling
   - Attentive pooling with learned attention weights

3. **Word representation improvements**:
   - Using pre-trained embeddings
   - Fine-tuning embeddings during training
   - Sharing embedding matrices between title and description

4. **Recurrent architectures**:
   - Bidirectional LSTMs
   - Combined CNN-RNN models

5. **Optimization techniques**:
   - Early stopping based on validation metrics
   - Learning rate scheduling
   - Performance monitoring and model checkpoint saving

Sources:
- [week02_classification/homework_part2.ipynb:40-98]()

## Conclusion

The text classification module provides a comprehensive introduction to both classical and neural approaches to text classification. Through two practical tasks (toxic comment classification and salary prediction), students implement and compare different feature extraction methods and model architectures. The module emphasizes not only model performance but also interpretability, allowing for insights into how models make predictions based on text inputs.

---

# Page: Language Modeling

# Language Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [week03_lm/README.md](week03_lm/README.md)
- [week03_lm/homework_pytorch.ipynb](week03_lm/homework_pytorch.ipynb)
- [week03_lm/homework_tf.ipynb](week03_lm/homework_tf.ipynb)
- [week03_lm/seminar.ipynb](week03_lm/seminar.ipynb)

</details>



## Purpose and Scope

This page documents the language modeling components of the NLP course, focusing on both traditional statistical approaches (N-gram models) and neural network-based approaches. Language modeling is a fundamental NLP task that assigns probabilities to sequences of words or characters, enabling text generation and serving as a building block for more complex NLP systems. This documentation covers implementation details, evaluation methods, and practical applications using the codebase.

For information about sequence-to-sequence models that build upon language modeling concepts, see [Sequence-to-Sequence Models](#2.4).

Sources: [README.md:19-22](), [week03_lm/README.md:3-4]()

## Language Model Fundamentals

A language model estimates the probability distribution over sequences of tokens in a language. For a sequence of tokens $X = (w_1, w_2, ..., w_T)$, a language model computes the joint probability $P(X)$.

Using the chain rule of probability, this joint probability can be factorized as:

$$P(w_1, w_2, ..., w_T) = P(w_1) \cdot P(w_2|w_1) \cdot P(w_3|w_1,w_2) \cdot ... \cdot P(w_T|w_1,...,w_{T-1})$$

This allows us to express the probability of a sequence as the product of conditional probabilities of each token given its preceding tokens.

Sources: [week03_lm/seminar.ipynb:108-114](), [week03_lm/homework_pytorch.ipynb:154-162]()

## N-gram Language Models

N-gram models simplify the language modeling task by making a Markov assumption that each token depends only on the N-1 previous tokens:

$$P(w_t | w_1, ..., w_{t-1}) \approx P(w_t | w_{t-N+1}, ..., w_{t-1})$$

This approximation is called the N-gram language model or N-th order Markov assumption.

### N-gram Model Architecture

The following diagram illustrates the architecture and key components of the N-gram language model implementation:

```mermaid
graph TD
    A["Input Text (lines)"] --> B["Tokenized Text"]
    B --> C["count_ngrams(lines, n)"]
    C --> D["counts dictionary {prefix: Counter(next_tokens)}"]
    D --> E["NGramLanguageModel.__init__(lines, n)"]
    E --> F["model.probs lookup table"]
    F --> G1["model.get_possible_next_tokens(prefix)"]
    F --> G2["model.get_next_token_prob(prefix, token)"]
    G1 --> H1["get_next_token(lm, prefix, temperature)"]
    G2 --> H2["perplexity(lm, lines)"]
    H1 --> I["Text Generation"]
    H2 --> J["Model Evaluation"]
```

Sources: [week03_lm/seminar.ipynb:147-176](), [week03_lm/seminar.ipynb:217-254](), [week03_lm/seminar.ipynb:344-350](), [week03_lm/seminar.ipynb:460-472]()

### Implementation Details

The implementation consists of several key components:

1. **N-gram Counting**: The `count_ngrams` function counts how many times each word occurs after a specific sequence of N-1 previous words:

```python
def count_ngrams(lines, n):
    """
    Count how many times each word occurred after (n - 1) previous words
    :returns: a dictionary { tuple(prefix_tokens): {next_token_1: count_1, next_token_2: count_2}}
    """
    counts = defaultdict(Counter)
    # counts[(word1, word2)][word3] = how many times word3 occurred after (word1, word2)
    ...
```

2. **Probability Estimation**: The `NGramLanguageModel` class computes probabilities from counts:

```python
class NGramLanguageModel:    
    def __init__(self, lines, n):
        """ 
        Train a simple count-based language model: 
        compute probabilities P(w_t | prefix) given ngram counts
        """
        self.n = n
        counts = count_ngrams(lines, self.n)
        # compute probabilities from counts
        self.probs = defaultdict(Counter)
        # probs[(word1, word2)][word3] = P(word3 | word1, word2)
        ...
```

3. **Token Prediction**: Methods for querying the model:

```python
def get_possible_next_tokens(self, prefix):
    """Returns a dictionary {token : probability} for all possible next tokens"""
    ...

def get_next_token_prob(self, prefix, next_token):
    """Returns P(next_token|prefix)"""
    ...
```

Sources: [week03_lm/seminar.ipynb:147-176](), [week03_lm/seminar.ipynb:217-254]()

### Smoothing Techniques

A major challenge with N-gram models is handling unseen N-grams, which would receive zero probability. Smoothing techniques address this:

#### Laplace (Additive) Smoothing

```python
class LaplaceLanguageModel(NGramLanguageModel): 
    def __init__(self, lines, n, delta=1.0):
        self.n = n
        counts = count_ngrams(lines, self.n)
        self.vocab = set(token for token_counts in counts.values() for token in token_counts)
        self.probs = defaultdict(Counter)

        for prefix in counts:
            token_counts = counts[prefix]
            total_count = sum(token_counts.values()) + delta * len(self.vocab)
            self.probs[prefix] = {token: (token_counts[token] + delta) / total_count
                                        for token in token_counts}
```

#### Kneser-Ney Smoothing

A more sophisticated technique that considers how often a word appears as a novel continuation. It is implemented as a separate class `KneserNeyLanguageModel` that inherits from `NGramLanguageModel`.

```mermaid
graph TD
    A["NGramLanguageModel"] --> B["Basic probability estimation from counts"]
    A --> C["LaplaceLanguageModel"]
    A --> D["KneserNeyLanguageModel"]
    C --> E["Add delta to all counts"]
    D --> F["Use continuation probability"]
    B & E & F --> G["Token probability estimation"]
    G --> H["Text generation & evaluation"]
```

Sources: [week03_lm/seminar.ipynb:565-592](), [week03_lm/seminar.ipynb:653-694]()

### Evaluation: Perplexity

Language models are evaluated using perplexity, which measures how well the model predicts a sample:

$$\text{Perplexity}(w_1, ..., w_N) = P(w_1, ..., w_N)^{-\frac{1}{N}}$$

Lower perplexity indicates better prediction accuracy. The implementation is:

```python
def perplexity(lm, lines, min_logprob=np.log(10 ** -50.)):
    """
    :param lines: a list of strings with space-separated tokens
    :param min_logprob: minimum log probability to avoid -infinity
    :returns: corpora-level perplexity - a single scalar number
    """
    ...
```

Sources: [week03_lm/seminar.ipynb:437-450](), [week03_lm/seminar.ipynb:460-472]()

## Neural Language Models

The course also covers neural network-based language models, which can learn more complex patterns than N-gram models.

### Model Architecture Comparison

| Model Type | Implementation | Context Representation | Advantages | Limitations |
|------------|----------------|------------------------|------------|-------------|
| N-gram (Basic) | `NGramLanguageModel` | Fixed window of previous tokens | Simple, efficient | Limited context, sparsity issues |
| N-gram (Laplace) | `LaplaceLanguageModel` | Fixed window with smoothing | Handles unseen n-grams | Uniform distribution for unknowns |
| N-gram (Kneser-Ney) | `KneserNeyLanguageModel` | Fixed window with sophisticated smoothing | Better handling of rare words | More complex implementation |
| Neural (Fixed-Window) | `FixedWindowLanguageModel` | Fixed window with learned embeddings | Dense representations | Limited context length |
| Neural (RNN) | `RNNLanguageModel` | Recurrent hidden state | Unlimited context | Training challenges (vanishing gradients) |

Sources: [week03_lm/homework_pytorch.ipynb:166-169](), [week03_lm/homework_pytorch.ipynb:475-478]()

### Neural Model Implementations

The following diagram shows the architecture and data flow in the neural language model implementations:

```mermaid
graph TD
    A["Input Text (lines)"] --> B["Character-level tokenization"]
    B --> C["token_to_id mapping"]
    C --> D["to_matrix function (converts to tensor)"]
    D --> E["input_ix tensor"]
    E --> F1["FixedWindowLanguageModel"]
    E --> F2["RNNLanguageModel"]
    F1 --> G1["Convolutional layers (fixed context)"]
    F2 --> G2["Recurrent layers (unlimited context)"]
    G1 & G2 --> H["Linear projection layer"]
    H --> I["Logits (pre-softmax outputs)"]
    I --> J["compute_loss function"]
    J --> K["optimizer.step() for training"]
    I --> L["model.get_possible_next_tokens"]
    L --> M["Text generation strategies"]
```

Sources: [week03_lm/homework_pytorch.ipynb:187-222](), [week03_lm/homework_pytorch.ipynb:482-523]()

#### Fixed-Window (Convolutional) Model

This model uses convolutional layers to process a fixed-size window of previous tokens:

```python
class FixedWindowLanguageModel(nn.Module):
    def __init__(self, n_tokens=n_tokens, emb_size=16, hid_size=64):
        """ 
        A fixed window model that looks on at least 5 previous symbols.
        """
        super().__init__()
        # Embedding layer, convolutional layers, etc.
        ...
    
    def __call__(self, input_ix):
        """
        compute language model logits given input tokens
        :param input_ix: batch of sequences with token indices
        :returns: pre-softmax outputs [batch_size, sequence_length, n_tokens]
        """
        ...
```

#### Recurrent Neural Network Model

RNN models maintain a hidden state that can theoretically capture information from an unlimited context:

```python
class RNNLanguageModel(nn.Module):
    def __init__(self, n_tokens=n_tokens, emb_size=16, hid_size=256):
        """ 
        Build a recurrent language model.
        Recommended architecture: embeddings -> LSTM/GRU -> linear layer
        """
        super().__init__()
        # Embedding layer, RNN layers, etc.
        ...
    
    def __call__(self, input_ix):
        """
        compute language model logits given input tokens
        :returns: pre-softmax outputs [batch_size, sequence_length, n_tokens]
        """
        ...
```

Sources: [week03_lm/homework_pytorch.ipynb:187-222](), [week03_lm/homework_pytorch.ipynb:482-523]()

### Training Process

Neural language models are trained to minimize the cross-entropy loss:

```python
def compute_loss(model, input_ix):
    """
    :param model: language model that can compute next token logits
    :param input_ix: int32 matrix of tokens, shape: [batch_size, length]
    :returns: scalar loss function, mean crossentropy over non-eos tokens
    """
    input_ix = torch.as_tensor(input_ix, dtype=torch.int64)
    
    logits = model(input_ix[:, :-1])
    reference_answers = input_ix[:, 1:]
    
    # Compute cross-entropy loss
    ...
```

The training loop involves:
1. Sampling batches from the training data
2. Computing the loss
3. Backpropagation and gradient-based optimization
4. Evaluation on development data

Sources: [week03_lm/homework_pytorch.ipynb:302-326](), [week03_lm/homework_pytorch.ipynb:426-456]()

## Text Generation Strategies

Once a language model is trained, it can generate text by iteratively predicting the next token. Several sampling strategies are implemented:

```mermaid
graph TD
    A["Starting prefix text"] --> B["Language Model"]
    B --> C["Token probability distribution"]
    C --> D1["Basic sampling (get_next_token)"]
    C --> D2["Temperature sampling (temperature parameter)"]
    C --> D3["Top-k sampling"]
    C --> D4["Nucleus sampling (generate_nucleus)"]
    C --> D5["Beam search (generate_beamsearch)"]
    D1 & D2 & D3 & D4 & D5 --> E["Generated token"]
    E --> F["Append to prefix"]
    F --> G{"End condition met?<br>EOS token or max length"}
    G -- "No" --> B
    G -- "Yes" --> H["Final generated text"]
```

### Basic Sampling

```python
def get_next_token(lm, prefix, temperature=1.0):
    """
    return next token after prefix;
    :param temperature: samples proportionally to lm probabilities ^ (1 / temperature)
    """
    token_probs = lm.get_possible_next_tokens(prefix)
    tokens, probs = zip(*token_probs.items())
    # Sample based on probabilities
    ...
```

### Temperature Sampling

Temperature sampling adjusts the probability distribution to control diversity:
- Lower temperature (T < 1): Makes distribution more peaked (less diverse)
- Higher temperature (T > 1): Makes distribution more uniform (more diverse)
- T = 0: Always selects the most likely token (greedy)

### Advanced Sampling Strategies

#### Nucleus (Top-p) Sampling

```python
def generate_nucleus(model, prefix=BOS, nucleus=0.9, max_len=100):
    """
    Generate a sequence with nucleus sampling
    :param nucleus: N from the formulae above, N \in [0, 1]
    :param max_len: generate sequences with at most this many tokens
    """
    while True:
        token_probs = model.get_possible_next_tokens(prefix)
        tokens, probs = zip(*token_probs.items())
        
        # Select tokens from the top-p probability mass
        ...
```

#### Beam Search

```python
def generate_beamsearch(model, prefix=BOS, beam_size=4, length=5):
    """
    Generate a sequence with beam search
    :param beam_size: number of hypotheses to maintain
    :param length: generate sequences with at most this many tokens
    :returns: beam_size most likely candidates
    """
    # Maintain and expand multiple hypotheses
    ...
```

Sources: [week03_lm/seminar.ipynb:344-350](), [week03_lm/homework_pytorch.ipynb:659-697](), [week03_lm/homework_pytorch.ipynb:746-759]()

## Practical Applications

The primary application demonstrated in the course is scientific paper generation using ArXiv data. The implementation involves:

1. Loading and preprocessing ArXiv papers
2. Training either an N-gram or neural language model
3. Generating text using various sampling strategies

Example usage:

```python
# Example of text generation with an N-gram model
prefix = 'artificial'
for i in range(100):
    prefix += ' ' + get_next_token(lm, prefix, temperature=0.5)
    if prefix.endswith(EOS) or len(lm.get_possible_next_tokens(prefix)) == 0:
        break
print(prefix)
```

This can produce coherent-looking scientific text, though the semantic content may not be valid.

Sources: [week03_lm/seminar.ipynb:394-419](), [week03_lm/homework_pytorch.ipynb:468-469]()

## Evaluation Process

The models are evaluated by splitting the dataset into training and test sets, and measuring perplexity on the test set:

```mermaid
graph TD
    A["Dataset (ArXiv papers)"] --> B["train_test_split"]
    B --> C["Training set (train_lines)"]
    B --> D["Test set (test_lines)"]
    C --> E["Train language model"]
    E --> F["Trained model"]
    F --> G["compute_loss/perplexity on test_lines"]
    D --> G
    G --> H["Final perplexity score"]
    H --> I["Lower perplexity = Better model"]
```

Typical results show that:
1. Higher N in N-gram models generally improves performance but risks overfitting
2. Neural models typically outperform N-gram models (lower perplexity)
3. Smoothing techniques significantly improve N-gram model performance

Sources: [week03_lm/seminar.ipynb:517-524](), [week03_lm/homework_pytorch.ipynb:453-456]()

## Summary

The language modeling component of the NLP course provides a comprehensive exploration of both statistical and neural approaches. Students learn to implement N-gram models with various smoothing techniques, as well as neural language models using both fixed-window and recurrent architectures. The course also covers diverse text generation strategies and evaluation methods. This knowledge forms a foundation for more advanced NLP tasks such as machine translation and text generation.

---

# Page: Sequence-to-Sequence Models

# Sequence-to-Sequence Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [week04_seq2seq/README.md](week04_seq2seq/README.md)
- [week04_seq2seq/data.txt](week04_seq2seq/data.txt)
- [week04_seq2seq/practice_and_homework_pytorch.ipynb](week04_seq2seq/practice_and_homework_pytorch.ipynb)
- [week04_seq2seq/utils.py](week04_seq2seq/utils.py)
- [week04_seq2seq/vocab.py](week04_seq2seq/vocab.py)

</details>



## Purpose and Scope

This document covers the implementation and theory of Sequence-to-Sequence (Seq2Seq) models as presented in week 4 of the NLP course. The material focuses on encoder-decoder architectures, attention mechanisms, and their application to machine translation. The implementation demonstrates translating hotel descriptions from Russian to English using neural networks.

This page does not cover language modeling (see [Language Modeling](#2.3)) or transfer learning approaches that build on Seq2Seq architectures (see [Transfer Learning](#3.1)).

## Architectural Overview

Sequence-to-Sequence models convert one sequence (source) into another sequence (target) of potentially different length. The architecture consists of two primary components:

```mermaid
flowchart LR
    subgraph "Encoder"
        E1["Embedding Layer"] --> E2["GRU/RNN Layer"]
        E2 --> E3["Final Hidden State"]
    end
    
    subgraph "Decoder"
        D1["Initial State"] --> D2["GRU/RNN Cell"]
        D3["Embedding Layer"] --> D2
        D2 --> D4["Output Layer"]
        D4 --> D5["Next Token"]
        D5 -->|"Feedback (inference)"| D3
    end
    
    E3 --> D1
```

The encoder processes the input sequence and compresses it into a context vector (the final hidden state). The decoder uses this context to generate the output sequence one token at a time.

Sources: [week04_seq2seq/practice_and_homework_pytorch.ipynb:250-336]()

## Data Preprocessing

Before training, the input data undergoes several preprocessing steps:

### Tokenization and Byte Pair Encoding

To handle large vocabularies effectively, the implementation uses Byte Pair Encoding (BPE), which:

1. Starts with character-level tokenization
2. Iteratively merges the most frequent character pairs
3. Creates a vocabulary with both whole words and subword units

```mermaid
flowchart TD
    A["Raw Text"] --> B["WordPunct Tokenization"]
    B --> C["Byte Pair Encoding (BPE)"]
    C --> D["Tokenized Sequences"]
    D --> E["Vocabulary Building"]
    E --> F["Token-to-Index Mapping"]
```

This approach balances between the efficiency of word-level models and the coverage of character-level models.

Sources: [week04_seq2seq/practice_and_homework_pytorch.ipynb:71-93](), [week04_seq2seq/practice_and_homework_pytorch.ipynb:154-156]()

### Vocabulary Management

The `Vocab` class handles:
- Converting between token strings and indices
- Special tokens (BOS, EOS, UNK)
- Creating fixed-size matrices from variable-length sequences
- Computing masks for padding tokens

```python
# Key functions of the Vocab class
tokenize()     # Convert string to token list with BOS/EOS
to_matrix()    # Convert token lists to numeric matrix
to_lines()     # Convert matrix back to token lists
compute_mask() # Generate mask for valid tokens
```

Sources: [week04_seq2seq/vocab.py:6-76]()

## Basic Encoder-Decoder Model

The `BasicModel` class implements a standard Seq2Seq architecture:

```mermaid
classDiagram
    class BasicModel {
        +inp_voc: Vocab
        +out_voc: Vocab
        +hid_size: int
        +emb_inp: Embedding
        +emb_out: Embedding
        +enc0: GRU
        +dec_start: Linear
        +dec0: GRUCell
        +logits: Linear
        +forward(inp, out)
        +encode(inp)
        +decode_step(prev_state, prev_tokens)
        +decode(initial_state, out_tokens)
        +decode_inference(initial_state, max_len)
        +translate_lines(inp_lines)
    }
```

### Encoder

The encoder:
1. Embeds input tokens into vectors
2. Processes these through a GRU (Gated Recurrent Unit)
3. Produces a final state representing the entire input sequence
4. Transforms this state to initialize the decoder

### Decoder

The decoder:
1. Takes the encoder's final state as its initial state
2. Embeds the current input token
3. Updates its state with the GRU cell
4. Produces logits for predicting the next token

Sources: [week04_seq2seq/practice_and_homework_pytorch.ipynb:250-336]()

## Training and Inference

### Training Loss

The training objective is to maximize the probability of generating the correct output sequence given the input. This is implemented as a cross-entropy loss:

$$ L = {1 \over |D|} \sum_{X, Y \in D} \sum_{y_t \in Y} - \log p(y_t | y_1, \dots, y_{t-1}, X, \theta) $$

Where:
- $|D|$ is the total length of all sequences (excluding padding)
- $X, Y$ are input and output sequences
- $y_t$ is the target token at position $t$

Sources: [week04_seq2seq/practice_and_homework_pytorch.ipynb:410-436]()

### Inference Process

During inference (translation):
1. The input sequence is encoded
2. Decoding starts with the BOS (beginning of sequence) token
3. At each step, the most probable token is generated
4. This token is fed as input for the next step
5. Generation stops when EOS (end of sequence) is produced or max length is reached

```mermaid
sequenceDiagram
    participant Encoder
    participant Decoder
    participant Output
    
    Encoder->>Encoder: Process input sequence
    Encoder->>Decoder: Pass final state
    Decoder->>Decoder: Initialize with BOS token
    loop Until EOS or max length
        Decoder->>Decoder: Update state
        Decoder->>Output: Generate token
        Output->>Decoder: Feed back as next input
    end
```

Sources: [week04_seq2seq/practice_and_homework_pytorch.ipynb:323-336]()

### Evaluation: BLEU Score

Translation quality is evaluated using the BLEU (Bilingual Evaluation Understudy) score, which:
1. Measures n-gram overlap between predicted and reference translations
2. Applies penalties for translations that are too short
3. Returns a score between 0 and 100 (higher is better)

Sources: [week04_seq2seq/practice_and_homework_pytorch.ipynb:482-497]()

## Attention Mechanism

The basic encoder-decoder model struggles with long sequences as it compresses all information into a fixed-size vector. Attention mechanisms address this limitation.

### Attention Layer

The `AttentionLayer` class implements an additive attention mechanism:

```mermaid
flowchart LR
    A["Encoder States <br> [batch, time, enc_size]"] --> C["Attention Scores"]
    B["Decoder State <br> [batch, dec_size]"] --> C
    C --> D["Attention Weights <br> (softmax)"]
    D --> E["Context Vector <br> [batch, enc_size]"]
    A --> |"weighted sum"| E
```

For each decoder step:
1. Compute compatibility scores between decoder state and encoder outputs
2. Convert scores to weights using softmax
3. Create a context vector as a weighted sum of encoder outputs

The mathematical formulation is:
$$ a_t = \text{linear}_{out}(\tanh(\text{linear}_{e}(h^e_t) + \text{linear}_{d}(h_d))) $$
$$ p_t = \frac{e^{a_t}}{\sum_{\tau} e^{a_{\tau}}} $$
$$ \text{attn} = \sum_t p_t \cdot h^e_t $$

Sources: [week04_seq2seq/practice_and_homework_pytorch.ipynb:654-693]()

### Attentive Seq2Seq Model

The `AttentiveModel` extends the basic model by:
1. Storing all encoder outputs, not just the final state
2. Computing attention weights and context at each decoding step
3. Incorporating this context in predictions

```mermaid
flowchart TD
    A["Input Sequence"] --> B["Encoder"]
    B --> C["Encoder States"]
    C --> D["Attention Layer"]
    E["Decoder State"] --> D
    D --> F["Context Vector"]
    F --> G["Decoder Update"]
    E --> G
    G --> H["Next Token"]
    H --> |"Feedback"| E
```

This approach significantly improves translation quality, especially for longer sequences.

Sources: [week04_seq2seq/practice_and_homework_pytorch.ipynb:729-769]()

### Attention Visualization

A key benefit of attention mechanisms is their interpretability. The implementation includes visualization tools to display attention weights:

```mermaid
flowchart LR
    A["Input Tokens (x-axis)"] --> B["Attention Matrix"]
    C["Output Tokens (y-axis)"] --> B
    B --> D["Visualization <br> (intensity = attention weight)"]
```

This visualization reveals which input tokens the model focuses on when generating each output token.

Sources: [week04_seq2seq/practice_and_homework_pytorch.ipynb:836-861]()

## Model Extensions

The implementation suggests several extensions to improve the basic Seq2Seq model:

| Extension | Description | Benefit |
|-----------|-------------|---------|
| Bidirectional Encoder | Process input in both directions | Captures context from both past and future tokens |
| Different Attention Types | Dot-product, multi-head attention | Improved efficiency and representation power |
| Beam Search | Track multiple candidate translations | Better inference by considering alternatives |
| Word Dropout | Randomly mask input tokens during training | Improved generalization |
| Deeper Architectures | Multiple encoder/decoder layers | Higher capacity for complex patterns |

These extensions represent the evolution toward more powerful sequence-to-sequence architectures like the Transformer.

Sources: [week04_seq2seq/practice_and_homework_pytorch.ipynb:907-917]()

## Implementation Details

The implementation consists of several key components:

### Machine Translation Dataset

The dataset contains pairs of Russian and English hotel descriptions:
- Source files: train.bpe.ru (Russian with BPE)
- Target files: train.bpe.en (English with BPE)
- Vocabulary sizes: ~8000 tokens for each language

Sources: [week04_seq2seq/data.txt:1-363](), [week04_seq2seq/practice_and_homework_pytorch.ipynb:87-93]()

### Training Pipeline

The training loop:
1. Randomly samples batches from the training set
2. Computes model predictions and loss
3. Updates model parameters using Adam optimizer
4. Evaluates BLEU score periodically on the development set
5. Tracks metrics like training loss and BLEU score over time

Sources: [week04_seq2seq/practice_and_homework_pytorch.ipynb:534-578]()

## Practical Considerations

### Handling Long Sequences

Sequence-to-sequence models face challenges with long inputs and outputs. Strategies to address this include:
- Attention mechanisms to avoid information bottleneck
- Limiting maximum sequence length during training
- Using BPE to reduce sequence length while maintaining information

### Computational Efficiency

Training sequence-to-sequence models can be computationally expensive. The implementation includes:
- Batch processing for parallel computation
- Teacher forcing to stabilize training
- Gradient clipping to prevent exploding gradients

### Generalization

To improve model generalization, consider:
- Larger and more diverse training data
- Data augmentation techniques
- Regularization methods like dropout
- Using pre-trained embeddings

## Conclusion

Sequence-to-Sequence models provide a powerful framework for machine translation and other sequence transformation tasks. The implementation in this course demonstrates the basic architecture and attention mechanisms, providing a foundation for understanding more advanced models like the Transformer.

---

# Page: Advanced NLP Techniques

# Advanced NLP Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a technical overview of the advanced NLP techniques covered in the second part of the Yandex Data School NLP course (weeks 5-8). These techniques build upon the core fundamentals covered in the [Core NLP Fundamentals](#2) section and represent the current state-of-the-art approaches in natural language processing. The advanced techniques section focuses on transfer learning, large language models, parameter-efficient fine-tuning, and reinforcement learning from human feedback.

## Progression Path and Structure

The Advanced NLP Techniques module follows a logical progression, starting with transfer learning as a foundation and culminating in alignment techniques like RLHF.

```mermaid
flowchart TD
    A["Transfer Learning<br>(week05_transfer)"] --> B["Large Language Models<br>& Prompting<br>(week06_llm)"]
    B --> C["Parameter-Efficient<br>Fine-Tuning<br>(week07_peft)"]
    B --> D["Reinforcement Learning<br>from Human Feedback<br>(week08_rlhf)"]
    
    A --> A1["Pre-trained Language Models"]
    A --> A2["BERT Fine-tuning"]
    
    B --> B1["Scaling Laws"]
    B --> B2["Emergent Abilities"]
    B --> B3["Prompting Techniques"]
    
    C --> C1["Transformer Architecture<br>Evolution"]
    C --> C2["PEFT Algorithms"]
    
    D --> D1["Model Alignment"]
    D --> D2["RLHF Pipeline"]
    D --> D3["ChatGPT Case Study"]
```

Sources: [README.md:29-44]()

## Transfer Learning (Week 5)

Transfer learning in NLP involves pre-training models on large corpora and then adapting them for specific downstream tasks. This approach has become fundamental to modern NLP by allowing models to leverage knowledge gained from massive datasets.

### Key Concepts

- **Contextual Word Representations**: Evolution from static word embeddings (Word2Vec, GloVe) to context-dependent representations (CoVe, ELMo)
- **Model Pre-training**: Self-supervised learning on large unlabeled text corpora
- **Fine-tuning**: Adapting pre-trained models to specific downstream tasks

```mermaid
flowchart LR
    A["Pre-trained Models"] --> B["BERT/GPT Models"]
    B --> C["Fine-tuning Process"]
    C --> D["Downstream Tasks"]
    
    D --> D1["Text Classification"]
    D --> D2["Named Entity Recognition"]
    D --> D3["Question Answering"]
    
    subgraph "week05_transfer Implementation"
        C1["BERT Fine-tuning"]
    end
```

Sources: [README.md:29-31]()

### Pre-trained Model Landscape

The course covers the evolutionary path of transfer learning models:

| Model Type | Examples | Key Innovation |
|------------|----------|----------------|
| Word-in-Context | CoVe, ELMo | Context-dependent word representations |
| Pre-trained Models | GPT, BERT | Replace embeddings with full pre-trained models |
| Adapters | Various adapter methods | Parameter-efficient transfer learning |

### Homework Implementation

The course includes a homework assignment focused on fine-tuning a pre-trained BERT model for specific NLP tasks, enabling students to implement transfer learning techniques directly.

Sources: [README.md:31]()

## Large Language Models and Prompting (Week 6)

Large Language Models (LLMs) represent a paradigm shift in NLP, with models containing billions of parameters trained on vast text corpora. This section explores their capabilities, limitations, and effective use through prompting techniques.

### Scaling Laws and Emergent Abilities

LLMs demonstrate that model performance scales predictably with three key factors:

```mermaid
graph TD
    A["Scaling Factors in LLMs"] --> B["Model Size<br>(Parameters)"]
    A --> C["Dataset Size<br>(Tokens)"]
    A --> D["Compute Resources<br>(FLOPs)"]
    
    E["Emergent Abilities"] --> E1["In-context Learning"]
    E --> E2["Instruction Following"]
    E --> E3["Chain-of-Thought<br>Reasoning"]
    E --> E4["Tool Use"]
    
    subgraph "week06_llm Implementation"
        P1["Prompt Engineering"]
        P2["Chain-of-Thought<br>Reasoning"]
    end
```

Sources: [README.md:34-36]()

### Prompting Techniques

Prompting (also known as "in-context learning") enables directing LLM behavior without updating model weights. The course covers various prompting strategies:

| Technique | Description | Application |
|-----------|-------------|-------------|
| Zero-shot | Direct question or instruction | Simple tasks |
| Few-shot | Providing examples before query | Complex tasks requiring pattern recognition |
| Chain-of-Thought | Reasoning step-by-step | Multi-step reasoning problems |
| Self-consistency | Generating multiple solutions | Problems with ambiguities |

The course includes a homework assignment on manual prompt engineering and chain-of-thought reasoning, allowing students to experiment with these techniques directly.

Sources: [README.md:36]()

## Parameter-Efficient Fine-Tuning (Week 7)

As language models grow in size, fine-tuning all parameters becomes computationally expensive and inefficient. PEFT methods allow adaptation of large models by updating only a small subset of parameters.

### Evolution of Transformer Architecture

The course traces the evolution of transformer architectures from the original Vaswani et al. (2017) paper to modern LLMs.

```mermaid
flowchart LR
    A["Original Transformer<br>(Vaswani et al., 2017)"] --> B["BERT/GPT"]
    B --> C["GPT-2/RoBERTa/T5"]
    C --> D["GPT-3/PaLM/LLaMA"]
    
    subgraph "Architectural Components"
        I1["Layer Normalization"]
        I2["Activation Functions"]
        I3["Attention Mechanisms"]
        I4["Positional Encodings"]
    end
    
    subgraph "week07_peft Implementation"
        P1["PEFT Algorithms"]
        P2["LLM Fine-tuning"]
    end
```

Sources: [README.md:38-40]()

### PEFT Methods

The course covers several PEFT methods for efficient model adaptation:

| Method | Approach | Parameter Efficiency | Implementation |
|--------|----------|---------------------|----------------|
| Adapter Tuning | Add small adapter modules | 1-3% of parameters | week07_peft |
| Prefix Tuning | Prepend trainable prefix vectors | < 1% of parameters | week07_peft |
| LoRA | Low-rank matrix decomposition | < 1% of parameters | week07_peft |
| P-tuning | Add prompt embeddings | < 1% of parameters | week07_peft |

The course includes a homework assignment on fine-tuning a large language model with PEFT algorithms, allowing students to implement these techniques directly.

Sources: [README.md:40]()

## Reinforcement Learning from Human Feedback (Week 8)

RLHF is a technique for aligning language models with human preferences, addressing issues like harmfulness, hallucination, and helpfulness.

### RLHF Pipeline

```mermaid
flowchart LR
    A["Pre-trained LLM"] --> B["Supervised Fine-tuning<br>(SFT)"]
    B --> C["Reward Model<br>Training"]
    C --> D["RL Optimization<br>(PPO)"]
    
    subgraph "Data Sources"
        B1["Human Demonstrations"] --> B
        C1["Human Preference Data"] --> C
    end
    
    subgraph "week08_rlhf Implementation"
        D1["HuggingFace trl Library"]
        D2["Language Model Fine-tuning"]
    end
```

Sources: [README.md:42-44]()

### Case Study: ChatGPT

The course examines ChatGPT as a case study of applying RLHF to create a helpful, harmless, and honest assistant:

1. **Supervised Fine-tuning**: Training on human demonstrations of desired behavior
2. **Reward Modeling**: Learning from human preferences between responses
3. **Policy Optimization**: Using PPO to optimize the model's behavior

The course provides practical experience through a homework assignment where students fine-tune their own language model with RL using the HuggingFace `trl` library.

Sources: [README.md:43-44]()

## Connection to Special Topics

The advanced NLP techniques connect with special topics covered in the course:

```mermaid
graph TD
    A["Advanced NLP Techniques"] --> B["Domain Adaptation<br>(week_extra/domain_adaptation)"]
    A --> C["Efficient Inference<br>(week10_efficiency)"]
    A --> D["Retrieval Augmented Generation<br>(week_extra/retrieval)"]
    
    B --> B1["Domain Adaptation for BERT"]
    B --> B2["Reweighting Techniques"]
    B --> B3["Adversarial Adaptation"]
    
    C --> C1["RTN Quantization"]
    C --> C2["GPTQ 4-bit Methods"]
    C --> C3["Deployment Strategies"]
    
    D --> D1["Token-level Retrieval"]
    D --> D2["RAG Implementation"]
    D --> D3["Tools: langchain, HF Agents"]
```

Sources: [README.md:46-55]()

## Practical Implementation Components

The course provides practical implementation experience through a series of homework assignments, enabling students to apply these advanced techniques:

| Week | Topic | Implementation | Tools |
|------|-------|----------------|-------|
| 5 | Transfer Learning | BERT fine-tuning | HuggingFace Transformers |
| 6 | LLMs & Prompting | Prompt engineering | Manual prompting techniques |
| 7 | PEFT | Adapter/LoRA fine-tuning | PEFT library |
| 8 | RLHF | RL-based fine-tuning | trl library |

Sources: [README.md:31,36,40,44]()

## Learning Progression

The Advanced NLP Techniques section builds on the fundamental concepts covered in [Core NLP Fundamentals](#2) and serves as a bridge to specialized applications in [Special Topics](#4). This organized progression ensures that students develop a comprehensive understanding of modern NLP techniques from basic principles to cutting-edge applications.

---

# Page: Transfer Learning

# Transfer Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details pre-trained language models and transfer learning techniques for NLP tasks, focusing on how knowledge gained from pre-training can be transferred to downstream tasks. It bridges foundational concepts covered in [Sequence-to-Sequence Models](#2.4) and leads into more advanced topics like [Large Language Models and Prompting](#3.2). For domain-specific adaptation techniques, see [Domain Adaptation](#4.1).

Sources: [README.md:29-31]()

## Introduction to Transfer Learning in NLP

Transfer learning represents a paradigm shift in NLP, moving from task-specific models trained from scratch to leveraging knowledge from pre-trained models on large corpora. This approach significantly reduces the amount of task-specific data and computational resources required while improving performance across tasks.

### Position in NLP Development

```mermaid
flowchart LR
    A["Word Embeddings"] --> B["Text Classification"]
    A --> C["Language Modeling"]
    B & C --> D["Seq2Seq with Attention"]
    D --> E["Transfer Learning"]
    E --> F["Large Language Models"]
    E --> G["Parameter-Efficient Fine-Tuning"]
    E -.-> H["Domain Adaptation"]
```

Transfer learning serves as a critical bridge between traditional NLP approaches and modern large language models, enabling more efficient use of data and computational resources.

Sources: [README.md:29-31]()

## Evolution of Transfer Learning in NLP

Transfer learning in NLP has evolved through several key stages, each representing a significant advancement in how knowledge is transferred from pre-training to downstream tasks.

### Stage 1: From Word Embeddings to Words-in-Context

The earliest form of transfer learning in NLP involved static word embeddings:

```mermaid
flowchart TD
    A["Traditional NLP Pipeline"] --> B["Static Word Embeddings"]
    B --> B1["Word2Vec"]
    B --> B2["GloVe"]
    B1 & B2 --> C["Task-specific Architecture"]
    C --> D["Downstream Task"]
    
    subgraph "Limitation"
      E["Cannot capture context-dependent meaning"]
    end
    
    B1 & B2 --- E
```

To address the limitations of static embeddings, contextual word representations were developed:

```mermaid
flowchart TD
    A["Contextual Word Representations"] --> B["CoVe"]
    A --> C["ELMo"]
    
    B --> B1["MT Encoder"]
    B1 --> B2["Context-aware Vectors"]
    
    C --> C1["Bidirectional LSTM LM"]
    C1 --> C2["Context-sensitive Embeddings"]
    
    B2 & C2 --> D["Task-specific Architecture"]
    D --> E["Downstream Task"]
```

Sources: [README.md:29-30]()

### Stage 2: From Replacing Embeddings to Replacing Models

The next major advancement came with models that could be pre-trained on large corpora and then fine-tuned for specific tasks:

```mermaid
flowchart TD
    A["Pre-trained Models"] --> B["GPT"]
    A --> C["BERT"]
    
    B --> B1["Unidirectional Transformer"]
    B1 --> B2["Causal LM Pre-training"]
    
    C --> C1["Bidirectional Transformer"]
    C1 --> C2["MLM + NSP Pre-training"]
    
    B2 & C2 --> D["Fine-tuning"]
    D --> E["Downstream Task"]
```

Instead of just transferring word representations, these approaches transfer entire pre-trained models that can be fine-tuned with relatively small amounts of task-specific data.

Sources: [README.md:30]()

## Pre-trained Model Architectures

Different pre-trained model architectures are suitable for different types of NLP tasks:

```mermaid
flowchart LR
    A["Transfer Learning Models"] --> B["BERT_EncoderOnly"]
    A --> C["GPT_DecoderOnly"]
    A --> D["T5_EncoderDecoder"]
    
    B --> B1["MLM + NSP objectives"]
    C --> C1["Causal LM objective"]
    D --> D1["Span corruption objective"]
    
    subgraph "TaskTypes"
        E["Classification, NER, QA"]
        F["Text Generation, Completion"]
        G["Translation, Summarization"]
    end
    
    B1 --> E
    C1 --> F
    D1 --> G
```

Sources: [README.md:30]()

## Fine-tuning Pre-trained Models

Fine-tuning adapts a pre-trained model to a specific downstream task using task-specific labeled data, which is the primary focus of the homework for this section.

### Fine-tuning Process

```mermaid
flowchart LR
    A["PretrainedModel"] --> B["FineTuningProcess"]
    C["TaskSpecificData"] --> B
    B --> D["TaskSpecificModel"]
    
    subgraph "FineTuningApproaches"
        E["FullFineTuning: Update all parameters"]
        F["FeatureBased: Freeze pre-trained parameters"]
        G["LayerWise: Gradually unfreeze layers"]
    end
    
    B --> E
    B --> F
    B --> G
```

### BERT Fine-tuning Implementation

When fine-tuning BERT for downstream tasks, the process typically involves:

1. Adding a task-specific output layer on top of BERT
2. Initializing the model with pre-trained weights
3. Training on task-specific data, updating all parameters

```mermaid
flowchart TD
    A["BERT_Model"] --> B["BERT_Embeddings"]
    B --> C["BERT_Encoder"]
    C --> D["BERT_Pooler"]
    D --> E["TaskSpecificOutputLayer"]
    
    subgraph "InputProcessing"
        F["Tokenization"]
        G["Special Tokens Addition"]
        H["Token Type IDs"]
    end
    
    F --> B
    G --> B
    H --> B
    
    subgraph "FinetuningStep"
        I["Forward Pass"]
        J["Loss Calculation"]
        K["Backward Pass"]
        L["Parameter Update"]
    end
    
    E --> I
    I --> J
    J --> K
    K --> L
```

### Common Downstream Tasks

Transfer learning models can be fine-tuned for various NLP tasks:

| Task Type | Examples | Output Layer | Loss Function |
|-----------|----------|--------------|---------------|
| Sequence Classification | Sentiment analysis, topic classification | Linear classifier | Cross-entropy |
| Token Classification | Named entity recognition, POS tagging | Token-level classifier | Token-level cross-entropy |
| Question Answering | SQuAD, Natural Questions | Span prediction head | Span start/end prediction loss |
| Regression | Semantic similarity scoring | Linear regressor | Mean squared error |
| Text Generation | Summarization, completion | Language modeling head | Next token prediction loss |

Sources: [README.md:31]()

## Adaptors for Parameter-Efficient Transfer Learning

As pre-trained models grow larger, fine-tuning all parameters becomes inefficient. Adaptors offer a parameter-efficient alternative.

```mermaid
flowchart TD
    A["BERT_Layer"] --> B["LayerNorm"]
    B --> C["MultiHeadAttention"]
    C --> D["LayerNorm"]
    D --> E["FeedForward"]
    E --> F["AdaptorModule"]
    F --> G["NextLayer"]
    
    subgraph "AdaptorArchitecture"
        H["DownProjection"]
        I["Activation"]
        J["UpProjection"]
    end
    
    F --> H
    H --> I
    I --> J
    J --> G
```

Adaptors significantly reduce the number of trainable parameters while maintaining performance comparable to full fine-tuning. For more detailed techniques, see [Parameter-Efficient Fine-Tuning](#3.3).

Sources: [README.md:30]()

## Analysis and Interpretability

Understanding what pre-trained models learn and how they transfer knowledge is crucial for improving their design and application.

### Analysis Techniques

```mermaid
flowchart LR
    A["Analysis Methods"] --> B["ProbingTasks"]
    A --> C["AttentionVisualization"]
    A --> D["RepresentationSimilarity"]
    A --> E["FeatureAttribution"]
    
    B --> B1["Train classifier on frozen representations"]
    C --> C1["Visualize attention weights"]
    D --> D1["Compare representations across layers/models"]
    E --> E1["Identify important input features"]
    
    subgraph "LinguisticProperties"
        F["Lexical (word-level)"]
        G["Syntactic (grammar)"]
        H["Semantic (meaning)"]
    end
    
    B1 --> F & G & H
```

### Knowledge Hierarchy in Pre-trained Models

Research has shown that pre-trained models capture a hierarchy of linguistic information across their layers:

| Layer Level | Information Captured | Example Tasks |
|-------------|----------------------|---------------|
| Lower layers | Lexical, surface features | POS tagging, word identification |
| Middle layers | Syntactic relationships | Parsing, dependency tracking |
| Higher layers | Semantic, task-specific information | Sentiment, entailment, QA |

This hierarchical structure helps explain why these models transfer well across different NLP tasks.

Sources: [README.md:30]()

## Practical Applications

The transfer learning techniques covered in this section are applied in the homework, where students fine-tune a pre-trained BERT model for a specific downstream task.

Key implementation aspects include:
- Data preprocessing for BERT input format
- Adding appropriate classification heads
- Setting learning rates and other hyperparameters
- Implementing evaluation metrics
- Analyzing model performance

Sources: [README.md:31]()

## Conclusion

Transfer learning has revolutionized NLP by enabling more efficient use of data and computational resources. The progression from static word embeddings to contextual representations to full pre-trained models represents a fundamental shift in how NLP systems are built. These techniques form the foundation for modern approaches like large language models, which are covered in [Large Language Models and Prompting](#3.2).

Sources: [README.md:29-31]()

---

# Page: Large Language Models and Prompting

# Large Language Models and Prompting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the concepts, techniques, and applications of Large Language Models (LLMs) and prompting strategies covered in Week 6 of the NLP course. It explores scaling laws, emergent abilities, prompting techniques, and the theoretical underpinnings of why in-context learning works. For related topics, see [Transfer Learning](#3.1) for pre-trained model fundamentals and [Parameter-Efficient Fine-Tuning](#3.3) for adapting LLMs to specific tasks.

Sources: [README.md:34-36]()

## LLM Fundamentals

Large Language Models represent the current state-of-the-art in natural language processing. These models, typically based on the transformer architecture, have been scaled to billions of parameters and trained on massive text corpora. This section covers their key properties and capabilities.

### Scaling Laws and Architecture

LLMs follow predictable scaling laws where performance improvements correlate with increases in three key dimensions:

```mermaid
graph TD
    LLM["LLM Performance"] --> M["Model Size (Parameters)"]
    LLM --> D["Data Size (Tokens)"]
    LLM --> C["Compute Resources"]
    
    M --> P["Power Law Relationships"]
    D --> P
    C --> P
    
    P --> E["Emergent Abilities"]
    
    E --> E1["In-context Learning"]
    E --> E2["Zero-shot Capabilities"]
    E --> E3["Chain-of-thought Reasoning"]
    E --> E4["Instruction Following"]
```

**Scaling Laws in LLMs**

Modern LLMs are primarily transformer-decoder architectures that scale according to predictable power laws. As the number of parameters increases from millions to billions, capabilities improve in ways that cannot be predicted from smaller models alone.

Sources: [README.md:34-35]()

### Emergent Abilities

Emergent abilities are capabilities that appear only when models reach a certain scale:

| Ability | Description | Emergence Point |
|---------|-------------|-----------------|
| In-context learning | Learning from examples in the prompt | ~10B parameters |
| Chain-of-thought | Step-by-step reasoning | ~100B parameters |
| Instruction following | Following natural language directions | Varies by training methodology |
| Tool use | Using external tools or APIs | Requires specific training |

These abilities often appear as discontinuous jumps in performance rather than gradual improvements, suggesting qualitative changes in model behavior beyond certain scale thresholds.

Sources: [README.md:35]()

## Prompting Techniques

Prompting (also called "in-context learning") is the practice of providing context, examples, or instructions to guide an LLM's responses without updating model weights.

```mermaid
flowchart TD
    P["Prompting Techniques"] --> B["Basic Prompting"]
    P --> A["Advanced Prompting"]
    
    B --> B1["Zero-shot"]
    B --> B2["Few-shot"]
    
    A --> A1["Chain-of-thought"]
    A --> A2["Self-consistency"]
    A --> A3["ReAct Framework"]
    A --> A4["Role-based Prompting"]
    
    B1 --> E1["Direct question/instruction"]
    B2 --> E2["Examples + question"]
    
    A1 --> E3["Let's think step by step..."]
    A2 --> E4["Multiple reasoning paths"]
    A3 --> E5["Reasoning + Action cycles"]
    A4 --> E6["You are an expert..."]
```

**Prompting Techniques Hierarchy**

### Basic Prompting Strategies

Zero-shot prompting involves giving an instruction without examples:
```
Translate the following English text to French: "The cat sat on the mat."
```

Few-shot prompting includes examples before the task:
```
English: The dog is big.
French: Le chien est grand.

English: The cat sat on the mat.
French:
```

Sources: [README.md:35-36]()

### Advanced Prompting Techniques

Chain-of-thought prompting encourages step-by-step reasoning:

```
Question: If John has 5 apples and gives 2 to Mary, then buys 3 more, how many apples does John have?

Thinking through this step by step:
1. John starts with 5 apples
2. John gives 2 apples to Mary, so he now has 5 - 2 = 3 apples
3. John buys 3 more apples, so he now has 3 + 3 = 6 apples
Therefore, John has 6 apples.
```

This technique significantly improves performance on reasoning tasks by decomposing complex problems into simpler steps.

Self-consistency improves reliability by generating multiple reasoning paths and taking the most common answer, while role-based prompting assigns the model a specific expert persona to elicit better responses.

Sources: [README.md:36]()

## Understanding Prompt Mechanisms

A central question in LLM research is why and how in-context learning works. Several hypotheses attempt to explain this phenomenon:

```mermaid
graph TD
    ICL["In-context Learning Theories"] --> H1["Hypothesis 1: Gradient Descent Simulation"]
    ICL --> H2["Hypothesis 2: Task Identification"]
    ICL --> H3["Hypothesis 3: Bayesian Inference"]
    ICL --> H4["Hypothesis 4: Working Memory Activation"]
    
    H1 --> E1["Model simulates training updates"]
    H2 --> E2["Examples help identify the task type"]
    H3 --> E3["Model performs Bayesian updates on priors"]
    H4 --> E4["Examples activate relevant parameters"]
```

**Hypotheses for In-context Learning Mechanisms**

Research suggests models may not "understand" prompts in a human sense but instead:
1. Use examples to identify the task type
2. Activate relevant knowledge stored in parameters
3. Simulate something similar to fine-tuning within the forward pass

The course explores whether models truly understand instructions or merely pattern-match to produce desired outputs.

Sources: [README.md:35]()

## Analysis and Interpretability

Understanding the internal mechanisms of LLMs is crucial for improving prompting techniques and model reliability:

```mermaid
flowchart LR
    A["Analysis Methods"] --> B["Attention Pattern Analysis"]
    A --> C["Representation Probing"]
    A --> D["Causal Interventions"]
    
    B --> B1["Visualizing attention flows"]
    C --> C1["Testing for knowledge encoding"]
    D --> D1["Modifying activations"]
    
    B1 --> R["Understanding Model Behavior"]
    C1 --> R
    D1 --> R
    
    R --> I["Improved Prompting"]
    R --> E["Exposure of Limitations"]
```

**LLM Analysis Approaches**

By examining how different prompting techniques affect internal representations, researchers can better understand model capabilities and limitations, leading to more effective prompt engineering strategies.

Sources: [README.md:35]()

## Practical Applications in the Course

The course provides hands-on experience with LLMs and prompting through focused homework assignments:

### Manual Prompt Engineering

Students practice developing effective prompts for various tasks, learning to:
- Craft clear and specific instructions
- Provide helpful examples
- Structure prompts for optimal responses
- Debug and iteratively improve prompts

### Chain-of-Thought Reasoning

Students implement and analyze the effectiveness of chain-of-thought techniques on complex reasoning tasks, comparing performance with standard prompting approaches.

```mermaid
flowchart TD
    HW["Homework Tasks"] --> PE["Manual Prompt Engineering"]
    HW --> CT["Chain-of-Thought Implementation"]
    
    PE --> T1["Task Definition"]
    PE --> T2["Prompt Crafting"]
    PE --> T3["Evaluation"]
    PE --> T4["Iteration"]
    
    CT --> S1["Step-by-Step Problem Decomposition"]
    CT --> S2["Performance Analysis"]
    CT --> S3["Error Analysis"]
    
    T4 --> T2
```

**Homework Structure for LLM Prompting**

The homework helps students develop practical skills in designing effective prompts and understanding how different prompting techniques influence model performance across various tasks.

Sources: [README.md:36]()

## Connection to Other Course Modules

Large Language Models and prompting techniques build upon earlier course modules and provide foundations for more advanced topics:

```mermaid
flowchart TD
    TL["3.1 Transfer Learning"] --> LLM["3.2 LLMs and Prompting"]
    LLM --> PEFT["3.3 Parameter-Efficient Fine-Tuning"]
    LLM --> RLHF["3.4 Reinforcement Learning from Human Feedback"]
    
    LLM --> EI["4.2 Efficient Inference"]
    LLM --> RAG["4.3 Retrieval Augmented Generation"]
    
    TL --> |"Pre-trained models"| LLM
    LLM --> |"Prompting limitations"| PEFT
    LLM --> |"Alignment challenges"| RLHF
    LLM --> |"Deployment constraints"| EI
    LLM --> |"Knowledge limitations"| RAG
```

**LLMs in the Course Progression**

Understanding LLMs and prompting is crucial for:
1. Recognizing when prompting alone is insufficient (leading to fine-tuning)
2. Appreciating the need for alignment techniques like RLHF
3. Addressing practical deployment challenges through efficient inference
4. Overcoming knowledge limitations via retrieval augmentation

Sources: [README.md:29-55]()

## Summary

Large Language Models represent a significant paradigm shift in NLP, enabling powerful applications through prompting techniques without traditional fine-tuning. The course covers both practical applications and theoretical understanding of these models, preparing students to effectively utilize and evaluate LLMs across diverse use cases.

By understanding scaling laws, emergent abilities, and effective prompting strategies, students gain essential skills for working with modern NLP systems while developing critical perspectives on their capabilities and limitations.

Sources: [README.md:34-36]()

---

# Page: Parameter-Efficient Fine-Tuning

# Parameter-Efficient Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [week07_peft/lecture_llm_tricks.odp](week07_peft/lecture_llm_tricks.odp)
- [week07_peft/lecture_llm_tricks.pdf](week07_peft/lecture_llm_tricks.pdf)
- [week_extra/domain_adaptation/README.md](week_extra/domain_adaptation/README.md)
- [week_extra/domain_adaptation/homework.ipynb](week_extra/domain_adaptation/homework.ipynb)
- [week_extra/domain_adaptation/lecture.pdf](week_extra/domain_adaptation/lecture.pdf)

</details>



Parameter-Efficient Fine-Tuning (PEFT) encompasses techniques designed to adapt large language models (LLMs) to specific tasks while updating only a small fraction of the model's parameters. This document explains the theoretical foundations, implementation approaches, and practical applications of PEFT techniques covered in the NLP course, focusing on how to efficiently adapt transformer-based models without the computational and storage requirements of full fine-tuning.

For information about general transfer learning concepts, see [Transfer Learning](#3.1). For information about reinforcement learning approaches to model alignment, see [Reinforcement Learning from Human Feedback](#3.4).

Sources: [README.md:38-40]()

## Why Parameter-Efficient Fine-Tuning?

Traditional fine-tuning of large language models faces three significant challenges:

1. **Computational cost**: Fine-tuning all parameters in models with billions of parameters requires substantial GPU resources
2. **Storage requirements**: Each fine-tuned model creates a complete copy of the original model weights
3. **Catastrophic forgetting**: Updating all parameters can lead to the model losing previously learned general knowledge

PEFT techniques address these challenges by modifying only a small subset of parameters or adding a limited number of new trainable parameters, making adaptation of large models feasible even with modest computational resources.

```mermaid
flowchart TD
    subgraph "Traditional Fine-Tuning"
        A1["Original Model\n(Billions of parameters)"] --> B1["Task-Specific Model\n(Complete copy, all parameters updated)"]
    end
    
    subgraph "Parameter-Efficient Fine-Tuning"
        A2["Original Model\n(Frozen parameters)"] --> B2["Task-Specific Model\n(Original model + small number of\nadditional parameters)"]
    end
    
    style A1 stroke-width:2px
    style B1 stroke-width:2px
    style A2 stroke-width:2px
    style B2 stroke-width:2px
```
Title: Comparison of Traditional Fine-Tuning vs. PEFT

Sources: [README.md:38-40]()

## Common PEFT Techniques

Parameter-efficient fine-tuning encompasses several key methodologies, each with distinct approaches to achieving efficiency:

### Adapter Methods

Adapter methods involve inserting small trainable modules (adapters) between existing layers of a pre-trained model while keeping the original parameters frozen.

```mermaid
flowchart TD
    subgraph "Transformer Layer with Adapter"
        I["Input"] --> A["Attention"]
        A --> N1["Layer Norm"]
        N1 --> ADP1["Adapter Down-projection"]
        ADP1 --> ACT["Activation"]
        ACT --> ADP2["Adapter Up-projection"]
        ADP2 --> ADD["Residual Connection"]
        ADD --> F["Feed Forward"]
        F --> N2["Layer Norm"]
        N2 --> O["Output"]
    end
    
    classDef frozen stroke-dasharray: 5 5
    classDef trainable stroke-width:3px
    class A,N1,F,N2,ADD frozen
    class ADP1,ADP2,ACT trainable
```
Title: Adapter Architecture in Transformer Layer

Sources: [README.md:38-40]()

### Low-Rank Adaptation (LoRA)

LoRA leverages low-rank decomposition to efficiently adapt large weight matrices, significantly reducing the number of trainable parameters.

```mermaid
flowchart TD
    subgraph "LoRA Parameter Update"
        X["Input x"] --> |"W0 (frozen)"| Y0["Original output"]
        X --> |"A"| M["Intermediate\nrepresentation"]
        M --> |"B"| DELTA["Low-rank update\n(r << d)"]
        Y0 --> ADD["+ (Addition)"]
        DELTA --> ADD
        ADD --> Y["Final output y"]
    end
    
    classDef frozen stroke-dasharray: 5 5
    classDef trainable stroke-width:3px
    class X,Y0,Y normal
    class W0 frozen
    class A,B,M,DELTA trainable
```
Title: Low-Rank Adaptation (LoRA) Mechanism

Sources: [README.md:38-40]()

### Prefix Tuning and Prompt Tuning

These methods prepend trainable vectors (or "virtual tokens") to the input or hidden states of a transformer model, steering its behavior without modifying existing parameters.

```mermaid
flowchart LR
    subgraph "Prefix Tuning"
        I["Input Tokens"] --> C["Concatenate"]
        PT["Trainable Prefix\nTokens"] --> C
        C --> TM["Transformer Model\n(Frozen)"]
        TM --> O["Output"]
    end
    
    classDef frozen stroke-dasharray: 5 5
    classDef trainable stroke-width:3px
    class TM frozen
    class PT trainable
    class I,C,O normal
```
Title: Prefix Tuning Architecture

Sources: [README.md:38-40]()

### Parameter-Efficient Transfer Learning Methods Comparison

| Method | Trainable Parameters | Layer Modification | Training Stability | Inference Overhead |
|--------|---------------------|-------------------|-------------------|-------------------|
| **Adapter** | ~1-4% | Add bottleneck modules | High | Moderate |
| **LoRA** | ~0.1-1% | Low-rank matrix updates | Medium | Low |
| **Prefix Tuning** | ~0.1-1% | Prepend virtual tokens | Lower | Low |
| **BitFit** | <0.1% | Update bias terms only | Medium | None |
| **Full Fine-tuning** | 100% | Update all parameters | High | None |

Sources: [README.md:38-40]()

## Implementation Workflow

The process of implementing PEFT involves several key steps, from selecting the appropriate technique to evaluating the fine-tuned model.

```mermaid
flowchart TD
    A["Select PEFT Technique"] --> B["Load Pre-trained Model"]
    B --> C["Add PEFT Modules"]
    C --> D["Freeze Original Parameters"]
    D --> E["Prepare Dataset"]
    E --> F["Train PEFT Parameters"]
    F --> G["Evaluate"]
    G --> H{Performance\nSatisfactory?}
    H -- Yes --> I["Deploy"]
    H -- No --> J["Adjust Hyperparameters"]
    J --> F
```
Title: PEFT Implementation Workflow

Sources: [README.md:38-40]()

## LoRA: Implementation Details

LoRA (Low-Rank Adaptation) has become one of the most popular PEFT techniques due to its simplicity and effectiveness. Here's how LoRA modifies weight matrices in transformer models:

Original weight update: $W = W_0 + \Delta W$

LoRA decomposition: $\Delta W = A \times B$ where:
- $A$ is a matrix of size $d \times r$
- $B$ is a matrix of size $r \times d$
- $r$ is the rank (typically 4-64)
- $d$ is the original dimension (could be thousands)

The update can then be applied as: $h = W_0 x + AB x = W_0 x + A(Bx)$

This reduces trainable parameters from $d \times d$ to just $2 \times d \times r$, where $r \ll d$.

For example, in a model where $d = 4096$ and using $r = 8$:
- Full matrix: 16.8M parameters
- LoRA matrices: 65.5K parameters (0.4% of original)

LoRA is typically applied to attention weight matrices (query, key, value, output) in transformer models.

Sources: [README.md:38-40]()

## PEFT in the NLP Course

The NLP course covers PEFT as part of the advanced techniques section, building on earlier concepts of transfer learning and large language models. The materials explore both theoretical foundations and practical implementations.

```mermaid
flowchart TD
    subgraph "LLM Ecosystem in NLP Course"
        TL["Transfer Learning\n(Week 5)"] --> LLM["Large Language Models\n(Week 6)"]
        LLM --> PEFT["Parameter-Efficient\nFine-Tuning\n(Week 7)"]
        PEFT --> RLHF["Reinforcement Learning\nfrom Human Feedback\n(Week 8)"]
        PEFT -.-> DA["Domain Adaptation\n(Extra Week)"]
        PEFT -.-> EI["Efficient Inference\n(Week 10)"]
    end
    
    classDef current stroke-width:3px
    class PEFT current
```
Title: Position of PEFT in the NLP Course Curriculum

Sources: [README.md:29-44]()

## Practical Applications

PEFT techniques enable several practical applications that would be challenging with full fine-tuning:

1. **Resource-constrained environments**: Fine-tuning large models on consumer hardware
2. **Personalization**: Creating user-specific adaptations of large models
3. **Multi-task adaptation**: Efficiently creating task-specific versions of a base model
4. **Cross-lingual transfer**: Adapting models to new languages with minimal parameters

```mermaid
flowchart LR
    LLM["Base LLM"] --> PEFT1["PEFT\nAdapter 1"]
    LLM --> PEFT2["PEFT\nAdapter 2"]
    LLM --> PEFT3["PEFT\nAdapter 3"]
    LLM --> PEFT4["PEFT\nAdapter 4"]
    
    PEFT1 --> T1["Task: Classification"]
    PEFT2 --> T2["Task: Generation"]
    PEFT3 --> T3["Task: Translation"]
    PEFT4 --> T4["Task: Summarization"]
```
Title: Multiple Task Adaptation with Single Base Model

Sources: [README.md:38-40]()

## Advantages and Limitations

### Advantages

- **Efficiency**: Train models with limited computational resources
- **Storage**: Store only small adapter weights instead of full model copies
- **Composability**: Mix and match adapters for different tasks
- **Preservation**: Maintain general knowledge of the base model

### Limitations

- **Performance gap**: May not reach full fine-tuning performance for all tasks
- **Design choices**: Requires careful selection of which parameters to modify
- **Integration complexity**: Some methods require changes to model architecture
- **Optimization challenges**: Smaller parameter space can make optimization harder

Sources: [README.md:38-40]()

## Conclusion

Parameter-Efficient Fine-Tuning represents a crucial advancement in the practical application of large language models. By dramatically reducing the computational and storage requirements for adaptation, PEFT techniques democratize access to state-of-the-art NLP capabilities. The NLP course materials explore these techniques from both theoretical and practical perspectives, enabling students to efficiently adapt large language models for specific applications.

As models continue to grow in size, PEFT methods will become increasingly important in the NLP practitioner's toolkit, allowing for efficient specialization without the prohibitive costs of full fine-tuning.

Sources: [README.md:38-40]()

---

# Page: Reinforcement Learning from Human Feedback

# Reinforcement Learning from Human Feedback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [week08_rlhf/lecture_chatgpt.odp](week08_rlhf/lecture_chatgpt.odp)
- [week08_rlhf/lecture_chatgpt.pdf](week08_rlhf/lecture_chatgpt.pdf)

</details>



## Purpose and Scope

This document details the Reinforcement Learning from Human Feedback (RLHF) techniques covered in week 8 of the NLP course. RLHF represents an advanced method for aligning language models with human preferences and expectations. This page explains the theoretical foundations of RLHF, its implementation process, practical applications through case studies (InstructGPT and ChatGPT), and describes the homework assignment which involves fine-tuning a language model using reinforcement learning with HuggingFace's `trl` library.

For foundational information on large language models, see [Large Language Models and Prompting](#3.2). For details on parameter-efficient fine-tuning techniques that can be combined with RLHF, see [Parameter-Efficient Fine-Tuning](#3.3).

Sources: [README.md:42-44]()

## RLHF Fundamentals

Reinforcement Learning from Human Feedback is a technique that combines reinforcement learning algorithms with human preference data to align language models with human values and intentions. Unlike traditional supervised learning, which relies on labeled examples, RLHF uses human feedback to create reward signals that guide model optimization.

### Key Components

1. **Base Language Model**: A pre-trained model that serves as the starting point
2. **Reward Model**: A model trained to predict human preferences 
3. **Reinforcement Learning Optimization**: Process that fine-tunes the base model using the reward signals

```mermaid
flowchart TB
    subgraph "RLHF Process"
        A["Pre-trained LLM"] --> B["Supervised Fine-Tuning"]
        B --> C["Reward Model Training"]
        C --> D["RL Optimization"]
        D --> E["Aligned LLM"]
    end

    subgraph "Human Feedback Collection"
        F["Generate Responses"] --> G["Human Evaluators"]
        G --> H["Preference Data"]
        H --> C
    end
```

Sources: [README.md:42-44]()

## RLHF Training Process

The RLHF training process typically consists of three main stages:

### 1. Supervised Fine-Tuning (SFT)

The pre-trained language model is first fine-tuned on a dataset of high-quality examples that demonstrate the desired behavior. This creates an initial model that can generate responses following basic instructions.

### 2. Reward Model Training

Human evaluators rank or compare multiple responses to the same prompt. These preferences are used to train a reward model that can score how well a response aligns with human preferences.

### 3. Reinforcement Learning Optimization

The SFT model is further optimized using reinforcement learning algorithms (typically Proximal Policy Optimization - PPO) with the reward model providing feedback signals.

```mermaid
sequenceDiagram
    participant PM as "Prompt"
    participant LM as "Language Model"
    participant RM as "Reward Model"
    participant RL as "RL Optimizer (PPO)"
    
    PM->>LM: Input prompt
    LM->>RM: Generate response
    RM->>RL: Compute reward
    RL->>LM: Update model parameters
    
    Note over LM,RL: Iteration continues until convergence
```

Sources: [README.md:42-44]()

## Case Studies: InstructGPT and ChatGPT

The lecture covers two notable implementations of RLHF in commercial models:

### InstructGPT

InstructGPT represents the first major commercial application of RLHF, developed by OpenAI to make language models better at following instructions. The key technical aspects include:

1. Initial fine-tuning on instruction datasets
2. Human feedback collection through comparative evaluations
3. Iterative refinement through RL training

### ChatGPT

ChatGPT extends the InstructGPT approach with:

1. Additional focus on conversational contexts
2. More sophisticated reward modeling that accounts for dialogue history
3. Enhanced safety training and moderation techniques

```mermaid
graph TD
    A["GPT-3"] --> B["InstructGPT"]
    B --> C["ChatGPT"]
    
    subgraph "Evolution of Alignment"
        D["Basic Instruction Following"] --> E["Conversational Alignment"]
        E --> F["Safety and Helpfulness Optimization"]
    end
    
    B --- D
    C --- F
```

Sources: [README.md:42-44]()

## RLHF Implementation with HuggingFace trl

The course homework involves implementing RLHF using HuggingFace's `trl` (Transformer Reinforcement Learning) library, which simplifies the process of training models with reinforcement learning.

### Key Components of trl

1. **PPOTrainer**: Implements the Proximal Policy Optimization algorithm for RL training
2. **RewardTrainer**: Facilitates training of reward models based on human preference data
3. **SFTTrainer**: Handles supervised fine-tuning before the RL phase

### Implementation Workflow

```mermaid
flowchart LR
    A["Pre-trained LLM\n(e.g., LLaMA, GPT-2)"] --> B["SFTTrainer"]
    B --> C["Fine-tuned Model"]
    
    D["Comparison Dataset"] --> E["RewardTrainer"]
    E --> F["Reward Model"]
    
    C --> G["PPOTrainer"]
    F --> G
    G --> H["RLHF-optimized Model"]
    
    I["Text Generation\nPipeline"] --> J["Evaluation"]
    H --> I
```

### Training Configuration Example

The typical workflow for implementing RLHF with trl includes:

1. Loading a pre-trained model and tokenizer
2. Creating a reward model (or using an existing one)
3. Setting up the PPOTrainer with appropriate configurations
4. Running the training loop with prompt generation and reward computation
5. Evaluating the resulting model on test prompts

Sources: [README.md:44]()

## Technical Challenges and Solutions

### Common Challenges in RLHF

| Challenge | Description | Solution Approach |
|-----------|-------------|-------------------|
| Reward Hacking | Models learn to exploit reward functions rather than genuinely improve | Use KL divergence penalties to prevent deviation from the original model |
| Reward Model Quality | The reward model might contain biases or fail to capture nuances | Regularly update the reward model with diverse feedback data |
| Computational Cost | RLHF training is resource-intensive | Use parameter-efficient fine-tuning methods in conjunction with RLHF |
| Response Diversity | Models may converge to "safe" but bland responses | Add diversity bonuses to the reward function |

### RLHF Alignment with Human Values

Effective RLHF implementation requires careful consideration of:

1. **Value Pluralism**: Different humans may have different preferences
2. **Contextual Appropriateness**: The same behavior may be appropriate in some contexts but not others
3. **Safety Considerations**: Avoiding harmful, unethical, or misleading outputs

Sources: [README.md:42-44]()

## Evaluation Metrics

Evaluating RLHF-trained models typically involves:

1. **Human Preference Testing**: Having humans compare model outputs before and after RLHF
2. **Instruction Following Accuracy**: Measuring how closely outputs match the given instructions
3. **Safety Benchmarks**: Testing against datasets designed to probe for harmful outputs
4. **Helpfulness Metrics**: Assessing the practical utility of responses across diverse tasks

```mermaid
graph TD
    subgraph "RLHF Evaluation Framework"
        A["Model Output"] --> B["Human Evaluation"]
        A --> C["Automated Metrics"]
        
        B --> D["Preference Rating"]
        B --> E["Safety Assessment"]
        
        C --> F["Instruction Following Score"]
        C --> G["Diversity Metrics"]
        
        D & E & F & G --> H["Overall Alignment Score"]
    end
```

Sources: [README.md:42-44]()

## Integration with Other NLP Techniques

RLHF complements other advanced NLP techniques covered in the course:

1. **Transfer Learning**: RLHF typically starts with a pre-trained model (see [Transfer Learning](#3.1))
2. **Parameter-Efficient Fine-Tuning**: PEFT methods can reduce computational costs of RLHF (see [PEFT](#3.3))
3. **Prompt Engineering**: Well-designed prompts can enhance RLHF performance (see [LLMs and Prompting](#3.2))

This integration creates a comprehensive approach to developing language models that are not only powerful but also aligned with human values and intentions.

Sources: [README.md:42-44]()

---

# Page: Special Topics

# Special Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the supplementary topics that extend the core NLP curriculum. The Special Topics section covers advanced techniques and methodologies that build upon the foundational concepts and address specialized aspects of NLP systems. These topics are designed to provide practical applications and optimizations for real-world NLP scenarios.

The Special Topics include Domain Adaptation, Efficient Inference, and Retrieval Augmented Generation. These areas represent cutting-edge developments in NLP that address specific challenges encountered when deploying language models in production environments.

For core NLP fundamentals, see [Core NLP Fundamentals](#2). For advanced techniques like transfer learning and large language models, see [Advanced NLP Techniques](#3).

Sources: [README.md:46-55]()

## Domain Adaptation

Domain Adaptation addresses the challenge of adapting NLP models trained on one domain to perform effectively on data from a different domain. This is particularly important in real-world applications where training data often comes from domains different from the target application domain.

### Key Domain Adaptation Methods

```mermaid
flowchart TD
    subgraph "Domain_Adaptation_Methods"
        A["domainAdaptation"] --> B["reweighting"]
        A --> C["proxyLabels"]
        A --> D["adversarialDA"]
    end
    
    subgraph "Applications"
        E["namedEntityRecognition"]
        F["textClassification"]
    end
    
    B & C & D --> E
    B & C & D --> F
    
    subgraph "Implementation"
        G["BERT_finetuning"]
        H["domainClassifier"]
    end
    
    D --> H
    A --> G
```

The course covers three primary methods for domain adaptation:

1. **Reweighting**: Adjusts the importance of training samples based on their similarity to the target domain
2. **Proxy Labels**: Generates pseudo-labels for unlabeled target domain data to supplement training
3. **Adversarial Domain Adaptation**: Trains the model to be domain-invariant by including an adversarial domain classifier

The domain adaptation techniques are applied primarily to Named Entity Recognition tasks, demonstrating how models can maintain performance when applied to texts from different domains (e.g., news articles vs. scientific papers).

The implementation involves fine-tuning BERT models with domain adaptation strategies, allowing for better transfer of knowledge between domains.

Sources: [README.md:46-48]()

## Efficient Inference

Efficient Inference techniques address the computational challenges of deploying large language models in resource-constrained environments. As language models grow in size, these optimization methods become critical for practical applications.

### Quantization Methods

```mermaid
flowchart TD
    subgraph "quantizationMethods"
        A["modelQuantization"] --> B["roundToNearest"]
        A --> C["GPTQ"]
        A --> D["QUIK"]
    end
    
    subgraph "bitRepresentation"
        E["4bit"]
        F["8bit"]
    end
    
    B & C & D --> E
    B & C & D --> F
    
    subgraph "benefits"
        G["memorySavings"]
        H["speedImprovement"]
    end
    
    E & F --> G
    E & F --> H
    
    subgraph "implementation"
        I["RTN_GPTQ_implementation"]
        J["LLM_7B_models"]
    end
    
    A --> I
    I --> J
```

The quantization methods covered in the course include:

1. **Round-To-Nearest (RTN)**: A simple quantization technique that rounds floating-point values to the nearest representable value in the quantized space
2. **GPTQ**: A more sophisticated quantization approach designed specifically for transformer-based language models
3. **QUIK**: An advanced quantization technique that further optimizes model weights

These techniques allow for representing model weights and activations using 4-bit or 8-bit precision instead of the standard 32-bit floating-point format, resulting in significant memory savings and inference speed improvements.

### Other Optimization Techniques

Beyond quantization, the course covers additional optimization approaches:

- **Sparsification**: Reducing the number of non-zero parameters in the model
- **ACT (Adaptive Computation Time)**: Dynamically adjusting the amount of computation based on input complexity
- **Deployment Strategies**: Including containerization for easier deployment
- **Speculative Decoding**: A technique to accelerate generation by predicting multiple tokens in parallel

The practical component involves implementing RTN and GPTQ quantization methods for 4-bit compression of Large Language Models, enabling 7B parameter models to run efficiently on consumer-grade GPUs.

Sources: [README.md:50-52]()

## Retrieval Augmented Generation

Retrieval Augmented Generation (RAG) combines the generative capabilities of language models with the ability to retrieve and incorporate external knowledge, enhancing response accuracy and factuality.

### RAG Architecture and Components

```mermaid
flowchart LR
    subgraph "RAG_System"
        A["retrievalAugmentedGeneration"] --> B["documentRetrieval"]
        A --> C["languageModel"]
        B --> D["relevanceScoring"]
        D --> E["contextIntegration"]
        E --> C
    end
    
    subgraph "retrievalMethods"
        F["tokenLevelRetrieval"]
        G["KNNLM"]
        H["denseRetrieval"]
    end
    
    B --> F & G & H
    
    subgraph "tools"
        I["langchain"]
        J["HF_Agents"]
    end
    
    A --> I & J
    
    subgraph "models"
        K["RETRO"]
    end
    
    A --> K
```

The key components of Retrieval Augmented Generation systems include:

1. **Token-level Retrieval**: Retrieving relevant information at the token level during text generation
2. **KNNLM**: K-nearest neighbors language models that integrate retrieval directly into the language modeling process
3. **Dense Retrieval**: Using dense vector representations to retrieve relevant documents or passages
4. **RETRO**: A retrieval-enhanced transformer model architecture

The course explores how these approaches can be implemented using tools like:
- **Langchain**: A framework for developing applications with LLMs through composability
- **Hugging Face Agents**: Tools for creating task-driven autonomous agents powered by LLMs

RAG techniques significantly improve language models' ability to access and incorporate factual information, reducing hallucinations and improving response quality for knowledge-intensive tasks like question answering.

Sources: [README.md:54-55]()

## Integration with Core Curriculum

The Special Topics build upon and extend the core NLP curriculum, particularly connecting to advanced techniques covered in the later weeks of the course.

```mermaid
flowchart TD
    subgraph "Core_Fundamentals"
        A["wordEmbeddings"]
        B["textClassification"]
        C["languageModeling"]
        D["seq2seqAttention"]
    end
    
    subgraph "Advanced_Techniques"
        E["transferLearning"]
        F["LLMsPrompting"]
        G["PEFT"]
        H["RLHF"]
    end
    
    subgraph "Special_Topics"
        I["domainAdaptation"]
        J["efficientInference"]
        K["retrievalAugmentedGeneration"]
    end
    
    A --> B --> C --> D --> E --> F --> G --> H
    
    E --> I
    F --> J
    F --> K
    
    I --> G
    J --> F
    K --> F
```

The diagram illustrates how the Special Topics connect to and extend the core curriculum:

- **Domain Adaptation** builds upon Transfer Learning techniques, applying them to domain-specific challenges
- **Efficient Inference** addresses practical deployment concerns for Large Language Models
- **Retrieval Augmented Generation** enhances LLM capabilities with external knowledge retrieval

These topics represent practical applications and optimizations of the theoretical concepts covered in the main course track, preparing students for real-world NLP system implementation.

Sources: [README.md:29-55]()

## Practical Implementation and Resources

Each Special Topic includes practical components that allow students to implement and experiment with the techniques covered:

| Topic | Practical Component | Location | Key Techniques |
|-------|---------------------|----------|----------------|
| Domain Adaptation | Optional homework: implement domain adaptation when fine-tuning BERT models | ./week_extra/domain_adaptation | Reweighting, Proxy Labels, Adversarial Domain Adaptation |
| Efficient Inference | Practice: implement RTN and GPTQ for 4-bit LLM quantization | ./week10_efficiency | Quantization, Sparsification, Adaptive Computation Time |
| Retrieval Augmented Generation | Guest lecture materials on integrating retrieval with LMs | ./week_extra/retrieval | KNNLM, RAG, RETRO, Langchain, HF Agents |

These practical exercises provide hands-on experience with implementing cutting-edge NLP techniques, bridging the gap between theoretical understanding and practical application.

Sources: [README.md:46-55]()

---

# Page: Domain Adaptation

# Domain Adaptation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [week07_peft/lecture_llm_tricks.odp](week07_peft/lecture_llm_tricks.odp)
- [week07_peft/lecture_llm_tricks.pdf](week07_peft/lecture_llm_tricks.pdf)
- [week_extra/domain_adaptation/README.md](week_extra/domain_adaptation/README.md)
- [week_extra/domain_adaptation/homework.ipynb](week_extra/domain_adaptation/homework.ipynb)
- [week_extra/domain_adaptation/lecture.pdf](week_extra/domain_adaptation/lecture.pdf)

</details>



## Purpose and Scope

This document covers Domain Adaptation in Natural Language Processing as presented in the course materials. Domain adaptation addresses the challenge of adapting models trained on one domain (source) to perform well on a different but related domain (target) where labeled data may be limited or unavailable. This is a critical technique in practical NLP applications where training data often comes from different distributions than the data encountered during deployment.

For information about general transfer learning approaches in NLP, see [Transfer Learning](#3.1).

## What is Domain Adaptation?

Domain adaptation is a specific case of transfer learning focused on mitigating the performance degradation caused by domain shift - the difference in data distributions between source and target domains. In NLP, domains might represent different text genres (news vs. blogs), subject areas (medical vs. general text), writing styles (formal vs. informal), or time periods.

```mermaid
flowchart LR
    A["Source Domain"] --> B["Labeled Data"]
    C["Target Domain"] --> D["Limited/No Labels"]
    
    B --> E["NLP Model"]
    
    F["Domain Adaptation Methods"] --> G["Adapted Model"]
    
    E --> F
    D --> F
    
    G --> H["Improved Performance on Target Domain"]
```

Sources: week_extra/domain_adaptation/README.md

## Why Domain Adaptation?

Domain adaptation addresses several critical challenges in NLP:

| Challenge | Description | Example |
|-----------|-------------|---------|
| Domain Shift | Different word distributions between domains | Medical terms rare in general text |
| Limited Target Data | Insufficient labeled data in target domain | Few annotated social media posts |
| Cost Reduction | Avoid expensive annotation in new domains | Reuse news NER for social media |
| Model Generalization | Improve model robustness across domains | Single model for multiple text types |

## Domain Adaptation Methods

The course covers three main approaches to domain adaptation:

### 1. Instance Weighting and Data Selection

Instance weighting assigns different importance to source domain examples based on their relevance to the target domain. Data selection involves choosing a subset of source domain examples that are most similar to the target domain.

```mermaid
flowchart TD
    A["Source Domain Data"] --> B["Relevance Scoring"]
    B --> C["Weight Assignment/Selection"]
    C --> D["Weighted Training"]
    D --> E["Adapted Model"]
    
    F["Learning Algorithm"] --> D
    G["Target Domain Data Sample"] --> B
```

Sources: week_extra/domain_adaptation/README.md (lines 44-48)

### 2. Proxy Label Methods

Proxy label methods generate pseudo-labels for unlabeled target domain data, which are then used for training. This includes techniques like self-training, tri-training, and asymmetric tri-training.

```mermaid
flowchart TD
    A["Source-trained Model"] --> B["Predict on Target Data"]
    B --> C["Generate High-confidence Pseudo-labels"]
    C --> D["Retrain with Source + Pseudo-labeled Target"]
    D --> E["Adapted Model"]
    
    F["Unlabeled Target Data"] --> B
    G["Source Labeled Data"] --> D
```

Sources: week_extra/domain_adaptation/README.md (lines 50-52)

### 3. Adversarial Domain Adaptation

Adversarial methods use a domain discriminator to help learn domain-invariant features. By using techniques like gradient reversal, the feature extractor is trained to produce representations that are effective for the main task but don't reveal domain information.

```mermaid
flowchart LR
    A["Feature Extractor"] --> B["Task Classifier"]
    A --> C["Domain Discriminator"]
    
    D["Source Data"] --> A
    E["Target Data"] --> A
    
    F["Task Loss"] --> B
    G["Domain Loss"] --> C
    
    H["Gradient Reversal Layer"] --> C
```

Sources: week_extra/domain_adaptation/README.md (lines 61-65)

## Implementation: Domain Adaptation for BERT

The course includes an optional homework assignment that implements domain adaptation techniques when fine-tuning BERT models. This practical implementation demonstrates how to apply domain adaptation to modern transformer-based models.

```mermaid
flowchart TD
    A["homework.ipynb"] --> B["BERT Encoder"]
    A --> C["Task-Specific Head"]
    A --> D["Domain Adaptation Component"]
    
    E["Source Domain"] --> F["Labeled Data"]
    G["Target Domain"] --> H["Unlabeled/Limited Data"]
    
    F --> B
    H --> B
    
    B --> I["Shared Feature Space"]
    I --> C
    I --> D
    
    J["Task Loss"] --> C
    K["Adaptation Loss"] --> D
    
    L["Fine-tuned BERT with Domain Adaptation"] --> M["Evaluation on Target Domain"]
```

Sources: week_extra/domain_adaptation/README.md (line 13), README.md (line 48)

## Applications in NLP

Domain adaptation has been successfully applied to various NLP tasks:

### Named Entity Recognition (NER)

The course specifically highlights NER as an application for domain adaptation. NER models trained on news corpora often perform poorly on social media, biomedical texts, or other specialized domains.

```mermaid
flowchart LR
    A["Named Entity Recognition"] --> B["Source Domain: News"]
    A --> C["Target Domains"]
    
    C --> D["Social Media"]
    C --> E["Biomedical Text"]
    C --> F["Legal Documents"]
    
    G["Domain Adaptation Methods"] --> H["Domain-Adapted NER Model"]
    
    B --> G
    C --> G
```

### Other NLP Applications

Domain adaptation is also widely used in:

| Task | Common Adaptation Scenarios |
|------|----------------------------|
| Sentiment Analysis | Reviews → News, Product categories |
| Machine Translation | General → Technical/Legal/Medical |
| Text Classification | News → Social media, Academic → Web content |
| Part-of-speech Tagging | Formal → Informal language |

Sources: week_extra/domain_adaptation/README.md, README.md (line 47)

## Theoretical Foundations

The course materials cover important theoretical aspects of domain adaptation:

### Learning Bounds

Understanding the theoretical limits and guarantees for domain adaptation performance.

### Analysis of Representations

Examining how representations can be made invariant across domains.

### In-domain vs Out-of-domain Generalization

Analyzing the differences between models that work well in-domain versus those that generalize across domains.

Sources: week_extra/domain_adaptation/README.md (lines 27-34)

## Integration with Course Structure

```mermaid
flowchart TD
    A["NLP Course"] --> B["Core Modules"]
    A --> C["Special Topics"]
    
    B --> B1["week01_embeddings"]
    B --> B2["week02_classification"]
    B --> B3["week03_lm"]
    B --> B4["week04_seq2seq"]
    B --> B5["week05_transfer"]
    B --> B6["week06_llm"]
    B --> B7["week07_peft"]
    B --> B8["week08_rlhf"]
    
    C --> C1["week_extra/domain_adaptation"]
    C --> C2["week10_efficiency"]
    C --> C3["week_extra/retrieval"]
    
    B5 -.-> C1["Builds on transfer learning concepts"]
    
    C1 --> D1["lecture.pdf: Theory and Methods"]
    C1 --> D2["homework.ipynb: BERT Adaptation"]
    C1 --> D3["README.md: Resources and Papers"]
```

Sources: README.md (lines 45-48)

## Data-centric vs. Model-centric Methods

The course materials distinguish between two broad categories of domain adaptation approaches:

```mermaid
flowchart TD
    A["Domain Adaptation Approaches"] --> B["Data-centric Methods"]
    A --> C["Model-centric Methods"]
    
    B --> B1["Instance Weighting/Selection"]
    B --> B2["Proxy-label Methods"]
    B --> B3["Unsupervised Pre-training"]
    B --> B4["Back-translation"]
    
    C --> C1["Adversarial Methods"]
    C --> C2["Feature Alignment"]
    C --> C3["Structural Correspondence Learning"]
    C --> C4["Knowledge Distillation"]
    C --> C5["Batch Normalization Adaptation"]
```

| Data-centric Methods | Description |
|---------------------|-------------|
| Instance Weighting | Adjust importance of training examples based on relevance |
| Proxy-label Methods | Generate pseudo-labels for unlabeled target data |
| Unsupervised Pre-training | Continue pre-training language models on target domain text |
| Back-translation | Augment data using translation to intermediate language and back |

| Model-centric Methods | Description |
|---------------------|-------------|
| Adversarial Methods | Use domain discriminator to learn domain-invariant features |
| Feature Alignment | Explicitly align feature distributions between domains |
| Structural Correspondence Learning | Identify pivot features that behave similarly across domains |
| Knowledge Distillation | Transfer knowledge from source model to target model |
| Batch Normalization Adaptation | Adapt batch normalization statistics to target domain |

Sources: week_extra/domain_adaptation/README.md (lines 37-78)

## Resources and Further Reading

The course provides an extensive collection of papers and resources for further exploration:

### Survey Papers
- "Neural Unsupervised Domain Adaptation in NLP—A Survey" (Ramponi & Plank, 2021)

### Theoretical Foundations
- "Learning Bounds for Domain Adaptation" (Blitzer et al., 2007)
- "A theory of learning from different domains" (Ben-David, Blitzer, 2010)

### Key Method Papers
- "Don't Stop Pretraining: Adapt Language Models to Domains and Tasks" (Gururangan et al., 2020)
- "Unsupervised Domain Adaptation by Backpropagation" (Ganin & Lempitsky, 2014)
- "Strong Baselines for Neural Semi-supervised Learning under Domain Shift" (Ruder & Plank, 2018)

The complete list of resources is available in the course materials.

Sources: week_extra/domain_adaptation/README.md (lines 23-78)

## Videos and Additional Materials

The course provides several video resources for deeper understanding:

- "Tutorial on Domain Adaptation" by Hal Daumé III
- "Domain Adaptation with Structural Correspondence Learning" by John Blitzer
- "Learning with Scarce and Biased Data in Natural Language Processing" by Barbara Plank

Sources: week_extra/domain_adaptation/README.md (lines 15-19)

---

# Page: Efficient Inference

# Efficient Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [week10_efficiency/benchmark.ipynb](week10_efficiency/benchmark.ipynb)
- [week10_efficiency/gptq_block_error_reference.pt](week10_efficiency/gptq_block_error_reference.pt)
- [week10_efficiency/gptq_block_weight_reference.pt](week10_efficiency/gptq_block_weight_reference.pt)
- [week10_efficiency/gptq_weight_reference.pt](week10_efficiency/gptq_weight_reference.pt)
- [week10_efficiency/hw_quantization.ipynb](week10_efficiency/hw_quantization.ipynb)
- [week10_efficiency/hw_speculative.ipynb](week10_efficiency/hw_speculative.ipynb)
- [week10_efficiency/kernel.cpp](week10_efficiency/kernel.cpp)
- [week10_efficiency/kernel.cu](week10_efficiency/kernel.cu)
- [week10_efficiency/lecture_efficiency.odp](week10_efficiency/lecture_efficiency.odp)
- [week10_efficiency/lecture_efficiency.pdf](week10_efficiency/lecture_efficiency.pdf)
- [week10_efficiency/utils.py](week10_efficiency/utils.py)

</details>



This page documents techniques for optimizing the inference speed and memory requirements of large language models (LLMs) and other neural networks. The focus is primarily on post-training optimization methods that allow models to run efficiently on consumer hardware without significant loss in performance quality.

For information about large language models themselves, see [Large Language Models and Prompting](#3.2).

## Introduction to Efficient Inference

Large language models (LLMs) like LLaMA-7B contain billions of parameters that require substantial computational resources for deployment. Without optimization, these models demand significant GPU memory and computational power, making them impractical for many real-world applications, especially on consumer hardware.

Efficient inference techniques address these challenges by reducing model size and accelerating computation while maintaining model quality. The primary goal is to make advanced NLP models accessible on hardware with limited resources.

```mermaid
flowchart TD
    A["Efficient Inference Challenges"] --> B["Memory Constraints"]
    A --> C["Computational Speed"]
    A --> D["Deployment Requirements"]
    
    B --> E["Model Quantization"]
    C --> F["Optimized Matrix Operations"]
    C --> G["Speculative Decoding"]
    D --> H["Docker Containerization"]
    
    E --> I["4-bit/8-bit Representation"]
    I --> J["Memory Savings"]
    F --> K["Speed Improvement"]
    G --> K
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
```

**Diagram: Efficient Inference Challenges and Solutions**

Sources:
- [week10_efficiency/benchmark.ipynb:115-124](). Memory measurement function.
- [week10_efficiency/benchmark.ipynb:162-164](). Model size calculations.
- [README.md:50-52](). Course module description.

## Quantization Methods

Quantization is the process of converting model weights from higher precision (e.g., 32-bit or 16-bit floating-point) to lower precision (e.g., 8-bit or 4-bit integers). This significantly reduces memory requirements and often improves computational efficiency.

### Memory Footprint Reduction

The impact of quantization on model memory footprint is substantial. For example, a LLaMA-7B model that requires about 14GB in FP16 format can be reduced to approximately 7GB in INT8 and 3.5GB in INT4 representation.

| Precision | Size (GB) | Memory Reduction |
|-----------|-----------|------------------|
| FP16      | ~14       | Baseline         |
| INT8      | ~7        | ~50%             |
| INT4      | ~3.5      | ~75%             |

Sources:
- [week10_efficiency/benchmark.ipynb:136-165](). Model footprint calculation.
- [week10_efficiency/benchmark.ipynb:191-202](). Memory footprint visualization.

### Quantization Techniques

```mermaid
flowchart LR
    A["Quantization Methods"] --> B["Round-To-Nearest (RTN)"]
    A --> C["GPTQ"]
    A --> D["QUIK"]
    
    B --> E["Basic Scalar Quantization"]
    C --> F["Gradient-Based Quantization"]
    D --> G["Quantization with Inversion Key"]
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
```

**Diagram: Quantization Methods Overview**

Sources:
- [week10_efficiency/hw_quantization.ipynb:9-16](). Introduction to quantization approaches.
- [README.md:51-52](). Mentions of RTN and GPTQ techniques.

#### Round-To-Nearest (RTN)

RTN is a straightforward quantization method that maps floating-point values to the nearest representable value in the target quantization range.

The process involves:
1. Determining the scale and zero-point parameters to map the original values to the quantization range
2. Applying the quantization function to convert values
3. Dequantizing during inference to recover approximated original values

```mermaid
sequenceDiagram
    participant Original as "Original Weights"
    participant Scale as "Scale Calculation"
    participant Quant as "Quantization"
    participant Storage as "Quantized Storage"
    participant Dequant as "Dequantization"
    participant Inference as "Inference"
    
    Original->>Scale: Calculate scale and zero-point
    Scale->>Quant: Apply quantization formula
    Quant->>Storage: Store in reduced precision
    Storage->>Dequant: Load and dequantize on demand
    Dequant->>Inference: Use for model computations
```

**Diagram: RTN Quantization Flow**

Sources:
- [week10_efficiency/hw_quantization.ipynb:114-167](). RTN implementation.
- [week10_efficiency/hw_quantization.ipynb:195-237](). Quantization and dequantization functions.

#### GPTQ (GPT Quantization)

GPTQ is an advanced quantization technique specifically designed for large language models. Unlike simple RTN, GPTQ applies a layer-by-layer quantization procedure that minimizes the error introduced by quantization.

Key aspects of GPTQ:
- Uses a Hessian-based error correction mechanism
- Processes one layer at a time to maintain accuracy
- Can achieve near-original performance even at 4-bit precision

Sources:
- [week10_efficiency/hw_quantization.ipynb:15-16](). GPTQ reference.
- [week10_efficiency/gptq_weight_reference.pt](). Reference weights for GPTQ.
- [week10_efficiency/gptq_block_weight_reference.pt](). Block-wise reference weights.
- [week10_efficiency/gptq_block_error_reference.pt](). Block error reference for GPTQ.

## Implementation Details

### Basic Quantization Implementation

The implementation of quantization involves several key components:

1. **Scale and Zero-Point Calculation**: Determines the mapping parameters to fit original values into the quantized range.

```python
def get_scale_and_zero(x: Tensor, max_abs: float) -> tuple[Tensor, Tensor]:
    """Calculate scale and zero-point for quantization"""
    # Find the range of values in each row
    # Map this range to the quantization range (0 to max_abs)
```

2. **Quantization and Dequantization Functions**: Convert between floating-point and integer representations.

```python
def quantize(x: Tensor, scale: Tensor, zero: Tensor, bits: int) -> Tensor:
    """Quantize a tensor to specified bit precision"""
    # Apply the quantization formula: round((x / scale) + zero)
    # Clamp to ensure values stay within the allowed range
    
def dequantize(quantized_x: Tensor, scale: Tensor, zero: Tensor) -> Tensor:
    """Dequantize a tensor back to floating point"""
    # Apply the inverse formula: (quantized_x - zero) * scale
```

3. **Quantized Linear Layer**: A modified linear layer that works with quantized weights.

```python
class QuantizedLinear(nn.Module):
    """Linear layer with quantized weights"""
    # Store quantized weights and dequantize on-the-fly during forward pass
```

Sources:
- [week10_efficiency/hw_quantization.ipynb:127-167](). Scale and zero-point calculation.
- [week10_efficiency/hw_quantization.ipynb:195-237](). Quantization and dequantization functions.
- [week10_efficiency/hw_quantization.ipynb:284-294](). Quantized Linear layer implementation.

### Optimized Matrix Multiplication

For maximum performance with quantized models, optimized CUDA kernels can be used for matrix multiplication operations with INT4 and INT8 data types.

```mermaid
flowchart TD
    A["Python Interface"] --> B["PyTorch Extension"]
    B --> C["C++ Wrapper"]
    C --> D["CUDA Kernels"]
    D --> E["INT4 Matrix Multiply"]
    D --> F["INT8 Matrix Multiply"]
    
    E --> G["CUTLASS Optimized Implementation"]
    F --> G
```

**Diagram: Optimized Quantized Matrix Multiplication Architecture**

Sources:
- [week10_efficiency/kernel.cpp:1-22](). C++ wrapper for CUDA kernels.
- [week10_efficiency/kernel.cu:1-47](). CUDA implementation for INT4 matrix multiplication.
- [week10_efficiency/kernel.cu:49-66](). CUDA implementation for INT8 matrix multiplication.

## Performance Benchmarking

### Memory Savings

Quantization significantly reduces the memory footprint of large language models. For LLaMA-7B, the reduction is substantial:

| Representation | Memory Usage | Reduction |
|----------------|--------------|-----------|
| FP16 (original)| 14 GB        | 0%        |
| INT8           | 7 GB         | 50%       |
| INT4           | 3.5 GB       | 75%       |

Sources:
- [week10_efficiency/benchmark.ipynb:94-111](). Memory measurement.
- [week10_efficiency/benchmark.ipynb:136-165](). Model footprint calculation.

### Computational Efficiency

Matrix operations with quantized weights can be faster than their floating-point counterparts, especially with specialized hardware acceleration.

The primary benefits include:
- Reduced memory bandwidth requirements
- More efficient cache utilization
- Potential for specialized hardware acceleration (e.g., INT4/INT8 operations)

Sources:
- [week10_efficiency/benchmark.ipynb:222-229](). Benchmarking multiplication operations.

## Other Optimization Techniques

Beyond quantization, several other techniques can improve inference efficiency:

```mermaid
flowchart LR
    A["Inference Optimization Techniques"] --> B["Pruning"]
    A --> C["Knowledge Distillation"]
    A --> D["Speculative Decoding"]
    A --> E["Activation Compression"]
    
    B --> F["Structured Pruning"]
    B --> G["Unstructured Pruning"]
    
    C --> H["Teacher-Student Models"]
    
    D --> I["Draft Model Generation"]
    D --> J["Verification by Main Model"]
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
```

**Diagram: Inference Optimization Techniques Beyond Quantization**

Sources:
- [README.md:51-52](). Mentions of various optimization techniques.

### Pruning

Pruning removes less important weights from the model, creating a sparser network that requires less computation and memory. There are two main approaches:

- **Structured Pruning**: Removes entire structures (neurons, attention heads, layers)
- **Unstructured Pruning**: Removes individual weights based on importance criteria

### Knowledge Distillation

Knowledge distillation trains a smaller "student" model to mimic the behavior of a larger "teacher" model. The student model learns not just from ground truth labels but also from the teacher model's output distributions.

### Speculative Decoding

Speculative decoding uses a smaller, faster model to generate initial "draft" tokens, which are then verified by the main model. This technique can significantly accelerate text generation without sacrificing quality.

Sources:
- [README.md:51-52](). Brief mention of techniques.

## Deployment Strategies

Deploying optimized models efficiently requires consideration of containerization, API design, and hardware capabilities.

```mermaid
flowchart TD
    A["Deployment Strategies"] --> B["Containerization (Docker)"]
    A --> C["Inference APIs"]
    A --> D["Hardware Selection"]
    
    B --> E["Environment Consistency"]
    B --> F["Dependency Management"]
    
    C --> G["REST APIs"]
    C --> H["Streaming Response"]
    
    D --> I["GPU Requirements"]
    D --> J["CPU Fallback"]
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
```

**Diagram: Model Deployment Considerations**

Sources:
- [README.md:51-52](). Mentions of deployment considerations.

### Docker Containerization

Docker provides a consistent environment for deploying models, ensuring that all dependencies are properly managed and the environment is reproducible across different systems.

### Hardware Considerations

With proper optimization techniques like quantization:
- LLaMA-7B can run on consumer GPUs with 4-8GB VRAM
- Smaller models can potentially run on CPU with acceptable latency
- Hybrid CPU-GPU deployment can maximize resource utilization

Sources:
- [README.md:51-52](). Hardware considerations.

## Conclusion

Efficient inference techniques, particularly quantization methods like RTN and GPTQ, are essential for deploying large language models on consumer hardware. These methods can reduce memory requirements by up to 75% while maintaining most of the model's original performance.

The implementation of these techniques involves careful consideration of quantization parameters, optimized matrix operations, and deployment strategies. By applying these methods, even large models like LLaMA-7B can be made accessible on hardware with limited resources.

Sources:
- [week10_efficiency/hw_quantization.ipynb:9-16](). Overview of quantization approaches.
- [README.md:50-52](). Course module description.

---

# Page: Retrieval Augmented Generation

# Retrieval Augmented Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [week12_retrieval/README.md](week12_retrieval/README.md)
- [week12_retrieval/data.py](week12_retrieval/data.py)
- [week12_retrieval/practice.ipynb](week12_retrieval/practice.ipynb)

</details>



## Purpose and Scope

This document provides technical documentation on Retrieval Augmented Generation (RAG) as implemented in the NLP course. RAG combines information retrieval with text generation to produce more accurate, factual, and contextually relevant responses. This documentation covers the architecture, implementation details, and usage patterns of the RAG system in the codebase.

The page focuses specifically on the retrieval-augmented question answering system that combines a neural retriever model with a large language model for generating natural language answers. For information about efficient inference techniques that may be used with this system, see [Efficient Inference](#4.2).

Sources: [week12_retrieval/practice.ipynb:1-25](), [README.md:54-55]()

## RAG Architecture Overview

Retrieval Augmented Generation consists of two primary components:

1. **Retriever**: Searches for relevant texts from a knowledge database (e.g., Wikipedia)
2. **Generator**: Uses the retrieved texts to generate an appropriate answer in natural language

```mermaid
flowchart LR
    A["User Query"] --> B["Retriever Component"]
    B --> C["Information Database"]
    C --> B
    B --> D["Retrieved Relevant Texts"]
    D --> E["Generator Component"]
    A --> E
    E --> F["Generated Answer"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```

This architecture addresses limitations of standard language models by:
- Enhancing factual accuracy by providing relevant contextual information
- Reducing hallucinations by grounding generation in retrieved facts
- Enabling access to knowledge beyond the model's training data
- Allowing updates to the knowledge base without retraining the model

Sources: [week12_retrieval/practice.ipynb:20-24]()

## Retriever Component

The retriever's function is to search for and identify texts that are most relevant to a given query. In our implementation, it uses a dual-encoder architecture based on BERT.

### Retriever Architecture

The retriever uses a Deep Semantic Similarity Model (DSSM) with two vectorizers:
- Question vectorizer: Encodes the question into a fixed-size vector
- Answer vectorizer: Encodes potential answers into fixed-size vectors

```mermaid
flowchart TB
    subgraph "Retriever System"
        direction TB
        A["Question"] --> B["BERT Encoder"]
        B --> C["Question Vectorizer"]
        C --> E["Question Vector"]
        
        F["Potential Answers"] --> G["BERT Encoder"]
        G --> H["Answer Vectorizer"]
        H --> I["Answer Vectors"]
        
        E --> J["Similarity Computation"]
        I --> J
        J --> K["Best Matching Answers"]
    end
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
    style H stroke-width:2px
    style I stroke-width:2px
    style J stroke-width:2px
    style K stroke-width:2px
```

The core classes and components of the retriever include:
- `Vectorizer`: Neural network on top of pre-trained BERT to encode text
- Similarity function: Computes similarity between question and answer vectors (typically dot product)
- Training objective: Triplet loss to make correct answers closer to questions than incorrect answers

Sources: [week12_retrieval/practice.ipynb:234-262](), [week12_retrieval/practice.ipynb:395-411]()

### Training Methodology

The retriever is trained using triplet loss, which optimizes the model to make question vectors closer to correct answer vectors than to incorrect ones:

$$L = \frac{1}{N} \sum_{q, a^+, a^-} \max(0, \delta - \text{sim}[V_q(q), V_a(a^+)] + \text{sim}[V_q(q), V_a(a^-)])$$

Where:
- $V_q(q)$ and $V_a(a)$ are the question and answer vectorizer functions
- $a^+$ represents a correct answer
- $a^-$ represents an incorrect answer
- $\delta$ is a margin hyperparameter (typically 1.0)
- sim[a, b] is a similarity function (e.g., dot product)

Training uses minibatches of question-answer triples, with each triple consisting of a question, a correct answer, and an incorrect answer.

Sources: [week12_retrieval/practice.ipynb:368-382](), [week12_retrieval/practice.ipynb:319-347]()

## Generator Component

The generator takes the retrieved context along with the original question and generates a natural language answer. In our implementation, we use a large language model with appropriate prompting.

### Generator Architecture

```mermaid
flowchart LR
    A["Question"] --> D["Prompt Constructor"]
    B["Retrieved Contexts"] --> D
    D --> E["Combined Prompt"]
    E --> F["Large Language Model"]
    F --> G["Generated Answer"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
```

The generator uses models like Mistral-7B with instruct tuning to effectively leverage the retrieved information and produce coherent responses.

Sources: [week12_retrieval/practice.ipynb:696-708](), [week12_retrieval/practice.ipynb:757-773]()

### Prompt Engineering

The system constructs prompts that effectively guide the language model to use the retrieved information. A typical prompt structure includes:

1. System instruction: Directs the model to answer based on the provided information
2. Question: The original user query
3. Retrieved information: Context selected by the retriever

Example prompt construction:
```
You will be given a question and a piece of information that contains the answer. 
Please reply with a short informal answer to a question based on the information given.

Question: [user question]

Information: [retrieved context]
```

Sources: [week12_retrieval/practice.ipynb:758-767]()

## Implementation Details

### Dataset Processing

The system uses the Stanford Question Answering Dataset (SQuAD), which is processed to extract questions, potential answer sentences, and labels indicating which sentences contain the correct answers.

The dataset processing includes:
- Sentence tokenization of paragraphs
- Identification of sentences containing answers
- Creation of question-answer pairs
- Splitting into training and testing sets

Sources: [week12_retrieval/data.py:12-72]()

### Retriever Model Implementation

The retriever model is implemented as follows:

1. **Vectorizers**: Neural networks built on top of a pre-trained BERT model
   - The `Vectorizer` class implements a few dense layers on top of BERT
   - Both question and answer vectorizers share the same architecture but are trained separately

2. **Similarity Computation**:
   - Computes similarity between question and answer vectors using dot product
   - Used for both training and inference

3. **Training Loop**:
   - Uses triplet loss to optimize the retriever
   - Samples question-answer triples from the dataset
   - Evaluates performance using recall metric (correct answers ranked higher than incorrect ones)

4. **Answer Selection**:
   - During inference, computes similarity between the question and all potential answers
   - Selects the answer with the highest similarity score

Sources: [week12_retrieval/practice.ipynb:234-262](), [week12_retrieval/practice.ipynb:395-411](), [week12_retrieval/practice.ipynb:512-551](), [week12_retrieval/practice.ipynb:589-601]()

### Generator Model Integration

The generator is integrated with the retriever through the following steps:

1. Best answer selection by the retriever
2. Construction of a prompt including the question and retrieved information
3. Tokenization and formatting of the prompt according to the model's chat template
4. Generation of the answer using the language model with appropriate parameters
5. Decoding and post-processing of the generated output

Sources: [week12_retrieval/practice.ipynb:757-773]()

## Performance Evaluation

### Retriever Evaluation

The retriever's performance is evaluated using two primary metrics:

1. **Recall**: Measures how often a correct answer is ranked higher than an incorrect one
   - Formula: Percentage of cases where similarity(question, correct_answer) > similarity(question, incorrect_answer)
   - Target performance: > 85% recall on test set

2. **Accuracy**: Measures how often the highest-ranked answer is correct
   - Formula: Percentage of cases where the selected answer is among the correct answers
   - Target performance: > 65% accuracy

Sources: [week12_retrieval/practice.ipynb:447-457](), [week12_retrieval/practice.ipynb:612-623]()

### System Evaluation Table

| Component | Metric | Target Performance | Notes |
|-----------|--------|-------------------|-------|
| Retriever | Recall | > 85% | Correct answer ranked higher than incorrect |
| Retriever | Accuracy | > 65% | Top-ranked answer is correct |
| Generator | Qualitative | NA | Evaluated manually for coherence and relevance |
| End-to-End | Factual Accuracy | NA | Evaluated manually for factual correctness |

Sources: [week12_retrieval/practice.ipynb:561-564](), [week12_retrieval/practice.ipynb:621-623]()

## Advanced Topics

### Hard Negative Mining

Training efficiency can be improved by using hard negative mining:

1. **Hard Negative**: Wrong answer with highest similarity to the question
   - Mathematically: $a^-_{hard} = \underset{a^-}{\arg\max} \space \text{sim}[V_q(q), V_a(a^-)]$

2. **Semi-Hard Negative**: Wrong answer with highest similarity among those farther than the positive example
   - Useful when some wrong answers might be mislabeled correct answers

Hard negative mining helps focus the training on challenging examples that provide stronger learning signals.

Sources: [week12_retrieval/practice.ipynb:786-798]()

### Integration with External Knowledge Sources

The RAG system can be extended to search over larger datasets:
- Entire corpus instead of just a few sentences per question
- External knowledge bases like Wikipedia
- Specialized search indices for efficient retrieval

For large-scale retrieval, specialized techniques are recommended:
- KD-Tree for approximate nearest neighbor search
- Hierarchical Navigable Small World (HNSW) for efficient similarity search

Sources: [week12_retrieval/practice.ipynb:812-820]()

## Code References and Library Dependencies

### Key Libraries

- **Transformers**: For pre-trained language models and tokenizers
- **PyTorch**: Core deep learning framework
- **NLTK**: For text tokenization and preprocessing
- **Pandas/NumPy**: For data manipulation

### Model Names and Types

| Component | Model Used | Notes |
|-----------|------------|-------|
| BERT Encoder | `sentence-transformers/bert-base-nli-mean-tokens` | Pre-trained sentence embedding model |
| Generator | `TheBloke/Mistral-7B-Instruct-v0.2-GPTQ` | Instruct-tuned language model with quantization |

Sources: [week12_retrieval/practice.ipynb:129-132](), [week12_retrieval/practice.ipynb:699-708]()

## Comparison with Traditional QA Systems

```mermaid
flowchart LR
    subgraph "Traditional QA System"
        A1["Question"] --> B1["NLP Processing"]
        B1 --> C1["Direct Answer Prediction"]
        C1 --> D1["Answer"]
    end
    
    subgraph "RAG System"
        A2["Question"] --> B2["Retriever"]
        B2 --> C2["Knowledge Source"]
        C2 --> B2
        B2 --> D2["Retrieved Context"]
        A2 --> E2["Generator"]
        D2 --> E2
        E2 --> F2["Answer"]
    end
    
    style A1 stroke-width:2px
    style B1 stroke-width:2px
    style C1 stroke-width:2px
    style D1 stroke-width:2px
    style A2 stroke-width:2px
    style B2 stroke-width:2px
    style C2 stroke-width:2px
    style D2 stroke-width:2px
    style E2 stroke-width:2px
    style F2 stroke-width:2px
```

RAG systems offer several advantages over traditional QA systems:
- Enhanced factual accuracy by grounding in retrieved information
- Ability to access and use up-to-date information
- Flexibility to use different knowledge sources without retraining
- Transparent sourcing of information through explicit retrieval

Sources: [week12_retrieval/practice.ipynb:9-24]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/README.md](docker/README.md)
- [docker/run_jupyter.sh](docker/run_jupyter.sh)
- [resources/__init__.py](resources/__init__.py)
- [resources/banhammer.jpg](resources/banhammer.jpg)

</details>



The Development Environment page provides technical documentation for setting up and working with the NLP course infrastructure. This page is intended to help students, instructors, and contributors establish the necessary computational environment to run the NLP course materials, including notebooks, coding exercises, and homework assignments.

For detailed information on course resources like lecture slides and external references, see [Course Resources](#5.2).

## Overview

The NLP course is designed to run in a containerized environment to ensure consistency across different operating systems and hardware configurations. This approach minimizes installation issues and dependency conflicts, allowing students to focus on learning NLP concepts rather than troubleshooting environment setup problems.

```mermaid
flowchart TD
    User["Student/Instructor"] --> |"Interacts with"| Container
    Container --> |"Hosts"| Jupyter["Jupyter Notebook Server"]
    Jupyter --> |"Serves"| Notebooks["Course Notebooks"]
    Notebooks --> |"Include"| Tutorials["Tutorials"]
    Notebooks --> |"Include"| Exercises["Exercises"]
    Notebooks --> |"Include"| Homework["Homework"]
    Container --> |"Provides"| Libraries["ML/NLP Libraries"]
    Libraries --> TF["TensorFlow"]
    Libraries --> PyTorch["PyTorch"]
    Libraries --> NLP["NLTK, Gensim, etc."]
```

Sources: [Dockerfile](https://github.com/yandexdataschool/nlp_course/blob/master/Dockerfile), [docker/Dockerfile](https://github.com/yandexdataschool/nlp_course/blob/master/docker/Dockerfile), [docker/README.md](https://github.com/yandexdataschool/nlp_course/blob/master/docker/README.md)

## System Requirements

To work with the NLP course materials, you need:

1. A computer with a modern operating system (Windows, macOS, or Linux)
2. Docker installed (or Kitematic for a GUI-based approach)
3. Sufficient disk space (~5GB) for Docker images and course materials
4. Internet connection (for pulling Docker images and downloading datasets)

The containerized setup has been designed to work on systems with modest computational requirements, though some of the more advanced exercises involving transformer models may benefit from additional RAM and CPU cores.

Sources: [docker/README.md](https://github.com/yandexdataschool/nlp_course/blob/master/docker/README.md)

## Docker Container Architecture

The course utilizes Docker containers to provide a consistent Python environment with all necessary dependencies pre-installed. The container exposes a Jupyter Notebook server that can be accessed through a web browser.

```mermaid
flowchart TB
    subgraph "Host Machine"
        LocalFiles["Local Files/Directory"]
        Browser["Web Browser"]
    end
    
    subgraph "Docker Container"
        PythonEnv["Python 3.7 Environment"]
        JupyterServer["Jupyter Notebook Server"]
        CourseRepo["NLP Course Repository"]
        
        subgraph "Libraries"
            TensorFlow["TensorFlow 1.13.1"]
            PyTorch["PyTorch"]
            NLTK["NLTK"]
            Sklearn["scikit-learn"]
            Gensim["Gensim"]
            Other["Other Dependencies"]
        end
    end
    
    LocalFiles <--> |"Volume Mount"| CourseRepo
    JupyterServer --> |"Exposes Port 8888"| Browser
    PythonEnv --> JupyterServer
    CourseRepo --> JupyterServer
    Libraries --> PythonEnv
```

Sources: [Dockerfile:14-19](https://github.com/yandexdataschool/nlp_course/blob/master/Dockerfile), [docker/Dockerfile:25-58](https://github.com/yandexdataschool/nlp_course/blob/master/docker/Dockerfile)

## Container Configuration Details

The Docker container is configured with the following key components:

| Component | Description |
|-----------|-------------|
| Base Image | Python 3.7 slim / Ubuntu 16.04 |
| Python Packages | TensorFlow, PyTorch, Keras, scikit-learn, NLTK, Gensim, etc. |
| Exposed Port | 8888 (Jupyter Notebook) |
| Volume Mount | Maps local directory to container workspace |
| Jupyter Setup | No browser, root access, IP 0.0.0.0 (accessible from host) |

The container automatically clones the NLP course repository, providing immediate access to all course materials once the container is running.

Sources: [Dockerfile](https://github.com/yandexdataschool/nlp_course/blob/master/Dockerfile), [docker/run_jupyter.sh](https://github.com/yandexdataschool/nlp_course/blob/master/docker/run_jupyter.sh)

## Installation and Setup

### Installing Docker

Before setting up the environment, you must install Docker on your system:

- **Windows/macOS**: Install [Docker Desktop](https://www.docker.com/products/docker-desktop)
- **Linux**: Follow the [installation instructions](https://docs.docker.com/engine/install/) for your distribution

Alternatively, you can install [Kitematic](https://kitematic.com/), which provides a graphical interface for managing Docker containers.

### Setting Up the Container

There are two approaches to setting up the container:

#### Using Kitematic (Graphical Interface)

1. Open Kitematic
2. Search for "justheuristic/nlp_course"
3. Download and launch the container
4. Access the Jupyter Notebook via the "Web Preview" button or note the port number (usually 32***)

#### Using Command Line

Run the following command, replacing `<local_dir>` with the path to your local directory where you want to store course files, and `<local_port>` with the port number you want to use (typically 8888):

```
docker run -it -v <local_dir>:/notebooks -p <local_port>:8888 justheuristic/nlp_course sh ../run_jupyter.sh
```

Example:

```
docker run -it -v /Users/student/nlp_course:/notebooks -p 8888:8888 justheuristic/nlp_course sh ../run_jupyter.sh
```

After running the container, access Jupyter Notebook by opening a web browser and navigating to:
```
http://localhost:<local_port>/
```

If prompted for a token, check the container logs for the authentication token.

Sources: [docker/README.md:5-27](https://github.com/yandexdataschool/nlp_course/blob/master/docker/README.md)

## Repository Structure and Workflow

The NLP course repository is organized by weeks, with each week focusing on a specific topic. When using the container, you'll interact with these materials through Jupyter Notebook.

```mermaid
flowchart TD
    Repository["NLP Course Repository"] --> WeekDirectories["Week Directories"]
    WeekDirectories --> Week1["week01_embeddings"]
    WeekDirectories --> Week2["week02_classification"]
    WeekDirectories --> Week3["week03_lm"]
    WeekDirectories --> Week4["week04_seq2seq"]
    WeekDirectories --> WeekN["...other weeks"]
    
    Week1 --> |"Contains"| W1Materials["Lecture Materials, Notebooks, Assignments"]
    Week2 --> |"Contains"| W2Materials["Lecture Materials, Notebooks, Assignments"]
    Week3 --> |"Contains"| W3Materials["Lecture Materials, Notebooks, Assignments"]
    Week4 --> |"Contains"| W4Materials["Lecture Materials, Notebooks, Assignments"]
    WeekN --> |"Contains"| WNMaterials["Lecture Materials, Notebooks, Assignments"]
    
    JupyterServer["Jupyter Notebook Server"] --> |"Provides access to"| Repository
    User["Student/User"] --> |"Interacts with"| JupyterServer
```

Sources: [README.md:9-55](https://github.com/yandexdataschool/nlp_course/blob/master/README.md)

## Typical Workflow

1. **Start the container** using the command or Kitematic interface
2. **Access Jupyter Notebook** through your web browser
3. **Navigate to the appropriate week's directory** based on your current course progress
4. **Open the notebook files** (.ipynb) to view lectures, complete exercises, or work on homework
5. **Save your work** - changes are automatically saved to your local directory through the volume mount

## Dependencies and Libraries

The environment comes pre-configured with all necessary libraries for the course. Key components include:

| Component | Version/Description | Purpose |
|-----------|---------------------|---------|
| Python | 3.7 | Programming language |
| Jupyter Notebook | Latest | Interactive computing environment |
| TensorFlow | 1.13.1 | Deep learning framework |
| PyTorch | Latest | Deep learning framework |
| Keras | Latest | High-level neural networks API |
| scikit-learn | Latest | Machine learning toolkit |
| NLTK | Latest | Natural language processing toolkit |
| Gensim | Latest | Topic modeling library |
| Matplotlib | Latest | Plotting library |
| Other utilities | Various | tqdm, editdistance, graphviz, etc. |

This comprehensive set of libraries supports all the exercises and assignments throughout the course, from basic word embeddings to advanced transformer models.

Sources: [Dockerfile:17-19](https://github.com/yandexdataschool/nlp_course/blob/master/Dockerfile), [docker/Dockerfile:25-58](https://github.com/yandexdataschool/nlp_course/blob/master/docker/Dockerfile)

## Troubleshooting

### Common Issues

1. **Container fails to start**
   - Ensure Docker is properly installed and running
   - Check if the port (8888) is already in use by another application

2. **Cannot access Jupyter Notebook**
   - Verify the correct URL and port in your browser
   - Check container logs for the correct token if authentication is required

3. **Missing libraries or dependencies**
   - The container should include all required libraries
   - If a specific library is missing, you can install it within the container using pip

### Getting Help

For technical issues, ideas, bugs in course materials, or contribution suggestions:
- Add an [issue](https://github.com/yandexdataschool/nlp_course/issues) to the GitHub repository
- For library installation and troubleshooting, refer to [this thread](https://github.com/yandexdataschool/nlp_course/issues/1)

Sources: [README.md:4-5](https://github.com/yandexdataschool/nlp_course/blob/master/README.md)

## Building Custom Container (Advanced)

For advanced users who need to customize the environment, you can build your own container:

1. Clone the repository:
   ```
   git clone https://github.com/yandexdataschool/nlp_course.git
   ```

2. Navigate to the repository directory:
   ```
   cd nlp_course
   ```

3. Build the Docker container:
   ```
   docker build -t nlp .
   ```

4. Run your custom container:
   ```
   docker run --rm -it -v <local_dir>:/notebooks -p <local_port>:8888 nlp
   ```

This approach allows you to modify the Dockerfile to add custom dependencies or adjust configurations to suit your specific needs.

Sources: [docker/README.md:29-44](https://github.com/yandexdataschool/nlp_course/blob/master/docker/README.md)

## Conclusion

The development environment for the NLP course provides a consistent, reproducible platform for learning and applying natural language processing techniques. By using Docker containers, the course minimizes setup challenges and allows students to focus on the course content rather than environment configuration. The pre-configured environment includes all necessary libraries and tools for a wide range of NLP tasks, from basic word embeddings to advanced deep learning models.

Sources: [Dockerfile](https://github.com/yandexdataschool/nlp_course/blob/master/Dockerfile), [docker/README.md](https://github.com/yandexdataschool/nlp_course/blob/master/docker/README.md), [README.md](https://github.com/yandexdataschool/nlp_course/blob/master/README.md)

---

# Page: Docker Setup

# Docker Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [LICENSE](LICENSE)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/README.md](docker/README.md)
- [docker/run_jupyter.sh](docker/run_jupyter.sh)
- [resources/__init__.py](resources/__init__.py)
- [resources/banhammer.jpg](resources/banhammer.jpg)

</details>



This document provides technical documentation for the Docker container environment used for development in the NLP course. It covers container specifications, deployment methods, and workflow for using Docker with course materials.

For information about course content and educational resources available within the container, see [Course Resources](#5.2).

## Docker Container Overview

The NLP course repository provides Docker configurations to ensure consistent development environments across different platforms. This eliminates dependency conflicts and simplifies setup for students and contributors.

```mermaid
graph TB
    subgraph "Host System"
        A["Local Directory"]
        B["Web Browser (localhost:port)"]
    end
    
    subgraph "Docker Container (justheuristic/nlp_course)"
        C["Jupyter Notebook Server (run_jupyter.sh)"]
        D["Python 3.7 Environment"]
        E["NLP Libraries"]
        F["/home/user/nlp_course Repository"]
    end
    
    A -- "Volume Mount (-v)" --> G["Container /notebooks Directory"]
    B -- "HTTP Connection" --> C
    C --- D
    D --- E
    D --- F
    
    E --> E1["tensorflow==1.13.1"]
    E --> E2["keras"]
    E --> E3["sklearn, nltk, gensim"]
    
    G --- C
```

Sources: [Dockerfile:1-35](), [docker/run_jupyter.sh:1-3]()

## Container Specifications

The repository includes two Dockerfile configurations:

1. Root `Dockerfile`: Production container for course participants
2. `docker/Dockerfile`: Alternative configuration with additional features

### Root Dockerfile (Production)

The main `Dockerfile` is based on `python:3.7-slim` and includes all dependencies needed for course materials:

```mermaid
graph TB
    A["Docker Container"]
    
    A --> B["Base: python:3.7-slim (Dockerfile)"]
    A --> C["System Dependencies"]
    A --> D["Python Packages"]
    A --> E["Repository: nlp_course"]
    
    C --> C1["gcc, g++, libstdc++6"]
    C --> C2["libopenblas-dev, liblapack-dev"]
    C --> C3["cmake, zlib1g-dev, swig"]
    
    D --> D1["tensorflow==1.13.1"]
    D --> D2["keras"]
    D --> D3["sklearn, tqdm, nltk"]
    D --> D4["editdistance, joblib, graphviz"]
    D --> D5["pandas, gensim, matplotlib"]
    
    E -- "git clone" --> E1["https://github.com/yandexdataschool/nlp_course"]
```

Key components:
- Base image: `python:3.7-slim` (Debian-based)
- System packages: gcc, libopenblas-dev, liblapack-dev, etc.
- Python dependencies: tensorflow==1.13.1, keras, sklearn, nltk, etc.
- User setup: Creates a non-root user with home directory
- Repository: Automatically clones the NLP course repository

Sources: [Dockerfile:1-35]()

### Docker Directory Dockerfile (Alternative)

The `docker/Dockerfile` provides an alternative configuration:

- Base image: `ubuntu:16.04`
- Both Python 2.7 and Python 3.5 environments
- Libraries for both Python versions:
  - Python 2.7: tensorflow, torch-0.4.0, torchvision, keras
  - Python 3.5: torch-0.4.0, torchvision, tensorflow, keras
- Port exposure: 8888 for Jupyter access
- Working directory: `/notebooks` for data persistence
- Entrypoint: `run_jupyter.sh` script

Sources: [docker/Dockerfile:1-67](), [docker/run_jupyter.sh:1-3]()

## Container File Structure

```mermaid
graph TB
    subgraph "Container File System"
        A["/"]
        A --> B["/home/user"]
        A --> C["/notebooks"]
        A --> D["/run_jupyter.sh"]
        
        B --> E["/home/user/nlp_course"]
        E --> F["/home/user/nlp_course/week01_embeddings"]
        E --> G["/home/user/nlp_course/week02_classification"]
        E --> H["/home/user/nlp_course/..."]
        
        C --> I["Mounted Host Directory"]
        I --> J["Your notebooks and files"]
    end
    
    subgraph "Repository Files"
        K["Dockerfile"]
        L["docker/Dockerfile"]
        M["docker/run_jupyter.sh"]
    end
    
    K -.-> A
    L -.-> A
    M -.-> D
```

Sources: [Dockerfile:21-35](), [docker/Dockerfile:61-66]()

## Deployment Methods

### Option 1: Kitematic (GUI Approach)

For users preferring a graphical interface:

1. Install [Kitematic](https://kitematic.com/)
2. Search for `justheuristic/nlp_course` in the registry
3. Download and launch the container
4. Access Jupyter through the web preview or port mapping (usually 32***)

Sources: [docker/README.md:6-16]()

### Option 2: Command Line Deployment

For terminal-based deployment:

```bash
docker run -it -v <local_dir>:/notebooks -p <local_port>:8888 justheuristic/nlp_course sh ../run_jupyter.sh
```

Parameters:
- `-it`: Interactive terminal mode
- `-v <local_dir>:/notebooks`: Mount local directory to container's `/notebooks`
- `-p <local_port>:8888`: Map container's port 8888 to host port
- `justheuristic/nlp_course`: Pre-built container image
- `sh ../run_jupyter.sh`: Command to execute inside container

Example:
```bash
docker run -it -v /Users/student/nlp_course:/notebooks -p 8888:8888 justheuristic/nlp_course sh ../run_jupyter.sh
```

Sources: [docker/README.md:18-27]()

### Option 3: Manual Build and Run

For customizing the container:

```bash
# Clone repository
git clone https://github.com/yandexdataschool/nlp_course

# Build container
docker build -t nlp .

# Run container
docker run --rm -it -v <local_dir>:/notebooks -p <local_port>:8888 nlp
```

Parameters for build:
- `-t nlp`: Tag the built image as "nlp"

Additional run parameters:
- `--rm`: Remove container when it exits

Sources: [docker/README.md:29-44]()

## Container Usage Workflow

```mermaid
sequenceDiagram
    participant User
    participant Docker as "Docker CLI"
    participant Container as "justheuristic/nlp_course"
    participant Jupyter as "run_jupyter.sh"
    participant Browser as "Web Browser"
    
    User->>Docker: docker run -it -v local_dir:/notebooks -p port:8888 justheuristic/nlp_course
    Docker->>Container: Start container (python:3.7-slim)
    Container->>Jupyter: Execute /run_jupyter.sh
    Jupyter->>Container: jupyter notebook --no-browser --allow-root --ip 0.0.0.0
    Container-->>User: Show jupyter URL + token
    User->>Browser: Navigate to localhost:port
    Browser->>Jupyter: Request /notebooks content
    Jupyter->>Container: Access files in mounted volume
    Container->>User: Display notebooks in browser
    User->>Browser: Edit notebooks
    Browser->>Jupyter: Save changes
    Jupyter->>Container: Write to /notebooks
    Container->>User: Persist changes to local_dir
```

The workflow shows how the Docker container interacts with the host system and how users interact with Jupyter notebooks running inside the container.

Sources: [docker/run_jupyter.sh:1-3](), [docker/README.md:18-27]()

## Volume Mounting and Data Persistence

The `-v <local_dir>:/notebooks` parameter creates a bind mount that:

- Maps a directory on your host system to the `/notebooks` directory in the container
- Persists your work even when the container is stopped or removed
- Allows you to use your preferred editor on the host while running code in the container
- Enables sharing notebook files with others without sharing the entire container

Sources: [docker/README.md:19-22]()

## Jupyter Notebook Access

The container runs Jupyter Notebook with these parameters:

```bash
jupyter notebook --no-browser --allow-root --ip 0.0.0.0 --NotebookApp.token=
```

Access the notebook server at:
```
http://localhost:<local_port>
```

The `--NotebookApp.token=` parameter disables token authentication for simplicity. In some configurations, a token may be required, which will be displayed in the container logs.

Sources: [docker/run_jupyter.sh:1-3](), [docker/README.md:25-27]()

## Troubleshooting Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `port is already allocated` | Another service is using the specified port | Use a different port (e.g., `-p 8889:8888`) |
| `permission denied` | Insufficient permissions on host directory | Change permissions on local directory or use sudo |
| `No such file or directory` | Invalid path for volume mount | Ensure local directory exists before mounting |
| Container exits immediately | Misconfiguration or conflicting service | Check logs with `docker logs <container_id>` |
| Cannot access Jupyter | Network configuration issue | Try accessing `http://127.0.0.1:<port>` instead |
| Token authentication required | Token-based security enabled | Find token in container console output |

Sources: [docker/README.md:25-44]()

---

# Page: Course Resources

# Course Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [resources/slides/nlp18_05_slides.pdf](resources/slides/nlp18_05_slides.pdf)

</details>



## Purpose and Scope

This document catalogs the educational resources available in the NLP course repository, including lecture materials, seminar notebooks, homework assignments, datasets, and external references. These resources support the learning objectives outlined in the course syllabus. For information about the Docker environment setup, see [Docker Setup](#5.1).

## Course Resource Structure

The NLP course provides comprehensive resources organized by weekly modules, accessible through the GitHub repository. These resources support both the core NLP fundamentals and advanced techniques tracks.

```mermaid
flowchart TD
    CR["Course Resources"] --> LM["Lecture Materials"]
    CR --> SN["Seminar Notebooks"]
    CR --> HA["Homework Assignments"]
    CR --> DS["Datasets"]
    CR --> ER["External References"]

    LM --> PDF["PDF Slides"]
    LM --> ODP["ODP Presentations"]
    LM --> INM["Interactive Materials"]

    SN --> PyT["PyTorch Implementations"]
    SN --> TF["TensorFlow Implementations"]

    DS --> D1["CONLL/WNUT"]
    DS --> D2["SQuAD"]
    DS --> D3["ArXiv Papers"]
    DS --> D4["Multilingual Word Pairs"]

    ER --> EP["Research Papers"]
    ER --> EB["Books"]
    ER --> EW["Websites & Tutorials"]
    ER --> EV["Video Lectures"]
```

Sources: [README.md:1-65]()

## Weekly Module Resources

Each weekly module in the course contains specific resources focused on particular NLP topics, organized in dedicated folders.

### Resource Organization by Week

| Week | Topic | Lecture Materials | Seminar Materials | Homework |
|------|-------|-------------------|-------------------|----------|
| Week 01 | Word Embeddings | Word embedding theory, distributional semantics | Word and sentence embeddings | Embedding-based machine translation |
| Week 02 | Text Classification | Feature extraction, classifiers, neural approaches | Convolutional NNs for classification | Statistical & neural classification |
| Week 03 | Language Modeling | N-gram and neural language models | Building N-gram models | Neural LMs & smoothing techniques |
| Week 04 | Seq2seq and Attention | Encoder-decoder architecture, attention mechanisms | Basic sequence-to-sequence models | Machine translation with attention |
| Week 05 | Transfer Learning | Contextual embeddings, pre-trained models | - | Fine-tuning BERT models |
| Week 06 | LLMs and Prompting | Scaling laws, prompting techniques | - | Prompt engineering, chain-of-thought |
| Week 07 | Transformer Architecture | Training tips, architecture evolution, PEFT | - | Fine-tuning with PEFT algorithms |
| Week 08 | RLHF | Model alignment, InstructGPT & ChatGPT case studies | - | Fine-tuning with RL |
| Week 09* | Domain Adaptation | Reweighting, proxy labels, adversarial adaptation | - | BERT domain adaptation (optional) |
| Week 10 | Efficient Inference | Compression, acceleration, quantization | RTN and GPTQ implementation | - |
| Week 11* | Retrieval Augmented LMs | Token-level retrieval, RAG, RETRO | - | - |

*Extra topics

Sources: [README.md:8-56]()

## Resource to Repository Mapping

The following diagram illustrates how course resources are mapped to the repository directory structure:

```mermaid
graph TD
    subgraph "Repository Structure"
        repo["Github Repository"]
        weekFolders["Week Folders"]
        readme["README.md"]
    end

    subgraph "Week Folder Structure"
        lecture["Lecture Materials"]
        seminar["Seminar Materials"]
        homework["Homework Materials"]
        readme_week["README.md"]
    end
    
    repo --> weekFolders
    repo --> readme
    weekFolders --> week01["week01_embeddings/"]
    weekFolders --> week02["week02_classification/"]
    weekFolders --> week03["week03_lm/"]
    weekFolders --> week04["week04_seq2seq/"]
    weekFolders --> week05["week05_transfer/"]
    weekFolders --> week06["week06_llm/"]
    weekFolders --> week07["week07_peft/"]
    weekFolders --> week08["week08_rlhf/"]
    weekFolders --> week10["week10_efficiency/"]
    weekFolders --> week_extra["week_extra/"]
    
    week01 --> lecture
    week01 --> seminar
    week01 --> homework
    week01 --> readme_week
    
    readme_week --> instructions["Task Instructions"]
    readme_week --> links["Resource Links"]
```

Sources: [README.md:1-65]()

## Lecture Materials

Lecture materials are provided in multiple formats to accommodate different learning preferences:

1. **PDF Slides**: Downloadable presentations for offline reference
2. **ODP Presentations**: Editable OpenDocument presentations for those who wish to annotate
3. **Interactive Materials**: Web-based interactive materials hosted at [lena-voita.github.io](https://lena-voita.github.io/nlp_course.html)

### Interactive Content Coverage

The interactive materials supplement the lectures with:

- Interactive visualizations of NLP concepts
- Additional explanatory content
- Expanded examples
- Links to related research
- Practical tips for implementation

Sources: [README.md:9-11](), [README.md:14-16](), [README.md:19-21](), [README.md:24-26](), [README.md:29-31]()

## Seminar and Homework Resources

Seminars and homework assignments provide hands-on experience with the theoretical concepts covered in lectures.

```mermaid
flowchart LR
    subgraph "Learning Path"
        L["Lecture"]
        S["Seminar"]
        H["Homework"]
        
        L -->|"Introduces concepts"| S
        S -->|"Applies concepts"| H
        H -->|"Reinforces learning"| NextL["Next Lecture"]
    end
    
    subgraph "Resource Types"
        NB["Jupyter Notebooks"]
        ID["Input Datasets"]
        SD["Starter Code"]
        TS["Test Suites"]
        
        NB --- ID
        NB --- SD
        NB --- TS
    end
    
    S --> NB
    H --> NB
```

### Seminar Notebooks

Seminar materials primarily consist of Jupyter notebooks that:

1. Demonstrate practical implementation of lecture concepts
2. Provide code templates for common NLP tasks
3. Include guided exercises with solutions
4. Support multiple frameworks (PyTorch and TensorFlow implementations)

### Homework Assignments

Homework assignments build upon seminar content and challenge students to:

1. Implement more complex versions of algorithms
2. Apply techniques to real-world datasets
3. Experiment with model architectures and hyperparameters
4. Evaluate and analyze model performance

Sources: [README.md:11-12](), [README.md:16-17](), [README.md:21-22](), [README.md:26-27](), [README.md:31](), [README.md:36](), [README.md:40](), [README.md:44](), [README.md:48](), [README.md:52]()

## Datasets

The course utilizes several datasets across different modules:

1. **CONLL/WNUT**: Named entity recognition datasets
2. **SQuAD**: Stanford Question Answering Dataset for reading comprehension
3. **ArXiv Papers**: Scientific paper corpus for language modeling
4. **Multilingual Word Pairs**: For cross-lingual word embedding tasks

### Dataset Usage by Topic

| Dataset | Primary Usage | Associated Weeks |
|---------|---------------|-----------------|
| CONLL/WNUT | Named Entity Recognition | Week 05, Week 09 |
| SQuAD | Question Answering | Week 05, Week 11 |
| ArXiv Papers | Scientific Text Generation | Week 03, Week 06 |
| Multilingual Word Pairs | Cross-lingual Embeddings | Week 01 |
| Toxic Comments | Text Classification | Week 02 |
| Parallel Corpora | Machine Translation | Week 04 |

Sources: [README.md:12](), [README.md:17](), [README.md:22](), [README.md:27]()

## External References

The course provides various external references to supplement the core materials:

1. **Research Papers**: Foundation papers for key NLP algorithms and techniques
2. **Books**: Comprehensive textbooks on NLP and machine learning
3. **Websites & Tutorials**: Additional online resources for extended learning
4. **Video Lectures**: Recorded presentations by field experts

### Interactive Lecture Materials

The course particularly emphasizes the interactive lecture materials available at [lena-voita.github.io](https://lena-voita.github.io/nlp_course.html), which provide:

- In-depth explanations of concepts
- Interactive visualizations
- Practical implementation details
- Analysis and interpretability insights

Sources: [README.md:10](), [README.md:15](), [README.md:20](), [README.md:25](), [README.md:30]()

## Technical Support Resources

The course provides several channels for technical support and troubleshooting:

1. **GitHub Issues**: Technical issues, bug reports, and feature requests can be submitted via the [issues page](https://github.com/yandexdataschool/nlp_course/issues)
2. **Installation Thread**: A dedicated [thread](https://github.com/yandexdataschool/nlp_course/issues/1) for library installation and environment setup issues
3. **Course Staff**: A team of instructors and TAs available to assist with course-related questions

```mermaid
flowchart TB
    subgraph "Support Channels"
        GI["GitHub Issues"]
        IT["Installation Thread"]
        CS["Course Staff"]
    end
    
    subgraph "Issue Types"
        TE["Technical Issues"]
        BG["Bug Reports"]
        ID["Improvement Ideas"]
        CT["Contribution Proposals"]
        IS["Installation Support"]
    end
    
    TE --> GI
    BG --> GI
    ID --> GI
    CT --> GI
    IS --> IT
    
    GI --> CS
    IT --> CS
```

Sources: [README.md:4-5](), [README.md:57-64]()

## Course Contributors

The course materials are developed and maintained by a team of contributors:

1. **Course Author**: Elena Voita
2. **Lecturers**: Mikhail Diskin, Ignat Romanov, Ruslan Svirschevski
3. **Course Admin**: Valentina Broner (for on-campus students)
4. **Additional Contributors**: Boris Kovarsky, David Talbot, Sergey Gubanov, Just Heuristic
5. **Volunteers**: 30+ contributors who refined notebooks and course materials
6. **Teaching Assistants**: Multiple TAs who grade homework submissions

Sources: [README.md:57-64]()