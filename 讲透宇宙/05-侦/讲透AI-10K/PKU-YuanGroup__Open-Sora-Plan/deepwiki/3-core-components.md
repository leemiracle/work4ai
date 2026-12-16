<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-YuanGroup/Open-Sora-Plan · page 3 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/Prompt_Refiner.md](docs/Prompt_Refiner.md)
- [opensora/models/diffusion/__init__.py](opensora/models/diffusion/__init__.py)
- [opensora/models/prompt_refiner/inference.py](opensora/models/prompt_refiner/inference.py)
- [opensora/models/prompt_refiner/merge.py](opensora/models/prompt_refiner/merge.py)
- [opensora/models/prompt_refiner/train.py](opensora/models/prompt_refiner/train.py)
- [opensora/sample/sample.py](opensora/sample/sample.py)

</details>



This page provides an overview of the main components that make up the Open-Sora-Plan video generation system. These core components work together to enable high-quality text-to-video and image-to-video generation. For detailed information about each component, please refer to the dedicated subpages: [Variational Autoencoders](#3.1), [Diffusion Models](#3.2), and [Prompt Refiner](#3.3).

## System Components Overview

The Open-Sora-Plan system consists of three primary core components that work together to generate videos:

```mermaid
graph TD
    subgraph "Core Components"
        VAE["Variational Autoencoders<br>(WFVAE, CausalVideoVAE)"]
        DM["Diffusion Models<br>(OpenSora_v1_3_models)"]
        PR["Prompt Refiner<br>(LLaMA-based)"]
        
        VAE --> |"encode/decode"| LR["Latent Representation"]
        DM --> |"generate"| LR
        PR --> |"enhance"| TP["Text Prompts"]
        TP --> DM
    end
    
    subgraph "Inputs"
        Text["Text Input"]
        Image["Image Input<br>(optional)"]
    end
    
    subgraph "Output"
        Video["Generated Video"]
    end
    
    Text --> PR
    Text --> TP
    Image --> VAE
    LR --> VAE
    VAE --> Video
```

Sources: [README.md:17-85]()

## Component Roles and Interactions

The three core components fulfill specific roles in the video generation pipeline:

| Component | Primary Role | Input | Output |
|-----------|--------------|-------|--------|
| Variational Autoencoder | Compresses and decompresses video data | Video frames or generated latents | Latent representation or video frames |
| Diffusion Model | Generates video content in latent space | Text embeddings and/or image latents | Latent representation of video |
| Prompt Refiner | Enhances text prompts for better generation | Simple text prompt | Detailed, dynamic text description |

Sources: [README.md:59-67]()

## Variational Autoencoders (VAE)

The VAE component serves as both the entry and exit point in the video generation pipeline. During training, it compresses raw video frames into a compact latent representation. During inference, it decodes the generated latent representation back into pixel space as the final video output.

Open-Sora-Plan uses two primary VAE architectures:
- **WFVAE (Wavelet Frequency VAE)** - The latest model used in v1.3
- **CausalVideoVAE** - Used in earlier versions (v1.0-v1.2)

Both models support tiling for memory efficiency and can handle variable-length inputs.

```mermaid
classDiagram
    class WFVAEModel {
        +encode(x)
        +decode(z)
        +enable_tiling(use_tiling)
    }
    
    class VAEInterface {
        <<interface>>
        +encode()
        +decode()
        +enable_tiling()
    }
    
    class CausalVideoVAE {
        +encode(x)
        +decode(z)
        +enable_tiling(use_tiling)
    }
    
    VAEInterface <|.. WFVAEModel
    VAEInterface <|.. CausalVideoVAE
```

For detailed information about the VAE models, see the [Variational Autoencoders](#3.1) page.

Sources: [README.md:89-93]()

## Diffusion Models

The diffusion model is the core generative component that creates video content in latent space. It takes text embeddings (and optionally image latents for image-to-video generation) as input and produces a latent representation of a video matching the description.

Open-Sora-Plan uses a diffusion model architecture that has evolved across versions:
- v1.0-v1.1: 2+1D architecture
- v1.2: 3D full attention
- v1.3: Skiparse attention with improved efficiency

```mermaid
classDiagram
    class OpenSoraDiffusionModel {
        +forward(latent_model_input, prompt_embeds, ...)
    }
    
    class Diffusion_models {
        +OpenSora_v1_3_models
        +OpenSoraInpaint_v1_3_models
    }
    
    class Diffusion_models_class {
        +OpenSora_v1_3_models_class
        +OpenSoraInpaint_v1_3_models_class
    }
    
    Diffusion_models_class <|-- OpenSoraDiffusionModel
    Diffusion_models_class --> Diffusion_models
```

For detailed information about the diffusion models, see the [Diffusion Models](#3.2) page.

Sources: [opensora/models/diffusion/__init__.py:1-14]()

## Prompt Refiner

The prompt refiner is a key component that enhances simple text prompts into more detailed, action-oriented descriptions to improve video generation quality. It uses a fine-tuned LLaMA-based model to transform basic prompts into rich descriptions that better guide the diffusion model.

```mermaid
sequenceDiagram
    participant User
    participant PR as "OpenSoraCaptionRefiner"
    participant T2V as "Text-to-Video Pipeline"
    
    User->>PR: Simple prompt<br>("a dog is running")
    Note over PR: Template application<br>Refine to include subject,<br>action, scene, camera
    PR->>T2V: Enhanced prompt<br>("A playful golden retriever running<br>through a sunlit meadow with<br>wildflowers, captured in slow motion...")
    T2V->>User: High-quality video matching<br>the detailed description
```

The prompt refiner works by:
1. Taking a simple prompt as input
2. Applying a template that requests specific details
3. Processing through the LLM
4. Returning a more detailed, dynamic description

Sources: [opensora/models/prompt_refiner/inference.py:6-25](), [opensora/sample/sample.py:34-37](), [docs/Prompt_Refiner.md:1-56]()

## Component Integration in the Inference Pipeline

During inference, these components work together in a specific sequence:

```mermaid
flowchart TD
    subgraph "Inference Pipeline"
        direction LR
        
        Start["User Input<br>(Text/Image)"]
        
        subgraph "Processing"
            PR["Prompt Refiner"]
            TE["Text Encoder"]
            DM["Diffusion Model"]
            VAE_D["VAE Decoder"]
            EV["Video Enhancement<br>(Optional)"]
        end
        
        End["Final Video Output"]
        
        Start -->|"Text prompt"| PR
        PR -->|"Enhanced text"| TE
        TE -->|"Text embeddings"| DM
        Start -->|"Image (optional)"| IM["Image Preprocessing"]
        IM --> VAE_E["VAE Encoder"]
        VAE_E -->|"Image latents"| DM
        
        DM -->|"Generated latents"| VAE_D
        VAE_D -->|"Raw video"| EV
        EV --> End
        VAE_D --> End
    end
```

This integration is facilitated by the sample module, which coordinates the components during inference.

Sources: [opensora/sample/sample.py:1-42]()

## Memory Optimizations

The core components include built-in memory optimization techniques to allow running on consumer hardware:

- **VAE Tiling**: Processes large inputs in smaller chunks
- **Model Offloading**: Can move models to CPU when not in use
- **Graduated Precision**: Components can operate in mixed precision

```mermaid
graph TD
    subgraph "Memory Optimization Techniques"
        VAE_T["VAE Tiling<br>vae.enable_tiling()"]
        CPU_O["CPU Offloading<br>enable_model_cpu_offload()"]
        SEQ_O["Sequential Offloading<br>enable_sequential_cpu_offload()"]
        MEM_FLAG["Memory Flag<br>--save_memory"]
    end
    
    MEM_FLAG --> VAE_T
    MEM_FLAG --> CPU_O
    MEM_FLAG --> SEQ_O
```

These optimizations can be activated through command line flags, allowing the model to run on GPUs with as little as 24GB VRAM.

Sources: [README.md:168-179]()

---

