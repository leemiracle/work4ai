<!-- source: DeepWiki mcp.deepwiki.com · repo AUTOMATIC1111/stable-diffusion-webui · page 7 Training and Fine-tuning · fetched 2026-11-19 -->

# Training and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/deepbooru.py](modules/deepbooru.py)
- [modules/hypernetworks/hypernetwork.py](modules/hypernetworks/hypernetwork.py)
- [modules/hypernetworks/ui.py](modules/hypernetworks/ui.py)
- [modules/textual_inversion/autocrop.py](modules/textual_inversion/autocrop.py)
- [modules/textual_inversion/dataset.py](modules/textual_inversion/dataset.py)
- [modules/textual_inversion/learn_schedule.py](modules/textual_inversion/learn_schedule.py)
- [modules/textual_inversion/textual_inversion.py](modules/textual_inversion/textual_inversion.py)
- [modules/textual_inversion/ui.py](modules/textual_inversion/ui.py)

</details>



This page documents the training and fine-tuning capabilities of the Stable Diffusion Web UI. It covers the implementation of Textual Inversion (embeddings) and Hypernetworks training, including dataset preparation, training workflows, and integration with the model. For information about using LoRA models, see [Extra Networks Panel](#3.3).

## Overview of Training Capabilities

Stable Diffusion Web UI supports two primary methods of fine-tuning:

1. **Textual Inversion (Embeddings)**: Teaches the model new concepts by training special token embeddings. This is generally used for specific subjects, styles, or concepts.

2. **Hypernetworks**: Trains small auxiliary networks that modify the weights of the base model during inference. Hypernetworks can capture more complex styles and attributes than textual inversion.

Both methods allow customizing the base model without changing its weights, making them efficient ways to extend model capabilities with minimal storage requirements.

```mermaid
flowchart TD
    subgraph "Training Methods"
        TextualInversion["Textual Inversion (Embeddings)"]
        Hypernetworks["Hypernetworks"]
    end

    subgraph "Training Components"
        Dataset["Dataset Management"]
        LearnScheduler["Learning Rate Scheduler"]
        Optimizer["Optimizer Configuration"]
        Sampling["Latent Sampling"]
        Preview["Preview Generation"]
    end

    subgraph "Integration"
        EmbeddingDB["Embedding Database"]
        HypernetworkLoader["Hypernetwork Loader"]
        SDModelHijack["SD Model Hijack"]
    end

    TextualInversion --> Dataset
    Hypernetworks --> Dataset
    
    TextualInversion --> LearnScheduler
    Hypernetworks --> LearnScheduler
    
    TextualInversion --> Preview
    Hypernetworks --> Preview
    
    TextualInversion --> EmbeddingDB
    Hypernetworks --> HypernetworkLoader
    
    EmbeddingDB --> SDModelHijack
    HypernetworkLoader --> SDModelHijack
```

Sources:
- [modules/textual_inversion/textual_inversion.py:400-688]()
- [modules/hypernetworks/hypernetwork.py:472-732]()

## Training Workflow

Both training methods share a similar workflow, with differences in network architecture and integration.

```mermaid
sequenceDiagram
    participant User
    participant UI as Training UI
    participant Dataset as Dataset Preparation
    participant Trainer as Training Loop
    participant Model as SD Model
    
    User->>UI: Configure training parameters
    UI->>Dataset: Initialize dataset
    Dataset->>Dataset: Load and process images
    Dataset->>Dataset: Create text conditioning
    
    UI->>Trainer: Start training
    
    loop For each step
        Trainer->>Dataset: Get batch
        Dataset->>Trainer: Return images & conditioning
        Trainer->>Model: Forward pass
        Model->>Trainer: Return loss
        Trainer->>Trainer: Backward pass & update weights
        
        alt Save checkpoint
            Trainer->>Trainer: Save model
        end
        
        alt Generate preview
            Trainer->>Model: Generate preview image
        end
    end
    
    Trainer->>UI: Return final model
    UI->>User: Display results
```

Sources:
- [modules/textual_inversion/textual_inversion.py:400-688]()
- [modules/hypernetworks/hypernetwork.py:472-732]()

## Dataset Preparation

Both training methods use the same dataset preparation pipeline. The system loads images from a directory, processes them to the correct size, and pairs them with text prompts based on templates.

### Dataset Structure and Loading

The `PersonalizedBase` class handles loading and preprocessing of the training data:

```mermaid
flowchart TD
    DataDir["Data Directory"] --> LoadImages["Load Images"]
    LoadImages --> ProcessImages["Process Images"]
    ProcessImages --> CreateLatents["Create Latents"]
    
    TemplateFile["Template File"] --> LoadTemplate["Load Template"]
    LoadTemplate --> CreateText["Create Text Conditioning"]
    
    FilenameText["Filename or Text File"] --> CreateText
    
    CreateLatents --> DatasetEntry["Dataset Entry"]
    CreateText --> DatasetEntry
    
    DatasetEntry --> TrainingBatch["Training Batch"]
```

Key features of the dataset preparation:

- **Image Loading**: Supports various image formats and optional alpha channel support for weighted training
- **Text Conditioning**: Can be loaded from separate text files or extracted from filenames
- **Template System**: Uses templates with placeholders for flexible prompt generation
- **Tag Features**: Supports tag shuffling and dropout for data augmentation
- **Latent Sampling**: Multiple methods to handle latent space encoding

Sources:
- [modules/textual_inversion/dataset.py:32-145]()
- [modules/textual_inversion/textual_inversion.py:465-466]()
- [modules/hypernetworks/hypernetwork.py:529-530]()

### Prompt Templates

The system uses text templates to generate prompts for training. Templates use special placeholders:

- `[name]`: Replaced with the token/concept being trained
- `[filewords]`: Replaced with words from the filename or accompanying text file

For example, a template might be: `a photo of [name], [filewords]`

Sources:
- [modules/textual_inversion/dataset.py:152-161]()

## Textual Inversion (Embeddings)

Textual Inversion teaches the model new concepts by training embeddings for new tokens. These embeddings are small vectors that become part of the model's vocabulary.

### Embedding Structure

```mermaid
classDiagram
    class Embedding {
        vec: torch.Tensor
        name: string
        step: int
        shape: int
        vectors: int
        cached_checksum: string
        sd_checkpoint: string
        sd_checkpoint_name: string
        optimizer_state_dict: dict
        filename: string
        hash: string
        shorthash: string
        save(filename)
        checksum()
    }
    
    class EmbeddingDatabase {
        ids_lookup: dict
        word_embeddings: dict
        skipped_embeddings: dict
        expected_shape: int
        embedding_dirs: dict
        load_textual_inversion_embeddings()
        register_embedding()
        find_embedding_at_position()
        load_from_file()
    }
    
    Embedding --> EmbeddingDatabase
```

Sources:
- [modules/textual_inversion/textual_inversion.py:39-52]()
- [modules/textual_inversion/textual_inversion.py:111-145]()

### Training Process

The `train_embedding` function manages the entire training process:

1. **Initialization**: Loads embedding, prepares directories for logs and outputs
2. **Dataset Setup**: Creates a `PersonalizedBase` dataset with the specified parameters
3. **Optimizer Configuration**: Sets up AdamW optimizer with learning rate scheduler
4. **Training Loop**: Performs gradient steps, updates weights, and logs progress
5. **Checkpointing**: Periodically saves the embedding and generates preview images
6. **Integration**: Automatically registers the embedding with the embedding database

Key parameters include learning rate, batch size, gradient accumulation steps, and training duration.

Sources:
- [modules/textual_inversion/textual_inversion.py:400-688]()
- [modules/textual_inversion/ui.py:17-37]()

## Hypernetworks

Hypernetworks are small auxiliary networks that modify attention layers in the base model. They can capture more complex styles and attributes than textual inversion embeddings.

### Hypernetwork Architecture

```mermaid
classDiagram
    class HypernetworkModule {
        linear: Sequential
        multiplier: float
        forward(x)
        trainables()
    }
    
    class Hypernetwork {
        name: string
        layers: dict
        step: int
        sd_checkpoint: string
        sd_checkpoint_name: string
        layer_structure: list
        activation_func: string
        weight_init: string
        add_layer_norm: bool
        use_dropout: bool
        dropout_structure: list
        optimizer_name: string
        optimizer_state_dict: dict
        weights()
        train()
        eval()
        save(filename)
        load(filename)
    }
    
    HypernetworkModule "2" --* Hypernetwork : per dimension
```

The hypernetwork consists of small MLP networks that process key and value tensors in the attention mechanism. The architecture is configurable with options for:

- **Layer structure**: Controls the width of hidden layers (e.g., [1, 2, 1])
- **Activation functions**: Various activation functions like ReLU, LeakyReLU, etc.
- **Normalization**: Optional layer normalization
- **Dropout**: Optional dropout with configurable structure

Sources:
- [modules/hypernetworks/hypernetwork.py:25-125]()
- [modules/hypernetworks/hypernetwork.py:144-168]()

### Training Process

The `train_hypernetwork` function manages the hypernetwork training process:

1. **Initialization**: Loads or creates a hypernetwork, prepares logging directories
2. **Dataset Setup**: Creates a dataset with the same infrastructure as textual inversion
3. **Optimizer Configuration**: Configurable optimizer (defaults to AdamW)
4. **Training Loop**: Similar to textual inversion but updating hypernetwork weights
5. **Integration**: Dynamically modifies attention layers during inference

The hypernetwork integrates with the model through the `apply_hypernetworks` function which is called during the model's attention mechanism.

Sources:
- [modules/hypernetworks/hypernetwork.py:472-732]()
- [modules/hypernetworks/hypernetwork.py:382-407]()
- [modules/hypernetworks/ui.py:11-37]()

## Learning Rate Scheduling

Both training methods use a learning rate scheduler that supports complex schedules:

```mermaid
flowchart LR
    Initialize["Initialize Schedule"] --> ParseSchedule["Parse Schedule String"]
    ParseSchedule --> ScheduleIterator["Create Schedule Iterator"]
    ScheduleIterator --> Training["Apply to Training Loop"]
    
    Training --> CheckStep["Check Step Number"]
    CheckStep -->|Step reached| UpdateRate["Update Learning Rate"]
    CheckStep -->|Continue| Training
```

The scheduler supports advanced configurations like:
- Comma-separated list of rate:step pairs
- Gradual rate changes at specific steps
- Rate boundaries for different training phases

Example: `0.001:100, 0.0001:1000, 1e-5:10000` sets rates of:
- 0.001 until step 100
- 0.0001 from step 100 to 1000
- 1e-5 from step 1000 to 10000

Sources:
- [modules/textual_inversion/learn_schedule.py:4-81]()
- [modules/textual_inversion/textual_inversion.py:446]()
- [modules/hypernetworks/hypernetwork.py:515]()

## Advanced Features

### Latent Space Sampling Methods

The system supports different approaches to handling latent space during training:

1. **Once**: Encodes images to latent space once at the start
2. **Deterministic**: Uses fixed latent vectors without randomness
3. **Random**: Samples new latent vectors on each epoch

Sources:
- [modules/textual_inversion/dataset.py:97-105]()
- [modules/textual_inversion/dataset.py:170-171]()

### Weight Maps from Alpha Channels

Alpha channels in training images can be used as weight maps, giving more importance to certain parts of the image during training. This is particularly useful for focusing on specific subjects.

Sources:
- [modules/textual_inversion/dataset.py:66-117]()

### Gradient Accumulation

Both training methods support gradient accumulation, allowing effective training with larger batches on limited memory.

Sources:
- [modules/textual_inversion/textual_inversion.py:557-568]()
- [modules/hypernetworks/hypernetwork.py:634-646]()

### Automatic Image Tagging with DeepBooru

The DeepBooru module can be used to automatically generate tags for training images:

```mermaid
flowchart LR
    Image["Training Image"] --> DeepDanbooru["DeepDanbooru Model"]
    DeepDanbooru --> Tags["Generated Tags"]
    Tags --> Templates["Prompt Templates"]
    Templates --> Training["Training Process"]
```

Sources:
- [modules/deepbooru.py:12-95]()

## Tensorboard Integration

Both training methods include Tensorboard integration for tracking metrics:

- Loss values over time
- Learning rates
- Preview images
- Training progress

This provides a visual way to monitor training and identify potential issues.

Sources:
- [modules/textual_inversion/textual_inversion.py:350-374]()
- [modules/hypernetworks/hypernetwork.py:668-673]()

## Best Practices

### Dataset Preparation

- **Image Selection**: 10-20 high-quality images work better than many low-quality ones
- **Image Variety**: Include different angles, lighting conditions, and contexts
- **Text Description**: Provide accurate and consistent descriptions
- **Image Size**: Matching the training resolution to your intended generation resolution improves results

### Training Parameters

- **Learning Rate**: Start with 0.005 for textual inversion, 0.0001 for hypernetworks
- **Steps**: 3000-5000 steps for textual inversion, 10000+ for hypernetworks
- **Batch Size & Gradient Steps**: Increase the effective batch size (batch_size × gradient_steps) for better stability
- **Previews**: Generate previews every 500 steps to track progress
- **Checkpoints**: Save checkpoints regularly to avoid losing progress

### Hardware Considerations

- Training requires more VRAM than inference
- The `--lowvram` option is not compatible with training
- For memory-constrained systems, use smaller batch sizes with gradient accumulation

Sources:
- [modules/textual_inversion/ui.py:19]()
- [modules/hypernetworks/ui.py:20]()

---

