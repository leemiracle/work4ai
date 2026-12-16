<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/PLMpapers · page 2 Pre-trained Language Models · fetched 2026-11-19 -->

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

