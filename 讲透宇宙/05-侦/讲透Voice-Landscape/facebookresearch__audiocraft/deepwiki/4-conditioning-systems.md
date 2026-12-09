<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/audiocraft · page 4 Conditioning Systems · fetched 2026-12-09 -->

# Conditioning Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audiocraft/models/musicgen.py](audiocraft/models/musicgen.py)
- [audiocraft/modules/conditioners.py](audiocraft/modules/conditioners.py)

</details>



## Purpose and Scope

This document describes the conditioning systems in the AudioCraft framework, which enable controlled audio generation based on various input types such as text descriptions, audio examples, melodies, and symbolic music information. The conditioning system transforms these diverse inputs into a format that can be effectively used by the language models to influence the generation process.

For information about the language models themselves, see [Language Models](#3.2). For specific information about specialized conditioning methods like text prompting or style conditioning, see [Text Conditioning](#4.1) and [Style Conditioning](#4.2).

## Conditioning Architecture Overview

```mermaid
graph TD
    I["Inputs"] --> CA["ConditioningAttributes"]
    CA --> CP["ConditioningProvider"]
    
    subgraph "Conditioner Types"
        T["TextConditioners"] 
        W["WaveformConditioners"]
        J["JointEmbeddingConditioners"]
        S["SymbolicConditioners"]
    end
    
    CP --> T
    CP --> W
    CP --> J
    CP --> S
    
    T --> E["Embeddings"]
    W --> E
    J --> E
    S --> E
    
    E --> CF["ConditionFuser"]
    
    CF --> LM["Language Model Input"]
    
    style CA fill:#fff,stroke:#000
    style CP fill:#fff,stroke:#000
    style CF fill:#fff,stroke:#000
```

The conditioning system consists of several key components:

1. **ConditioningAttributes**: A data structure that holds different types of conditions (text, audio, joint embedding, symbolic)
2. **ConditioningProvider**: Manages different conditioners and prepares the conditions for the model
3. **Conditioners**: Transform specific input types into embeddings that can influence the model
4. **ConditionFuser**: Combines different conditioned embeddings with the model input through various fusion methods

Sources: [audiocraft/modules/conditioners.py:77-126](), [audiocraft/modules/conditioners.py:1469-1668]()

## Data Structures

### ConditioningAttributes

The core data structure in the conditioning system is `ConditioningAttributes`, which organizes different types of conditioning inputs:

```mermaid
classDiagram
    class ConditioningAttributes {
        +Dict[str, Optional[str]] text
        +Dict[str, WavCondition] wav
        +Dict[str, JointEmbedCondition] joint_embed
        +Dict[str, SymbolicCondition] symbolic
        +text_attributes()
        +wav_attributes()
        +joint_embed_attributes()
        +symbolic_attributes()
        +to_flat_dict()
        +from_flat_dict()
    }
    
    class WavCondition {
        +Tensor wav
        +Tensor length
        +List[int] sample_rate
        +List[Optional[str]] path
        +List[Optional[float]] seek_time
    }
    
    class JointEmbedCondition {
        +Tensor wav
        +List[Optional[str]] text
        +Tensor length
        +List[int] sample_rate
        +List[Optional[str]] path
        +List[Optional[float]] seek_time
    }
    
    class SymbolicCondition {
        +Optional[Tensor] frame_chords
        +Optional[Tensor] melody
    }
    
    ConditioningAttributes --> WavCondition
    ConditioningAttributes --> JointEmbedCondition
    ConditioningAttributes --> SymbolicCondition
```

This structure organizes conditions into four categories:
- **text**: Text-based conditions like descriptions or genres
- **wav**: Audio waveform conditions like melodies or reference audio
- **joint_embed**: Combined text and audio conditions
- **symbolic**: Music notation like chords and melody

Sources: [audiocraft/modules/conditioners.py:77-126]()

## Conditioner Hierarchy

```mermaid
graph TD
    BC["BaseConditioner"] --> TC["TextConditioner"]
    BC --> WC["WaveformConditioner"]
    BC --> JEC["JointEmbeddingConditioner"]
    
    TC --> LUT["LUTConditioner"]
    TC --> T5["T5Conditioner"]
    
    WC --> CSC["ChromaStemConditioner"]
    WC --> FE["FeatureExtractor"]
    
    FE --> SC["StyleConditioner"]
    
    JEC --> CLAP["CLAPEmbeddingConditioner"]
    
    style BC fill:#fff,stroke:#000
    style TC fill:#fff,stroke:#000
    style WC fill:#fff,stroke:#000
    style JEC fill:#fff,stroke:#000
```

AudioCraft implements several types of conditioners, each specialized for different input types:

### Text Conditioners
- **LUTConditioner**: Uses lookup tables for simple text conditioning (genres, artists)
- **T5Conditioner**: Uses T5 transformer model for complex text description conditioning

### Waveform Conditioners
- **ChromaStemConditioner**: Extracts chroma features from audio stems for melody conditioning
- **FeatureExtractor**: Base class for extracting features from audio
- **StyleConditioner**: Conditions on audio style by extracting and quantizing features

### Joint Embedding Conditioners
- **CLAPEmbeddingConditioner**: Uses CLAP (Contrastive Language-Audio Pretraining) to create embeddings from either text or audio

Sources: [audiocraft/modules/conditioners.py:345-381](), [audiocraft/modules/conditioners.py:383-515](), [audiocraft/modules/conditioners.py:518-1003](), [audiocraft/modules/conditioners.py:1006-1133]()

## Conditioning Provider and Fusion

```mermaid
flowchart LR
    A["Inputs"] --> B["ConditioningAttributes"]
    B --> C["ConditioningProvider.tokenize()"]
    C --> D["Tokenized Representations"]
    D --> E["ConditioningProvider.forward()"]
    E --> F["(Embeddings, Masks)"]
    F --> G["ConditionFuser"]
    
    G --> H["sum"]
    G --> I["prepend"]
    G --> J["cross"]
    G --> K["input_interpolate"]
    
    H --> L["Model Input"]
    I --> L
    J --> L
    K --> L
    
    style B fill:#fff,stroke:#000
    style C fill:#fff,stroke:#000
    style E fill:#fff,stroke:#000
    style G fill:#fff,stroke:#000
```

The ConditioningProvider and ConditionFuser work together to process and integrate conditions:

1. **ConditioningProvider** ([audiocraft/modules/conditioners.py:1469-1668]()):
   - Manages all conditioners in the system
   - Handles tokenization of inputs in preparation for conditioning
   - Produces embeddings and masks for each condition

2. **ConditionFuser** ([audiocraft/modules/conditioners.py:1672-1764]()):
   - Combines conditions with model input through various fusion methods:
     - **sum**: Adds condition embedding to input embedding
     - **prepend**: Prepends condition tokens to input sequence
     - **cross**: Provides condition for cross-attention
     - **input_interpolate**: Interpolates condition to match input sequence length
     - **ignore**: Skips the condition

Sources: [audiocraft/modules/conditioners.py:1469-1668](), [audiocraft/modules/conditioners.py:1672-1764]()

## Dropout Mechanisms

Dropout mechanisms are essential for enabling classifier-free guidance during inference.

```mermaid
flowchart TD
    A["ConditioningAttributes"] --> B{"Dropout Applied?"}
    B -->|"No"| C["Original Condition"]
    B -->|"Yes"| D["nullify_condition()"]
    
    subgraph "Dropout Types"
        E["AttributeDropout<br>(selective dropout)"]
        F["ClassifierFreeGuidanceDropout<br>(all-or-nothing)"]
    end
    
    E --> B
    F --> B
    
    D --> G["Nullified Condition"]
    C --> H["Language Model"]
    G --> H
    
    style A fill:#fff,stroke:#000
    style B fill:#fff,stroke:#000
    style E fill:#fff,stroke:#000
    style F fill:#fff,stroke:#000
```

The system implements two main dropout mechanisms:

1. **AttributeDropout** ([audiocraft/modules/conditioners.py:1372-1425]()):
   - Selectively drops specific attributes with individual probabilities
   - Allows for fine-grained control over which conditions influence generation

2. **ClassifierFreeGuidanceDropout** ([audiocraft/modules/conditioners.py:1427-1467]()):
   - Drops all conditions with a single probability
   - Used for classifier-free guidance during training

Both dropout mechanisms use helper functions to nullify conditions:
- `nullify_condition()`: Creates a zero tensor for general conditions
- `nullify_wav()`: Nullifies audio wave conditions
- `nullify_joint_embed()`: Nullifies joint embedding conditions
- `nullify_chords()` and `nullify_melody()`: Nullify symbolic music conditions

Sources: [audiocraft/modules/conditioners.py:138-221](), [audiocraft/modules/conditioners.py:1372-1425](), [audiocraft/modules/conditioners.py:1427-1467]()

## Conditioning Workflow

The typical workflow for using the conditioning system involves:

1. **Creating ConditioningAttributes** with the desired inputs:
```python
attributes = ConditioningAttributes(
    text={'description': 'A rock song with electric guitar'},
    wav={'self_wav': melody_wav_condition},
    symbolic={'chords': chord_condition}
)
```

2. **Tokenizing** the inputs using the ConditioningProvider:
```python
tokenized = conditioning_provider.tokenize([attributes])
```

3. **Generating embeddings** from the tokenized inputs:
```python
embeddings = conditioning_provider.forward(tokenized)
```

4. **Fusing** the embeddings with the model input:
```python
model_input, cross_attention_input = condition_fuser(input_tensor, embeddings)
```

Sources: [audiocraft/models/musicgen.py:193-249]()

## Use in Different Models

The conditioning system is used by all AudioCraft models but with different configurations:

| Model | Key Conditioners | Conditioning Types |
|-------|------------------|-------------------|
| MusicGen | T5Conditioner, ChromaStemConditioner | Text, melody |
| MusicGen-Style | T5Conditioner, StyleConditioner | Text, audio style |
| MAGNeT | T5Conditioner | Text |
| JASCO | T5Conditioner, ChromaStemConditioner | Text, melody, chords, drums |

For the MusicGen model, the conditioning flow is:

```mermaid
sequenceDiagram
    participant U as User
    participant MG as MusicGen
    participant CP as ConditioningProvider
    participant LM as Language Model
    
    U->>MG: descriptions, melody_wavs
    MG->>MG: _prepare_tokens_and_attributes()
    MG->>CP: tokenize(attributes)
    CP->>CP: Process text with T5Conditioner
    CP->>CP: Process melody with ChromaStemConditioner
    CP-->>MG: tokenized conditions
    MG->>LM: generate(prompt_tokens, attributes)
    LM->>CP: forward(tokenized)
    CP-->>LM: condition embeddings
    LM->>LM: Generate tokens with conditioning
    LM-->>MG: generated tokens
    MG-->>U: Generated audio
```

Sources: [audiocraft/models/musicgen.py:193-249](), [audiocraft/models/musicgen.py:40-93]()

## Style Conditioning

The StyleConditioner is a specialized waveform conditioner that implements audio conditioning from the paper "Audio Conditioning for Music Generation via Discrete Bottleneck Features":

```mermaid
flowchart TD
    A["Audio Input"] --> B["FeatureExtractor"]
    B --> C["Feature Embeddings"]
    C --> D["Transformer Encoder"]
    D --> E["Transformed Embeddings"]
    E --> F["Residual Vector Quantizer"]
    F --> G["Quantized Embeddings"]
    G --> H["Downsampled Embeddings"]
    H --> I["StyleConditioner Output"]
    
    style A fill:#fff,stroke:#000
    style B fill:#fff,stroke:#000
    style F fill:#fff,stroke:#000
    style I fill:#fff,stroke:#000
```

Parameters that control the style conditioning:
- `eval_q`: Number of quantization streams used at evaluation time
- `excerpt_length`: Length of audio excerpt used for conditioning
- `ds_factor`: Downsampling factor for conditioning
- `encodec_n_q`: Number of EnCodec quantization streams

Sources: [audiocraft/modules/conditioners.py:872-1003](), [audiocraft/models/musicgen.py:134-153]()

## JASCO Conditioning

The JASCO model uses specialized symbolic conditioning for music generation:

```mermaid
graph TD
    A["JASCO Model"] --> B["Text Conditioning"]
    A --> C["Melody Conditioning"]
    A --> D["Chord Conditioning"]
    A --> E["Drum Conditioning"]
    
    C --> F["ChromaStemConditioner"]
    D --> G["ChordsEmbConditioner"]
    E --> H["DrumsConditioner"]
    
    subgraph "SymbolicCondition"
        I["frame_chords"]
        J["melody"]
    end
    
    G --> I
    F --> J
    
    style A fill:#fff,stroke:#000
    style F fill:#fff,stroke:#000
    style G fill:#fff,stroke:#000
    style H fill:#fff,stroke:#000
```

The specialized symbolic conditioners in JASCO allow for fine-grained control over music generation by conditioning on chord progressions, melody, and drum patterns.

Sources: [audiocraft/modules/conditioners.py:46-53](), [audiocraft/modules/conditioners.py:72-75](), [audiocraft/modules/conditioners.py:201-220]()

## Conclusion

The conditioning system in AudioCraft provides a flexible framework for controlling audio generation through various input types. By transforming text descriptions, audio examples, and symbolic music information into embeddings, it enables the language model to generate audio that follows the specified conditions.

The architecture's modularity allows for easy extension with new conditioner types and fusion methods, making it adaptable to different audio generation tasks and models.

---

