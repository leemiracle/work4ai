<!-- source: DeepWiki mcp.deepwiki.com · repo ostris/ai-toolkit · page 4 Data Processing System · fetched 2026-11-19 -->

# Data Processing System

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





This page provides an overview of the data loading pipeline: how raw image, video, and audio files are discovered, preprocessed, bucketed by resolution, optionally cached, and assembled into batches that the training loop consumes. It covers the primary classes, the mixin architecture, and the flow from disk to `DataLoaderBatchDTO`.

For the configuration fields that drive this system, see [Dataset Configuration](#2.6). For how batches are consumed in the training step, see [BaseSDTrainProcess Architecture](#3.2) and [SDTrainer Implementation](#3.3). For latent and embedding caching details, see [Caching Strategies](#4.4).

---

## System Overview

The data processing system transforms a folder of raw media into a stream of batched tensors for training. It is built around three cooperating layers:

1.  **Configuration** — `DatasetConfig` [toolkit/config_modules.py:1-147]() describes what files to load and how to process them.
2.  **Dataset** — `AiToolkitDataset` [toolkit/data_loader.py:381-600]() implements `torch.utils.data.Dataset`. It reads files, assigns them to resolution buckets, and optionally pre-caches latents and embeddings.
3.  **Transfer Objects** — `FileItemDTO` [toolkit/data_transfer_object/data_loader.py:45-170]() represents a single item; `DataLoaderBatchDTO` [toolkit/data_transfer_object/data_loader.py:177-360]() aggregates a bucket-aligned batch.

**Data Pipeline Diagram**

```mermaid
flowchart TD
    A["YAML config\n(datasets list)"] --> B["DatasetConfig"]
    B --> C["AiToolkitDataset.__init__"]
    C --> D["Scan folder_path\nfor images/videos/audio"]
    D --> E["FileItemDTO per file\n(reads w, h, signature)"]
    E --> F["BucketsMixin.setup_buckets()"]
    F --> G{"Caching enabled?"}
    G -- "cache_latents_to_disk" --> H["LatentCachingMixin\n(encode via VAE, save .safetensors)"]
    G -- "cache_clip_vision_to_disk" --> I["CLIPCachingMixin\n(encode via CLIP, save .safetensors)"]
    G -- "cache_text_embeddings" --> J["TextEmbeddingCachingMixin\n(encode via TE, save .safetensors)"]
    G -- "none" --> K["Load on demand in __getitem__"]
    H --> L["DataLoader collate_fn"]
    I --> L
    J --> L
    K --> L
    L --> M["DataLoaderBatchDTO"]
    M --> N["Training loop"]
```

Sources: [toolkit/data_loader.py:381-600](), [toolkit/data_transfer_object/data_loader.py:42-163](), [toolkit/dataloader_mixins.py:22-23]()

---

## Key Classes and Their Relationships

### Class Hierarchy

**DataLoaderBatchDTO and FileItemDTO composition diagram**

```mermaid
classDiagram
    class AiToolkitDataset {
        +dataset_config: DatasetConfig
        +file_list: List~FileItemDTO~
        +buckets: Dict~str, Bucket~
        +batch_indices: List~List~int~~
        +sd: StableDiffusion
        +__getitem__(index)
        +__len__()
        +setup_buckets()
        +cache_latents_to_disk()
    }
    class FileItemDTO {
        +path: str
        +width: int
        +height: int
        +dataset_config: DatasetConfig
        +tensor: Tensor
        +scale_to_width: int
        +scale_to_height: int
        +crop_x: int
        +crop_y: int
        +crop_width: int
        +crop_height: int
        +raw_caption: str
        +caption: str
        +is_reg: bool
        +network_weight: float
        +loss_multiplier: float
        +load_caption()
        +get_caption()
        +load_and_process_image()
        +get_latent()
        +cleanup()
    }
    class DataLoaderBatchDTO {
        +file_items: List~FileItemDTO~
        +tensor: Tensor
        +latents: Tensor
        +control_tensor: Tensor
        +clip_image_tensor: Tensor
        +mask_tensor: Tensor
        +prompt_embeds: PromptEmbeds
        +extra_values: Tensor
        +loss_multiplier_list: List~float~
        +first_frame_latents: Tensor
        +audio_latents: Tensor
    }
    class DatasetConfig {
        +folder_path: str
        +resolution: int
        +caption_ext: str
        +cache_latents: bool
        +cache_latents_to_disk: bool
        +cache_text_embeddings: bool
        +bucket_tolerance: int
        +random_crop: bool
        +square_crop: bool
        +shuffle_tokens: bool
        +caption_dropout_rate: float
        +token_dropout_rate: float
        +network_weight: float
        +is_reg: bool
        +scale: float
        +augments: list
        +controls: list
        +num_frames: int
    }

    AiToolkitDataset --> FileItemDTO : "contains list of"
    AiToolkitDataset --> DatasetConfig : "configured by"
    DataLoaderBatchDTO --> FileItemDTO : "aggregates"
    FileItemDTO --> DatasetConfig : "references"
```

Sources: [toolkit/data_loader.py:381-480](), [toolkit/data_transfer_object/data_loader.py:42-163](), [toolkit/data_transfer_object/data_loader.py:179-360](), [toolkit/config_modules.py:1-147]()

---

## AiToolkitDataset

Defined in [toolkit/data_loader.py:381](), `AiToolkitDataset` is the main dataset class. It assembles capabilities by inheriting from a stack of mixins:

```python
class AiToolkitDataset(
    LatentCachingMixin,
    ControlCachingMixin,
    CLIPCachingMixin,
    TextEmbeddingCachingMixin,
    BucketsMixin,
    CaptionMixin,
    Dataset
):
    ...
```

**Initialization sequence:**

1.  Reads `dataset_config.folder_path` to enumerate image, video, or audio files. Supported extensions include `.jpg`, `.png`, `.webp` for images [toolkit/data_loader.py:39](), `.mp4`, `.mov` for videos [toolkit/data_loader.py:40](), and `.mp3`, `.wav`, `.flac` for audio [toolkit/data_loader.py:41]().
2.  Queries media dimensions for each file. For images, it uses `image_utils.get_image_size` for fast header reading [toolkit/data_transfer_object/data_loader.py:151](), or `exif_transpose(Image.open())` as a fallback [toolkit/data_transfer_object/data_loader.py:160](). Dimensions are cached in a `size_database` to speed up subsequent runs [toolkit/data_transfer_object/data_loader.py:162]().
3.  Creates a `FileItemDTO` for each file [toolkit/data_transfer_object/data_loader.py:45]().
4.  Calls `setup_buckets()` to group files by aspect ratio and resolved crop dimensions [toolkit/dataloader_mixins.py:181]().
5.  If latent/CLIP/text-embedding caching is configured, runs the full caching pass against the `StableDiffusion` model object.

The `sd` argument is required when any caching mode is active — the VAE, CLIP model, or text encoder must be available to produce the cache. For details, see [Dataset Architecture and FileItemDTO](#4.1).

Sources: [toolkit/data_loader.py:381-600](), [toolkit/data_transfer_object/data_loader.py:45-163](), [toolkit/dataloader_mixins.py:22]()

---

## FileItemDTO

`FileItemDTO` is defined in [toolkit/data_transfer_object/data_loader.py:45-170]() and is a data-transfer object that accumulates all per-sample state. It also inherits from a mixin stack including `LatentCachingFileItemDTOMixin`, `ImageProcessingDTOMixin`, and `AudioProcessingDTOMixin` [toolkit/data_transfer_object/data_loader.py:47-59]().

**Key fields set during construction:**

| Field | Source |
| :--- | :--- |
| `path` | kwarg [toolkit/data_transfer_object/data_loader.py:61]() |
| `width`, `height` | Read from file or `size_database` [toolkit/data_transfer_object/data_loader.py:163-164]() |
| `is_video` | Detected via file extension [toolkit/data_transfer_object/data_loader.py:66]() |
| `num_frames` | Set from config for videos [toolkit/data_transfer_object/data_loader.py:69]() |
| `is_audio_model` | Kwarg flag [toolkit/data_transfer_object/data_loader.py:67]() |

The `cleanup()` method (inherited via mixins) frees all cached tensor data and is called after a batch has been assembled to avoid memory accumulation. For details, see [Dataset Architecture and FileItemDTO](#4.1).

Sources: [toolkit/data_transfer_object/data_loader.py:45-170]()

---

## DataLoaderBatchDTO

`DataLoaderBatchDTO` [toolkit/data_transfer_object/data_loader.py:177-360]() is constructed by the custom collate function. It takes a list of `FileItemDTO` objects from a single bucket and assembles them into stacked tensors.

**Assembly logic:**

*   If latents are **not** cached: stacks `file_item.tensor` into `self.tensor` [toolkit/data_transfer_object/data_loader.py:186-193]().
*   If latents **are** cached: calls `file_item.get_latent()` on each item, stacking into `self.latents` [toolkit/data_transfer_object/data_loader.py:183-185]().
*   For optional fields (`control_tensor`, `clip_image_tensor`, `mask_tensor`): assembles only if at least one item has that field populated; fills absent items with zero tensors [toolkit/data_transfer_object/data_loader.py:210-250]().
*   `prompt_embeds` is left `None` at construction and filled by the training process [toolkit/data_transfer_object/data_loader.py:330]().

The resulting object is what the training loop receives each step as `batch`. For details, see [Dataset Architecture and FileItemDTO](#4.1).

Sources: [toolkit/data_transfer_object/data_loader.py:177-360]()

---

## Mixin Architecture

The mixin system allows `AiToolkitDataset` and `FileItemDTO` to acquire behaviours composably. Mixins in `dataloader_mixins.py` handle tasks like augmentation, captioning, and caching.

**Mixin to Responsibility Mapping**

```mermaid
flowchart LR
    subgraph "AiToolkitDataset mixins (dataloader_mixins.py)"
        BM["BucketsMixin\n.setup_buckets()\n.shuffle_buckets()\n.build_batch_indices()"]
        CM["CaptionMixin\n.get_caption_item()"]
        LCM["LatentCachingMixin\n.cache_latents_to_disk()"]
        CCM["CLIPCachingMixin\n.cache_clip_vision_to_disk()"]
        TCM["TextEmbeddingCachingMixin\n.cache_text_embeddings()"]
        CtCM["ControlCachingMixin\n.generate_controls()"]
    end
    subgraph "FileItemDTO mixins (dataloader_mixins.py)"
        CPM["CaptionProcessingDTOMixin\n.load_caption()\n.get_caption()"]
        IPM["ImageProcessingDTOMixin\n.load_and_process_image()\n.load_and_process_video()"]
        LCFM["LatentCachingFileItemDTOMixin\n.get_latent()\n.cache_to_disk()\n.cleanup_latent()"]
        TEFM["TextEmbeddingFileItemDTOMixin\n.get_text_embedding()\n.cleanup_text_embedding()"]
        CFMD["ControlFileItemDTOMixin\n.load_control()"]
        CIFM["ClipImageFileItemDTOMixin\n.load_clip_image()"]
        MFM["MaskFileItemDTOMixin\n.load_mask()"]
        AFM["AugmentationFileItemDTOMixin\n.apply_augmentations()"]
    end
```

For details, see [Data Processing Mixins](#4.5).

Sources: [toolkit/dataloader_mixins.py:129-292](), [toolkit/data_transfer_object/data_loader.py:13-26](), [toolkit/data_loader.py:22]()

---

## Bucketing System

`BucketsMixin` [toolkit/dataloader_mixins.py:181-292]() groups images by their scaled-and-cropped resolution so that a batch always contains images of identical spatial dimensions — a requirement for `torch.stack`.

**How buckets are formed:**

1.  For each `FileItemDTO`, compute `width * scale` and `height * scale`.
2.  Group images by aspect ratio using `get_bucket_for_image_size` [toolkit/buckets.py:17-23]().
3.  Compute the scale factor needed to fit the image into the bucket, then compute crop parameters [toolkit/dataloader_mixins.py:181]().
4.  After all items are processed, call `build_batch_indices()` to split each bucket into sub-lists of `batch_size` [toolkit/dataloader_mixins.py:230]().

The `bucket_tolerance` field on `DatasetConfig` is the divisibility constraint (e.g., 64 for SDXL, 16 for Flux). For details, see [Bucketing System](#4.3).

Sources: [toolkit/dataloader_mixins.py:181-292](), [toolkit/data_loader.py:381-420]()

---

## Caption Loading

Mechanisms exist in `CaptionMixin.get_caption_item()` [toolkit/dataloader_mixins.py:131-173]() and `CaptionProcessingDTOMixin.load_caption()`:

| Mechanism | Description |
| :--- | :--- |
| Sidecar `.txt` | Same base name as image with `caption_ext` extension [toolkit/dataloader_mixins.py:148]() |
| Sidecar `default.txt` | Folder-level default prompt [toolkit/dataloader_mixins.py:151-165]() |
| Trigger Words | Injected into the prompt during processing [toolkit/dataloader_mixins.py:29]() |

`get_caption()` applies transformations like trigger word injection via `inject_trigger_into_prompt()` [toolkit/prompt_utils.py:35]() and token replacements. For details, see [Data Processing Mixins](#4.5).

Sources: [toolkit/dataloader_mixins.py:130-173]()

---

## Caching Strategies

When caching is enabled, `AiToolkitDataset` runs an initial encoding pass.

| Config Key | Storage | What is cached | Mixin |
| :--- | :--- | :--- | :--- |
| `cache_latents` | Memory | VAE-encoded latent tensors | `LatentCachingMixin` |
| `cache_latents_to_disk` | Disk (`.safetensors`) | VAE-encoded latent tensors | `LatentCachingMixin` |
| `cache_text_embeddings` | Disk (`.safetensors`) | Text encoder embeddings | `TextEmbeddingCachingMixin` |

When `cache_latents_to_disk` is active, the `is_latents_cached` flag is set on `BaseSDTrainProcess` [jobs/process/BaseSDTrainProcess.py:143](), which allows the VAE to be offloaded from VRAM during training. For details, see [Caching Strategies](#4.4).

Sources: [toolkit/dataloader_mixins.py:22](), [jobs/process/BaseSDTrainProcess.py:143-156]()

---

## Image and Video Processing

`ImageProcessingDTOMixin` handles per-item loading:

**Image path:**
1.  Open with PIL, apply EXIF transpose [toolkit/data_loader.py:145]().
2.  Resize and crop based on bucket parameters.
3.  Apply `transforms.ToTensor()` and rescale to `[-1, 1]` via `RescaleTransform` [toolkit/data_loader.py:44-49]().

**Video path:**
1.  Open with `cv2.VideoCapture` [toolkit/data_transfer_object/data_loader.py:130]().
2.  Sample frames according to `num_frames` [toolkit/data_transfer_object/data_loader.py:69]().
3.  Stack frames into a temporal tensor.

For details, see [Image and Video Processing Pipeline](#4.2).

Sources: [toolkit/dataloader_mixins.py:22](), [toolkit/data_loader.py:143-180](), [toolkit/data_transfer_object/data_loader.py:112-144]()

---

## Full Pipeline Data Flow

**End-to-end flow from files to training step**

```mermaid
sequenceDiagram
    participant cfg as "DatasetConfig"
    participant ds as "AiToolkitDataset"
    participant dto as "FileItemDTO"
    participant bkt as "BucketsMixin"
    participant cache as "Caching Mixins"
    participant dl as "DataLoader"
    participant batch as "DataLoaderBatchDTO"
    participant trainer as "SDTrainer.hook_train_loop()"

    cfg->>ds: "__init__(dataset_config, sd=sd)"
    ds->>dto: "create FileItemDTO per file\n(reads w/h from disk)"
    ds->>bkt: "setup_buckets()"
    bkt->>dto: "assigns scale/crop dims"
    ds->>cache: "cache_latents_to_disk()\ncache_text_embeddings()"
    cache->>dto: "writes .safetensors files"
    loop "each training step"
        dl->>dto: "__getitem__(idx)"
        dto->>dto: "load_and_process_image()\nget_latent()"
        dl->>batch: "collate_fn([FileItemDTO,...])"
        batch->>trainer: "batch.latents / batch.tensor"
    end
```

Sources: [toolkit/data_loader.py:381-600](), [toolkit/dataloader_mixins.py:181-292](), [toolkit/data_transfer_object/data_loader.py:177-360]()

---

