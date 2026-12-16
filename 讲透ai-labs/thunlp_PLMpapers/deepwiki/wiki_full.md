# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides an introduction to the PLMpapers repository, a comprehensive collection of research papers focused on Pre-trained Language Models (PLMs) in the field of Natural Language Processing.

## Repository Purpose and Scope

The PLMpapers repository serves as a centralized resource for researchers and practitioners interested in Pre-trained Language Models. It compiles must-read papers on PLMs, showcases their relationships through visual diagrams, and tracks the evolution of this rapidly developing field. The repository has been maintained since 2018, when PLMs began achieving significant success in NLP tasks.

For specific details about individual PLM models, see [Pre-trained Language Models](#2).
For in-depth coverage of various PLM research directions, see [PLM Research Areas](#3).
For prompt-based tuning techniques, see [Prompt-based Tuning](#3.4).

Sources: [README.md:1-11]()

## Repository Organization

The PLMpapers repository is structured as a curated academic resource, organized into the following major sections:

### Repository Structure Diagram

```mermaid
flowchart TD
    repo["PLMpapers Repository"]
    
    repo --> papers["Research Papers"]
    repo --> resources["Resources & Tutorials"]
    repo --> openPLMs["Open-Source PLMs"]
    
    papers --> modelPapers["PLM Models"]
    papers --> compressionPapers["Model Compression & Acceleration"]
    papers --> analysisPapers["Model Analysis"]
    papers --> finetuningPapers["Finetuning & Adaptation"]
    papers --> promptPapers["Prompt-based Tuning"]
    
    modelPapers --> foundationalModels["Foundational Models (BERT, GPT, etc.)"]
    modelPapers --> multimodalModels["Multimodal PLMs (VisualBERT, etc.)"]
    modelPapers --> multilingualModels["Multilingual PLMs (XLM, etc.)"]
    
    resources --> surveys["Survey Papers"]
    resources --> tools["Tools & Libraries (Transformers)"]
```

Sources: [README.md:25-163]()

## PLM Research Areas

The repository categorizes research papers into several key areas that reflect the main directions in PLM development:

### PLM Research Domains

```mermaid
graph TD
    PLM["Pre-trained Language Models Research"]
    PLM --> Models["PLM Model Architectures"]
    PLM --> Compression["Model Compression & Acceleration"]
    PLM --> Analysis["Model Analysis"]
    PLM --> Finetuning["Finetuning & Adaptation"]
    PLM --> Prompt["Prompt-based Tuning"]

    Models --> FoundationalModels["Foundational Models"]
    Models --> CrossLingual["Cross-lingual Models"]
    Models --> Multimodal["Multimodal Models"]
    
    FoundationalModels --> ELMo["ELMo"]
    FoundationalModels --> ULMFiT["ULMFiT"]
    FoundationalModels --> BERT["BERT"]
    FoundationalModels --> GPT["GPT Family"]
    
    Compression --> KD["Knowledge Distillation"]
    Compression --> WeightReduce["Parameter Reduction"]
    Compression --> StructCompress["Structural Compression"]
    
    Analysis --> AttnAnalysis["Attention Analysis"]
    Analysis --> LingAnalysis["Linguistic Knowledge"]
    Analysis --> RepAnalysis["Representation Analysis"]
    
    Finetuning --> Domain["Domain Adaptation"]
    Finetuning --> Task["Task Adaptation"]
    
    Prompt --> ManualPrompt["Manual Prompting"]
    Prompt --> AutoPrompt["Automatic Prompting"]
    Prompt --> SoftPrompt["Soft Prompting"]
```

Sources: [README.md:25-78](), [README.md:79-102](), [README.md:104-148](), [README.md:150-158](), [README.md:160-162]()

## Evolution of PLMs

The following diagram illustrates the chronological development of key PLMs from 2018 to 2021:

### PLM Evolution Timeline

```mermaid
flowchart LR
    ELMo["ELMo (2018)"] --> BERT["BERT (2018)"]
    ULMFiT["ULMFiT (2018)"] --> BERT
    GPT["GPT (2018)"] --> GPT2["GPT-2 (2019)"]
    
    BERT --> RoBERTa["RoBERTa (2019)"]
    BERT --> ELECTRA["ELECTRA (2020)"]
    BERT --> ALBERT["ALBERT (2020)"]
    BERT --> SpanBERT["SpanBERT (2019)"]
    
    BERT --> XLM["XLM (2019)"]
    XLM --> CPM1["CPM-1 (2020)"]
    CPM1 --> CPM2["CPM-2 (2021)"]
    
    BERT --> BART["BART (2019)"]
    BERT --> T5["T5 (2019)"]
```

Sources: [README.md:25-61]()

## PLM Architectural Categories

PLMs can be categorized based on their architecture and pre-training objectives:

### PLM Architecture Types

```mermaid
flowchart TD
    PLM["Pre-trained Language Models"]
    
    PLM --> AR["Autoregressive Models"]
    PLM --> MLM["Masked Language Models"]
    PLM --> Seq2Seq["Sequence-to-Sequence Models"]
    
    AR --> GPT["GPT Family (OpenAI)"]
    AR --> XLNet["XLNet"]
    
    MLM --> BERT["BERT Family (Google)"]
    MLM --> RoBERTa["RoBERTa (Facebook)"]
    MLM --> ALBERT["ALBERT (Google)"]
    MLM --> ELECTRA["ELECTRA"]
    
    Seq2Seq --> T5["T5 (Google)"]
    Seq2Seq --> BART["BART (Facebook)"]
    Seq2Seq --> MASS["MASS (Microsoft)"]
    
    BERT --> Multimodal["Multimodal Extensions"]
    BERT --> Multilingual["Multilingual Extensions"]
    BERT --> KnowledgeEnhanced["Knowledge-Enhanced Extensions"]
    
    Multimodal --> VisualBERT["VisualBERT"]
    Multimodal --> ViLBERT["ViLBERT"]
    Multimodal --> LXMERT["LXMERT"]
    
    Multilingual --> mBERT["Multilingual BERT"]
    Multilingual --> XLM["XLM"]
    
    KnowledgeEnhanced --> ERNIE_THU["ERNIE (Tsinghua)"]
    KnowledgeEnhanced --> KBERT["K-BERT"]
```

Sources: [README.md:25-61]()

## Open PLMs Released by THUNLP

The repository maintainers (THUNLP) have developed and released several open-source PLMs:

| Model Name | Description | Release Year | Resources |
|------------|-------------|--------------|-----------|
| CPM-2 | Cost-Effective Pre-trained Language Models | 2021 | Model & Code available |
| CPM-1 | Chinese Pre-trained Language Model | 2020 | Model, Code & Paper available |
| OpenCLap | Open-source Chinese Language Pre-Trained Model Zoo | 2019 | GitHub repository |

For more detailed information about these models and other open PLMs, see [Open PLMs](#2.1).

Sources: [README.md:13-19]()

## Repository Contributors and License

The PLMpapers repository is maintained by researchers from THUNLP (Tsinghua University Natural Language Processing Group), primarily contributed to by Xiaozhi Wang and Zhengyan Zhang. The repository and its contents are available under the MIT License, which permits free use, modification, and distribution with proper attribution.

Sources: [README.md:3](), [LICENSE:1-21]()

---

# Page: PLM Families and Relationships

# PLM Families and Relationships

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PLMfamily.jpg](PLMfamily.jpg)
- [PLMfamily.pptx](PLMfamily.pptx)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a visual overview of the major Pre-trained Language Model (PLM) families and their relationships. It maps the evolutionary development of PLMs, illustrates their architectural differences, and shows how various model types have influenced each other. For specific details on individual model implementations, see [Foundational PLM Models](#2.2), and for applications in multilingual or multimodal contexts, see [Multilingual PLMs](#2.4) and [Multimodal PLMs](#2.3).

Sources: [README.md:5-10]()

## Evolution of PLM Families

Pre-trained Language Models have evolved rapidly since 2018, with each new model building upon or diverging from previous architectures. The diagram below illustrates the chronological evolution and relationships between major PLM families.

```mermaid
graph TD
    subgraph "2015-2017: Early Foundations"
        SSL["Semi-supervised Sequence Learning (2015)"]
        C2V["context2vec (2016)"]
        PTSEQ["Pre-trained seq2seq (2017)"]
    end

    subgraph "2018: First Generation PLMs"
        ELMO["ELMo (2018)"]
        ULMFiT["ULMFiT (2018)"]
        GPT1["GPT (2018)"]
        BERT["BERT (2018)"]
    end

    subgraph "2019: Refinement & Specialization"
        GPT2["GPT-2 (2019)"]
        XLNET["XLNet (2019)"]
        ROBERTA["RoBERTa (2019)"]
        ERNIE_T["ERNIE-Tsinghua (2019)"]
        ERNIE_B["ERNIE-Baidu (2019)"]
        XLM["XLM (2019)"]
        SPANBERT["SpanBERT (2019)"]
        T5["T5 (2019)"]
        BART["BART (2019)"]
        UNILM["UniLM (2019)"]
    end

    subgraph "2020-Present: Advanced Architectures"
        ELECTRA["ELECTRA (2020)"]
        ALBERT["ALBERT (2020)"]
        CPM["CPM-1 (2020)"]
        CPM2["CPM-2 (2021)"]
    end

    SSL --> ELMO
    C2V --> ELMO
    ELMO --> BERT
    ULMFiT --> BERT
    ULMFiT --> GPT1
    GPT1 --> GPT2
    GPT1 --> XLNET
    BERT --> ROBERTA
    BERT --> ERNIE_T
    BERT --> ERNIE_B
    BERT --> XLM
    BERT --> SPANBERT
    BERT --> UNILM
    BERT --> T5
    BERT --> BART
    BERT --> ELECTRA
    BERT --> ALBERT
    ROBERTA --> CPM
    CPM --> CPM2
```

Sources: [README.md:25-78]()

## Architectural Taxonomy

PLMs can be categorized based on their architectural design and pre-training objectives. This taxonomy helps understand the fundamental differences between model families.

```mermaid
graph TD
    subgraph "PLM Architectural Taxonomy"
        ROOT["Pre-trained Language Models"]
        
        ROOT --> ENC["Encoder-only Models"]
        ROOT --> DEC["Decoder-only Models"]
        ROOT --> ENCDEC["Encoder-Decoder Models"]
        
        ENC --> MLM["Masked Language Modeling"]
        ENC --> RTD["Replaced Token Detection"]
        
        MLM --> BERT_FAMILY["BERT Family
        BERT, RoBERTa, ERNIE, SpanBERT, ALBERT"]
        
        RTD --> ELECTRA_MODELS["ELECTRA Models"]
        
        DEC --> AR["Autoregressive Models"]
        AR --> GPT_FAMILY["GPT Family
        GPT, GPT-2"]
        AR --> XLNET_MODELS["XLNet Models"]
        
        ENCDEC --> DAE["Denoising Autoencoder"]
        ENCDEC --> SEQ2SEQ["Sequence-to-Sequence"]
        
        DAE --> BART_MODELS["BART Models"]
        SEQ2SEQ --> T5_MODELS["T5 Models"]
        SEQ2SEQ --> MASS_MODELS["MASS Models"]
        
        ENC -.-> SPECIAL["Specialized Variants"]
        DEC -.-> SPECIAL
        ENCDEC -.-> SPECIAL
        
        SPECIAL --> MULTI["Multilingual PLMs
        XLM, mBERT"]
        SPECIAL --> MODAL["Multimodal PLMs
        VisualBERT, ViLBERT, LXMERT"]
        SPECIAL --> DOMAIN["Domain-specific PLMs
        SciBERT, BioBERT"]
    end
```

Sources: [README.md:25-78]()

## Model Families and Their Key Innovations

This table summarizes the major PLM families and their distinctive characteristics:

| Family | Key Representative Models | Pre-training Objective | Notable Innovations |
|--------|---------------------------|------------------------|---------------------|
| BERT | BERT, RoBERTa, ALBERT, SpanBERT, ERNIE | Masked Language Modeling | Bidirectional representations, NSP/SOP tasks |
| GPT | GPT, GPT-2 | Autoregressive Language Modeling | Left-to-right generation, zero-shot task learning |
| XLNet | XLNet | Permutation Language Modeling | Combines autoregressive modeling with bidirectional context |
| T5/BART | T5, BART | Sequence-to-Sequence, Denoising | Text-to-text framework, span corruption, document reconstruction |
| ELECTRA | ELECTRA | Replaced Token Detection | Generator-discriminator architecture, token replacement task |
| Multilingual | XLM, mBERT | Cross-lingual MLM | Shared vocabulary, parallel data training |
| Multimodal | VisualBERT, ViLBERT, LXMERT | Multi-modal alignment | Vision-language alignment, cross-modal representations |

Sources: [README.md:25-78]()

## Open PLMs from THUNLP

THUNLP has contributed several open-source PLMs to the research community:

```mermaid
graph LR
    subgraph "THUNLP Open PLM Contributions"
        THUNLP["THUNLP PLM Repositories"]
        THUNLP --> CPM1["CPM-1 (2020)
        Chinese Pre-trained Language Model"]
        THUNLP --> CPM2["CPM-2 (2021)
        Cost-Effective Pre-trained Language Models"]
        THUNLP --> OPENCLAP["OpenCLaP (2019)
        Open-source Chinese Language Pre-trained Model Zoo"]
        THUNLP --> ERNIE["ERNIE-Tsinghua (2019)
        Enhanced Language Representation with Informative Entities"]
    end
```

Sources: [README.md:13-19](), [README.md:35]()

## Research Focus Areas in PLM Development

The repository organizes research papers into several focus areas that represent different aspects of PLM development and application:

```mermaid
mindmap
    root(("PLM Research
    Areas"))
        Models
            BERT-based
            GPT-based
            T5/BART
            Specialized
        Compression & Acceleration
            Knowledge Distillation
                TinyBERT
                DistilBERT
            Parameter Reduction
                ALBERT
            Pruning & Quantization
        Analysis
            Attention Mechanisms
            Linguistic Capabilities
            Representation Learning
        Finetuning & Adaptation
            Domain Adaptation
            Task-specific Tuning
        Prompt-based Tuning
            Manual Prompts
            Automatic Prompts
            Soft Prompts
```

Sources: [README.md:25-162]()

## Relationships Between PLM Architecture Types

This diagram illustrates the relationship between different architectural approaches in PLMs and how they process information:

```mermaid
flowchart LR
    subgraph "Information Flow Patterns"
        INPUT["Input Text"] --> PREPROC["Tokenization & Embedding"]
        
        PREPROC --> ENCODER["Encoder Architecture
        (BERT, RoBERTa, ALBERT)"]
        PREPROC --> DECODER["Decoder Architecture
        (GPT, GPT-2)"]
        PREPROC --> ENCDEC["Encoder-Decoder Architecture
        (T5, BART)"]
        
        ENCODER --> BIDIR["Bidirectional Context"]
        DECODER --> UNIDIR["Unidirectional Context"]
        ENCDEC --> SEQ2SEQ["Sequence Transformation"]
        
        BIDIR --> ENCAPP["Applications:
        Classification, NER, QA"]
        UNIDIR --> DECAPP["Applications:
        Text Generation, Completion"]
        SEQ2SEQ --> EDAPP["Applications:
        Summarization, Translation"]
    end
```

Sources: [README.md:25-78]()

## References and Further Reading

For a comprehensive understanding of PLMs, refer to the survey paper:

"Pre-Trained Models: Past, Present and Future" by Han et al. (2021)

The repository maintains extensive lists of papers organized by research focus areas:
- PLM Models [README.md:25-78]()
- Model Compression & Acceleration [README.md:79-102]()
- Model Analysis [README.md:104-148]()
- Finetuning & Adaptation [README.md:150-158]()
- Prompt-based Tuning [README.md:160-162]()

For implementation details and tools, see [Tools and Libraries](#4.2).

Sources: [README.md:21-23](), [README.md:165-167]()

---

# Page: Pre-trained Language Models

# Pre-trained Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Pre-trained Language Models (PLMs) are a foundational technology in modern Natural Language Processing. This page provides an overview of the main PLM models tracked in the PLMpapers repository, explaining their evolution, key architectures, and general taxonomy. For more specific information on subcategories of PLMs, see [Open PLMs](#2.1), [Foundational PLM Models](#2.2), [Multimodal PLMs](#2.3), and [Multilingual PLMs](#2.4).

## Introduction to Pre-trained Language Models

Pre-trained Language Models have revolutionized NLP since their emergence in 2018. These models are initially trained on large-scale unlabeled text data using self-supervised learning objectives. The resulting models capture rich linguistic knowledge and contextual representations that can be transferred to downstream tasks through fine-tuning or other adaptation techniques.

The key advantages of PLMs include:
- Reduced need for labeled data in downstream tasks
- Strong transfer learning capabilities
- State-of-the-art performance across various NLP benchmarks
- Ability to capture contextual representations of language

The PLMpapers repository maintains a curated collection of research papers that track the rapid development of PLMs and their applications.

Sources: [README.md:5-11]()

## PLM Family Taxonomy

Pre-trained Language Models can be organized into several major categories based on their architecture, pre-training objectives, and capabilities:

```mermaid
graph TD
    PLM["Pre-trained Language Models"]
    PLM --> Foundation["Foundational Models"]
    PLM --> OpenPLM["Open PLMs"]
    PLM --> Multimodal["Multimodal PLMs"]
    PLM --> Multilingual["Multilingual PLMs"]
    
    Foundation --> AR["Autoregressive Models"]
    Foundation --> Bidirectional["Bidirectional Models"]
    Foundation --> Seq2Seq["Sequence-to-Sequence Models"]
    
    AR --> GPT["GPT Family (Lines 32, 34)"]
    
    Bidirectional --> BERT["BERT (Line 33)"]
    Bidirectional --> RoBERTa["RoBERTa (Line 43)"]
    Bidirectional --> ALBERT["ALBERT (Line 90)"]
    Bidirectional --> ELECTRA["ELECTRA (Line 62)"]
    Bidirectional --> SpanBERT["SpanBERT (Line 44)"]
    
    Seq2Seq --> T5["T5 (Line 60)"]
    Seq2Seq --> BART["BART (Line 61)"]
    Seq2Seq --> MASS["MASS (Line 40)"]
    
    OpenPLM --> CPM1["CPM-1 (Line 18)"]
    OpenPLM --> CPM2["CPM-2 (Line 17)"]
    OpenPLM --> OpenCLaP["OpenCLaP (Line 19)"]
    
    Multimodal --> VL["Vision-Language Models"]
    VL --> VisualBERT["VisualBERT (Line 46)"]
    VL --> ViLBERT["ViLBERT (Line 47)"]
    VL --> LXMERT["LXMERT (Line 49)"]
    VL --> UNITER["UNITER (Line 58)"]
    VL --> VideoBERT["VideoBERT (Line 48)"]
    
    Multilingual --> XLM["XLM (Line 38)"]
    Multilingual --> mBERT["Multilingual BERT (Line 117)"]
```

Sources: [README.md:25-61](), [README.md:13-19](), [README.md:46-51](), [README.md:38](), [README.md:117]()

## Evolution of PLM Models

The field of PLMs has evolved rapidly since 2018, with several distinct generations of models introducing increasingly sophisticated architectures and training methods:

```mermaid
timeline
    title Evolution of Pre-trained Language Models
    
    section 2018: First Generation
        ELMo : "Contextualized word embeddings with BiLSTM (Line 30)"
        ULMFiT : "Transfer learning for NLP tasks (Line 31)"
        GPT : "Unidirectional Transformer decoder (Line 32)"
        BERT : "Bidirectional Transformer encoder (Line 33)"
    
    section 2019: Refinement
        GPT-2 : "Scaled-up GPT with 1.5B parameters (Line 34)"
        RoBERTa : "Optimized BERT with improved training (Line 43)"
        XLNet : "Permutation-based language modeling (Line 42)"
        ERNIE : "Entity-enhanced representations (Lines 35-36)"
        SpanBERT : "Span-based pretraining (Line 44)"
        XLM : "Cross-lingual language model (Line 38)"
        T5 : "Text-to-Text Transfer Transformer (Line 60)"
        BART : "Denoising sequence-to-sequence (Line 61)"
    
    section 2020: Efficiency & Specialization
        ELECTRA : "Replaced token detection (Line 62)"
        ALBERT : "Parameter-efficient BERT variant (Line 90)"
        CPM-1 : "Chinese Pre-trained Language Model (Line 18)"
    
    section 2021: Scaling
        CPM-2 : "Cost-Effective Pre-trained Language Model (Line 17)"
```

Sources: [README.md:25-61](), [README.md:13-19]()

## Pre-training Paradigms

Different PLMs employ various pre-training objectives that fundamentally shape their architecture and capabilities. The three primary paradigms are:

### 1. Autoregressive Language Modeling

Exemplified by the GPT family, these models predict the next token in a sequence conditioning only on previous tokens using a unidirectional (left-to-right) attention mechanism.

```
Input: "The cat sat on the"
Task: Predict the next word → "mat"
```

Key models: GPT, GPT-2, XLNet (with permutation-based approach)

### 2. Masked Language Modeling

Led by BERT and its variants, these models randomly mask tokens in the input and train the model to predict the original tokens using bidirectional context.

```
Input: "The cat [MASK] on the mat"
Task: Predict the masked word → "sat"
```

Key models: BERT, RoBERTa, ALBERT, ELECTRA (with replaced token detection)

### 3. Sequence-to-Sequence Pre-training

Models like T5 and BART use encoder-decoder architectures with various pre-training objectives such as span corruption and denoising.

```
Input: "The cat [SPAN] the mat"
Task: Reconstruct → "The cat sat on the mat"
```

Key models: T5, BART, MASS

Sources: [README.md:32-34](), [README.md:33](), [README.md:60-61]()

## Model Architecture Relationships

The following diagram illustrates how different PLM architectures relate to each other and the Transformer architecture they're built upon:

```mermaid
flowchart TD
    subgraph "Transformer Architecture"
        Transformer["Transformer (Vaswani et al., 2017)"]
        Transformer --> Encoder["Encoder Stack"]
        Transformer --> Decoder["Decoder Stack"]
    end
    
    subgraph "PLM Architectures"
        Encoder --> BidirectionalModels["Bidirectional Encoder Models"]
        Decoder --> ARModels["Autoregressive Decoder Models"]
        
        BidirectionalModels --> BERT["BERT (Devlin et al., 2019)
        README.md:Line 33"]
        
        ARModels --> GPT["GPT (Radford et al., 2018)
        README.md:Line 32"]
        
        BERT --> BERTVariants["BERT Variants"]
        BERTVariants --> RoBERTa["RoBERTa
        Line 43"]
        BERTVariants --> ALBERT["ALBERT
        Line 90"]
        BERTVariants --> SpanBERT["SpanBERT
        Line 44"]
        BERTVariants --> ERNIE["ERNIE
        Lines 35-36"]
        
        GPT --> GPT2["GPT-2
        Line 34"]
        
        Encoder --> EncoderDecoder["Encoder-Decoder Models"]
        Decoder --> EncoderDecoder
        
        EncoderDecoder --> T5["T5
        Line 60"]
        EncoderDecoder --> BART["BART
        Line 61"]
        EncoderDecoder --> MASS["MASS
        Line 40"]
    end
    
    subgraph "Specialization"
        BERT --> MultimodalBERT["Multimodal BERT Variants"]
        BERT --> MultilingualBERT["Multilingual BERT Variants"]
        
        MultimodalBERT --> VisualBERT["VisualBERT
        Line 46"]
        MultimodalBERT --> ViLBERT["ViLBERT
        Line 47"]
        MultimodalBERT --> LXMERT["LXMERT
        Line 49"]
        
        MultilingualBERT --> mBERT["Multilingual BERT
        Line 117"]
        MultilingualBERT --> XLM["XLM
        Line 38"]
    end
```

Sources: [README.md:30-61](), [README.md:90](), [README.md:46-50](), [README.md:117]()

## Open PLMs

The repository tracks several open-source PLMs released by research institutions:

| Model | Description | Reference |
|-------|-------------|-----------|
| CPM-2 | Cost-Effective Pre-trained Language Model (2021) | [README.md:17]() |
| CPM-1 | Chinese Pre-trained Language Model (2020) | [README.md:18]() |
| OpenCLaP | Open-source Chinese Language Pre-Trained Model Zoo (2019) | [README.md:19]() |

For more detailed information on these and other open PLMs, see the [Open PLMs](#2.1) page.

Sources: [README.md:13-19]()

## PLM Research Areas

While this page focuses on the models themselves, research on PLMs spans several important dimensions:

```mermaid
mindmap
    root(("PLM Research"))
        Models
            Architecture_Design
            Scaling_Techniques
            Pre-training_Objectives
        Compression_and_Efficiency
            Knowledge_Distillation
            Weight_Pruning
            Quantization
        Analysis
            Attention_Analysis
            Linguistic_Knowledge
            Representation_Properties
        Adaptation
            Fine-tuning_Methods
            Domain_Adaptation
            Prompt-based_Tuning
```

For details on these research directions, see [PLM Research Areas](#3).

Sources: [README.md:79-164]()

## Applications

PLMs have become foundational technologies for a wide range of NLP tasks. The following table summarizes the key application areas covered in the tracked papers:

| Application Area | Description | Representative Models |
|-----------------|-------------|------------------------|
| Text Classification | Sentiment analysis, topic classification | BERT, RoBERTa |
| Sequence Labeling | Named entity recognition, part-of-speech tagging | BERT, ALBERT |
| Question Answering | Extractive and generative QA | BERT, T5, GPT |
| Text Generation | Summarization, story generation | GPT-2, BART, T5 |
| Machine Translation | Cross-lingual text translation | XLM, T5 |
| Multimodal Tasks | Image captioning, visual question answering | VisualBERT, LXMERT |

Sources: [README.md:46-51](), [README.md:60-61](), [README.md:34](), [README.md:38]()

## Research Surveys

For a comprehensive overview of PLMs, refer to the survey paper:

"Pre-Trained Models: Past, Present and Future" by Han et al. (2021)

This survey provides a thorough review of PLM development, methodologies, and future directions.

Sources: [README.md:23]()

---

# Page: Open PLMs

# Open PLMs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Open Pre-trained Language Models (PLMs) are publicly accessible language models that researchers and developers can freely use, modify, and build upon. This page documents the open-source PLMs released by THUNLP (Tsinghua University Natural Language Processing Lab) and related organizations.

For information about foundational PLM models like BERT, GPT, ELMo, and others, see [Foundational PLM Models](#2.2).

## Overview of THUNLP's Open PLM Initiatives

THUNLP has been actively developing and releasing open-source PLMs since 2019, with a particular focus on Chinese language resources. The repository tracks three main open PLM projects developed by THUNLP:

```mermaid
timeline
    title Evolution of THUNLP Open Pre-trained Language Models
    
    section 2019
        OpenCLaP : Open-source Chinese Language Pre-Trained Model Zoo
    
    section 2020
        CPM-1 : Chinese Pre-trained Language Model
    
    section 2021
        CPM-2 : Cost-Effective Pre-trained Language Models
```

Sources: [README.md:15-19]()

## Available Open PLM Resources

These three PLM projects represent THUNLP's contributions to the open-source pre-trained language model ecosystem:

```mermaid
graph TD
    subgraph "THUNLP_Open_PLMs"
        TH["THUNLP"] --> CPM2["CPM-2 (2021)"]
        TH --> CPM1["CPM-1 (2020)"]
        TH --> OCL["OpenCLaP (2019)"]
    end
    
    CPM2 --> CPM2Repo["TsinghuaAI/CPM-2 Repository"]
    
    CPM1 --> CPM1Repo["TsinghuaAI/CPM-Generate Repository"]
    CPM1 --> CPM1Paper["Research Paper (arXiv:2012.00413)"]
    
    OCL --> OCLRepo["thunlp/OpenCLaP Repository"]
```

Sources: [README.md:15-19]()

## CPM-2 (2021)

CPM-2 stands for "Cost-Effective Pre-trained Language Models" and was released in 2021. As the name suggests, this project focuses on developing pre-trained language models with improved computational efficiency while maintaining strong performance.

The model and associated code are available through the TsinghuaAI/CPM-2 repository. CPM-2 represents THUNLP's most recent contribution to open PLMs at the time of the repository's documentation.

Sources: [README.md:17]()

## CPM-1 (2020)

CPM-1 or "Chinese Pre-trained Language Model" was released in 2020. This model represents a significant effort in pre-training language models specifically for Chinese text processing and generation.

The model is more comprehensively documented than CPM-2, with both implementation code and a research paper. The code is available in the TsinghuaAI/CPM-Generate repository, while the research paper is published as arXiv:2012.00413.

Sources: [README.md:18]()

## OpenCLaP (2019)

OpenCLaP, which stands for "Open-source Chinese Language Pre-Trained Model Zoo," was released in 2019. This was THUNLP's earliest documented open PLM initiative, providing a collection of pre-trained models specialized for Chinese language processing.

The model collection is available through the thunlp/OpenCLaP repository. As its name indicates, it focuses on creating accessible pre-trained model resources for Chinese language processing tasks.

Sources: [README.md:19]()

## Comparison of THUNLP's Open PLMs

The following table summarizes the key information about THUNLP's open PLM resources and how to access them:

| Model | Year | Description | Repository Reference | Additional Resources |
|-------|------|-------------|---------------------|----------------------|
| CPM-2 | 2021 | Cost-Effective Pre-trained Language Models | TsinghuaAI/CPM-2 | - |
| CPM-1 | 2020 | Chinese Pre-trained Language Model | TsinghuaAI/CPM-Generate | Research paper (arXiv:2012.00413) |
| OpenCLaP | 2019 | Open-source Chinese Language Pre-Trained Model Zoo | thunlp/OpenCLaP | - |

Sources: [README.md:15-19]()

## Position in the PLM Ecosystem

THUNLP's open PLMs exist within the broader ecosystem of pre-trained language models. The following diagram illustrates their relationship to other PLM categories:

```mermaid
flowchart TD
    subgraph "PLM_Research_Categories"
        PLMs["Pre-trained Language Models"]
        
        PLMs --> OpenPLMs["Open PLM Research"]
        PLMs --> FoundationalModels["Foundational Models"]
        PLMs --> MultimodalPLMs["Multimodal PLMs"]
        PLMs --> MultilingualPLMs["Multilingual PLMs"]
        
        OpenPLMs --> THUNLPModels["THUNLP Open PLMs"]
        
        THUNLPModels --> OCL["OpenCLaP (2019)"]
        THUNLPModels --> CPM1["CPM-1 (2020)"]
        THUNLPModels --> CPM2["CPM-2 (2021)"]
        
        FoundationalModels --> BERT["BERT Family"]
        FoundationalModels --> GPT["GPT Family"]
        FoundationalModels --> T5["T5/BART Family"]
        
        MultilingualPLMs -.-> CPM1["Chinese Focus"]
        MultilingualPLMs -.-> OCL["Chinese Focus"]
    end
```

Sources: [README.md:15-19]()

The THUNLP open PLM initiatives represent important contributions to the PLM ecosystem, particularly for Chinese language processing. They provide researchers and developers with freely accessible resources to build upon, facilitating further advancements in natural language processing.

---

# Page: Foundational PLM Models

# Foundational PLM Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PLMfamily.pptx](PLMfamily.pptx)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the pioneering Pre-trained Language Models (PLMs) that established the field between 2018-2020. These foundational models revolutionized NLP by demonstrating the effectiveness of large-scale unsupervised pre-training followed by task-specific fine-tuning. For information about multimodal variants, see [Multimodal PLMs](#2.3), for multilingual models, see [Multilingual PLMs](#2.4), and for compression techniques, see [Model Compression & Acceleration](#3.1).

Sources: [README.md:5-11]()

## Timeline of Foundational PLMs

```mermaid
timeline
    title Evolution of Foundational Pre-trained Language Models
    
    section 2018
        ELMo : Contextualized word embeddings using BiLSTM
        ULMFiT : Transfer learning framework for NLP
        GPT : Unidirectional Transformer pre-training
        BERT : Bidirectional Transformer pre-training
    
    section 2019
        GPT-2 : Scaled up GPT (1.5B parameters)
        RoBERTa : Optimized BERT training
        XLNet : Permutation-based bidirectional pre-training
        T5 : Text-to-Text Transfer Transformer
        BART : Denoising sequence-to-sequence pre-training
    
    section 2020
        ELECTRA : Replaced token detection pre-training
        ALBERT : Parameter-efficient BERT variant
```

Sources: [README.md:30-62]()

## Paper References in PLMpapers Repository

This diagram shows how foundational PLM models are represented as paper references in the PLMpapers repository:

```mermaid
graph LR
    README["README.md"]
    
    README --> ELMoPaper["Line 30: ELMo Paper
    Deep contextualized word
    representations"]
    
    README --> ULMFiTPaper["Line 31: ULMFiT Paper
    Universal Language Model
    Fine-tuning for Text Classification"]
    
    README --> GPTPaper["Line 32: GPT Paper
    Improving Language Understanding
    by Generative Pre-Training"]
    
    README --> BERTPaper["Line 33: BERT Paper
    Pre-training of Deep Bidirectional
    Transformers for Language Understanding"]
    
    README --> GPT2Paper["Line 34: GPT-2 Paper
    Language Models are
    Unsupervised Multitask Learners"]
    
    README --> T5Paper["Line 60: T5 Paper
    Exploring the Limits of Transfer
    Learning with a Unified Text-to-Text Transformer"]
    
    README --> BARTPaper["Line 61: BART Paper
    Denoising Sequence-to-Sequence Pre-training"]
```

Sources: [README.md:30-37](), [README.md:60-61]()

## Key Architectural Paradigms

```mermaid
graph TD
    PLM["Pre-trained Language Models"]
    
    PLM --> Unidirectional["Unidirectional Models"]
    PLM --> Bidirectional["Bidirectional Models"] 
    PLM --> Seq2Seq["Sequence-to-Sequence Models"]
    PLM --> FeatureBased["Feature-based Approaches"]
    
    Unidirectional --> GPT["GPT (2018)
    README.md Line 32"]
    Unidirectional --> GPT2["GPT-2 (2019)
    README.md Line 34"]
    
    Bidirectional --> BERT["BERT (2018)
    README.md Line 33"]
    Bidirectional --> RoBERTa["RoBERTa (2019)
    README.md Line 43"]
    Bidirectional --> ALBERT["ALBERT (2020)
    README.md Line 90"]
    Bidirectional --> ELECTRA["ELECTRA (2020)
    README.md Line 62"]
    
    Seq2Seq --> T5["T5 (2019)
    README.md Line 60"]
    Seq2Seq --> BART["BART (2019)
    README.md Line 61"]
    
    FeatureBased --> ELMo["ELMo (2018)
    README.md Line 30"]
```

Sources: [README.md:30-37](), [README.md:43-44](), [README.md:60-62](), [README.md:90]()

## Key Foundational Models

### Unidirectional Models

#### GPT (Generative Pre-Training)
Introduced by OpenAI in 2018, GPT was among the first to apply the Transformer architecture to language model pre-training. It uses a unidirectional approach, predicting each token based only on previous context, and established the two-stage paradigm of unsupervised pre-training followed by supervised fine-tuning.

**Paper Reference**: "Improving Language Understanding by Generative Pre-Training" (Radford et al., 2018)

Sources: [README.md:32]()

#### GPT-2
A scaled-up successor to GPT with 1.5B parameters, GPT-2 demonstrated impressive zero-shot capabilities across various tasks without specific fine-tuning. It highlighted the importance of scale in language modeling.

**Paper Reference**: "Language Models are Unsupervised Multitask Learners" (Radford et al., 2019)

Sources: [README.md:34]()

### Bidirectional Models

#### BERT (Bidirectional Encoder Representations from Transformers)
BERT represented a major advance by enabling bidirectional context modeling using masked language modeling (MLM) and next sentence prediction (NSP) pre-training objectives. Its strong performance across various NLP benchmarks established it as a critical baseline model.

**Paper Reference**: "BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding" (Devlin et al., 2019)

Sources: [README.md:33]()

#### RoBERTa (Robustly Optimized BERT Approach)
RoBERTa enhanced BERT through optimized training procedures, including longer training, larger batches, and removing the NSP objective. It demonstrated that BERT was underoptimized and could achieve stronger results with modified training.

**Paper Reference**: "RoBERTa: A Robustly Optimized BERT Pretraining Approach" (Liu et al., 2019)

Sources: [README.md:43]()

#### ALBERT (A Lite BERT)
ALBERT introduced parameter reduction techniques while maintaining BERT-level performance. Key innovations include cross-layer parameter sharing and factorized embedding parameterization, reducing model size substantially.

**Paper Reference**: "ALBERT: A Lite BERT for Self-supervised Learning of Language Representations" (Lan et al., 2020)

Sources: [README.md:90]()

#### ELECTRA (Efficiently Learning an Encoder that Classifies Token Replacements Accurately)
ELECTRA introduced a new pre-training approach where a discriminator model learns to distinguish between "real" tokens and "fake" tokens generated by a small masked language model. This improves both computational efficiency and performance.

**Paper Reference**: "ELECTRA: Pre-training Text Encoders as Discriminators Rather Than Generators" (Clark et al., 2020)

Sources: [README.md:62]()

### Sequence-to-Sequence Models

#### T5 (Text-to-Text Transfer Transformer)
T5 reframed all NLP tasks as text-to-text problems, using a unified sequence-to-sequence approach. This enabled a single model architecture and pre-training method to handle multiple downstream tasks.

**Paper Reference**: "Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer" (Raffel et al., 2019)

Sources: [README.md:60]()

#### BART (Bidirectional and Auto-Regressive Transformers)
BART combines a bidirectional encoder (like BERT) with an autoregressive decoder (like GPT). It is pre-trained to reconstruct text corrupted by various noising functions, making it particularly effective for generation tasks.

**Paper Reference**: "BART: Denoising Sequence-to-Sequence Pre-training for Natural Language Generation, Translation, and Comprehension" (Lewis et al., 2020)

Sources: [README.md:61]()

### Feature-Based Approaches

#### ELMo (Embeddings from Language Models)
ELMo introduced contextualized word representations using a bidirectional LSTM architecture. Unlike later transformer-based models, ELMo is a feature-based approach that produces representations complementary to existing task-specific architectures.

**Paper Reference**: "Deep contextualized word representations" (Peters et al., 2018)

Sources: [README.md:30]()

## Pre-training Objectives Comparison

The table below compares the key characteristics of foundational PLMs:

| Model | Architecture | Pre-training Objective(s) | Bidirectional | Parameter Size |
|-------|-------------|--------------------------|--------------|---------------|
| ELMo  | BiLSTM      | Forward & backward LM | Yes (shallow) | 94M |
| ULMFiT | AWD-LSTM   | Language modeling | No | 100M+ |
| GPT   | Transformer decoder | Language modeling | No | 117M |
| BERT  | Transformer encoder | Masked LM & Next Sentence Prediction | Yes | 110M-340M |
| GPT-2 | Transformer decoder | Language modeling | No | 117M-1.5B |
| RoBERTa | Transformer encoder | Masked LM | Yes | 125M-355M |
| ALBERT | Transformer encoder | Masked LM & Sentence Order Prediction | Yes | 12M-235M |
| ELECTRA | Transformer encoder | Replaced Token Detection | Yes | 14M-335M |
| T5    | Transformer encoder-decoder | Span corruption | Yes | 60M-11B |
| BART  | Transformer encoder-decoder | Text denoising | Yes | 140M-400M |

Sources: [README.md:30-37](), [README.md:43-44](), [README.md:60-62](), [README.md:90]()

## Model Evolution and Influences

```mermaid
graph TD
    ELMo["ELMo (2018)
    README.md Line 30"] --> BERT
    
    ULMFiT["ULMFiT (2018)
    README.md Line 31"] --> GPT
    
    GPT["GPT (2018)
    README.md Line 32"] --> BERT
    GPT --> GPT2["GPT-2 (2019)
    README.md Line 34"]
    
    BERT["BERT (2018)
    README.md Line 33"] --> RoBERTa["RoBERTa (2019)
    README.md Line 43"]
    BERT --> ALBERT["ALBERT (2020)
    README.md Line 90"]
    BERT --> ELECTRA["ELECTRA (2020)
    README.md Line 62"]
    BERT --> T5["T5 (2019)
    README.md Line 60"]
    BERT --> BART["BART (2019)
    README.md Line 61"]
    
    GPT --> BART
```

Sources: [README.md:30-37](), [README.md:43](), [README.md:60-62](), [README.md:90]()

## Impact and Legacy

These foundational models established several key paradigms that continue to influence modern NLP research and applications:

1. **Pre-training and fine-tuning paradigm**: Large-scale unsupervised pre-training followed by task-specific fine-tuning
2. **Scaling laws**: Performance improvements through larger models and datasets
3. **Architectural innovations**: Evolution from RNN-based to Transformer-based architectures
4. **Training objective diversity**: From unidirectional language modeling to masked language modeling and other specialized objectives

Their collective impact enabled a shift from task-specific architectures to general-purpose pre-trained models adaptable to various downstream tasks with minimal specialization. This paradigm has been further extended in larger models like GPT-3 and domain-specific variants.

Sources: [README.md:26-62]()

---

# Page: Multimodal PLMs

# Multimodal PLMs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers Multimodal Pre-trained Language Models (Multimodal PLMs), which extend traditional text-only PLMs to incorporate multiple modalities such as images, video, and audio. The focus is on the architecture, key models, and applications of these multimodal approaches. For information about cross-lingual PLMs, see [Multilingual PLMs](#2.4), and for foundational text-only PLMs, see [Foundational PLM Models](#2.2).

Sources: [README.md:21-58]()

## Introduction to Multimodal PLMs

Multimodal PLMs represent an evolution of traditional language models that combine linguistic understanding with visual perception or other modalities. These models are designed to process, align, and generate representations that capture the relationship between different types of data (e.g., image-text pairs, video-text sequences). 

The key advancement of multimodal PLMs is their ability to create joint representations where information from different modalities informs and enhances each other, enabling more comprehensive understanding of complex content.

### Modality Types in Current Research

| Modality Combination | Description | Example Models |
|----------------------|-------------|----------------|
| Vision-Language | Models that combine image and text processing | VisualBERT, ViLBERT, LXMERT, VL-BERT, Unicoder-VL, UNITER |
| Video-Language | Models that process video sequences and text | VideoBERT, CBT |
| Object-Text Fusion | Models that integrate detected object information with text | B2T2 |

Sources: [README.md:46-58]()

## Architecture of Multimodal PLMs

Multimodal PLMs typically follow one of three architectural patterns:

```mermaid
flowchart TD
    subgraph "Multimodal PLM Architectures"
        SingleEncoder["Single-Stream Architecture"]
        DualEncoder["Dual-Stream Architecture"]
        FusionEncoder["Fusion Architecture"]
    end

    SingleEncoder --> |"Example"| VisualBERT["VisualBERT"]
    DualEncoder --> |"Examples"| ViLBERT["ViLBERT"]
    DualEncoder --> |"Examples"| LXMERT["LXMERT"]
    FusionEncoder --> |"Example"| B2T2["B2T2"]

    SingleEncoder --- |"Processes all\nmodalities together"| SingleDesc["Single transformer\nencoder for all inputs"]
    DualEncoder --- |"Separate processing\nthen interaction"| DualDesc["Separate encoders with\ncross-modal attention"]
    FusionEncoder --- |"Late fusion of\nindependently processed\nmodalities"| FusionDesc["Separate encoders with\nfusion at higher layers"]
```

Sources: [README.md:46-54]()

### Cross-Modal Representation Learning

The key challenge in multimodal PLMs is aligning representations across different modalities. This is typically achieved through:

1. **Cross-modal attention mechanisms**: Allowing features from one modality to attend to features from another
2. **Joint embedding spaces**: Projecting different modalities into a shared semantic space
3. **Multimodal pretraining objectives**: Tasks specifically designed to learn cross-modal correspondences

```mermaid
flowchart TB
    subgraph "Cross-Modal Learning Flow"
        direction TB
        VisualInput["Visual Input\n(Images/Video)"] 
        TextInput["Text Input\n(Sentences/Words)"]
        
        subgraph "Feature Extraction"
            VisualFeatures["Visual Feature Extractor\n(ResNet/Faster R-CNN)"]
            TextFeatures["Text Feature Extractor\n(BERT/Tokenizer)"]
        end
        
        subgraph "Alignment & Fusion"
            CrossAttention["Cross-Modal Attention"]
            JointRep["Joint Representation"]
        end
        
        PretrainingTasks["Pretraining Tasks"]
        
        VisualInput --> VisualFeatures
        TextInput --> TextFeatures
        VisualFeatures --> CrossAttention
        TextFeatures --> CrossAttention
        CrossAttention --> JointRep
        JointRep --> PretrainingTasks
    end
```

Sources: [README.md:46-52]()

## Key Multimodal PLM Models

### Vision-Language Models

#### VisualBERT

VisualBERT extends BERT to jointly process visual and textual input. It treats visual features from regions of an image as additional input tokens alongside the textual tokens and applies self-attention over the combined sequence.

Key characteristics:
- Single-stream architecture
- Direct integration of visual and linguistic features
- Uses self-supervised pretraining

Sources: [README.md:46]()

#### ViLBERT

ViLBERT (Vision-and-Language BERT) employs a dual-stream architecture with two separate transformers for visual and textual inputs that interact through co-attention layers.

Key characteristics:
- Dual-stream architecture
- Co-attentional transformer layers
- Pretrained on Conceptual Captions dataset

Sources: [README.md:47]()

#### LXMERT

LXMERT (Learning Cross-Modality Encoder Representations from Transformers) uses three encoders: an object relationship encoder, a language encoder, and a cross-modality encoder that facilitates interaction between visual and linguistic features.

Key characteristics:
- Three specialized encoders
- Cross-modal attention mechanism
- Multiple pretraining tasks including cross-modality matching

Sources: [README.md:49]()

#### VL-BERT and Unicoder-VL

These models represent additional approaches to vision-language modeling with variations in how they handle cross-modal attention and integration.

Sources: [README.md:50-51]()

#### UNITER

UNITER (UNiversal Image-TExt Representation) creates a unified representation through a shared transformer network that processes visual and textual inputs collectively.

Key characteristics:
- Single-stream architecture
- Four pretraining tasks targeting different aspects of cross-modal learning
- Large-scale pretraining on four image-text datasets

Sources: [README.md:58]()

### Video-Language Models

#### VideoBERT and CBT

VideoBERT and CBT (Contrastive Bidirectional Transformer) extend the transformer architecture to video data by treating video frames or clips as visual tokens that can be processed alongside text.

Key characteristics:
- Processing of temporal information in videos
- Alignment between video segments and textual descriptions
- Pretraining on instructional videos with narrations

Sources: [README.md:48,54]()

## Model Comparison and Evolution

```mermaid
timeline
    title Evolution of Multimodal PLMs
    
    section 2019
        VisualBERT : First simple integration of visual features into BERT
        ViLBERT : Introduced dual-stream architecture with co-attention
        VideoBERT : Extended to video-text domain
        LXMERT : Cross-modality encoder with specialized pretraining tasks
        VL-BERT : Generic visual-linguistic representations
        Unicoder-VL : Universal encoder for vision and language
        CBT : Contrastive learning for temporal representations
        B2T2 : Object-text fusion for visual question answering
    
    section 2020
        UNITER : Universal Image-Text Representations
```

Sources: [README.md:46-58]()

## Applications of Multimodal PLMs

Multimodal PLMs have enabled significant advances in various cross-modal tasks:

| Application | Description | Relevant Models |
|-------------|-------------|----------------|
| Visual Question Answering (VQA) | Answering questions about image content | ViLBERT, LXMERT, B2T2 |
| Image Captioning | Generating text descriptions of images | VisualBERT, UNITER |
| Visual Commonsense Reasoning | Making inferences about visual content using commonsense knowledge | ViLBERT, VL-BERT |
| Video Retrieval | Finding relevant videos given textual queries | VideoBERT, CBT |
| Video Captioning | Generating descriptions for video content | VideoBERT |
| Visual Dialog | Multi-turn conversations about visual content | Various vision-language PLMs |

Sources: [README.md:46-58]()

## Relationship to Other PLM Types

Multimodal PLMs build upon the architectures and techniques developed for text-only PLMs, particularly those based on the Transformer architecture like BERT.

```mermaid
graph TD
    PLM["Pre-trained Language Models"] --> TextOnly["Text-Only PLMs\n(BERT, GPT, RoBERTa, etc.)"]
    PLM --> Multimodal["Multimodal PLMs"]
    PLM --> CrossLingual["Cross-lingual PLMs\n(XLM, etc.)"]
    
    TextOnly --> |"Extends architecture\nto handle visual inputs"| Multimodal
    CrossLingual --> |"Techniques can be\ncombined"| MultilingualMultimodal["Multilingual Multimodal PLMs"]
    
    Multimodal --> VisionLanguage["Vision-Language PLMs\n(VisualBERT, ViLBERT, etc.)"]
    Multimodal --> VideoLanguage["Video-Language PLMs\n(VideoBERT, CBT)"]
    Multimodal --> OtherModalities["Other Modality Combinations\n(future directions)"]
```

Sources: [README.md:31-58]()

## Future Directions

Multimodal PLMs continue to evolve in several directions:

1. **Expanded modality combinations**: Incorporating audio, 3D data, or sensor inputs
2. **More efficient architectures**: Reducing computational requirements for multimodal processing
3. **Improved cross-modal alignment**: Better techniques for mapping between different modality spaces
4. **Multilingual multimodal models**: Combining cross-lingual and cross-modal capabilities
5. **Zero/few-shot cross-modal transfer**: Leveraging multimodal pretraining for new tasks with minimal examples

Sources: [README.md:46-58]()

---

# Page: Multilingual PLMs

# Multilingual PLMs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents multilingual Pre-trained Language Models (PLMs) which are designed to understand and generate text across multiple languages. Multilingual PLMs differ from monolingual models by being trained on corpora spanning numerous languages and developing cross-lingual representations. For models that incorporate multiple modalities like text and images, see [Multimodal PLMs](#2.3).

## Introduction to Multilingual PLMs

Multilingual PLMs extend the capabilities of traditional PLMs by learning representations that work across language boundaries. These models are typically trained on large multilingual corpora and can perform cross-lingual transfer learning, where knowledge acquired in one language can benefit tasks in another language.

```mermaid
flowchart TD
    subgraph "Multilingual PLM Architecture"
        Training["Multilingual Training"]
        Training --> Shared["Shared Parameters Across Languages"]
        Training --> Vocabulary["Multilingual Vocabulary"]
        
        Shared --> CrossLingual["Cross-lingual Representations"]
        Vocabulary --> TokenizationStrategy["Tokenization Strategy"]
        
        CrossLingual --> ZeroShot["Zero-shot Cross-lingual Transfer"]
        CrossLingual --> Translation["Translation Capabilities"]
    end
```

Sources: README.md:12, README.md:112, README.md:119, README.md:140-141

## Key Multilingual PLM Models

The PLMpapers repository tracks several influential multilingual pre-trained language models that have advanced the field of cross-lingual NLP.

### Chronological Evolution

```mermaid
timeline
    title Evolution of Multilingual Pre-trained Language Models
    
    section 2018
        mBERT : Multilingual BERT - Trained on 104 languages
    
    section 2019
        XLM : Cross-lingual Language Model Pre-training
        UDify : 75 Languages, 1 Model for Universal Dependencies
        MultiFiT : Efficient Multi-lingual Language Model Fine-tuning
        
    section 2020
        XLM-R : XLM-RoBERTa - Scaled-up multilingual pre-training
```

Sources: README.md:12, README.md:30, README.md:34, README.md:112, README.md:140-141

### Major Multilingual PLM Families

The following table summarizes the key multilingual PLM models tracked in the repository:

| Model | Year | Architecture | # Languages | Key Features |
|-------|------|-------------|-------------|--------------|
| mBERT | 2018 | Transformer (BERT) | 104 | Shared vocabulary and parameters across languages |
| XLM | 2019 | Transformer | 15-100 | Combines masked language modeling and translation language modeling |
| UDify | 2019 | Transformer (mBERT-based) | 75 | Universal Dependencies parsing model |
| MultiFiT | 2019 | AWD-LSTM | 6+ | Efficient fine-tuning for multi-lingual text classification |
| XLM-R | 2020 | Transformer (RoBERTa) | 100 | Scaled-up training with improved masking strategy |

Sources: README.md:12, README.md:30, README.md:34, README.md:119, README.md:140-141

## Cross-lingual Representation and Transfer

Multilingual PLMs develop shared representations across languages, enabling various forms of cross-lingual transfer.

```mermaid
graph TD
    subgraph "Cross-lingual Capabilities"
        Source["Source Language Knowledge"]
        Target["Target Language Applications"]
        
        Source --> SharedRep["Shared Multilingual Representations"]
        SharedRep --> Target
        
        SharedRep --> ZeroShot["Zero-shot Transfer"]
        SharedRep --> FewShot["Few-shot Transfer"]
        SharedRep --> FineTuning["Cross-lingual Fine-tuning"]
        
        ZeroShot --> TaskB["Target Language Task\nNo Target Language Examples"]
        FewShot --> TaskC["Target Language Task\nFew Target Language Examples"]
        FineTuning --> TaskD["Target Language Task\nSupervised Fine-tuning"]
    end
```

Sources: README.md:12, README.md:119, README.md:132-133, README.md:140-141

## Multilingual Model Architectures

Multilingual PLMs typically use one of the following architectural approaches:

1. **Shared Parameter Models**: Common architecture where all languages share the same model parameters (e.g., mBERT, XLM-R)
2. **Language-Specific Components**: Models with some language-specific modules or adapters
3. **Translation-Based Approaches**: Models that incorporate translation tasks during pre-training to improve cross-lingual alignment (e.g., XLM)

### Tokenization Approaches

A crucial aspect of multilingual models is their tokenization strategy:

| Approach | Description | Examples |
|----------|-------------|----------|
| WordPiece/BPE | Subword tokenization with shared vocabulary | mBERT, XLM |
| SentencePiece | Language-agnostic tokenization | XLM-R |
| Vocabulary Balancing | Ensuring fair representation of low-resource languages | XLM-R |

Sources: README.md:12, README.md:119, README.md:140-141

## Analysis of Cross-lingual Capabilities

The repository includes significant research analyzing the cross-lingual abilities of multilingual PLMs.

### Key Research Findings

1. **Cross-lingual Transfer**: Multilingual PLMs show strong zero-shot transfer capabilities for typologically similar languages
2. **Language Neutrality**: Studies examine how "language-neutral" representations are in these models
3. **Linguistic Structure**: Research on whether these models learn universal grammatical relations across languages
4. **Transfer Limitations**: Analysis of limitations when transferring between distant languages

```mermaid
graph LR
    subgraph "Cross-lingual Analysis Areas"
        A["Syntactic Transfer"] --- B["Semantic Transfer"]
        B --- C["Task Transfer"]
        C --- D["Language Similarity Effects"]
        D --- A
    end
```

Sources: README.md:112-113, README.md:119, README.md:132-133, README.md:140-142, README.md:146

## Current Research Directions

Current research on multilingual PLMs focuses on:

1. **Scaling to more languages**: Improving coverage of low-resource languages
2. **Cross-lingual alignment**: Better aligning representations across languages
3. **Analysis of bias**: Understanding how tokenization and data imbalance affects performance across languages
4. **Universal linguistic structures**: Identifying language-agnostic features learned by models
5. **Cross-lingual transfer efficiency**: Improving transfer to languages with limited resources

Sources: README.md:138-142, README.md:146

## Applications of Multilingual PLMs

Multilingual PLMs enable several important applications:

| Application | Description |
|-------------|-------------|
| Machine Translation | Zero-shot or few-shot translation between language pairs |
| Cross-lingual Classification | Applying classifiers trained on one language to others |
| Multilingual Question Answering | Answering questions in multiple languages |
| Cross-lingual Information Retrieval | Finding information across language barriers |
| Low-resource NLP | Transferring capabilities to languages with limited data |

Sources: README.md:12, README.md:50, README.md:132-133

## Challenges and Limitations

Despite their capabilities, multilingual PLMs face several challenges:

1. **Language Imbalance**: Performance varies significantly across languages, especially for low-resource ones
2. **Tokenization Bias**: Subword tokenization can create inequities across languages
3. **Cultural Differences**: Models may not capture cultural nuances specific to different languages
4. **Evaluation Complexity**: Proper evaluation requires native expertise across multiple languages
5. **Computational Requirements**: Training and fine-tuning multilingual models can be resource-intensive

Sources: README.md:138, README.md:140-142, README.md:146

## Recent Advances

Recent advances in multilingual PLMs include:

1. **Enhanced alignment techniques**: Improving cross-lingual representations through better alignment methods
2. **Vocabulary expansion**: Strategies to better represent low-resource languages
3. **Cross-lingual benchmarks**: Development of comprehensive evaluation suites across languages
4. **Adapter approaches**: Using language or task-specific adapters instead of full fine-tuning
5. **Multilingual prompting**: Applying prompt-based tuning techniques across languages

Sources: README.md:132-133, README.md:140-142, README.md:146

## Relationship to Other PLM Categories

Multilingual PLMs relate to other PLM categories in the following ways:

```mermaid
graph TD
    MultiPLM["Multilingual PLMs"]
    
    Foundation["Foundational PLMs\n(BERT, GPT, etc.)"] --> MultiPLM
    MultiPLM --> Compression["Model Compression\n& Acceleration"]
    MultiPLM --> Adaptation["Domain Adaptation"]
    MultiPLM <--> Multimodal["Multimodal PLMs"]
    MultiPLM --> Prompt["Prompt-based Tuning"]
    
    subgraph "Cross-Category Techniques"
        Compression
        Adaptation
        Prompt
    end
```

Sources: README.md:12, README.md:31-34, README.md:140-141

Multilingual PLMs build upon foundational PLM architectures while addressing the unique challenges of cross-lingual representation and transfer. They face many of the same challenges as other PLMs, such as computational efficiency and domain adaptation, but with the added complexity of handling multiple languages effectively.

---

# Page: PLM Research Areas

# PLM Research Areas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the main research directions in Pre-trained Language Model (PLM) development. It serves as a guide to the primary areas of innovation and investigation in the PLM landscape. For specific details about foundational PLM models, see [Pre-trained Language Models](#2), and for information about open-source PLMs, see [Open PLMs](#2.1).

## Introduction to PLM Research Directions

Pre-trained Language Models research has evolved rapidly since 2018, branching into several distinct but interconnected areas of investigation. These research areas represent the different challenges and opportunities in advancing PLM technology beyond the core model architectures.

```mermaid
flowchart TD
    subgraph "PLM Research Landscape"
        Core["Core Model Development"]
        Compress["Model Compression & Acceleration"]
        Analysis["Model Analysis & Interpretation"]
        Finetune["Finetuning & Adaptation"]
        Prompt["Prompt-based Tuning"]
        
        Core --> Compress
        Core --> Analysis
        Core --> Finetune
        Core --> Prompt
        
        Analysis -.-> Compress
        Analysis -.-> Finetune
        Analysis -.-> Prompt
        
        Compress -.-> Finetune
        Prompt -.-> Finetune
    end
    
    style Core stroke-width:2px
    style Compress stroke-width:2px
    style Analysis stroke-width:2px
    style Finetune stroke-width:2px
    style Prompt stroke-width:2px
```

**Diagram: Primary PLM Research Areas and Their Relationships**

Sources: [README.md:25-162]()

## Major Research Areas in PLM Development

The PLMpapers repository tracks research across four major areas that extend beyond core model development. Each of these represents a critical dimension of PLM advancement:

### 1. Model Compression & Acceleration

This research area focuses on making PLMs more efficient and deployable by reducing their size, computational requirements, and inference time.

Key approaches include:

| Approach | Description | Notable Examples |
|----------|-------------|------------------|
| Knowledge Distillation | Training smaller student models to mimic larger teacher models | TinyBERT, DistilBERT |
| Parameter Reduction | Architectural innovations to reduce parameters | ALBERT |
| Pruning | Removing unnecessary weights | Lottery Ticket Hypothesis |
| Quantization | Reducing precision of model weights | TernaryBERT, Q-BERT |
| Dynamic Computation | Conditional or early exit mechanisms | DeeBERT, BERT Loses Patience |

Sources: [README.md:79-102]()

### 2. Model Analysis

This research area focuses on understanding how PLMs work internally, what knowledge they capture, and what capabilities and limitations they have.

Key research directions include:

| Analysis Focus | Research Questions | Example Methods |
|----------------|-------------------|-----------------|
| Attention Mechanisms | How does attention distribute? What does it capture? | Visualization, probing tasks |
| Linguistic Knowledge | What syntactic/semantic knowledge is encoded? | Structural probes, linguistic tasks |
| Representational Geometry | How are concepts organized in embedding space? | Similarity analysis, clustering |
| Cross-lingual Capabilities | How do multilingual models transfer knowledge? | Cross-lingual probing |
| Knowledge Boundaries | What factual knowledge is encoded? What are the limits? | LAMA probe, knowledge testing |

Sources: [README.md:104-148]()

### 3. Finetuning & Adaptation

This research area explores techniques for adapting pre-trained models to specific domains and tasks more effectively.

Key approaches include:

| Adaptation Approach | Description | Notable Techniques |
|---------------------|-------------|-------------------|
| Domain Adaptation | Adapting to specific text domains | Continued pre-training |
| Task Adaptation | Optimizing for specific NLP tasks | Task-specific finetuning |
| Multi-task Learning | Leveraging multiple tasks simultaneously | MT-DNN |
| Parameter-efficient Tuning | Updating only a subset of parameters | Adapter modules |
| Regularization Techniques | Preventing catastrophic forgetting | SMART |
| Long Text Handling | Adapting PLMs to longer context | CogLTX |

Sources: [README.md:150-158]()

### 4. Prompt-based Tuning

This emerging research area explores how to use natural language prompts to elicit knowledge and guide behavior in PLMs, often with minimal parameter updates.

Key approaches include:

| Prompt Approach | Description | Example Methods |
|-----------------|-------------|-----------------|
| Manual Prompting | Hand-crafted prompts to guide generation | GPT-style completion |
| Automatic Prompt Engineering | Algorithms to discover effective prompts | AutoPrompt |
| Soft Prompts | Continuous, learnable prompt vectors | P-tuning |
| In-context Learning | Few-shot examples as part of the prompt | GPT-3 style |

Sources: [README.md:160-162]()

## Research Evolution and Relationships

The evolution of PLM research shows a progression from core model development to increasingly specialized areas of investigation, with knowledge flowing between these fields.

```mermaid
timeline
    title "Evolution of PLM Research Focus"
    
    section 2018-2019
        "Core Model Architectures" : "BERT, GPT, XLNet, RoBERTa"
        "Initial Analysis" : "Probing attention mechanisms"
        "Basic Finetuning" : "Task-specific adaptation"
    
    section 2019-2020
        "Model Compression" : "DistilBERT, ALBERT, TinyBERT"
        "Deeper Analysis" : "Linguistic knowledge, representation"
        "Advanced Finetuning" : "Multi-task learning, regularization"
    
    section 2020-Present
        "Efficient Architectures" : "Funnel Transformer, DynaBERT"
        "Knowledge Boundaries" : "Factual knowledge, reasoning capabilities"
        "Parameter-efficient Tuning" : "Adapters, sparse finetuning"
        "Prompt-based Methods" : "In-context learning, soft prompts"
```

**Diagram: Chronological Evolution of PLM Research Areas**

Sources: [README.md:25-162]()

## Paper Organization in Repository

The PLMpapers repository organizes research papers according to these research directions, with dedicated sections in the README file.

```mermaid
graph TD
    Root["PLMpapers Repository"]
    Models["PLM Models
    README.md:25-77"]
    Compression["Model Compression & Acceleration
    README.md:79-102"]
    Analysis["Model Analysis
    README.md:104-148"]
    Finetuning["Finetuning & Adaptation
    README.md:150-158"]
    Prompt["Prompt-based Tuning
    README.md:160-162"]
    
    Root --> Models
    Root --> Compression
    Root --> Analysis
    Root --> Finetuning
    Root --> Prompt
    
    Models --> CoreModels["Foundational Models
    (BERT, GPT, etc.)"]
    Models --> MultiModal["Multimodal PLMs
    (Visual-BERT, etc.)"]
    Models --> MultiLingual["Multilingual PLMs
    (XLM, etc.)"]
    
    Compression --> KD["Knowledge Distillation
    (TinyBERT, DistilBERT)"]
    Compression --> PR["Parameter Reduction
    (ALBERT)"]
    Compression --> DynComp["Dynamic Computation
    (DeeBERT)"]
    
    Analysis --> Attention["Attention Analysis"]
    Analysis --> Linguistic["Linguistic Knowledge"]
    Analysis --> Representation["Representation Geometry"]
    
    Finetuning --> Domain["Domain Adaptation"]
    Finetuning --> Task["Task Adaptation"]
    Finetuning --> RegFT["Regularized Finetuning"]
    
    Prompt --> Manual["Manual Prompting"]
    Prompt --> Auto["Automatic Prompting"]
    Prompt --> Soft["Soft Prompts"]
```

**Diagram: PLMpapers Repository Organization by Research Area**

Sources: [README.md:1-162]()

## Intersection and Trade-offs Between Research Areas

Research in these areas often reveals important trade-offs and complementary approaches:

| Research Intersection | Key Insights | Example Papers |
|----------------------|--------------|----------------|
| Compression + Analysis | Understanding which components are crucial helps with pruning | "Are Sixteen Heads Really Better than One?", "The Lottery Ticket Hypothesis for Pre-trained BERT Networks" |
| Analysis + Finetuning | Knowledge of model internals helps design better finetuning | "To Tune or Not to Tune? Adapting Pretrained Representations to Diverse Tasks" |
| Compression + Finetuning | Compressed models may require specialized finetuning | "TinyBERT: Distilling BERT for Natural Language Understanding" |
| Prompt-tuning + Analysis | Understanding model knowledge helps design better prompts | "AUTOPROMPT: Eliciting Knowledge from Language Models with Automatically Generated Prompts" |

Sources: [README.md:79-162]()

## Emerging Research Directions

Based on the evolution of papers in the repository, several emerging directions are gaining momentum:

1. **Parameter-efficient adaptation** - Methods that adapt PLMs with minimal parameter updates
2. **Retrieval-augmented PLMs** - Combining PLMs with external knowledge retrieval
3. **Multimodal PLM extensions** - Expanding PLMs to handle multiple modalities beyond text
4. **Reasoning capabilities** - Enhancing PLMs' ability to perform multi-step reasoning
5. **Ethical considerations** - Addressing bias, fairness, and safety in PLMs

Sources: [README.md:25-162]()

---

# Page: Model Compression & Acceleration

# Model Compression & Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents techniques for making Pre-trained Language Models (PLMs) smaller and faster while maintaining their performance. As PLMs grow in size and complexity, they require substantial computational resources for both training and inference. Model compression and acceleration methods address this challenge by reducing model size, decreasing inference latency, and lowering computational requirements without significant performance degradation.

For information about the foundational PLM models being compressed, see [Pre-trained Language Models](#2). For details on analyzing how compressed models work internally, see [Model Analysis](#3.2).

Sources: [README.md:79-102]()

## Overview of Compression Approaches

PLM compression and acceleration techniques can be categorized into several main approaches, each with different tradeoffs between model size, speed, and performance:

```mermaid
flowchart TD
    A["PLM Compression & 
    Acceleration Approaches"]
    
    A --> B["Knowledge Distillation"]
    A --> C["Quantization"]
    A --> D["Architectural Modifications"]
    A --> E["Inference Optimization"]
    A --> F["Pruning"]
    
    B --> B1["DistilBERT"]
    B --> B2["TinyBERT"]
    B --> B3["Patient-KD"]
    
    C --> C1["Q-BERT"]
    C --> C2["TernaryBERT"]
    
    D --> D1["ALBERT"]
    D --> D2["Funnel-Transformer"]
    D --> D3["BERT-of-Theseus"]
    
    E --> E1["DeeBERT"]
    E --> E2["BERT Loses Patience"]
    E --> E3["DynaBERT"]
    
    F --> F1["Lottery Ticket Hypothesis"]
    F --> F2["Structured Dropout"]
```

Sources: [README.md:81-102]()

## Knowledge Distillation

Knowledge Distillation (KD) is a widely used technique where a smaller "student" model is trained to mimic the behavior of a larger "teacher" model. This technique transfers knowledge from a complex model to a simpler one.

### Key Knowledge Distillation Methods

```mermaid
flowchart LR
    T["Teacher Model\n(e.g., BERT-large)"] --> |"Soft Targets"| D["Distillation Process"]
    L["Labeled Data"] --> |"Hard Targets"| D
    D --> S["Student Model\n(e.g., DistilBERT)"]
    
    subgraph "Distillation Variants"
        D1["Layer-level\nDistillation"]
        D2["Attention-level\nDistillation"]
        D3["Embedding-level\nDistillation"]
        D4["Task-specific\nDistillation"]
    end
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
```

#### Notable Knowledge Distillation Approaches

1. **DistilBERT**: Reduces BERT size by 40% while retaining 97% of its language understanding capabilities by using a triple loss combining language modeling, distillation, and cosine-distance losses.

2. **TinyBERT**: Performs distillation at multiple layers (embedding, attention, hidden states) to create a significantly smaller model that maintains performance on downstream tasks.

3. **Patient Knowledge Distillation (PKD)**: Distills knowledge at various intermediate layers, allowing for "patient" learning of the teacher model's internal representations.

4. **Contrastive Distillation**: Uses contrastive learning on intermediate layers to better transfer knowledge from teacher to student.

Sources: [README.md:81-87](), [README.md:91-92](), [README.md:96]()

## Quantization Methods

Quantization reduces the precision of model weights and activations (e.g., from 32-bit floating-point to 8-bit integers or even binary/ternary values), significantly reducing memory footprint and computational requirements.

### Prominent Quantization Approaches

1. **Q-BERT**: Applies Hessian-based mixed precision quantization to BERT, reducing model size while preserving accuracy.

2. **TernaryBERT**: Quantizes BERT weights to ternary values (-1, 0, 1) combined with knowledge distillation to maintain performance.

```mermaid
flowchart TD
    FP["Original PLM\nFull Precision (FP32)"] --> Q["Quantization Process"]
    
    Q --> Q1["TernaryBERT\n(-1, 0, +1)"]
    Q --> Q2["Q-BERT\nMixed Precision"]
    
    subgraph "Model Benefits"
        B1["Smaller Model Size"]
        B2["Lower Memory Footprint"]
        B3["Faster Inference"]
        B4["Energy Efficiency"]
    end
    
    Q1 --> B1
    Q1 --> B2
    Q1 --> B3
    Q1 --> B4
    Q2 --> B1
    Q2 --> B2
    Q2 --> B3
    Q2 --> B4
```

Sources: [README.md:89](), [README.md:98]()

## Architectural Modifications

These approaches modify the fundamental architecture of PLMs to achieve efficiency gains.

### Key Architectural Approaches

1. **ALBERT (A Lite BERT)**: Employs two parameter-reduction techniques:
   - Factorized embedding parameterization: separates embedding size from hidden layer size
   - Cross-layer parameter sharing: reduces parameters by sharing weights across layers

2. **Funnel-Transformer**: Reduces sequential redundancy in PLMs by progressively reducing sequence length through pooling, significantly improving efficiency.

3. **BERT-of-Theseus**: Progressive module replacing approach that gradually substitutes original modules with compact alternatives during training.

```mermaid
flowchart TD
    subgraph "Original BERT Architecture"
        OE["Embedding Layer"]
        OL1["Encoder Layer 1"]
        OL2["Encoder Layer 2"]
        OL3["Encoder Layer n"]
        
        OE --> OL1 --> OL2 --> OL3
    end
    
    subgraph "ALBERT Architecture"
        AE["Factorized Embedding"]
        AL["Shared Encoder Layer"]
        
        AE --> AL1["Layer 1 (Shared)"]
        AL1 --> AL2["Layer 2 (Shared)"]
        AL2 --> AL3["Layer n (Shared)"]
        
        AL1 -.- AL
        AL2 -.- AL
        AL3 -.- AL
    end
    
    subgraph "Funnel-Transformer"
        FE["Embedding Layer"]
        FL1["Encoder Block 1"]
        FP["Pooling Layer"]
        FL2["Encoder Block 2"]
        
        FE --> FL1 --> FP --> FL2
    end
```

Sources: [README.md:90](), [README.md:97](), [README.md:100]()

## Inference Optimization

These methods focus on making inference more efficient by dynamically adapting computation based on input complexity.

### Early Exit Strategies

1. **DeeBERT**: Dynamically determines the optimal layer to exit based on confidence scores, reducing computation for "easy" inputs.

2. **BERT Loses Patience**: Allows early exiting from BERT with a self-adaptive patience mechanism.

3. **DynaBERT**: Enables dynamic width and depth adjustments during inference for flexible speed-accuracy tradeoffs.

```mermaid
flowchart LR
    Input["Input Text"] --> L1["Layer 1"]
    L1 --> L2["Layer 2"]
    L2 --> L3["Layer 3"]
    L3 --> L4["Layer n"]
    
    L1 --> C1["Classifier 1"]
    L2 --> C2["Classifier 2"]
    L3 --> C3["Classifier 3"]
    L4 --> C4["Main Classifier"]
    
    C1 --> |"Confident?"| D1{"Decision"}
    C2 --> |"Confident?"| D2{"Decision"}
    C3 --> |"Confident?"| D3{"Decision"}
    
    D1 -->|"Yes"| Exit1["Early Exit"]
    D1 -->|"No"| L2
    D2 -->|"Yes"| Exit2["Early Exit"]
    D2 -->|"No"| L3
    D3 -->|"Yes"| Exit3["Early Exit"]
    D3 -->|"No"| L4
    
    C4 --> Output["Output"]
```

Sources: [README.md:95](), [README.md:101-102]()

## Pruning Methods

Pruning eliminates redundant or less important components from PLMs.

1. **Structured Dropout**: Removes entire layers from transformers, creating shallower models during fine-tuning.

2. **Lottery Ticket Hypothesis for BERT**: Identifies sparse subnetworks (winning tickets) within BERT that can be trained to match the performance of the full model.

Sources: [README.md:93](), [README.md:99]()

## Compression Methods Comparison

The following table compares key PLM compression methods:

| Method | Approach | Size Reduction | Speed Improvement | Performance Retention |
|--------|----------|----------------|-------------------|------------------------|
| DistilBERT | Knowledge Distillation | 40% | 60% faster | 97% of BERT performance |
| TinyBERT | Multi-layer Knowledge Distillation | 7.5x smaller | 9.4x faster | Comparable to BERT-base |
| ALBERT | Parameter Sharing | 18x fewer parameters | Similar to BERT | Improved performance on some tasks |
| TernaryBERT | Quantization + Distillation | 16x model compression | 2-3x faster | Minimal performance drop |
| DeeBERT | Early Exit | N/A | Up to 40% faster | Minimal performance drop |
| BERT-of-Theseus | Progressive Module Replacing | ~1.5-3x smaller | 1.5-3x faster | Comparable to teacher model |

Sources: [README.md:81-102]()

## Implementation Considerations

When deciding which compression method to use, consider:

1. **Use Case Requirements**: 
   - For extreme size constraints, consider quantization or aggressive distillation
   - For balanced performance-efficiency tradeoffs, ALBERT or DistilBERT
   - For dynamic deployment scenarios, early-exit strategies like DeeBERT

2. **Hardware Constraints**:
   - For edge devices, consider quantized models
   - For variable computational budgets, dynamic approaches like DynaBERT

3. **Task Sensitivity**:
   - Some NLP tasks are more sensitive to compression than others
   - Task-specific distillation often works better than general compression for specialized applications

4. **Combining Multiple Approaches**: 
   - For optimal results, multiple compression techniques can be combined (e.g., quantization with knowledge distillation)

Sources: [README.md:79-102]()

---

# Page: Model Analysis

# Model Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of research approaches focused on analyzing how Pre-trained Language Models (PLMs) work internally, what types of knowledge they encode, and how their representations function. Model analysis research aims to address the "black box" nature of large neural models by developing methods to probe, visualize, and interpret their internal mechanisms. For information about model compression techniques, see [Model Compression & Acceleration](#3.1), and for adaptation methodologies, see [Finetuning & Adaptation](#3.3).

Sources: [README.md:104-148]()

## Overview of Model Analysis Approaches

Model analysis research for PLMs can be categorized into four primary approaches, each focusing on different aspects of these complex systems:

```mermaid
graph TD
    A["PLM Analysis Methods"]
    A --> B["Attention Analysis"]
    A --> C["Linguistic Knowledge"]
    A --> D["Representation Analysis"]
    A --> E["Capability Probing"]
    
    B --> B1["Attention Pattern Visualization"]
    B --> B2["Head Importance Evaluation"]
    B --> B3["Attention as Explanation"]
    
    C --> C1["Syntactic Knowledge"]
    C --> C2["Semantic Knowledge"]
    C --> C3["Factual Knowledge"]
    C --> C4["Cross-lingual Knowledge"]
    
    D --> D1["Geometric Properties"]
    D --> D2["Contextual Analysis"]
    D --> D3["Layer-wise Evolution"]
    
    E --> E1["Probing Tasks"]
    E --> E2["Challenge Sets"]
    E --> E3["Adversarial Analysis"]
```

Sources: [README.md:104-148]()

## Attention Analysis

Attention mechanisms are a core component of transformer-based PLMs, and analyzing these mechanisms provides insights into how models process and relate different parts of text.

### Key Research Focus Areas

1. **Attention Pattern Visualization**: Examining what patterns emerge in attention heads and what linguistic phenomena they might correspond to
2. **Multi-Head Redundancy**: Investigating whether all attention heads are necessary or if models are overparameterized
3. **Attention as Explanation**: Evaluating whether attention weights can serve as valid explanations for model decisions

### Key Findings

| Research Focus | Key Papers | Primary Findings |
|----------------|------------|------------------|
| Attention Patterns | "What Does BERT Look At?" (Clark et al.) | Identified specialized attention heads that track syntactic phenomena like direct objects |
| Head Redundancy | "Are Sixteen Heads Really Better than One?" (Michel et al.) | Many attention heads can be pruned without significant performance degradation |
| Explainability | "On the Validity of Self-Attention as Explanation" (Brunner et al.) | Attention weights don't necessarily provide faithful explanations of model decisions |
| Structural Analysis | "Analyzing the Structure of Attention in a Transformer" (Vig & Belinkov) | Developed visualization tools for attention patterns and identified linguistic correlations |

Sources: [README.md:107-109](), [README.md:123-129]()

## Linguistic Knowledge Analysis

A major research direction involves investigating what linguistic knowledge is encoded in PLMs and how it is distributed across different components and layers.

```mermaid
flowchart TD
    subgraph "Linguistic Knowledge Analysis"
        A["Linguistic Probing Techniques"]
        B["Knowledge Distribution"]
        C["Cross-lingual Knowledge"]
        
        A --> A1["Syntactic Tasks"]
        A --> A2["Semantic Tasks"]
        A --> A3["Factual Knowledge"]
        
        B --> B1["Layer Analysis"]
        B --> B2["Component Analysis"]
        
        C --> C1["Transfer Evaluation"]
        C --> C2["Language Neutrality"]
    end

    A1 --> D1["Dependency Parsing Probes"]
    A1 --> D2["Constituent Structure"]
    A2 --> D3["Coreference Resolution"]
    A2 --> D4["Semantic Role Labeling"]
    A3 --> D5["Knowledge Base Completion"]
    A3 --> D6["Factual Question Answering"]
    
    B1 --> E1["Layer-specific Tasks"]
    B1 --> E2["Progressive Knowledge Emergence"]
    
    B2 --> E3["Feed-forward vs. Attention"]
    B2 --> E4["Token Representation"]
    
    C1 --> F1["Zero-shot Transfer"]
    C1 --> F2["Few-shot Transfer"]
    
    C2 --> F3["mBERT Analysis"]
    C2 --> F4["Language-specific Features"]
```

### Key Research Questions and Findings

1. **Syntactic Knowledge**: PLMs encode hierarchical syntactic information
   - "A Structural Probe for Finding Syntax in Word Representations" (Hewitt & Manning) demonstrated that BERT embeddings encode parse tree distances
   - "BERT Rediscovers the Classical NLP Pipeline" (Tenney et al.) showed that different linguistic tasks are captured at different layers

2. **Factual Knowledge**: PLMs store factual information that can be extracted
   - "Language Models as Knowledge Bases?" (Petroni et al.) showed BERT could retrieve factual knowledge without fine-tuning
   - "AUTOPROMPT" (Shin et al.) demonstrated techniques to elicit knowledge through automatically generated prompts

3. **Cross-lingual Capabilities**: 
   - "How multilingual is Multilingual BERT?" (Pires et al.) revealed strong cross-lingual transfer for structurally similar languages
   - "Identifying Elements Essential for BERT's Multilinguality" (Dufter & Schütze) explored architectural components necessary for cross-lingual transfer

Sources: [README.md:111-113](), [README.md:130-148]()

## Representation Analysis

This research direction examines the properties of vector representations produced by PLMs and how they capture meaning.

### Geometric Properties

Studies explore the geometric structure of PLM embedding spaces:

1. **Contextual Variation**: Measuring how word representations change across contexts
   - "How Contextual are Contextualized Word Representations?" (Ethayarajh) quantified contextuality across layers in ELMo, BERT, and GPT-2

2. **Visualization Techniques**: Methods to project high-dimensional representations into visualizable spaces
   - "Visualizing and Measuring the Geometry of BERT" (Coenen et al.) mapped BERT's representation space and found linear structures

### Layer-wise Progression

Research shows a progression of capabilities across model layers:

| Layer Position | Typical Capabilities |
|----------------|---------------------|
| Lower Layers | Surface features, part-of-speech information |
| Middle Layers | Syntactic structures, phrase-level information | 
| Upper Layers | Semantic information, task-specific features |

Sources: [README.md:115-116](), [README.md:120-122](), [README.md:127-128]()

## Capability Probing

Probing involves designing specific tasks to test what capabilities PLMs possess, often revealing both strengths and limitations.

```mermaid
graph TD
    A["Capability Probing"]
    A --> B["Probing Tasks"]
    A --> C["Challenge Sets"]
    A --> D["Adversarial Testing"]
    
    B --> B1["Number Reasoning"]
    B --> B2["Logical Reasoning"]
    B --> B3["Commonsense Knowledge"]
    
    C --> C1["Controlled Test Sets"]
    C --> C2["Negation Understanding"]
    C --> C3["Counterfactual Reasoning"]
    
    D --> D1["Universal Adversarial Triggers"]
    D --> D2["Perturbation Analysis"]
    D --> D3["Robustness Assessment"]
    
    B1 --> E1["Do NLP Models Know Numbers?"]
    B2 --> E2["Probing Natural Language Arguments"]
    B3 --> E3["NumerSense: Commonsense Knowledge"]
    
    C2 --> E4["Negated and Misprimed Probes"]
    C3 --> E5["Birds Can Talk, But Cannot Fly"]
    
    D1 --> E6["Universal Adversarial Triggers"]
    D2 --> E7["Perturbed Masking"]
```

### Notable Probing Studies and Findings

1. **Numerical Reasoning**: Models struggle with consistent numerical reasoning
   - "Do NLP Models Know Numbers?" (Wallace et al.) showed limitations in numerical understanding
   - "Birds have four legs?! NumerSense" (Lin et al.) exposed weaknesses in numerical commonsense

2. **Logical Consistency**: PLMs often fail at maintaining logical consistency
   - "Negated and Misprimed Probes" (Kassner & Schütze) revealed that models struggle with negation

3. **Robustness**: Models are vulnerable to adversarial attacks
   - "Universal Adversarial Triggers" (Wallace et al.) demonstrated that specific input phrases can cause models to generate targeted outputs
   - "Is BERT Really Robust?" (Jin et al.) showed how text classification models are vulnerable to word substitution attacks

Sources: [README.md:109](), [README.md:121](), [README.md:122](), [README.md:143-147]()

## Analysis Tools and Methodologies

The research community has developed various tools and methodologies for analyzing PLMs:

| Tool/Method | Purpose | Notable Implementation |
|-------------|---------|------------------------|
| Attention Visualization | Visualize attention patterns | BertViz |
| Probing Classifiers | Test for specific linguistic features | Edge Probing |
| Structural Probes | Test for syntactic structure | Hewitt & Manning's Structural Probe |
| Intervention Methods | Test causal relationships | Head pruning, neuron ablation |
| Challenge Sets | Test specific capabilities | LAMA probe, BLiMP |
| Interpretability Analysis | Explain model predictions | Integrated Gradients, LIME |

### Model Analysis Workflow

```mermaid
flowchart LR
    A["Pre-trained Model"] --> B["Feature Extraction"]
    B --> C1["Probing Classifiers"]
    B --> C2["Visualization"]
    B --> C3["Intervention"]
    B --> C4["Challenge Sets"]
    
    C1 --> D["Capability Assessment"]
    C2 --> D
    C3 --> D
    C4 --> D
    
    D --> E["Model Understanding"]
    E --> F1["Better Model Design"]
    E --> F2["Model Improvements"]
    E --> F3["Task-specific Adaptations"]
```

Sources: [README.md:107-109](), [README.md:133-136]()

## Key Challenges and Future Directions

Despite significant progress, several challenges remain in PLM analysis:

1. **Correlation vs. Causation**: Determining whether observed correlations between model components and linguistic phenomena are causal
2. **Interpretability Trade-offs**: Balancing the complexity of models with their interpretability
3. **Evaluation Metrics**: Developing standardized metrics for comparing analysis methods
4. **Scaling Analysis**: Adapting analysis techniques to increasingly larger models
5. **Cross-architectural Analysis**: Comparing different architectural paradigms (e.g., encoder-only vs. decoder-only)

### Emerging Research Directions

1. **Mechanistic Interpretability**: Moving beyond correlational analysis to understand causal mechanisms
2. **Concept-based Interpretations**: Analyzing models in terms of higher-level concepts rather than individual neurons
3. **Faithfulness Metrics**: Developing metrics to assess how faithfully interpretations reflect model behavior
4. **Multilingual Understanding**: Deeper analysis of how multilingual models represent different languages
5. **Knowledge Boundaries**: Determining the limits of knowledge that can be encoded in model parameters

Sources: [README.md:138-148]()

## Conclusion

Model analysis research provides crucial insights into the inner workings of PLMs, helping researchers and practitioners understand their capabilities, limitations, and potential improvements. As PLMs continue to grow in size and capability, developing more sophisticated analysis methods remains an important research direction for the field.

---

# Page: Finetuning & Adaptation

# Finetuning & Adaptation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers approaches for adapting Pre-trained Language Models (PLMs) to specific domains and tasks through finetuning and adaptation techniques. It focuses on methods that enable PLMs to be effectively utilized for downstream applications by adjusting model parameters or implementing specialized adaptation strategies. For information about prompt-based methods of adaptation, see [Prompt-based Tuning](#3.4).

## Introduction to Finetuning & Adaptation

Finetuning is a fundamental technique in the utilization of PLMs, where a pre-trained model undergoes additional training on task-specific data to adapt its parameters for downstream applications. Adaptation represents a broader set of techniques that includes finetuning and extends to other methods of transferring PLM knowledge to specific domains or tasks.

```mermaid
flowchart TB
    subgraph "PLM Lifecycle"
        direction LR
        Pretraining["Pre-training Phase
        (General Knowledge)"]
        -->|"Transfer"| Adaptation["Adaptation Phase"]
        -->|"Application"| Deployment["Downstream Tasks"]
    end
    
    subgraph "Adaptation Methods"
        direction TB
        Finetuning["Traditional Finetuning
        (All parameters)"]
        DomainAdapt["Domain Adaptation
        (Domain-specific data)"]
        TaskAdapt["Task Adaptation
        (Task-specific data)"]
        Parameter["Parameter-efficient
        Adaptation"]
    end
    
    Adaptation --- Finetuning
    Adaptation --- DomainAdapt
    Adaptation --- TaskAdapt
    Adaptation --- Parameter
```

Sources: [README.md:150-158]()

## Types of Adaptation

PLM adaptation can be broadly categorized into two main approaches:

### Domain Adaptation

Domain adaptation focuses on adapting PLMs to specific domains (e.g., medical, legal, financial) to improve performance on domain-specific tasks. This typically involves continued pre-training on domain-specific corpora before task-specific finetuning.

### Task Adaptation

Task adaptation concentrates on optimizing PLMs for specific NLP tasks such as text classification, named entity recognition, question answering, or summarization, regardless of domain.

```mermaid
flowchart LR
    subgraph "Pre-trained Model"
        BERT["BERT/RoBERTa/GPT/etc."]
    end
    
    subgraph "Domain Adaptation"
        ContinuedPT["Continued Pre-training
        on Domain Data"]
    end
    
    subgraph "Task Adaptation"
        TaskFT["Task-specific
        Finetuning"]
    end
    
    subgraph "Applications"
        MedQA["Medical QA"]
        LegalNER["Legal NER"]
        FinCls["Financial Classification"]
        GenSum["General Summarization"]
    end
    
    BERT -->|"Domain Text"| ContinuedPT
    BERT -->|"Task Data"| TaskFT
    
    ContinuedPT -->|"+ Task Data"| MedQA
    ContinuedPT -->|"+ Task Data"| LegalNER
    ContinuedPT -->|"+ Task Data"| FinCls
    
    TaskFT --> GenSum
```

Sources: [README.md:154]()

## Key Techniques and Approaches

### Regularized Optimization

SMART (Smoothness-inducing Adversarial Regularization) is a technique that enhances the robustness and generalization of finetuned models through principled regularized optimization, addressing the overfitting issues common in traditional finetuning.

| Technique | Key Features | Benefits |
|-----------|-------------|----------|
| SMART     | Adversarial regularization with bregman proximal point optimization | Improves robustness and generalization |

Sources: [README.md:152]()

### Model Parameter Tailoring

Monte-Carlo methods provide an alternative approach to traditional finetuning by selectively adapting parameters based on their importance for specific tasks, enhancing efficiency and performance.

Sources: [README.md:153]()

### Continued Pre-training

Continued pre-training on domain-specific data before task finetuning has been shown to significantly improve performance, especially for domain-specific applications. This approach bridges the gap between general language understanding and domain-specific knowledge.

```mermaid
flowchart LR
    subgraph "Domain Adaptation Process"
        direction TB
        Initial["Initial PLM
        (e.g., BERT)"]
        -->|"Domain Corpus"| ContinuedPT["Continued
        Pre-training"]
        -->|"Task Data"| TaskFT["Task 
        Finetuning"]
        -->|"Deployment"| FinalModel["Domain-adapted
        Task-specific Model"]
    end
    
    subgraph "Domain Examples"
        Biomedical["Biomedical Texts"]
        Scientific["Scientific Papers"]
        Legal["Legal Documents"]
        Financial["Financial Reports"]
    end
    
    Biomedical -.- ContinuedPT
    Scientific -.- ContinuedPT
    Legal -.- ContinuedPT
    Financial -.- ContinuedPT
```

Sources: [README.md:154]()

### Knowledge Retention Methods

Catastrophic forgetting is a common issue in finetuning, where the model loses previously acquired knowledge. Techniques like Recall and Learn address this by incorporating mechanisms to preserve general language understanding while adapting to specific tasks.

Sources: [README.md:155]()

### Alternative Finetuning Approaches

#### Masking-based Adaptation

This approach uses masking strategies instead of traditional finetuning to adapt PLMs, offering efficiency benefits by freezing most parameters and only training a small subset.

Sources: [README.md:156]()

#### Long Text Processing

CogLTX addresses the challenge of applying PLMs like BERT to longer texts by incorporating cognitive-inspired mechanisms for handling documents that exceed the maximum sequence length of standard models.

Sources: [README.md:157]()

## Practical Implementation Considerations

### General Finetuning Process

```mermaid
sequenceDiagram
    participant PLM as "Pre-trained Model"
    participant Data as "Task Data"
    participant Train as "Training Process"
    participant Eval as "Evaluation"
    participant Deploy as "Deployment"
    
    PLM ->> Train: Initialize with pre-trained weights
    Data ->> Train: Provide task-specific examples
    Train ->> Train: Update model parameters
    Train ->> Eval: Output finetuned model
    Eval ->> Deploy: Deploy if performance meets criteria
    Eval ->> Train: Adjust hyperparameters if needed
    
    Note over Train: Key Hyperparameters:<br/>Learning rate<br/>Batch size<br/>Training epochs<br/>Weight decay
```

Sources: [README.md:150-158]()

### Finetuning vs. Prompt-based Tuning

Traditional finetuning updates model parameters for each specific task, potentially requiring significant computational resources for multiple tasks. In contrast, prompt-based tuning (covered in [section 3.4](#3.4)) focuses on formulating inputs that guide the model's behavior without extensive parameter updates.

| Aspect | Traditional Finetuning | Prompt-based Tuning |
|--------|------------------------|---------------------|
| Parameter Updates | Updates most/all model parameters | Minimal parameter updates |
| Task Adaptability | Requires separate model for each task | Can handle multiple tasks with same model |
| Resource Requirements | Higher computational and storage needs | More efficient |
| Performance | Generally high performance with sufficient data | Competitive with less task-specific data |

Sources: [README.md:150-158](), [README.md:160-162]()

## Challenges and Future Directions

### Current Challenges

1. **Catastrophic Forgetting**: Models may lose general language understanding when finetuned on specific tasks
2. **Data Efficiency**: Traditional finetuning requires substantial task-specific data
3. **Computational Resources**: Full model finetuning is computationally expensive
4. **Transfer Capability**: Difficulty in transferring knowledge across substantially different domains

### Emerging Solutions

1. **Parameter-Efficient Finetuning**: Methods that update only a small subset of parameters
2. **Regularization Techniques**: Approaches that prevent overfitting to task-specific data
3. **Multi-Task Learning**: Finetuning on multiple related tasks simultaneously
4. **Hybrid Approaches**: Combining finetuning with prompt-based methods

Sources: [README.md:150-158]()

## Related Areas

Finetuning and adaptation interface closely with other PLM research areas:

1. **Model Compression & Acceleration** [Section 3.1](#3.1): Techniques to make finetuned models smaller and faster
2. **Model Analysis** [Section 3.2](#3.2): Understanding how finetuning affects internal representations
3. **Prompt-based Tuning** [Section 3.4](#3.4): Alternative adaptation approach using prompts instead of parameter updates

```mermaid
graph TD
    subgraph "PLM Research Areas"
        Models["PLM Model Architectures"]
        Compression["Model Compression 
        & Acceleration"]
        Analysis["Model Analysis"]
        Finetuning["Finetuning & Adaptation"]
        Prompt["Prompt-based Tuning"]
    end
    
    Models --> Finetuning
    Finetuning <--> Compression
    Finetuning <--> Analysis
    Finetuning <--> Prompt
    
    subgraph "Finetuning & Adaptation"
        TradFT["Traditional Finetuning"]
        DomainFT["Domain Adaptation"]
        ParameterEff["Parameter-Efficient Tuning"]
        RegFT["Regularized Finetuning"]
    end
```

Sources: [README.md:78-158](), [README.md:104-148](), [README.md:160-162]()

---

# Page: Prompt-based Tuning

# Prompt-based Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a technical overview of prompt-based tuning techniques for Pre-trained Language Models (PLMs). It covers the fundamental concepts, methodologies, and applications of using prompts to guide PLM behavior. For information about traditional fine-tuning approaches, see [Finetuning & Adaptation](#3.3).

## 1. Introduction to Prompt-based Tuning

Prompt-based tuning is an adaptation technique that reformulates downstream tasks to match the pre-training objectives of PLMs. Unlike traditional fine-tuning that introduces new parameters and modifies most or all of the PLM's weights, prompt-based methods use carefully designed input templates to elicit knowledge from the model while minimizing parameter updates.

```mermaid
flowchart LR
    subgraph "Traditional Fine-tuning"
        PLM1["PLM"] --> TaskHead["Task-specific Head"]
        TaskHead --> Output1["Task Output"]
        Update1["Update all/most parameters"]
    end
    
    subgraph "Prompt-based Tuning"
        PLM2["PLM"] --> Prompt["Prompt Template"]
        Prompt --> MaskPred["Masked Token Prediction"]
        MaskPred --> Verbalizer["Verbalizer Mapping"]
        Verbalizer --> Output2["Task Output"]
        Update2["Update few/no parameters"]
    end
```

**Key advantages:**
- Parameter efficiency (few or no parameters updated)
- Sample efficiency (works better in few-shot scenarios)
- Closer alignment with pre-training objectives
- Preservation of general language capabilities

Sources: [README.md:160-162]()

## 2. Prompt-based Tuning Approaches

Prompt-based tuning encompasses several methodologies that vary in how prompts are created and optimized.

```mermaid
flowchart TD
    PromptTuning["Prompt-based Tuning"] --> Manual["Manual Prompting"]
    PromptTuning --> Auto["Automatic Prompting"]
    PromptTuning --> Soft["Soft Prompting"]
    
    Manual --> M1["Human-crafted Templates"]
    Manual --> M2["Discrete Text Tokens"]
    
    Auto --> A1["Template Mining"]
    Auto --> A2["Gradient-based Search"]
    Auto --> A3["Auto-generated Templates"]
    
    Soft --> S1["Continuous Vector Prompts"]
    Soft --> S2["Prefix Tuning"]
    Soft --> S3["P-tuning"]
    
    S1 --> NLP["NLP Tasks"]
    S2 --> LG["Language Generation"]
    M1 --> CLS["Classification Tasks"]
    A3 --> QA["Question Answering"]
```

### 2.1 Manual Prompting

Manual prompting involves human-designed templates that convert task inputs into formats similar to the pre-training objectives. For instance, a sentiment classification task might use:

```
Input: "The movie was excellent."
Prompt: "The movie was excellent. The sentiment is [MASK]."
Expected completion: "positive"
```

This approach requires careful template design but offers interpretability and control.

Sources: [README.md:162]()

### 2.2 Automatic Prompting

Automatic prompting addresses the limitations of manual design by algorithmically generating or optimizing prompts:

- **AutoPrompt**: Uses gradient-based token selection to optimize discrete prompts
- **Prompt Mining**: Extracts effective prompt patterns from corpus data
- **Generation-based**: Uses another model to generate candidate prompts

AUTOPROMPT, described in the repository, uses gradient-informed search to automatically generate prompts that elicit knowledge from PLMs.

Sources: [README.md:147]()

### 2.3 Soft Prompting

Soft prompting moves beyond discrete tokens by using continuous, learnable vectors as prompts:

- **Prompt Tuning**: Optimizes a small number of continuous vectors prepended to inputs
- **Prefix Tuning**: Adds trainable vectors to each transformer layer
- **P-tuning**: Uses a small neural network to generate continuous prompts

These approaches offer greater expressiveness and are typically more effective but less interpretable than discrete prompts.

Sources: [README.md:162]()

## 3. Technical Components

The prompt-based tuning architecture consists of several key technical components:

```mermaid
sequenceDiagram
    participant Input as "Task Input"
    participant Template as "Prompt Template"
    participant PLM as "Pre-trained LM"
    participant Verbalizer as "Verbalizer"
    participant Output as "Task Output"
    
    Input->>Template: Raw input text
    Template->>PLM: Formatted prompt with [MASK]
    Note over Template,PLM: Template converts task to cloze/generation format
    PLM->>PLM: Process through transformer layers
    PLM->>Verbalizer: Token probabilities at [MASK] position
    Note over PLM,Verbalizer: Distribution over vocabulary
    Verbalizer->>Output: Map vocab to task-specific labels
    Note over Verbalizer,Output: e.g., "good" → positive class
```

### 3.1 Prompt Templates

Prompt templates define how to transform task inputs into formats suitable for PLMs:

| Template Type | Description | Example |
|---------------|-------------|---------|
| Cloze-style | Includes a [MASK] token to be filled | "The sentiment of {text} is [MASK]." |
| Prefix | Text prepended to original input | "Classify as positive or negative: {text}" |
| Instruction | Natural language task description | "Determine if the following expresses a positive or negative sentiment: {text}" |
| Demonstration | Few-shot examples before the test case | "Review: Great film! Sentiment: positive \n Review: {text} Sentiment:" |

### 3.2 Verbalizers

Verbalizers map the output space of the PLM (vocabulary distribution) to task-specific labels:

```
Sentiment Classification Verbalizer:
- "good", "great", "excellent" → Positive class
- "bad", "terrible", "poor" → Negative class
```

For complex tasks, verbalizers may use multiple tokens or scoring functions.

### 3.3 Optimization Strategies

Several optimization strategies exist for prompt-based methods:

| Strategy | Description | Suitable For |
|----------|-------------|-------------|
| Frozen PLM + Template Tuning | Only template parameters updated | Parameter-efficient adaptation |
| Prompt Engineering | Manual refinement of templates | Zero/few-shot scenarios |
| Mixed Tuning | Update both prompts and subset of PLM parameters | Complex tasks |
| Multitask Prompt Tuning | Shared prompt across multiple tasks | Transfer learning |

Sources: [README.md:147-148]()

## 4. Applications and Use Cases

Prompt-based tuning has been successfully applied to various NLP tasks:

- **Classification**: Sentiment analysis, topic classification, stance detection
- **Structured Prediction**: Named entity recognition, relation extraction
- **Generation**: Summarization, translation, code generation
- **Reasoning**: Commonsense reasoning, mathematical problem solving
- **Knowledge Probing**: Extracting factual knowledge from PLMs

## 5. Relationship to Other Research Areas

Prompt-based tuning connects with several other PLM research directions:

```mermaid
graph TD
    PT["Prompt-based Tuning"]
    
    PT --- FT["Fine-tuning & Adaptation"]
    PT --- MA["Model Analysis"]
    PT --- MC["Model Compression"]
    PT --- MM["Multimodal PLMs"]
    
    FT --- FT1["Parameter-efficient fine-tuning"]
    MA --- MA1["Knowledge probing"]
    MC --- MC1["Distillation with prompts"]
    MM --- MM1["Vision-language prompting"]
    
    PT --- RLH["Reinforcement Learning with Human Feedback"]
    PT --- COR["Chain-of-Thought Reasoning"]
    
    style PT fill:#f9f,stroke:#333,stroke-width:2px
```

The current research in PLMs increasingly adopts prompt-based approaches, especially for models with scaling capabilities where traditional fine-tuning becomes computationally prohibitive.

Sources: [README.md:160-162]()

## 6. Current Research Directions

Recent research focuses on several key areas:

1. **Prompt Engineering**: Systematic methods for designing effective prompts
2. **Multimodal Prompting**: Extending prompting to vision, audio, and other modalities
3. **Instruction Tuning**: Using natural language instructions as prompts
4. **Chain-of-Thought**: Prompting models to show intermediate reasoning steps
5. **Retrieval-Augmented Prompting**: Combining prompts with information retrieval

The repository maintainers have created a dedicated collection of papers on prompt-based tuning at https://github.com/thunlp/PromptPapers, indicating the growing importance of this research direction.

Sources: [README.md:160-162]()

## 7. Tools and Resources

While the main repository doesn't implement specific prompt-based tuning tools, several frameworks in the broader ecosystem support this paradigm:

- Hugging Face Transformers: Provides prompt-based pipelines
- OpenPrompt: A framework dedicated to prompt-based learning
- LangChain: Supports prompt engineering and chaining
- PromptSource: A repository of prompts for various tasks

For more tools supporting PLM development, see [Tools and Libraries](#4.2).

Sources: [README.md:162]()

---

# Page: Resources and References

# Resources and References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides additional materials and references for researchers working with Pre-trained Language Models (PLMs). For specific details about PLM model architectures, see [Pre-trained Language Models](#2). For information about research techniques like model compression or analysis, see [PLM Research Areas](#3).

## Survey Papers

The repository highlights key survey papers that provide comprehensive overviews of the PLM landscape:

### Comprehensive Overviews
* **Pre-Trained Models: Past, Present and Future** (Han et al., 2021)
  * Authors: Xu Han, Zhengyan Zhang, Ning Ding, Yuxian Gu, Xiao Liu, et al.
  * Publication: arXiv:2106.07139
  * Coverage: Historical development, architectural innovations, training objectives, adaptation approaches, and future directions

Sources: [README.md:21-23]()

## Tools and Libraries

### Hugging Face Transformers
The most widely referenced library for working with PLMs:

* **Transformers: State-of-the-art Natural Language Processing** (Wolf et al., 2020)
  * Published at EMNLP 2020
  * Features:
    * Implementation of popular PLMs (BERT, GPT, T5, etc.)
    * Support for PyTorch and TensorFlow
    * Utilities for tokenization, fine-tuning, and inference
  * GitHub: huggingface/transformers

### PLM Ecosystem Diagram

```mermaid
graph TD
    Resources["PLM Resources"] --> Models["Pre-trained Models"]
    Resources --> Implementations["Model Implementations"]
    Resources --> Tools["Software Tools"]
    Resources --> Tutorials["Tutorials & Resources"]
    
    Models --> OpenPLMs["THUNLP Open PLMs"]
    OpenPLMs --> CPM2["CPM-2 Repository"]
    OpenPLMs --> CPM1["CPM-1 Repository"]
    OpenPLMs --> OpenCLaP["OpenCLaP Repository"]
    
    CPM2 --> CPM2Code["github.com/TsinghuaAI/CPM-2"]
    CPM1 --> CPM1Code["github.com/TsinghuaAI/CPM-Generate"]
    OpenCLaP --> OpenCLaPCode["github.com/thunlp/OpenCLaP"]
    
    Tools --> HuggingFace["Hugging Face Transformers"]
    HuggingFace --> HFCode["github.com/huggingface/transformers"]
    
    Tutorials --> TransferLearning["Transfer Learning in NLP Tutorial"]
    Tutorials --> FamilyDiagram["PLM Family Diagram"]
```

Sources: [README.md:7-9](), [README.md:15-19](), [README.md:166-167]()

## Open PLM Implementations

The repository maintainers (THUNLP) have released several pre-trained language models:

1. **CPM-2** (Cost-Effective Pre-trained Language Models, 2021)
   * Focus: Efficient pre-training approach for Chinese language
   * Repository: github.com/TsinghuaAI/CPM-2

2. **CPM-1** (Chinese Pre-trained Language Model, 2020)
   * Paper: arXiv:2012.00413
   * Repository: github.com/TsinghuaAI/CPM-Generate

3. **OpenCLaP** (Open-source Chinese Language Pre-Trained Model Zoo, 2019)
   * Collection of Chinese language pre-trained models
   * Repository: github.com/thunlp/OpenCLaP

Sources: [README.md:15-19]()

## Tutorial Resources

Key tutorials referenced in the repository:

1. **Transfer Learning in Natural Language Processing**
   * Presented at NAACL 2019
   * Authors: Sebastian Ruder, Matthew E. Peters, Swabha Swayamdipta, Thomas Wolf
   * Content: Techniques for transfer learning in NLP using pre-trained models

2. **PLM Family Diagram**
   * Visual overview of PLM relationships
   * Available as PPT file for presentation use

Sources: [README.md:7-9](), [README.md:165-167]()

## PLM Research Workflow

```mermaid
flowchart LR
    subgraph ResearchProcess["PLM Research Process"]
        direction LR
        Start["Research Question"] --> Understand["Understand PLM Types"]
        Understand --> Select["Select Appropriate Model"]
        Select --> Implement["Implement Solution"]
        Implement --> Evaluate["Evaluate Results"]
    end
    
    subgraph ResourceUsage["Supporting Resources"]
        SurveyPapers["Survey Papers"]
        ModelPapers["Model Documentation"]
        OpenModels["Pre-trained Models"]
        TransformersLib["Transformers Library"]
        TutorialMaterials["Tutorial Materials"]
    end
    
    SurveyPapers --> Understand
    ModelPapers --> Select
    OpenModels --> Implement
    TransformersLib --> Implement
    TutorialMaterials --> Understand
    TutorialMaterials --> Implement
```

Sources: [README.md:7-9](), [README.md:15-19](), [README.md:21-23](), [README.md:165-167]()

## License and Usage Information

The PLMpapers repository serves as a curated collection of research papers and resources. As stated in the README: "Feel free to distribute or use it!" 

The repository includes:
1. Paper references organized by research category
2. The PLM family diagram available for use in presentations
3. Links to open-source implementations

When using specific models or implementations referenced in this repository, researchers should refer to the original sources for their specific license terms and usage conditions.

Sources: [README.md:7-11]()

## Paper Organization Table

The repository organizes papers into the following categories:

| Category | Description | Location in README |
|----------|-------------|-------------------|
| PLM Models | Foundational papers on model architectures | Lines 25-78 |
| Model Compression | Techniques for making PLMs smaller and faster | Lines 79-102 |
| Model Analysis | Methods and findings from analyzing PLMs | Lines 104-148 |
| Finetuning & Adaptation | Approaches for adapting PLMs to tasks | Lines 150-158 |
| Prompt-based Tuning | Techniques using prompts with PLMs | Lines 160-162 |
| Tutorials & Resources | Learning materials and tools | Lines 164-167 |

Sources: [README.md:25-167]()

---

# Page: Survey Papers

# Survey Papers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page catalogs and organizes comprehensive survey papers related to Pre-trained Language Models (PLMs). Survey papers provide critical overviews of the rapidly evolving PLM landscape, synthesizing research findings, methodologies, and trends. For specific PLM implementations, see [Pre-trained Language Models](#2), and for detailed research areas, see [PLM Research Areas](#3).

Sources: [README.md:21-23]()

## Key Survey Paper

The primary survey paper highlighted in the repository is:

**Pre-Trained Models: Past, Present and Future**  
*Xu Han, Zhengyan Zhang, Ning Ding, Yuxian Gu, Xiao Liu, Yuqi Huo, Jiezhong Qiu, Liang Zhang, Wentao Han, Minlie Huang, Qin Jin, Yanyan Lan, Yang Liu, Zhiyuan Liu, Zhiwu Lu, Xipeng Qiu, Ruihua Song, Jie Tang, Ji-Rong Wen, Jinhui Yuan, Wayne Xin Zhao, Jun Zhu*  
arXiv:2106.07139 2021.

This comprehensive survey covers the full evolution of pre-trained language models, analyzing their historical development, current state, and future directions. The paper is particularly valuable as it's authored by researchers from THUNLP, the same group that maintains this repository.

Sources: [README.md:21-23]()

## Survey Papers by Research Focus

Survey papers often specialize in different aspects of PLM research. The following diagram illustrates how survey papers map to the major research areas covered in this repository:

```mermaid
flowchart TD
    subgraph "PLM_Survey_Papers"
        SurveyNode["Survey Papers"]
    end

    subgraph "PLM_Categories"
        ModelArch["Model Architecture Surveys"]
        CompSurvey["Compression & Efficiency Surveys"]
        AnalSurvey["Analysis & Interpretability Surveys"]
        FineSurvey["Finetuning & Adaptation Surveys"]
        PromptSurvey["Prompt-based Learning Surveys"]
        AppSurvey["Application-specific Surveys"]
    end

    SurveyNode --> ModelArch
    SurveyNode --> CompSurvey
    SurveyNode --> AnalSurvey
    SurveyNode --> FineSurvey
    SurveyNode --> PromptSurvey
    SurveyNode --> AppSurvey

    ModelArch --> |"References"| ModelPapers["Papers in section 2"]
    CompSurvey --> |"References"| CompPapers["Papers in section 3.1"]
    AnalSurvey --> |"References"| AnalPapers["Papers in section 3.2"]
    FineSurvey --> |"References"| FinePapers["Papers in section 3.3"]
    PromptSurvey --> |"References"| PromptPapers["Papers in section 3.4"]
```

Sources: [README.md:25-78](), [README.md:79-102](), [README.md:104-148](), [README.md:150-158](), [README.md:160-162]()

## PLM Evolution Timeline and Survey Coverage

The following timeline illustrates the evolution of PLMs and how survey papers serve to document and analyze this progression:

```mermaid
timeline
    title Evolution of PLMs and Survey Coverage
    
    section 2018: First Generation PLMs
        ELMo : Contextual word embeddings
        ULMFiT : Transfer learning for NLP
        GPT : Unidirectional Transformer
        BERT : Bidirectional Transformer
    
    section 2019: Diversification
        GPT-2 : Larger generative models
        RoBERTa : Optimized training
        XLNet : Permutation language modeling
        ALBERT : Parameter-efficient models
        T5/BART : Seq2seq pre-training
    
    section 2020: Scaling & Efficiency
        Distillation studies : Knowledge transfer
        Analysis papers : Understanding capabilities
        Domain adaptation : Specialized PLMs
    
    section 2021: Comprehensive Surveys
        Pre-Trained Models: Past, Present and Future : Holistic overview
        Specialized surveys : Focused on research areas
```

Sources: [README.md:25-78](), [README.md:21-23]()

## Survey Paper Categorization

Survey papers on PLMs can be categorized based on their scope and focus. The table below presents a taxonomy:

| Type | Focus | Value to Researchers |
|------|-------|----------------------|
| Comprehensive | General PLM landscape | Provides overview of entire field; good for newcomers |
| Architecture-focused | Model designs and innovations | Helps understand technical evolution of PLMs |
| Task-specific | Performance on particular NLP tasks | Guides application of PLMs to specific problems |
| Domain-specific | PLMs for particular domains (biomedical, legal, etc.) | Supports specialized implementations |
| Method-specific | Particular techniques (compression, analysis) | Deepens understanding of specific research areas |
| Chronological | Evolution over time | Contextualizes advances in historical framework |

Sources: [README.md:21-23](), [README.md:25-78]()

## Using Survey Papers for PLM Research

Survey papers are valuable entry points for researchers working with PLMs. They provide:

1. **Context and background** for understanding the evolution of PLM research
2. **Taxonomies and categorizations** that help organize the vast landscape of PLM literature
3. **Comparative analyses** of different models and approaches
4. **Identification of research gaps** and future directions
5. **Standardized terminology** and evaluation frameworks

For researchers using this repository, survey papers can serve as navigational aids to the more specific research areas and papers categorized in other sections.

## Relationship to Other Resources

The following diagram illustrates how survey papers relate to other resources in the PLMpapers repository:

```mermaid
graph TD
    subgraph "Resources_Section"
        SurveyPapers["4.1 Survey Papers"]
        Tools["4.2 Tools and Libraries"]
        Licenses["4.3 License and Usage"]
    end
    
    subgraph "PLM_Knowledge_Structure"
        Overview["1. Overview"]
        Models["2. Pre-trained Language Models"]
        Research["3. PLM Research Areas"]
    end
    
    SurveyPapers --> |"Synthesizes"| Overview
    SurveyPapers --> |"Categorizes"| Models
    SurveyPapers --> |"Analyzes"| Research
    SurveyPapers --> |"Recommends"| Tools
    
    Researcher["Researcher"] --> SurveyPapers
    SurveyPapers --> |"Guides to specific"| PaperLists["Paper Lists by Category"]
```

Sources: [README.md:5-11](), [README.md:21-23]()

## Citation Practices for Survey Papers

When using survey papers for research, it's important to both cite the survey itself and the original papers for specific claims. The repository structure facilitates this by organizing papers into research categories that correspond to sections typically found in comprehensive surveys.

Sources: [README.md:11]()

---

# Page: Tools and Libraries

# Tools and Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the software tools and libraries available for researchers and practitioners working with Pre-trained Language Models (PLMs). It covers frameworks for accessing, implementing, and deploying PLMs, as well as specialized utilities for tasks such as fine-tuning, compression, and analysis. For information about the PLM models themselves, see [Pre-trained Language Models](#2), and for specific research directions, see [PLM Research Areas](#3).

Sources: [README.md:1-12]()

## Overview of PLM Ecosystem

Pre-trained Language Models require specialized tools throughout their lifecycle - from pre-training and adaptation to deployment and analysis. The diagram below shows the major categories of tools and their relationships in the PLM ecosystem.

```mermaid
flowchart TD
    subgraph "PLM Ecosystem"
        ModelImplementations["Model Implementations"]
        ModelRepositories["Model Repositories"]
        TrainingFrameworks["Training Frameworks"]
        AdaptationTools["Adaptation Tools"]
        AnalysisTools["Analysis Tools"]
        DeploymentTools["Deployment Tools"]
    end
    
    ModelImplementations --> ModelRepositories
    TrainingFrameworks --> ModelImplementations
    ModelRepositories --> AdaptationTools
    ModelRepositories --> AnalysisTools
    AdaptationTools --> DeploymentTools
    AnalysisTools --> AdaptationTools
```

Sources: [README.md:6-11](), [README.md:164-167]()

## Model Access and Implementation Frameworks

### Hugging Face Transformers

Hugging Face Transformers is the most widely-used library for accessing and working with PLMs. It provides a unified API for using pre-trained models across multiple frameworks (PyTorch, TensorFlow, JAX) and offers easy access to over a thousand pre-trained models.

```mermaid
flowchart LR
    subgraph "HuggingFace Transformers Library"
        ModelHub["Model Hub"]
        Tokenizers["Tokenizers"]
        ModelArchitectures["Model Architectures"]
        Pipelines["Pipelines API"]
    end
    
    ModelHub --> ModelArchitectures
    Tokenizers --> ModelArchitectures
    ModelArchitectures --> Pipelines
    
    subgraph "Supported Models"
        BERT["BERT"]
        GPT["GPT Family"]
        T5["T5"]
        BART["BART"]
        RoBERTa["RoBERTa"]
        XLNet["XLNet"]
        ELECTRA["ELECTRA"]
        OtherModels["Many Others..."]
    end
    
    ModelHub --> BERT
    ModelHub --> GPT
    ModelHub --> T5
    ModelHub --> BART
    ModelHub --> RoBERTa
    ModelHub --> XLNet
    ModelHub --> ELECTRA
    ModelHub --> OtherModels
```

Sources: [README.md:33-37](), [README.md:166-167]()

### Open PLM Repositories

Several research institutions maintain repositories of open-source PLMs:

| Repository | Organization | Focus | URL Reference |
|------------|--------------|-------|---------------|
| CPM-2 | TsinghuaAI | Cost-effective PLMs | [Model&Code](https://github.com/TsinghuaAI/CPM-2) |
| CPM-1 | TsinghuaAI | Chinese PLM | [Model&Code](https://github.com/TsinghuaAI/CPM-Generate) |
| OpenCLaP | THUNLP | Chinese Language Pre-Trained Models | [Link](https://github.com/thunlp/OpenCLaP) |

Sources: [README.md:13-19]()

## Major Tool Categories

### Model Implementation and Adaptation Tools

Tools for implementing, training, and adapting PLMs form the core of the ecosystem. The following diagram shows the typical workflow and tools involved in the adaptation process.

```mermaid
flowchart TD
    subgraph "PLM Adaptation Workflow"
        PretrainedModel["Pretrained Model"]
        FineTuning["Fine-Tuning"]
        PromptTuning["Prompt-based Tuning"]
        KnowledgeDistillation["Knowledge Distillation"]
        ModelCompression["Model Compression"]
        TaskSpecificDeployment["Task-Specific Deployment"]
    end
    
    PretrainedModel --> FineTuning
    PretrainedModel --> PromptTuning
    PretrainedModel --> KnowledgeDistillation
    KnowledgeDistillation --> ModelCompression
    FineTuning --> TaskSpecificDeployment
    PromptTuning --> TaskSpecificDeployment
    ModelCompression --> TaskSpecificDeployment
    
    subgraph "Popular Tools"
        HuggingFaceTransformers["Hugging Face Transformers"]
        MTTDNN["MT-DNN"]
        TinyBERT["TinyBERT Framework"]
        ALBERTTools["ALBERT Toolkit"]
        DistilBERTTools["DistilBERT Framework"]
        DeeBERT["DeeBERT"]
    end
    
    FineTuning -.-> HuggingFaceTransformers
    FineTuning -.-> MTTDNN
    KnowledgeDistillation -.-> TinyBERT
    KnowledgeDistillation -.-> DistilBERTTools
    ModelCompression -.-> ALBERTTools
    ModelCompression -.-> DeeBERT
```

Sources: [README.md:79-102](), [README.md:150-158](), [README.md:160-162]()

### Frameworks for Model Compression and Acceleration

Model compression is critical for deploying large PLMs in resource-constrained environments. The following table summarizes key frameworks for PLM compression:

| Framework | Approach | Key Features | Code Reference |
|-----------|----------|--------------|---------------|
| TinyBERT | Knowledge Distillation | Two-stage distillation (general & task-specific) | https://github.com/huawei-noah/Pretrained-Language-Model/tree/master/TinyBERT |
| DistilBERT | Knowledge Distillation | Triple loss for distillation | https://github.com/huggingface/transformers |
| ALBERT | Weight Reduction | Parameter sharing, factorized embedding | See paper implementation |
| DeeBERT | Dynamic Early Exiting | Accelerated inference via early exit | See ACL 2020 paper |
| DynaBERT | Dynamic Networks | Adaptive width and depth | See NeurIPS 2020 paper |
| BERT-of-Theseus | Progressive Module Replacing | Iterative module replacement | See EMNLP 2020 paper |

Sources: [README.md:79-102]()

### Analysis and Probing Tools

Tools for analyzing and understanding PLM behavior are essential for research and development. The diagram below shows categories of analysis tools and their applications:

```mermaid
flowchart TD
    subgraph "PLM Analysis Tools"
        AttentionVisualization["Attention Visualization"]
        RepresentationProbing["Representation Probing"]
        LinguisticAnalysis["Linguistic Analysis"]
        BehavioralTesting["Behavioral Testing"]
        StructuralAnalysis["Structural Analysis"]
    end
    
    subgraph "Key Libraries and Frameworks"
        BERTViz["BERTViz"]
        StructuralProbe["Structural Probe"]
        LanguageModelDiagnostics["LM Diagnostics"]
        NeuralNLPProbing["Neural NLP Probing"]
        CheckList["CheckList"]
        ExplaiNLI["ExplaiNLI"]
    end
    
    AttentionVisualization --> BERTViz
    RepresentationProbing --> NeuralNLPProbing
    LinguisticAnalysis --> LanguageModelDiagnostics
    StructuralAnalysis --> StructuralProbe
    BehavioralTesting --> CheckList
    BehavioralTesting --> ExplaiNLI
```

Sources: [README.md:104-148]()

## Integration Patterns

The following diagram illustrates how the tools in the PLM ecosystem typically integrate with each other, showing the flow from model selection to application deployment:

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        TaskDefinition["Task Definition"]
        DataPreparation["Data Preparation"]
        Evaluation["Evaluation"]
    end
    
    subgraph "Code Entity Space"
        ModelSelection["ModelSelection"]
        TokenizerConfiguration["TokenizerConfiguration"]
        PreprocessingPipeline["PreprocessingPipeline"]
        ModelTraining["ModelTraining"]
        ModelOptimization["ModelOptimization"]
        ModelServing["ModelServing"]
    end
    
    TaskDefinition --> ModelSelection
    DataPreparation --> TokenizerConfiguration
    DataPreparation --> PreprocessingPipeline
    ModelSelection --> ModelTraining
    TokenizerConfiguration --> ModelTraining
    PreprocessingPipeline --> ModelTraining
    ModelTraining --> ModelOptimization
    ModelOptimization --> ModelServing
    ModelServing --> Evaluation
    
    subgraph "Tool Implementations"
        HuggingFaceHub["HuggingFaceHub"]
        TransformersTokenizers["TransformersTokenizers"]
        DatasetLibrary["DatasetLibrary"]
        TrainerAPI["TrainerAPI"]
        OptimumLibrary["OptimumLibrary"]
        TFServing["TFServing"]
        PyTorchServe["PyTorchServe"]
        ONNXRuntime["ONNXRuntime"]
    end
    
    ModelSelection -.-> HuggingFaceHub
    TokenizerConfiguration -.-> TransformersTokenizers
    PreprocessingPipeline -.-> DatasetLibrary
    ModelTraining -.-> TrainerAPI
    ModelOptimization -.-> OptimumLibrary
    ModelServing -.-> TFServing
    ModelServing -.-> PyTorchServe
    ModelServing -.-> ONNXRuntime
```

Sources: [README.md:6-11](), [README.md:164-167]()

## Task-Specific Tools

Many specialized tools exist for specific PLM applications:

### Prompt-based Tuning Tools

Prompt-based tuning has emerged as an efficient alternative to traditional fine-tuning. The THUNLP organization maintains a dedicated repository of prompt-based tuning papers and code: [PromptPapers](https://github.com/thunlp/PromptPapers).

Sources: [README.md:160-162]()

### Domain Adaptation Tools

Tools for adapting PLMs to specific domains:

| Domain | Notable Tools | Key Features |
|--------|---------------|--------------|
| Biomedical | BioBERT, SciBERT | Domain-specific vocabulary and pre-training |
| Legal | Legal-BERT | Law corpus pre-training |
| Financial | FinBERT | Financial text understanding |
| Multilingual | XLM, mBERT | Cross-lingual transfer |

Sources: [README.md:38-40](), [README.md:150-158]()

## Getting Started

The following table summarizes beginner-friendly resources for working with PLM tools:

| Resource | Description | Link Reference |
|----------|-------------|----------------|
| Hugging Face Documentation | Comprehensive guides for Transformers library | [Transformers Docs](https://huggingface.co/docs/transformers) |
| "Transfer Learning in NLP" | NAACL 2019 tutorial slides | [NAACL Slides](https://docs.google.com/presentation/d/1fIhGikFPnb7G5kr58OvYC3GN4io7MznnM0aAgadvJfc) |
| PLM Papers Repository | Organized collection of PLM research | [This Repository](https://github.com/thunlp/PLMpapers) |

Sources: [README.md:164-167]()

## Conclusion

Tools and libraries for Pre-trained Language Models form a rich ecosystem that supports the entire PLM lifecycle. From the foundational Hugging Face Transformers library to specialized tools for tasks like compression, analysis, and domain adaptation, these resources enable researchers and practitioners to leverage PLMs efficiently. As the field advances, new tools continue to emerge, particularly for emerging techniques like prompt-based tuning and efficient adaptation methods.

---

# Page: License and Usage

# License and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose

This document details the licensing terms and usage guidelines for the PLMpapers repository. It explains how researchers and practitioners can legally use, modify, distribute, and build upon the curated collection of Pre-trained Language Models (PLMs) research papers and associated materials. For information about specific tools that can be used with PLMs, see [Tools and Libraries](#4.2).

## License Overview

The PLMpapers repository is licensed under the MIT License, as specified in the repository's LICENSE file.

```mermaid
flowchart TD
    MIT["MIT License"] --> Rights["Rights Granted"]
    MIT --> Conditions["Conditions"]
    MIT --> Limitations["Limitations"]
    
    Rights --> Use["Use"]
    Rights --> Copy["Copy"]
    Rights --> Modify["Modify"]
    Rights --> Distribute["Distribute"]
    Rights --> Sublicense["Sublicense"]
    Rights --> Sell["Sell"]
    
    Conditions --> Notice["Include Original Copyright & License Notice"]
    
    Limitations --> Liability["No Liability"]
    Limitations --> Warranty["No Warranty"]
```

Sources: [LICENSE:1-21]()

## Repository Contents and Usage Rights

The PLMpapers repository primarily consists of:

```mermaid
graph TD
    PLMpapers["PLMpapers Repository"] --> README["README.md: Paper Lists"]
    PLMpapers --> LICENSE["LICENSE: MIT License"]
    PLMpapers --> PLMfamily["PLMfamily.jpg/pptx: Model Relationship Diagram"]
    
    README --> ModelsList["PLM Models Papers"]
    README --> CompressionList["Model Compression Papers"]
    README --> AnalysisList["Model Analysis Papers"]
    README --> FinetuningList["Finetuning Papers"]
    README --> PromptList["Prompt-based Tuning"]
    README --> OpenPLMs["Open PLM References"]
    README --> Tutorial["Tutorial & Resource References"]
```

Sources: [README.md:1-167]()

### Paper Lists

The curated lists of papers in README.md can be used for research, education, and creating derivative works, as long as the original MIT License and copyright notice are included when substantially reproducing the content.

### PLM Family Diagram

As explicitly stated in the repository: "Feel free to distribute or use it! Here you can get the source PPT file of the diagram if you want to use it in your presentation." The diagram can be freely used with attribution.

Sources: [README.md:7-9]()

### Open PLM References

The repository references several open Pre-trained Language Models:

| Model | Year | Description | Reference Location |
|-------|------|-------------|-------------------|
| CPM-2 | 2021 | Cost-Effective Pre-trained Language Models | [README.md:17]() |
| CPM-1 | 2020 | Chinese Pre-trained Language Model | [README.md:18]() |
| OpenCLaP | 2019 | Open-source Chinese Language Pre-Trained Model Zoo | [README.md:19]() |

Each model has its own repository with specific licensing terms. Users should consult the respective repositories for usage details.

## Attribution Requirements

When using content from the PLMpapers repository, provide appropriate attribution:

### For Academic Use

```
@misc{PLMpapers,
  author = {Wang, Xiaozhi and Zhang, Zhengyan},
  title = {Must-Read Papers on Pre-trained Language Models (PLMs)},
  year = {2019},
  publisher = {GitHub},
  journal = {GitHub Repository},
  howpublished = {\url{https://github.com/thunlp/PLMpapers}}
}
```

### For General Use

A simple attribution line is sufficient:
"PLM papers collection from THUNLP (https://github.com/thunlp/PLMpapers)"

Sources: [README.md:3]()

## License Compliance Guide

Use this flowchart to determine proper compliance based on how you're using the repository:

```mermaid
flowchart TD
    Start["Using PLMpapers Content?"] -->|Yes| ContentType["What content?"]
    
    ContentType --> PaperLists["Paper Lists"]
    ContentType --> Diagram["PLM Family Diagram"]
    ContentType --> ModelRefs["Open PLM References"]
    
    PaperLists --> ListUsage["Usage type:"]
    ListUsage --> Citation["Minor citation"]
    ListUsage --> Reproduction["Substantial reproduction"]
    ListUsage --> Derivative["Creating derivatives"]
    
    Citation --> SimpleAttribution["Standard citation"]
    Reproduction --> FullAttribution["Include MIT License & Copyright"]
    Derivative --> FullAttribution
    
    Diagram --> DiagramUsage["Usage type:"]
    DiagramUsage --> AsIs["Using as-is"]
    DiagramUsage --> Modified["Creating modified version"]
    
    AsIs --> Attribution["Attribution to THUNLP"]
    Modified --> FullAttribution
    
    ModelRefs --> ModelUsage["Using the models?"]
    ModelUsage -->|Yes| ModelLicense["Check model-specific license"]
    ModelUsage -->|No| SimpleAttribution
    
    SimpleAttribution --> Compliant["Compliant Usage"]
    Attribution --> Compliant
    FullAttribution --> Compliant
    ModelLicense --> Compliant
```

Sources: [LICENSE:1-21](), [README.md:7-9]()

## Important Limitations

1. **Paper Content**: The repository license does not grant rights to the full text of referenced papers. Users should respect the copyright and licensing terms of individual papers.

2. **Liability**: As specified in the MIT License, the repository and its contents are provided "as is" without warranty of any kind.

3. **Model Usage**: When using the referenced open PLMs, refer to their specific licenses, which may differ from the MIT License governing the PLMpapers repository.

## Contributing to the Repository

As stated in [README.md:11](), corrections and suggestions to the repository are welcomed. Contributors should understand that their contributions will be subject to the same MIT License as the rest of the repository.

## Related Wiki Pages

- For information about specific PLM models, see [Pre-trained Language Models](#2)
- For PLM research areas, see [PLM Research Areas](#3)
- For additional resources, including survey papers, see [Survey Papers](#4.1)