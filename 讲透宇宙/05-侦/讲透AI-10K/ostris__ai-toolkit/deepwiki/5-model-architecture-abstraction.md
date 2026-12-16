<!-- source: DeepWiki mcp.deepwiki.com · repo ostris/ai-toolkit · page 5 Model Architecture Abstraction · fetched 2026-11-19 -->

# Model Architecture Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions_built_in/sd_trainer/SDTrainer.py](extensions_built_in/sd_trainer/SDTrainer.py)
- [jobs/process/BaseSDTrainProcess.py](jobs/process/BaseSDTrainProcess.py)
- [toolkit/config_modules.py](toolkit/config_modules.py)
- [toolkit/data_loader.py](toolkit/data_loader.py)
- [toolkit/data_transfer_object/data_loader.py](toolkit/data_transfer_object/data_loader.py)
- [toolkit/dataloader_mixins.py](toolkit/dataloader_mixins.py)
- [toolkit/models/base_model.py](toolkit/models/base_model.py)
- [toolkit/stable_diffusion_model.py](toolkit/stable_diffusion_model.py)

</details>





This page documents the model abstraction layer: how different diffusion model architectures are unified under a common interface that allows training and inference code to operate without per-architecture branching. It covers `BaseModel`, `StableDiffusion`, the extension model pattern, and the arch-to-class dispatch mechanism.

For individual architecture implementations (Flux, SDXL, Wan, etc.), see page [12](). For details on the abstract methods, see [BaseModel Interface](#5.1). For the standard implementation used by most models, see [StableDiffusion Model Class](#5.2). For device state management and mixed-precision handling, see [Device State Management](#5.3). For the model registry and `get_model_class()` dispatch, see [Model Registry and Discovery](#5.4).

---

## Design Goals

Training processes in the toolkit interact with models through a single typed reference (`self.sd`). Regardless of whether that model is SD 1.5, FLUX.1, or a video transformer like Wan2.1, the training loop calls the same methods: encode a prompt, add noise, predict noise, and decode latents. The abstraction layer makes this possible by defining a contract (`BaseModel`) and providing both a large concrete implementation for legacy/common architectures (`StableDiffusion`) and a lightweight extension pattern for newer models.

---

## Class Hierarchy

**Architecture of model classes:**

```mermaid
classDiagram
    class BaseModel {
        +arch: str
        +model: nn.Module
        +vae: AutoencoderKL
        +text_encoder: CLIPTextModel|List
        +tokenizer: CLIPTokenizer|List
        +noise_scheduler: DDPMScheduler
        +network: LoRASpecialNetwork
        +adapter: ControlNetModel|T2IAdapter
        +is_flow_matching: bool
        +is_transformer: bool
        +is_multistage: bool
        +load_model()*
        +get_generation_pipeline()*
        +generate_single_image()*
        +get_noise_prediction()*
        +get_prompt_embeds()*
        +save_model()*
        +generate_images()
        +encode_prompt()
    }

    class StableDiffusion {
        +arch: ModelArch
        +refiner_unet: UNet2DConditionModel
        +assistant_lora: LoRASpecialNetwork
        +load_model()
        +encode_prompt()
        +encode_images()
        +decode_latents()
        +generate_images()
        +save()
    }

    class Wan2214bModel {
        +arch = "wan2.2_14b"
        +load_model()
        +get_generation_pipeline()
        +generate_single_image()
        +get_noise_prediction()
        +encode_prompt()
    }

    class DualWanTransformer3DModel {
        +transformer_1: WanTransformer3DModel
        +transformer_2: WanTransformer3DModel
        +boundary_ratio: float
        +forward()
    }

    BaseModel <|-- StableDiffusion
    BaseModel <|-- Wan2214bModel
    Wan2214bModel ..> DualWanTransformer3DModel : "Uses for multistage"
```
Sources: [toolkit/models/base_model.py:98-186](), [toolkit/stable_diffusion_model.py:144-180](), [toolkit/util/get_model.py:74](), [jobs/process/BaseSDTrainProcess.py:93]()

---

## The `ModelArch` String

The `arch` string is the single authoritative identifier for a model's architecture. It flows from YAML configuration through `ModelConfig` into the model class.

`ModelArch` is defined as a class in `toolkit/config_modules.py`. Extension models add their own arch strings as class-level attributes. `ModelConfig` accepts `arch` from YAML and also handles legacy boolean flags, converting them to the equivalent `arch` string internally.

**How `arch` is resolved from code entities:**

```mermaid
flowchart TD
    YAML["YAML: arch: 'flux'"] --> MC["ModelConfig.__init__"]
    MC -->|"arch string set"| arch["self.arch = 'flux'"]
    arch --> dispatch["get_model_class(arch)"]
    dispatch -->|"arch in AI_TOOLKIT_MODELS"| ExtModel["Flux2Model (BaseModel subclass)"]
    dispatch -->|"arch in legacy set"| SD["StableDiffusion"]
    ExtModel --> instance["BaseSDTrainProcess.sd instance"]
    SD --> instance
```
Sources: [toolkit/config_modules.py:31](), [toolkit/util/get_model.py:74](), [jobs/process/BaseSDTrainProcess.py:118]()

---

## `BaseModel` — The Abstract Interface

`BaseModel` is defined in `toolkit/models/base_model.py`. Every model implementation, old or new, must satisfy this contract. It provides properties for backward compatibility and manages architecture-specific flags like `is_flow_matching` [toolkit/models/base_model.py:165](), `is_transformer` [toolkit/models/base_model.py:177](), and `is_multistage` [toolkit/models/base_model.py:183]().

The class also includes hooks for model-specific behavior, such as `_after_sample_img_hooks` [toolkit/models/base_model.py:173]() and `_status_update_hooks` [toolkit/models/base_model.py:174]().

For a detailed breakdown of the interface methods, see [BaseModel Interface](#5.1).

---

## `StableDiffusion` — The Primary Implementation

`StableDiffusion` in `toolkit/stable_diffusion_model.py` is the concrete implementation for a wide variety of models including SD1.5, SDXL, SD3, Flux, and PixArt. It handles the complexity of different component configurations and provides unified methods for encoding and decoding. It also manages specialized components like the `refiner_unet` [toolkit/stable_diffusion_model.py:145]() and `assistant_lora` [toolkit/stable_diffusion_model.py:24]().

### Component Storage

| Attribute | Type | Description |
|---|---|---|
| `model` | `UNet2DConditionModel \| FluxTransformer2DModel \| ...` | Main denoising network [toolkit/stable_diffusion_model.py:138]() |
| `vae` | `AutoencoderKL` | Variational autoencoder [toolkit/stable_diffusion_model.py:137]() |
| `text_encoder` | `CLIPTextModel \| List[...]` | Text encoding components [toolkit/stable_diffusion_model.py:139-140]() |
| `noise_scheduler` | `DDPMScheduler \| FlowMatchEulerDiscreteScheduler` | Training noise schedule [toolkit/stable_diffusion_model.py:141]() |

For more on how this class manages components and LoRA networks, see [StableDiffusion Model Class](#5.2).

---

## Extension Model Pattern

Architectures that diverge significantly from the standard Stable Diffusion training loop implement `BaseModel` directly as extensions. This allows the toolkit to support non-standard models like `Wan2.1`, `Wan2.2`, or `MiniMax-H3` without cluttering the main `StableDiffusion` class.

For example, models like Flux may use specialized guidance bypass logic [toolkit/models/flux.py:21-31]() or GPU splitting strategies for large transformers [toolkit/models/flux.py:121-167](). The `OmniGen2Pipeline` demonstrates another extension pattern using `Qwen2_5_VL` for multimodal encoding [extensions_built_in/diffusion_models/omnigen2/src/pipelines/omnigen2/pipeline_omnigen2.py:120-147]().

Extension models are registered and discovered via `get_model_class()` dispatch [toolkit/util/get_model.py:74](). For details on how these are discovered and registered, see [Model Registry and Discovery](#5.4).

---

## How Training Code Uses the Interface

`BaseSDTrainProcess` holds the model as `self.sd: StableDiffusion` [jobs/process/BaseSDTrainProcess.py:93](). It interacts with the model through the unified `BaseModel` interface.

**System Data Flow to Code Entities:**

```mermaid
sequenceDiagram
    participant BST as "BaseSDTrainProcess"
    participant SD as "StableDiffusion (BaseModel)"
    participant VAE as "AutoencoderKL (vae)"
    participant UNet as "Model (unet/transformer)"
    participant TE as "Text Encoder (te/te0/te1)"

    BST->>SD: "load_model()"
    BST->>SD: "encode_images(batch) -> latents"
    SD->>VAE: "vae.encode(pixels)"
    BST->>SD: "get_prompt_embeds(prompts) -> PromptEmbeds"
    SD->>TE: "text_encoder.forward(tokens)"
    BST->>SD: "get_noise_prediction(noisy_latents, t, embeds)"
    SD->>UNet: "model.forward(...)"
    BST->>SD: "save_model(path)"
```
Sources: [jobs/process/BaseSDTrainProcess.py:81-160](), [toolkit/stable_diffusion_model.py:127-147](), [toolkit/models/base_model.py:132-152]()

---

## `PromptEmbeds` — Unified Prompt Representation

Prompt encodings are wrapped in the `PromptEmbeds` class [toolkit/prompt_utils.py:10](). This object encapsulates the differences between architectures, such as whether there is a single text embedding or a list of embeddings with associated pooled projections (as in SDXL and Flux).

| Field | Type | Description |
|---|---|---|
| `text_embeds` | `Tensor \| List[Tensor]` | Main text embedding(s) |
| `pooled_embeds` | `Tensor \| None` | Pooled embedding for SDXL/Flux |
| `attention_mask` | `Tensor \| List[Tensor] \| None` | Attention mask(s) |

The toolkit also supports `AdvancedPromptEmbeds` for complex multi-modal or multi-encoder models. Models like Flux or OmniGen2 utilize these containers to manage high-dimensional conditioning data [toolkit/models/mean_flow_adapter.py:21-51]().

Sources: [toolkit/config_modules.py:10](), [toolkit/prompt_utils.py:10](), [toolkit/stable_diffusion_model.py:35]()

---

