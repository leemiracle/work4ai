<!-- source: DeepWiki mcp.deepwiki.com · repo ostris/ai-toolkit · page 10 Custom Adapter System · fetched 2026-11-19 -->

# Custom Adapter System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/convert_diffusers_to_comfy_transformer_only.py](scripts/convert_diffusers_to_comfy_transformer_only.py)
- [toolkit/custom_adapter.py](toolkit/custom_adapter.py)
- [toolkit/ip_adapter.py](toolkit/ip_adapter.py)
- [toolkit/models/LoRAFormer.py](toolkit/models/LoRAFormer.py)
- [toolkit/models/ilora.py](toolkit/models/ilora.py)
- [toolkit/models/te_adapter.py](toolkit/models/te_adapter.py)
- [toolkit/models/te_aug_adapter.py](toolkit/models/te_aug_adapter.py)
- [toolkit/models/vd_adapter.py](toolkit/models/vd_adapter.py)

</details>





This page covers the architecture and operation of the custom adapter framework in AI Toolkit. An *adapter* here is a trainable module that conditions a diffusion model's UNet or transformer on additional inputs — images, alternative text encoders, video frames, or per-pixel spatial signals — without modifying the base model weights directly.

For information about how LoRA networks are structured, see [LoRA and Low-Rank Networks](#9). For how adapters are configured in YAML, see [Network and Adapter Configuration](#2.5). For how adapters are saved and loaded, see [Adapter State Management](#10.5).

---

## System Overview

The adapter system centers on two classes: `CustomAdapter` (for the majority of adapter types) and `IPAdapter` (for IP-Adapter-style image conditioning). Both are `torch.nn.Module` subclasses that hold references to the `StableDiffusion` model and inject trainable attention processors into the UNet/transformer at construction time.

**Adapter Flow Diagram**

```mermaid
flowchart TD
    Config["AdapterConfig\n(toolkit/config_modules.py)"] --> CA["CustomAdapter\n(toolkit/custom_adapter.py)"]
    Config --> IPA["IPAdapter\n(toolkit/ip_adapter.py)"]
    CA --> SC["setup_clip()\n loads vision encoder"]
    CA --> SA["setup_adapter()\n instantiates sub-adapter"]
    SC --> VE["vision_encoder\n CLIPVisionModelWithProjection\n SiglipVisionModel\n ViTForImageClassification\n SAFEVisionModel\n PixtralVisionEncoderCompatible"]
    SA --> VDA["VisionDirectAdapter\n(toolkit/models/vd_adapter.py)"]
    SA --> TEA["TEAdapter\n(toolkit/models/te_adapter.py)"]
    SA --> ILA["InstantLoRAModule\n(toolkit/models/ilora.py)"]
    SA --> CLA["ControlLoraAdapter\n(toolkit/models/control_lora_adapter.py)"]
    SA --> MFA["MeanFlowAdapter\n(toolkit/models/mean_flow_adapter.py)"]
    SA --> I2VA["I2VAdapter\n(toolkit/models/i2v_adapter.py)"]
    SA --> SPA["SubpixelAdapter\n(toolkit/models/subpixel_adapter.py)"]
    SA --> LLMA["LLMAdapter\n(toolkit/models/llm_adapter.py)"]
    SA --> SVA["SingleValueAdapter\n(toolkit/models/single_value_adapter.py)"]
    SA --> RDA["ReduxImageEncoder\n(toolkit/models/redux.py)"]
    IPA --> IPPM["image_proj_model\n ImageProjModel / Resampler\n ZipperResampler"]
    IPA --> IPAP["CustomIPAttentionProcessor\n CustomIPFluxAttnProcessor2_0"]
    VDA --> VDAP["VisionDirectAdapterAttnProcessor\n CustomFluxVDAttnProcessor2_0"]
    TEA --> TEAP["TEAdapterAttnProcessor"]
```

Sources: [toolkit/custom_adapter.py:50-102](), [toolkit/ip_adapter.py:70-82](), [toolkit/models/vd_adapter.py:186-210](), [toolkit/models/te_adapter.py:79-112]()

---

## Adapter Types

The `adapter_type` field on `AdapterConfig` selects which adapter is constructed. The table below maps each type string to its implementation class and primary conditioning modality.

| `adapter_type` string | Implementation class | Conditioning modality | Module file |
|---|---|---|---|
| `ip` | `IPAdapter` + `ImageProjModel` | Image (linear projection) | `toolkit/ip_adapter.py` |
| `ip+` | `IPAdapter` + `Resampler` | Image (cross-attn resampler) | `toolkit/ip_adapter.py` |
| `ip_clip_face` | `IPAdapter` + `MLPProjModelClipFace` | Face embedding (MLP) | `toolkit/ip_adapter.py` |
| `ipz` | `IPAdapter` + `ZipperResampler` | Image (zipper resampler) | `toolkit/ip_adapter.py` |
| `photo_maker` | `CustomAdapter` + `FuseModule` | Identity image | `toolkit/custom_adapter.py` |
| `clip_fusion` | `CustomAdapter` + `CLIPFusionModule` | Image + text fusion | `toolkit/custom_adapter.py` |
| `ilora` | `CustomAdapter` + `InstantLoRAModule` | Image → dynamic LoRA weights | `toolkit/models/ilora.py` |
| `vision_direct` | `CustomAdapter` + `VisionDirectAdapter` | Image (direct attention injection) | `toolkit/models/vd_adapter.py` |
| `text_encoder` | `CustomAdapter` + `TEAdapter` | Alternative text encoder | `toolkit/models/te_adapter.py` |
| `llm_adapter` | `CustomAdapter` + `LLMAdapter` | LLM text encoder | `toolkit/models/llm_adapter.py` |
| `te_augmenter` | `CustomAdapter` + `TEAugAdapter` | Text encoder augmentation | `toolkit/models/te_aug_adapter.py` |
| `single_value` | `CustomAdapter` + `SingleValueAdapter` | Scalar conditioning tokens | `toolkit/models/single_value_adapter.py` |
| `redux` | `CustomAdapter` + `ReduxImageEncoder` | Image → text embedding space | `toolkit/models/redux.py` |
| `control_lora` | `CustomAdapter` + `ControlLoraAdapter` | Spatial control image | `toolkit/models/control_lora_adapter.py` |
| `mean_flow` | `CustomAdapter` + `MeanFlowAdapter` | Mean-flow loss conditioning | `toolkit/models/mean_flow_adapter.py` |
| `i2v` | `CustomAdapter` + `I2VAdapter` | Image-to-video start frame | `toolkit/models/i2v_adapter.py` |
| `subpixel` | `CustomAdapter` + `SubpixelAdapter` | High-frequency pixel-space signal | `toolkit/models/subpixel_adapter.py` |

Sources: [toolkit/custom_adapter.py:132-159](), [toolkit/ip_adapter.py:43-67]()

---

## `CustomAdapter` Class

`CustomAdapter` ([toolkit/custom_adapter.py:50-121]()) is a `torch.nn.Module` that acts as the top-level orchestrator for all non-IP-Adapter adapter types. It is instantiated by the training process and attached to the `StableDiffusion` instance.

For details, see [CustomAdapter Orchestration](#10.1).

### Constructor Sequence

```mermaid
sequenceDiagram
    participant TP as "TrainingProcess"
    participant CA as "CustomAdapter.__init__"
    participant SC as "setup_clip()"
    participant SA as "setup_adapter()"
    participant SD as "StableDiffusion\n(toolkit/stable_diffusion_model.py)"

    TP->>CA: "new CustomAdapter(sd, adapter_config, train_config)"
    CA->>CA: "store config, sd_ref (weakref), train_config"
    CA->>SC: "setup_clip()"
    SC->>SD: "load vision_encoder + image_processor\nbased on image_encoder_arch"
    SC-->>CA: "self.vision_encoder, self.image_processor set"
    CA->>SA: "setup_adapter()"
    SA->>SD: "inject attn processors / build sub-adapter"
    SA-->>CA: "sub-adapter assigned to self.vd_adapter,\nself.te_adapter, self.ilora_module, etc."
    CA->>CA: "load weights from name_or_path if given"
```

Sources: [toolkit/custom_adapter.py:51-121]()

### Key Instance Attributes

| Attribute | Type | Purpose |
|---|---|---|
| `sd_ref` | `weakref.ref[StableDiffusion]` | Avoid circular reference to model |
| `adapter_type` | `AdapterTypes` | Dispatch key for all methods |
| `vision_encoder` | vision model | Set by `setup_clip()` |
| `image_processor` | image preprocessor | Set by `setup_clip()` |
| `vd_adapter` | `VisionDirectAdapter` | Set when `type == 'vision_direct'` |
| `te_adapter` | `TEAdapter` | Set when `type == 'text_encoder'` |
| `ilora_module` | `InstantLoRAModule` | Set when `type == 'ilora'` |
| `control_lora` | `ControlLoraAdapter` | Set when `type == 'control_lora'` |
| `i2v_adapter` | `I2VAdapter` | Set when `type == 'i2v'` |
| `mean_flow_adapter` | `MeanFlowAdapter` | Set when `type == 'mean_flow'` |
| `conditional_embeds` | `Optional[Tensor]` | Active image/text embeddings |
| `unconditional_embeds` | `Optional[Tensor]` | Empty conditioning embeddings |
| `is_active` | `bool` | Gate for attention processors |
| `current_scale` | `float` | Conditioning strength (default 1.0) |

Sources: [toolkit/custom_adapter.py:51-102]()

---

## Vision Encoder Setup (`setup_clip`)

`setup_clip()` ([toolkit/custom_adapter.py:328-459]()) selects and loads the vision encoder and its paired image preprocessor based on `AdapterConfig.image_encoder_arch`. Adapters that don't use vision encoders (`text_encoder`, `llm_adapter`, `single_value`, `control_lora`, `subpixel`, `mean_flow`) return early.

**Vision Encoder Architecture Selection**

```mermaid
flowchart LR
    arch["image_encoder_arch\n(toolkit/config_modules.py)"] --> clip["'clip' / 'clip+'\nCLIPVisionModelWithProjection\nCLIPImageProcessor"]
    arch --> siglip["'siglip' / 'siglip2'\nSiglipVisionModel\nSiglipImageProcessor"]
    arch --> pixtral["'pixtral'\nPixtralVisionEncoderCompatible\nPixtralVisionImagePreprocessorCompatible"]
    arch --> vit["'vit'\nViTForImageClassification\nViTFeatureExtractor"]
    arch --> safe["'safe'\nSAFEVisionModel\nSAFEImageProcessor"]
    arch --> convnext["'convnext'\nConvNextForImageClassification\nConvNextImageProcessor"]
    arch --> vithybrid["'vit-hybrid'\nViTHybridForImageClassification\nViTHybridImageProcessor"]
```

The `clip+` variant doubles the preprocessor input size (4× the CLIP input size) and creates a `CLIPImagePreProcessor` to tile the image before passing it to the encoder.

Sources: [toolkit/custom_adapter.py:328-459]()

---

## Adapter Initialization (`setup_adapter`)

`setup_adapter()` ([toolkit/custom_adapter.py:132-316]()) constructs the sub-adapter module specific to the `adapter_type`. Each branch also injects trained attention processors into the UNet. For example:

- **`vision_direct`** creates `VisionDirectAdapter`, which registers `VisionDirectAdapterAttnProcessor` ([toolkit/models/vd_adapter.py:186-199]()) or `CustomFluxVDAttnProcessor2_0` (Flux) on every attention layer.
- **`text_encoder`** creates `TEAdapter`, which registers `TEAdapterAttnProcessor` ([toolkit/models/te_adapter.py:79-112]()) on cross-attention layers.
- **`ilora`** creates `InstantLoRAModule` ([toolkit/models/ilora.py:112-164]()), which replaces the `lora_down.forward` and `lora_up.forward` methods on every existing `LoRAModule`.

Sources: [toolkit/custom_adapter.py:132-316]()

---

## IPAdapter and Image Conditioning

`IPAdapter` ([toolkit/ip_adapter.py:373-850]()) is the implementation for all `ip`, `ip+`, `ip_clip_face`, and `ipz` adapter types. It uses an `image_proj_model` to translate vision encoder output into the dimension the UNet's cross-attention expects.

For details, see [IPAdapter and Image Conditioning](#10.2).

### Image Projection Models

| `adapter_type` | `image_proj_model` class | Description |
|---|---|---|
| `ip` | `ImageProjModel` | Linear projection of CLIP pooled embedding |
| `ip+` | `Resampler` | Perceiver-style cross-attention resampler |
| `ip_clip_face` | `MLPProjModelClipFace` ([toolkit/ip_adapter.py:43-67]()) | Two-layer MLP with LayerNorm for face IDs |
| `ipz` | `ZipperResampler` ([toolkit/models/zipper_resampler.py]()) | Zipper-style resampler preserving token count |

Sources: [toolkit/ip_adapter.py:43-67](), [toolkit/ip_adapter.py:70-82]()

---

## Spatial Conditioning Adapters

These adapters inject spatial or textual conditioning into the UNet/Transformer blocks.

- **`VisionDirectAdapter`**: Injects image conditioning directly into each attention layer's key/value path using `VisionDirectAdapterAttnProcessor` ([toolkit/models/vd_adapter.py:186-199]()) or `CustomFluxVDAttnProcessor2_0` (for Flux models).
- **`ControlLoraAdapter`**: Handles spatial control image concatenation (e.g. for inpainting or Canny).
- **`TEAdapter`**: Substitutes the model's text encoder with an alternative one (e.g., T5 or CLIP) and provides a `TEAdapterCaptionProjection` ([toolkit/models/te_adapter.py:20-46]()) for architectures like SDXL.

For details, see [Spatial Conditioning Adapters](#10.3).

Sources: [toolkit/models/vd_adapter.py:186-199](), [toolkit/models/te_adapter.py:20-46](), [toolkit/models/te_adapter.py:79-112]()

---

## Advanced Adapter Types

The toolkit supports specialized modules for dynamic modification of model behavior:

- **`InstantLoRAModule` (iLoRA)**: Generates LoRA weights dynamically from image embeddings at runtime using a `LoRAGenerator` ([toolkit/models/ilora.py:37-109]()). It utilizes `InstantLoRAMidModule` ([toolkit/models/ilora.py:112-164]()) to wrap existing LoRA modules.
- **`LLMAdapter`**: Conditions the diffusion model using large language model outputs.
- **`I2VAdapter`**: Provides conditioning for image-to-video transitions.
- **`LoRAFormer`**: A transformer-based module that generates LoRA weights.
- **`SubpixelAdapter`**: Handles high-frequency pixel-space signals.

For details, see [Advanced Adapter Types](#10.4).

Sources: [toolkit/models/ilora.py:37-109](), [toolkit/models/ilora.py:112-164](), [toolkit/custom_adapter.py:151-159](), [toolkit/models/LoRAFormer.py:141-198]()

---

## Adapter State Management

`CustomAdapter` and `IPAdapter` manage weight serialization and loading. `CustomAdapter.state_dict()` ([toolkit/custom_adapter.py:576-645]()) returns a namespaced dictionary, while `IPAdapter.state_dict()` ([toolkit/ip_adapter.py:814-850]()) bundles the projection model and attention processors.

For details, see [Adapter State Management](#10.5).

Sources: [toolkit/custom_adapter.py:104-121](), [toolkit/ip_adapter.py:814-850]()

---

## Adapter Lifecycle in Training

The following diagram shows how `CustomAdapter` fits into the per-step training loop:

```mermaid
sequenceDiagram
    participant DL as "DataLoader\n(toolkit/data_transfer_object/data_loader.py)"
    participant TP as "TrainingProcess\nhook_train_loop"
    participant CA as "CustomAdapter\n(toolkit/custom_adapter.py)"
    participant SD as "StableDiffusion\n(toolkit/stable_diffusion_model.py)"
    participant AP as "AttnProcessor\n(injected)"

    DL->>TP: "batch: DataLoaderBatchDTO"
    TP->>CA: "edit_batch_raw(batch)"
    TP->>SD: "encode images → latents"
    TP->>CA: "edit_batch_processed(batch)"
    TP->>SD: "add noise → noisy_latents"
    TP->>CA: "condition_noisy_latents(latents, batch)"
    CA-->>TP: "latents with control channels appended"
    TP->>CA: "set conditional_embeds / unconditional_embeds"
    TP->>SD: "unet forward pass"
    SD->>AP: "__call__(attn, hidden_states, ...)"
    AP->>CA: "read is_active, conditional_embeds"
    AP-->>SD: "conditioned hidden_states"
    SD-->>TP: "noise prediction"
    TP->>TP: "calculate_loss → backprop"
```

Sources: [toolkit/custom_adapter.py:50-102](), [toolkit/ip_adapter.py:83-163](), [toolkit/models/te_adapter.py:125-168]()

---

## Weak References and Memory Safety

All adapter classes hold their reference to `StableDiffusion` as `sd_ref: weakref.ref` ([toolkit/custom_adapter.py:54]()). Attention processors hold their reference to the owning adapter similarly (e.g., `adapter_ref: weakref.ref` in `CustomIPAttentionProcessor` ([toolkit/ip_adapter.py:73]()) and `TEAugAdapterCLIPAttention` ([toolkit/models/te_aug_adapter.py:24]())). This prevents reference cycles that would leak the model graph in memory.

Sources: [toolkit/custom_adapter.py:54](), [toolkit/ip_adapter.py:73](), [toolkit/models/vd_adapter.py:6](), [toolkit/models/te_adapter.py:24](), [toolkit/models/te_adapter.py:102](), [toolkit/models/te_aug_adapter.py:24]()

---

