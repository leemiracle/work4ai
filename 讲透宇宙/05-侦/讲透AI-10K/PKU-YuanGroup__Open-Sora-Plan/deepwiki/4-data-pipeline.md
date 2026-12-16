<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-YuanGroup/Open-Sora-Plan · page 4 Data Pipeline · fetched 2026-11-19 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opensora/dataset/__init__.py](opensora/dataset/__init__.py)
- [opensora/dataset/t2v_datasets.py](opensora/dataset/t2v_datasets.py)
- [opensora/utils/dataset_utils.py](opensora/utils/dataset_utils.py)

</details>



The Data Pipeline in Open-Sora-Plan is responsible for loading, processing, and batching data for training and inference. It handles both video and image inputs paired with text captions, supporting text-to-video and image-to-video generation tasks. This page documents the architecture and components of the data pipeline, explaining how data flows from raw inputs to model-ready batches.

For information about specific dataset management details, see [Dataset Management](#4.1).

## Architecture Overview

The data pipeline is designed to efficiently handle diverse inputs while ensuring consistent outputs for the model training process. It provides mechanisms for dynamic resolution handling, temporal sampling, and batch creation with similar-sized items to minimize padding.

```mermaid
flowchart TD
    subgraph "Raw Data"
        Videos[".mp4 Videos"]
        Images[".jpg Images"]
        Captions["Text Captions"]
    end

    subgraph "Dataset Classes"
        T2V["T2V_dataset"]
        I2V["Inpaint_dataset"]
    end

    subgraph "Data Processing"
        VL["Video Loading\ndecord_read/opencv_read"]
        IL["Image Loading"]
        TP["Text Processing\ntokenization"]
        TF["Transformations\nToTensorVideo/MaxHWResizeVideo"]
        TS["Temporal Sampling\nTemporalRandomCrop"]
    end
    
    subgraph "Batching"
        LGS["LengthGroupedSampler"]
        CL["Collate"]
        PAD["Padding"]
    end
    
    Videos --> T2V
    Images --> T2V
    Images --> I2V
    Captions --> T2V
    Captions --> I2V
    
    T2V --> VL
    T2V --> IL
    T2V --> TP
    I2V --> IL
    I2V --> TP
    
    VL --> TS
    VL --> TF
    IL --> TF
    
    TS --> TF
    TF --> LGS
    
    LGS --> CL
    CL --> PAD
    
    PAD --> Out["Model-Ready Batches\npixel_values, attention_mask, tokens"]
```

Sources: [opensora/dataset/__init__.py:1-54](), [opensora/dataset/t2v_datasets.py:172-657]()

## Dataset Classes

The data pipeline is built around two primary dataset classes that implement PyTorch's Dataset interface:

1. **T2V_dataset**: For text-to-video generation, handling both video and image inputs
2. **Inpaint_dataset**: For image-to-video generation with inpainting capabilities

Both classes share similar preprocessing steps but differ in how they handle inputs and masking.

```mermaid
classDiagram
    class Dataset {
        <<PyTorch>>
        +__len__()
        +__getitem__(idx)
    }
    
    class T2V_dataset {
        +__init__(args, transform, temporal_sample, tokenizer_1, tokenizer_2)
        +__len__()
        +__getitem__(idx)
        +get_data(idx)
        +get_video(idx)
        +get_image(idx)
        +define_frame_index(data)
        +decord_read(video_data)
        +opencv_read(video_data)
        +get_actual_frame(...)
    }
    
    class Inpaint_dataset {
        +__init__(args, resize_transform, transform, temporal_sample, tokenizer_1, tokenizer_2)
        +__len__()
        +__getitem__(idx)
        +process_data(...)
    }
    
    class DataSetProg {
        <<Singleton>>
        +set_cap_list(num_workers, cap_list, n_elements)
        +get_item(work_info)
    }
    
    Dataset <|-- T2V_dataset
    Dataset <|-- Inpaint_dataset
    T2V_dataset --> DataSetProg : uses
```

Sources: [opensora/dataset/t2v_datasets.py:75-111](), [opensora/dataset/t2v_datasets.py:172-173](), [opensora/dataset/__init__.py:34-54]()

## Data Flow Pipeline

The data pipeline follows a sequence of operations from data loading to batch creation:

```mermaid
flowchart LR
    subgraph "Configuration"
        args["Arguments\nnum_frames, train_fps, max_height, etc"]
    end
    
    subgraph "Dataset Initialization"
        load["Load Dataset Annotations"]
        filter["Filter by Resolution, Duration, etc.\ndefine_frame_index()"]
        index["Create Frame Indices"]
    end
    
    subgraph "Sample Loading" 
        fetch["Fetch Sample by Index\n__getitem__"]
        vid_load["Load Video\ndecord_read/opencv_read"]
        img_load["Load Image"]
        txt_load["Load Text Captions"]
    end
    
    subgraph "Processing"
        temp_sample["Temporal Sampling\nTemporalRandomCrop"]
        transform["Apply Transformations\nToTensorVideo/MaxHWResizeVideo"]
        normalize["Normalize"]
        tokenize["Tokenize Text"]
    end
    
    subgraph "Batch Creation"
        sample["Sample with LengthGroupedSampler"]
        collate["Collate Batch\ngroup items of similar shape"]
        pad["Pad to Consistent Dimensions"]
    end
    
    args --> load
    load --> filter
    filter --> index
    
    index --> fetch
    fetch --> vid_load
    fetch --> img_load
    fetch --> txt_load
    
    vid_load --> temp_sample
    temp_sample --> transform
    img_load --> transform
    transform --> normalize
    txt_load --> tokenize
    
    normalize --> sample
    tokenize --> sample
    sample --> collate
    collate --> pad
    
    pad --> output["Model Input Batch\npixel_values, attention_mask, tokens"]
```

Sources: [opensora/dataset/t2v_datasets.py:226-238](), [opensora/utils/dataset_utils.py:53-178]()

## Data Loading and Filtering

The data pipeline begins by loading dataset annotations and applying filtering criteria to ensure data quality.

### Annotation Format

The dataset expects annotations in JSON or Pickle format, with each entry containing:
- `path`: Path to the video or image file
- `cap`: Caption text (single string or list of alternatives)
- `resolution`: Object containing height and width
- `num_frames` & `fps`: For video files
- Optional `aesthetic` or `aes`: Aesthetic score for quality filtering

### Filtering Process

The filtering process includes several steps to ensure high-quality training data:

```mermaid
flowchart TD
    load["Load Annotations"] --> check_cap["Check for Caption"]
    check_cap -- "No caption" --> discard1["Discard"]
    check_cap -- "Has caption" --> check_res["Check Resolution"]
    
    check_res -- "Missing/invalid resolution" --> discard2["Discard"]
    check_res -- "Valid resolution" --> resize["Calculate Target Size\nmaxhwresize()"]
    
    resize --> check_size["Check Size Constraints"]
    check_size -- "Too small (< min_hxw)" --> discard3["Discard"]
    check_size -- "Acceptable size" --> check_aspect["Check Aspect Ratio"]
    
    check_aspect -- "Outside ratio limits" --> discard4["Discard"]
    check_aspect -- "Within ratio limits" --> vid_check{{"Is Video?"}}
    
    vid_check -- "Yes" --> check_duration["Check Duration"]
    check_duration -- "Too long" --> discard5["Discard"]
    check_duration -- "Too short" --> discard6["Discard"]
    check_duration -- "Appropriate length" --> sample_frames["Calculate Frame Indices"]
    
    vid_check -- "No" --> add_img["Add to Dataset\nwith single frame index"]
    
    sample_frames --> add_vid["Add to Dataset\nwith frame indices"]
    
    add_img --> filter_shape["Filter by Shape Frequency\n(require minimum batch count)"]
    add_vid --> filter_shape
    
    filter_shape --> final["Final Dataset"]
```

Sources: [opensora/dataset/t2v_datasets.py:360-566]()

## Video Processing Flow

Videos require specific processing to handle temporal dimensions:

### Frame Selection Process

```mermaid
flowchart TD
    init["Video File\n.mp4"] --> decord["Initialize Decoder\nDecordDecoder"]
    decord --> resample["Resample Frames Based on FPS\nvideo_fps → train_fps"]
    resample --> speedup["Apply Speed Factor\nOptionally accelerate sequence"]
    speedup --> temporal["Apply Temporal Sampling\nrandom crop if too long"]
    temporal --> adjust_length["Adjust to Divisible Length\nfor VAE encoding"]
    adjust_length --> read["Read Selected Frames"]
    read --> transform["Apply Spatial Transforms\nresize, crop, normalize"]
    transform --> tensor["To Tensor Format\nC T H W"]
```

Sources: [opensora/dataset/t2v_datasets.py:568-657]()

## Batching Strategy

The data pipeline uses a sophisticated batching strategy to minimize padding and optimize training efficiency:

### Length-Grouped Sampling

```mermaid
flowchart TD
    dataset["Dataset Items"] --> group["Group by Shape\n'{frames}x{height}x{width}'"]
    group --> sort["Sort Groups by Frequency"]
    sort --> shuffle_within["Shuffle Within Groups"]
    shuffle_within --> megabatch["Create Megabatches\nworld_size × batch_size"]
    megabatch --> split["Split for Distributed Training"]
    split --> shuffle_global["Shuffle Megabatches Globally"]
    shuffle_global --> dataloader["DataLoader\nwith Collate function"]
```

Sources: [opensora/utils/dataset_utils.py:260-365]()

## Collation and Padding

When forming batches, the pipeline handles variable-sized inputs by padding:

```mermaid
flowchart LR
    inputs["Batch Inputs\nVariable sizes"] --> check_shape["Check Input Shapes"]
    check_shape --> group_filter["Filter to Most Common Shape\nif group_data=True"]
    group_filter --> calc_max["Calculate Maximum Dimensions\npad_max_t, pad_max_h, pad_max_w"]
    calc_max --> pad["Pad Each Sample\nto uniform size"]
    pad --> create_mask["Create Attention Mask\nfor valid regions"]
    create_mask --> stack["Stack Tensors\ninto Batch"]
```

Sources: [opensora/utils/dataset_utils.py:86-178]()

## Transforms Pipeline

The transformations applied to video and image data include:

| Transform | Purpose | Applied To |
|-----------|---------|------------|
| `ToTensorVideo` | Convert numpy array to tensor | Videos & Images |
| `MaxHWResizeVideo` | Resize to max resolution while maintaining aspect ratio | Videos & Images |
| `SpatialStrideCropVideo` | Crop to dimensions divisible by stride | Videos & Images |
| `CenterCropResizeVideo` | Fixed resolution crop and resize | Videos & Images (when force_resolution=True) |
| `TemporalRandomCrop` | Select random temporal segment | Videos only |
| `NormalizeVideo` | Normalize pixel values | Videos & Images |

Sources: [opensora/dataset/__init__.py:19-43]()

## Integration with Training

The data pipeline integrates with the training system through the DataLoader, which uses the collation function to create batches:

```mermaid
flowchart TD
    args["Training Arguments"] --> get_dataset["getdataset()\nselect dataset class"]
    get_dataset --> create_sampler["Create LengthGroupedSampler"]
    create_sampler --> create_loader["Create DataLoader\nwith Collate function"]
    create_loader --> training["Training Loop"]
    
    subgraph "Batch Structure"
        pixel_values["pixel_values\n[B, C, T, H, W]"]
        attention_mask["attention_mask\n[B, T, H, W]"]
        input_ids["input_ids_1/2\n[B, L]"]
        cond_mask["cond_mask_1/2\n[B, L]"]
    end
    
    training --> pixel_values
    training --> attention_mask
    training --> input_ids
    training --> cond_mask
```

Sources: [opensora/dataset/__init__.py:19-54](), [opensora/utils/dataset_utils.py:53-178]()

## Key Configuration Parameters

The data pipeline behavior is controlled by several important parameters:

| Parameter | Description | Default/Example |
|-----------|-------------|-----------------|
| `num_frames` | Target number of frames for videos | 93 |
| `train_fps` | Target frames per second | 18 |
| `max_height`/`max_width` | Maximum dimensions for images/videos | 640 |
| `hw_stride` | Spatial dimension stride for divisibility | 16 |
| `ae_stride_t` | Temporal stride for VAE | 4 |
| `force_resolution` | Whether to force exact resolution | False |
| `max_hxw` | Maximum pixel count (height × width) | 384×384 |
| `min_hxw` | Minimum pixel count | 384×288 |
| `drop_short_ratio` | Probability to drop videos shorter than num_frames | 0.0 |
| `speed_factor` | Factor to accelerate videos | 1.0 |
| `cfg` | Classifier-free guidance probability | 0.1 |
| `group_data` | Whether to group data by shape for batching | True |

Sources: [opensora/dataset/__init__.py:68-104](), [opensora/dataset/t2v_datasets.py:173-190]()

## Performance Optimizations

The data pipeline includes several optimizations for performance:

1. **Singleton Data Catalog**: Uses a singleton pattern (`DataSetProg`) to manage dataset access across workers
2. **Thread Pool**: Employs a ThreadPoolExecutor with timeouts to handle hanging data loading operations
3. **Error Recovery**: Automatically selects alternative samples when errors occur
4. **Length-Grouped Batching**: Minimizes padding by grouping similarly-sized samples
5. **Pre-filtering**: Removes samples that would create inefficient batches
6. **Caching**: Configuration to support optimized video frame access

Sources: [opensora/dataset/t2v_datasets.py:62-111](), [opensora/dataset/t2v_datasets.py:216-237]()

---

