<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL-Embedding · extra page Dataset Loaders · fetched 2026-11-18 -->

# Dataset Loaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py](src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py)
- [src/evaluation/mmeb_v2/data/datasets/didemo_dataset.py](src/evaluation/mmeb_v2/data/datasets/didemo_dataset.py)
- [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py](src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py)

</details>



## Purpose and Scope

This document details the dataset loader system used in the MMEB-V2 evaluation framework. Dataset loaders are responsible for loading, preprocessing, and formatting evaluation datasets for different modalities (images, videos, visual documents) and task types (classification, QA, retrieval). The system uses a pluggable registry pattern that allows new datasets to be easily added without modifying core evaluation code.

For information about the overall evaluation framework architecture, see [Evaluation Framework Architecture](#5.2.1). For guidance on running evaluations, see [Running Evaluations](#5.4).

## AutoEvalPairDataset Registry System

The dataset loader system is built around the `AutoEvalPairDataset` class, which implements a registration pattern for pluggable dataset loaders. Each loader is a function decorated with `@AutoEvalPairDataset.register()` that handles loading and preprocessing for a specific dataset.

### Registry Pattern Architecture

```mermaid
graph TB
    subgraph "Registry System"
        AUTO["AutoEvalPairDataset<br/>(Registry Class)"]
        REG["@AutoEvalPairDataset.register(name)"]
        LOOKUP["AutoEvalPairDataset.get_loader(name)"]
    end
    
    subgraph "Dataset Loader Functions"
        IMG_CLS["load_image_cls_dataset()"]
        IMG_QA["load_image_qa_dataset()"]
        ACT_QA["load_activitynetqa_dataset()"]
        DIDEMO["load_didemo_dataset()"]
        CUSTOM["load_custom_dataset()"]
    end
    
    subgraph "Data Preparation"
        PREP_CLS["data_prepare()<br/>image_cls"]
        PREP_QA["data_prepare()<br/>image_qa"]
        PREP_ACT["data_prepare()<br/>activitynetqa"]
        PREP_DID["data_prepare()<br/>didemo"]
        HOOK["@add_metainfo_hook<br/>decorator"]
    end
    
    subgraph "Output Format"
        DS["HuggingFace Dataset<br/>query_input, cand_input, dataset_infos"]
        CORPUS["Corpus<br/>(Optional)"]
    end
    
    REG --> IMG_CLS
    REG --> IMG_QA
    REG --> ACT_QA
    REG --> DIDEMO
    REG --> CUSTOM
    
    AUTO --> LOOKUP
    LOOKUP --> IMG_CLS
    LOOKUP --> IMG_QA
    LOOKUP --> ACT_QA
    
    IMG_CLS --> PREP_CLS
    IMG_QA --> PREP_QA
    ACT_QA --> PREP_ACT
    DIDEMO --> PREP_DID
    
    HOOK --> PREP_CLS
    HOOK --> PREP_QA
    HOOK --> PREP_ACT
    HOOK --> PREP_DID
    
    PREP_CLS --> DS
    PREP_QA --> DS
    PREP_ACT --> DS
    PREP_DID --> DS
    
    DS --> CORPUS
```

**Sources:** [src/evaluation/mmeb_v2/data/datasets/base_eval_dataset.py:1-100](), [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:44-73](), [src/evaluation/mmeb_v2/data/datasets/image_qa_dataset.py:42-70]()

### Registration Mechanism

Each dataset loader is registered using a decorator pattern:

```python
@AutoEvalPairDataset.register(DATASET_PARSER_NAME)
def load_<dataset>_dataset(model_args, data_args, *args, **kwargs):
    # Load dataset
    # Apply preprocessing
    # Return dataset and optional corpus
    return dataset, corpus
```

The registration allows the evaluation framework to dynamically select the appropriate loader based on the dataset name specified in configuration YAML files.

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:48-49](), [src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py:90-91]()

## Dataset Loader Structure

### Common Loader Pattern

All dataset loaders follow a consistent structure:

```mermaid
graph TB
    subgraph "Loader Function Flow"
        START["load_<dataset>_dataset()"]
        LOAD["Load from HuggingFace<br/>load_hf_dataset()"]
        SAMPLE["Sample Dataset<br/>sample_dataset()"]
        MAP["dataset.map(data_prepare)"]
        SELECT["select_columns()"]
        RETURN["Return (dataset, corpus)"]
    end
    
    subgraph "data_prepare Function"
        HOOK_START["@add_metainfo_hook"]
        BATCH["Process batch_dict"]
        QUERY["Build query_inputs[]"]
        CAND["Build cand_inputs[]"]
        INFO["Build dataset_infos[]"]
        DICT["Return dict with 3 keys"]
    end
    
    subgraph "Input Processing"
        TEXT["Text Processing"]
        IMAGE["Image Path Resolution"]
        VIDEO["Video Frame Extraction"]
        INST["Instruction Formatting"]
    end
    
    START --> LOAD
    LOAD --> SAMPLE
    SAMPLE --> MAP
    MAP --> HOOK_START
    
    HOOK_START --> BATCH
    BATCH --> TEXT
    BATCH --> IMAGE
    BATCH --> VIDEO
    BATCH --> INST
    
    TEXT --> QUERY
    IMAGE --> QUERY
    VIDEO --> QUERY
    INST --> QUERY
    
    QUERY --> CAND
    CAND --> INFO
    INFO --> DICT
    
    DICT --> SELECT
    SELECT --> RETURN
```

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:48-73](), [src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py:90-112]()

### Loader Function Signature

Each loader function accepts standardized arguments:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_args` | `ModelArguments` | Model configuration (model path, dtype, etc.) |
| `data_args` | `DataArguments` | Data configuration (batch size, num workers, etc.) |
| `**kwargs` | `dict` | Dataset-specific parameters (image_root, video_root, num_frames, etc.) |

**Return Value:** A tuple `(dataset, corpus)` where:
- `dataset`: HuggingFace Dataset with columns `query_input`, `cand_input`, `dataset_infos`
- `corpus`: Optional corpus for retrieval tasks (usually `None` for classification/QA)

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_qa_dataset.py:46-70](), [src/evaluation/mmeb_v2/data/datasets/didemo_dataset.py:55-72]()

## Data Preparation Functions

### The add_metainfo_hook Decorator

The `@add_metainfo_hook` decorator wraps data preparation functions to add metadata fields to the output:

```mermaid
graph LR
    subgraph "Without Hook"
        INPUT1["batch_dict"]
        PREP1["data_prepare()"]
        OUTPUT1["query_input<br/>cand_input<br/>dataset_infos"]
    end
    
    subgraph "With @add_metainfo_hook"
        INPUT2["batch_dict"]
        PREP2["data_prepare()"]
        HOOK["add_metainfo_hook<br/>decorator"]
        OUTPUT2["query_input<br/>cand_input<br/>dataset_infos<br/>+ metadata fields"]
    end
    
    INPUT1 --> PREP1 --> OUTPUT1
    INPUT2 --> PREP2 --> HOOK --> OUTPUT2
```

**Sources:** [src/evaluation/mmeb_v2/data/datasets/base_eval_dataset.py:1-50](), [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:8-9]()

### data_prepare Function Structure

The `data_prepare` function transforms raw dataset batches into the format required by the evaluation framework:

```python
@add_metainfo_hook
def data_prepare(batch_dict, *args, **kwargs):
    # Extract configuration from kwargs
    image_root = kwargs['image_root']
    
    query_inputs, cand_inputs, dataset_infos = [], [], []
    
    # Process each example in the batch
    for example in batch:
        # Build query input (multimodal object)
        query_inputs.append({
            "text": text,
            "image": image_path,
            "instruction": instruction,
        })
        
        # Build candidate inputs (list of multimodal objects)
        cand_inputs.append([{"text": candidate} for candidate in candidates])
        
        # Build dataset metadata
        dataset_infos.append({
            "cand_names": candidates,
            "label_name": label,
        })
    
    return {
        "query_input": query_inputs,
        "cand_input": cand_inputs,
        "dataset_infos": dataset_infos,
    }
```

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:8-41](), [src/evaluation/mmeb_v2/data/datasets/image_qa_dataset.py:7-39]()

### Output Format Specification

Each `data_prepare` function returns a dictionary with three required keys:

| Key | Type | Description |
|-----|------|-------------|
| `query_input` | `List[Dict]` | List of multimodal objects for queries. Each dict has keys: `text`, `image`, `video`, `instruction` |
| `cand_input` | `List[List[Dict]]` | List of candidate lists. Each candidate list contains multimodal objects for candidates |
| `dataset_infos` | `List[Dict]` | List of metadata dicts containing `cand_names`, `label_name`, and task-specific fields |

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:37-41](), [src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py:80-84]()

## Dataset Loaders by Modality

### Image Dataset Loaders

Image dataset loaders handle tasks involving single images with text queries:

```mermaid
graph TB
    subgraph "Image Classification Loader"
        IMG_CLS_REG["@AutoEvalPairDataset.register('image_cls')"]
        IMG_CLS_LOAD["load_image_cls_dataset()"]
        IMG_CLS_PREP["data_prepare()"]
        IMG_CLS_DATA["HF Dataset: ziyjiang/MMEB_Test_Instruct"]
    end
    
    subgraph "Image QA Loader"
        IMG_QA_REG["@AutoEvalPairDataset.register('image_qa')"]
        IMG_QA_LOAD["load_image_qa_dataset()"]
        IMG_QA_PREP["data_prepare()"]
        IMG_QA_DATA["HF Dataset: ziyjiang/MMEB_Test_Instruct"]
    end
    
    subgraph "Input Structure"
        QRY["query_input<br/>text: question<br/>image: image_path<br/>instruction: task_prompt"]
        CAND["cand_input<br/>List of text candidates"]
        INFO["dataset_infos<br/>cand_names, label_name"]
    end
    
    IMG_CLS_REG --> IMG_CLS_LOAD
    IMG_CLS_LOAD --> IMG_CLS_DATA
    IMG_CLS_DATA --> IMG_CLS_PREP
    
    IMG_QA_REG --> IMG_QA_LOAD
    IMG_QA_LOAD --> IMG_QA_DATA
    IMG_QA_DATA --> IMG_QA_PREP
    
    IMG_CLS_PREP --> QRY
    IMG_QA_PREP --> QRY
    QRY --> CAND
    CAND --> INFO
```

**Image Classification Loader:**
- **File:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:1-73]()
- **Registry Name:** `"image_cls"`
- **Data Source:** `ziyjiang/MMEB_Test_Instruct`
- **Task:** Match images to category labels
- **Query:** Image + optional text
- **Candidates:** Text labels (class names)

**Image QA Loader:**
- **File:** [src/evaluation/mmeb_v2/data/datasets/image_qa_dataset.py:1-70]()
- **Registry Name:** `"image_qa"`
- **Data Source:** `ziyjiang/MMEB_Test_Instruct`
- **Task:** Answer questions about images
- **Query:** Image + question text
- **Candidates:** Text answer options

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:44-73](), [src/evaluation/mmeb_v2/data/datasets/image_qa_dataset.py:42-70]()

### Video Dataset Loaders

Video dataset loaders handle tasks involving video sequences:

```mermaid
graph TB
    subgraph "ActivityNet-QA Loader"
        ACT_REG["@AutoEvalPairDataset.register('activitynetqa')"]
        ACT_LOAD["load_activitynetqa_dataset()"]
        ACT_PREP["data_prepare()"]
        ACT_FRAMES["Video Frame Extraction<br/>cv2.VideoCapture<br/>save_frames()"]
        ACT_PROCESS["process_video_frames()"]
    end
    
    subgraph "DiDeMo Loader"
        DID_REG["@AutoEvalPairDataset.register('didemo')"]
        DID_LOAD["load_didemo_dataset()"]
        DID_PREP["data_prepare()"]
        DID_FRAMES["Video Frame Extraction<br/>save_frames()"]
        DID_PROCESS["process_video_frames()"]
    end
    
    subgraph "Frame Processing"
        VIDEO_PATH["video_path"]
        FRAME_DIR["frame_dir"]
        EXTRACT["Extract frames to disk"]
        SAMPLE["Sample num_frames"]
        PATHS["Frame paths list"]
    end
    
    ACT_REG --> ACT_LOAD
    ACT_LOAD --> ACT_PREP
    ACT_PREP --> ACT_FRAMES
    ACT_FRAMES --> ACT_PROCESS
    
    DID_REG --> DID_LOAD
    DID_LOAD --> DID_PREP
    DID_PREP --> DID_FRAMES
    DID_FRAMES --> DID_PROCESS
    
    VIDEO_PATH --> FRAME_DIR
    FRAME_DIR --> EXTRACT
    EXTRACT --> SAMPLE
    SAMPLE --> PATHS
```

**ActivityNet-QA Loader:**
- **File:** [src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py:1-112]()
- **Registry Name:** `"activitynetqa"`
- **Task:** Binary yes/no video QA
- **Query:** Video frames + question
- **Candidates:** `["yes", "no"]`
- **Frame Extraction:** Uses `cv2.VideoCapture` to extract and cache frames [activitynetqa_dataset.py:40-55]()

**DiDeMo Loader:**
- **File:** [src/evaluation/mmeb_v2/data/datasets/didemo_dataset.py:1-72]()
- **Registry Name:** `"didemo"`
- **Task:** Video-text retrieval
- **Query:** Text caption
- **Candidates:** Video frames
- **Frame Extraction:** Uses `save_frames()` utility [didemo_dataset.py:32]()

**Sources:** [src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py:90-112](), [src/evaluation/mmeb_v2/data/datasets/didemo_dataset.py:55-72]()

### Video Frame Processing Pipeline

Video loaders implement a two-step frame processing pipeline:

```mermaid
graph LR
    subgraph "Step 1: Frame Extraction"
        VID["Video File<br/>.mp4"]
        CHECK["Check frame_dir"]
        EXISTS{"Frames<br/>exist?"}
        EXTRACT["cv2.VideoCapture<br/>Extract frames"]
        SAVE["Save to frame_dir<br/>{0000..N}.jpeg"]
    end
    
    subgraph "Step 2: Frame Sampling"
        LOAD["load_frames(frame_dir)"]
        PROCESS["process_video_frames()"]
        SAMPLE["Sample num_frames"]
        PATHS["List of frame paths"]
    end
    
    VID --> CHECK
    CHECK --> EXISTS
    EXISTS -->|No| EXTRACT
    EXTRACT --> SAVE
    EXISTS -->|Yes| LOAD
    SAVE --> LOAD
    LOAD --> PROCESS
    PROCESS --> SAMPLE
    SAMPLE --> PATHS
```

**Frame Extraction Parameters:**

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `max_frames_saved` | Maximum frames to extract from video | 100-1000 |
| `num_frames` | Number of frames to sample for input | 8-64 |
| `video_root` | Directory containing video files | Dataset-specific |
| `frame_root` | Directory to cache extracted frames | Dataset-specific |

**Sources:** [src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py:40-55](), [src/evaluation/mmeb_v2/data/datasets/didemo_dataset.py:31-33]()

## Dataset Loader Configuration

### Configuration Parameters

Dataset loaders receive configuration through the `**kwargs` parameter. Common parameters include:

| Parameter | Type | Used By | Description |
|-----------|------|---------|-------------|
| `dataset_name` | `str` | All loaders | Name of the dataset to load |
| `image_root` | `str` | Image loaders | Root directory for image files |
| `video_root` | `str` | Video loaders | Root directory for video files |
| `frame_root` | `str` | Video loaders | Directory for cached frames |
| `num_frames` | `int` | Video loaders | Number of frames to sample per video |
| `max_frames_saved` | `int` | Video loaders | Maximum frames to extract from video |
| `num_sample_per_subset` | `int` | All loaders | Limit number of examples (for testing) |

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:9-10](), [src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py:15-19](), [src/evaluation/mmeb_v2/data/datasets/didemo_dataset.py:15-18]()

### Dataset Sampling

All loaders support sampling for quick testing or debugging:

```python
num_sample_per_subset = kwargs.get("num_sample_per_subset", sys.maxsize)
if num_sample_per_subset < dataset.num_rows:
    dataset = dataset.select(range(num_sample_per_subset))
```

This allows running evaluations on a subset of data during development.

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:53-58](), [src/evaluation/mmeb_v2/data/datasets/image_qa_dataset.py:50-56]()

## Instruction Formatting

Dataset loaders handle task-specific instruction formatting:

### Instruction Types

```mermaid
graph TB
    subgraph "Classification Instructions"
        CLS_INST["Clean and format instruction<br/>Remove legacy tokens"]
        CLS_QRY["Add to query_input"]
    end
    
    subgraph "QA Instructions"
        QA_INST["Task-specific prompt<br/>e.g., 'select most accurate answer'"]
        QA_FORMAT["Format question with options"]
        QA_QRY["Add to query_input"]
    end
    
    subgraph "Retrieval Instructions"
        RET_QRY_INST["Query instruction<br/>e.g., 'Find a video that...'"]
        RET_TGT_INST["Target instruction<br/>(optional)"]
    end
    
    CLS_INST --> CLS_QRY
    QA_INST --> QA_FORMAT
    QA_FORMAT --> QA_QRY
    RET_QRY_INST --> RET_TGT_INST
```

**Image Classification Example:**
```python
instruction = qry_inst.replace("<|image_1|>", "").strip()
query_inputs.append({
    "text": qry_text,
    "image": qry_img_path,
    "instruction": instruction,
})
```

**Video QA Example:**
```python
TASK_PROMPT = "Given a video and a question, select the most accurate answer from the provided candidates. Return only the exact text of your chosen answer."
query_text = query + '? (A) yes; (B) no.'
query_inputs.append({
    "text": query_text,
    "video": qry_frame_paths,
    "instruction": TASK_PROMPT,
})
```

**Retrieval Example:**
```python
TASK_INST_QRY = "Find a video that includes the following described scenes."
query_inputs.append({
    "text": caption,
    "instruction": TASK_INST_QRY,
})
```

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:21](), [src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py:10-11](), [src/evaluation/mmeb_v2/data/datasets/didemo_dataset.py:9]()

## Available Dataset Loaders

The following table summarizes all dataset loaders in the MMEB-V2 framework:

| Loader Name | Modality | Task Type | File | Registry Name |
|-------------|----------|-----------|------|---------------|
| Image Classification | Image | Classification | [image_cls_dataset.py]() | `"image_cls"` |
| Image QA | Image | Question Answering | [image_qa_dataset.py]() | `"image_qa"` |
| Image-to-Text | Image | Retrieval | (not shown) | `"image_i2t"` |
| Text-to-Image | Image | Retrieval | (not shown) | `"image_t2i"` |
| Image-to-Image | Image | Retrieval | (not shown) | `"image_i2i_vg"` |
| ActivityNet-QA | Video | Question Answering | [activitynetqa_dataset.py]() | `"activitynetqa"` |
| DiDeMo | Video | Retrieval | [didemo_dataset.py]() | `"didemo"` |
| EgoSchema | Video | Classification | (not shown) | `"egoschema"` |
| Moment Retrieval | Video | Retrieval | (not shown) | `"moment_retrieval"` |
| Visual Documents | Document | Retrieval | (not shown) | Various |

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:44-48](), [src/evaluation/mmeb_v2/data/datasets/image_qa_dataset.py:42-45](), [src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py:87-90](), [src/evaluation/mmeb_v2/data/datasets/didemo_dataset.py:52-55]()

## Adding Custom Dataset Loaders

### Implementation Steps

To add a new dataset loader:

```mermaid
graph TB
    START["1. Create new dataset file"]
    IMPORT["2. Import base classes<br/>from .base_eval_dataset"]
    DEFINE_CONST["3. Define constants<br/>TASK_PROMPT, OPTIONS, etc."]
    PREP["4. Implement data_prepare()<br/>with @add_metainfo_hook"]
    NAME["5. Define DATASET_PARSER_NAME"]
    REGISTER["6. Implement loader function<br/>with @AutoEvalPairDataset.register()"]
    TEST["7. Test with small sample"]
    YAML["8. Add to dataset config YAML"]
    
    START --> IMPORT
    IMPORT --> DEFINE_CONST
    DEFINE_CONST --> PREP
    PREP --> NAME
    NAME --> REGISTER
    REGISTER --> TEST
    TEST --> YAML
```

### Template Structure

```python
# 1. Imports
from .base_eval_dataset import AutoEvalPairDataset, add_metainfo_hook
from ...constant import EVAL_DATASET_HF_PATH
from ...utils.dataset_utils import load_hf_dataset, sample_dataset

# 2. Constants
TASK_PROMPT = "Your task instruction here"
DATASET_PARSER_NAME = "your_dataset_name"

# 3. Data preparation function
@add_metainfo_hook
def data_prepare(batch_dict, *args, **kwargs):
    # Extract configuration
    config_param = kwargs['config_param']
    
    query_inputs, cand_inputs, dataset_infos = [], [], []
    
    # Process batch
    for item in batch_dict['items']:
        # Build query input
        query_inputs.append({
            "text": item['text'],
            "image": item['image'],  # optional
            "instruction": TASK_PROMPT,
        })
        
        # Build candidates
        cand_inputs.append([{"text": cand} for cand in item['candidates']])
        
        # Build metadata
        dataset_infos.append({
            "cand_names": item['candidates'],
            "label_name": item['label'],
        })
    
    return {
        "query_input": query_inputs,
        "cand_input": cand_inputs,
        "dataset_infos": dataset_infos,
    }

# 4. Loader function
@AutoEvalPairDataset.register(DATASET_PARSER_NAME)
def load_your_dataset(model_args, data_args, *args, **kwargs):
    # Load dataset
    dataset = load_hf_dataset(EVAL_DATASET_HF_PATH[kwargs['dataset_name']])
    dataset = sample_dataset(dataset, **kwargs)
    
    # Apply preprocessing
    dataset = dataset.map(
        lambda x: data_prepare(x, **kwargs),
        batched=True,
        batch_size=256,
        num_proc=1,
        drop_last_batch=False,
        load_from_cache_file=False,
        keep_in_memory=True,
    )
    
    # Select required columns
    dataset = dataset.select_columns(["query_input", "cand_input", "dataset_infos"])
    
    return dataset, None
```

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:1-73](), [src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py:1-112]()

### Required Components

Each custom loader must implement:

| Component | Description | Required |
|-----------|-------------|----------|
| `DATASET_PARSER_NAME` | Unique string identifier for registry | Yes |
| `data_prepare()` | Function to transform raw data to evaluation format | Yes |
| `@add_metainfo_hook` | Decorator on data_prepare | Yes |
| `load_<dataset>_dataset()` | Main loader function | Yes |
| `@AutoEvalPairDataset.register()` | Decorator to register loader | Yes |
| Task constants | Prompts, options, etc. | Recommended |

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:44-73](), [src/evaluation/mmeb_v2/data/datasets/didemo_dataset.py:52-72]()

## Integration with Evaluation Pipeline

### Data Flow from Loader to Model

```mermaid
graph LR
    subgraph "Dataset Loader"
        LOAD["load_dataset()"]
        MAP["dataset.map(data_prepare)"]
        OUTPUT["query_input<br/>cand_input<br/>dataset_infos"]
    end
    
    subgraph "Evaluation Framework"
        COLLATOR["MultimodalEvalDataCollator"]
        BATCH["Batched tensors"]
    end
    
    subgraph "Model Processing"
        WRAPPER["MMEBEmbeddingModel"]
        ENCODE["encode_input()"]
        EMBEDDINGS["Query/Candidate<br/>embeddings"]
    end
    
    subgraph "Metrics"
        SIM["compute_similarity()"]
        SCORE["Ranking scores"]
        METRICS["NDCG, MAP, MRR, etc."]
    end
    
    LOAD --> MAP
    MAP --> OUTPUT
    OUTPUT --> COLLATOR
    COLLATOR --> BATCH
    BATCH --> WRAPPER
    WRAPPER --> ENCODE
    ENCODE --> EMBEDDINGS
    EMBEDDINGS --> SIM
    SIM --> SCORE
    SCORE --> METRICS
```

The dataset loaders produce standardized output that flows through the evaluation pipeline:

1. **Loader Output:** `query_input`, `cand_input`, `dataset_infos` columns
2. **Collation:** `MultimodalEvalDataCollator` batches multimodal objects
3. **Encoding:** `MMEBEmbeddingModel.encode_input()` generates embeddings
4. **Similarity:** Cosine similarity computed between queries and candidates
5. **Metrics:** Standard IR metrics calculated from similarity scores

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:37-41](), [src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py:80-84]()

---

