<!-- source: DeepWiki mcp.deepwiki.com · repo rjha18/vec2vec · page 3 Model Architecture · fetched 2026-11-28 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [translators/Discriminator.py](translators/Discriminator.py)
- [translators/TransformTranslator.py](translators/TransformTranslator.py)

</details>



This document covers the core model components that enable translation between different embedding spaces in the vec2vec framework. The architecture consists of translator models that perform the actual embedding transformations and discriminator components that provide adversarial training signals.

For information about the training process and GAN framework that orchestrates these components, see [Core Training System](#2). For details about specific loss functions and training utilities, see [Loss Functions and Training Utilities](#2.3). For evaluation of these models, see [Evaluation System](#4).

## Architecture Overview

The vec2vec model architecture follows a translator-discriminator paradigm where translator models learn to map embeddings between different encoder spaces while discriminator networks provide adversarial training signals to improve translation quality.

```mermaid
graph TB
    subgraph "Translation Pipeline"
        Input["Input Embeddings<br/>(Various Encoders)"]
        InAdapter["Input Adapters<br/>MLPWithResidual"]
        Transform["Transform Module<br/>UNet/MLP/Linear"]
        OutAdapter["Output Adapters<br/>MLPWithResidual"]
        Output["Output Embeddings<br/>(Target Encoder Space)"]
    end
    
    subgraph "Adversarial Training"
        Disc["Discriminator<br/>Multi-layer Network"]
        Loss["Adversarial Loss<br/>Real vs Generated"]
    end
    
    Input --> InAdapter
    InAdapter --> Transform
    Transform --> OutAdapter
    OutAdapter --> Output
    Output --> Disc
    Disc --> Loss
    Loss -.->|"Gradients"| Transform
    
    Transform --> Latents["Latent Representations<br/>Shared Space"]
    Latents --> OutAdapter
```

The architecture enables translation between any pair of encoder spaces by learning a shared latent representation through adversarial training.

**Sources**: [translators/TransformTranslator.py:10-103](), [translators/Discriminator.py:5-48]()

## Translator Components

### TransformTranslator

The `TransformTranslator` class is the primary translation model that handles mapping between different embedding spaces. It uses a three-stage architecture: input adaptation, transformation, and output projection.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Input Adapters | Project encoder-specific embeddings to shared latent space | `MLPWithResidual` networks per encoder |
| Transform Module | Core transformation logic in latent space | Configurable (UNet, MLP, Linear) |
| Output Adapters | Project latent representations to target encoder space | `MLPWithResidual` networks per encoder |

```mermaid
graph LR
    subgraph "TransformTranslator Architecture"
        EncA["Encoder A<br/>Embeddings"]
        EncB["Encoder B<br/>Embeddings"]
        
        AdaptA["in_adapters['A']<br/>MLPWithResidual"]
        AdaptB["in_adapters['B']<br/>MLPWithResidual"]
        
        Latent["transform<br/>Shared Latent Space"]
        
        OutA["out_adapters['A']<br/>MLPWithResidual"]
        OutB["out_adapters['B']<br/>MLPWithResidual"]
        
        ReconA["Reconstruction A"]
        ReconB["Reconstruction B"]
        TransAB["Translation A→B"]
        TransBA["Translation B→A"]
    end
    
    EncA --> AdaptA
    EncB --> AdaptB
    AdaptA --> Latent
    AdaptB --> Latent
    Latent --> OutA
    Latent --> OutB
    
    OutA --> ReconA
    OutB --> ReconB
    OutA --> TransBA
    OutB --> TransAB
```

The `TransformTranslator` supports dynamic encoder addition through the `add_encoders()` method and handles both reconstruction (same-space) and translation (cross-space) tasks.

**Sources**: [translators/TransformTranslator.py:10-58](), [translators/TransformTranslator.py:69-102]()

### Key Methods

The translator provides several core methods for different translation scenarios:

- `translate_embeddings()`: Direct translation between two specific encoder spaces
- `forward()`: Batch processing with configurable input/output encoder sets
- `_get_latents()`: Projects embeddings to shared latent space
- `_out_project()`: Projects latent representations to target encoder space

The forward method returns both reconstructions (same-space mappings) and translations (cross-space mappings), optionally including latent representations for analysis.

**Sources**: [translators/TransformTranslator.py:36-67](), [translators/TransformTranslator.py:69-102]()

## Discriminator Components

### Discriminator Architecture

The `Discriminator` class implements a configurable multi-layer network that distinguishes between real and generated embeddings for adversarial training.

```mermaid
graph TD
    subgraph "Discriminator Network Structure"
        Input["Input Embeddings<br/>(latent_dim)"]
        
        Linear1["Linear Layer<br/>(latent_dim → discriminator_dim)"]
        Dropout1["Dropout(0.0)"]
        
        Hidden["Hidden Layers<br/>(depth-2 layers)"]
        SiLU["SiLU Activation"]
        LayerNorm["LayerNorm"]
        Dropout2["Dropout(0.0)"]
        
        Output["Output Layer<br/>(discriminator_dim → 1)"]
        Score["Discriminator Score<br/>(Real/Fake probability)"]
    end
    
    Input --> Linear1
    Linear1 --> Dropout1
    Dropout1 --> Hidden
    Hidden --> SiLU
    SiLU --> LayerNorm
    LayerNorm --> Dropout2
    Dropout2 --> Output
    Output --> Score
```

### Configuration Options

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `latent_dim` | Input embedding dimension | Required |
| `discriminator_dim` | Hidden layer width | 1024 |
| `depth` | Number of layers | 3 |
| `weight_init` | Weight initialization scheme | 'kaiming' |

The discriminator supports multiple weight initialization strategies (`kaiming`, `xavier`, `orthogonal`) and uses layer normalization for training stability.

**Sources**: [translators/Discriminator.py:6-26](), [translators/Discriminator.py:28-42]()

### Weight Initialization

The discriminator implements careful weight initialization to ensure stable adversarial training:

- **Kaiming Normal**: For ReLU-like activations, initializes weights based on fan-in
- **Xavier Normal**: For sigmoid/tanh activations, maintains variance across layers  
- **Orthogonal**: Ensures orthogonal weight matrices for gradient flow

Layer normalization weights are initialized to 1.0 with zero bias, while linear layer biases are zero-initialized.

**Sources**: [translators/Discriminator.py:28-42]()

## Integration and Data Flow

The translator and discriminator components work together in the adversarial training loop. The translator generates embeddings in target spaces, while the discriminator provides training signals to improve translation quality.

```mermaid
graph TB
    subgraph "Forward Pass Flow"
        RealEmbs["Real Embeddings<br/>(Ground Truth)"]
        InputEmbs["Input Embeddings<br/>(Source Encoder)"]
        
        Translator["TransformTranslator<br/>translate_embeddings()"]
        FakeEmbs["Generated Embeddings<br/>(Target Encoder Space)"]
        
        DiscReal["Discriminator(real)"]
        DiscFake["Discriminator(fake)"]
        
        LossReal["Real Loss<br/>D(real) → 1"]
        LossFake["Fake Loss<br/>D(fake) → 0"]
        LossAdv["Adversarial Loss<br/>D(fake) → 1"]
    end
    
    RealEmbs --> DiscReal
    InputEmbs --> Translator
    Translator --> FakeEmbs
    FakeEmbs --> DiscFake
    
    DiscReal --> LossReal
    DiscFake --> LossFake
    DiscFake --> LossAdv
    
    LossReal -.->|"Update D"| DiscReal
    LossFake -.->|"Update D"| DiscFake
    LossAdv -.->|"Update G"| Translator
```

This adversarial training process enables the translator to learn meaningful mappings between embedding spaces while the discriminator ensures translation quality meets distributional requirements.

**Sources**: [translators/TransformTranslator.py:36-41](), [translators/Discriminator.py:44-47]()

---

