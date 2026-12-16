<!-- source: DeepWiki mcp.deepwiki.com · repo Robbyant/lingbot-map · page 6 Example Datasets · fetched 2026-11-19 -->

# Example Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/church/000000.png](example/church/000000.png)
- [example/church/000001.png](example/church/000001.png)
- [example/church/000002.png](example/church/000002.png)
- [example/church/000003.png](example/church/000003.png)
- [example/church/000004.png](example/church/000004.png)
- [example/church/000005.png](example/church/000005.png)
- [example/church/000010.png](example/church/000010.png)
- [example/church/000020.png](example/church/000020.png)
- [example/church/000050.png](example/church/000050.png)

</details>



The `example/` directory provides standardized image sequences used to demonstrate the capabilities of LingBot-Map. These datasets represent diverse environments—ranging from architectural landmarks to university campuses—and are used to validate the system's depth estimation, pose tracking, and 3D reconstruction performance.

## Overview of Example Sequences

The repository includes three primary scene categories. Each sequence consists of high-resolution PNG frames with a standardized naming convention (zero-padded 6-digit integers).

| Sequence Name | Path | Frame Count | Description |
| :--- | :--- | :--- | :--- |
| **Church** | `example/church/` | 286 | Close-range architectural sequence of a church exterior. |
| **Oxford** | `example/oxford/` | 320 | Outdoor urban sequence featuring street-level geometry. |
| **University4** | `example/university4/` | 324 | Large-scale campus sequence with complex structures. |

Sources: [example/church/000000.png:1-10](), [example/church/000001.png:1-10](), [example/church/000002.png:1-10](), [example/church/000003.png:1-10](), [example/church/000004.png:1-10](), [example/church/000005.png:1-10](), [example/church/000010.png:1-10](), [example/church/000020.png:1-10](), [example/church/000050.png:1-10]()

## Image Naming and Format

All example datasets follow a strict naming convention required for sequential processing by the `demo.py` script.
*   **Format:** `000XXX.png` (e.g., `000000.png` to `000285.png` for the church sequence).
*   **Resolution:** Frames are typically provided at a resolution compatible with the DINOv2 backbone (multiples of patch size 14).
*   **Loading:** The utility `load_and_preprocess_images` in `lingbot_map/utils/load_fn.py` handles the reading and normalization of these files.

For details on how images are prepared for the model, see [Image Loading and Preprocessing](#4.3).

Sources: [example/church/000000.png:1-10](), [example/church/000001.png:1-10]()

## Data Flow in Demo Execution

The following diagrams illustrate how the example datasets are ingested by the system and mapped to specific code entities during a demo run.

### Dataset Ingestion Diagram
This diagram shows the relationship between the physical files in `example/` and the loading logic.

```mermaid
graph TD
    subgraph "Natural Language Space"
        "Image Sequence"
        "Preprocessed Tensors"
    end

    subgraph "Code Entity Space"
        DIR["example/church/*.png"]
        LOAD["load_and_preprocess_images"]
        MODEL["GCTStream"]
    end

    DIR -->|"Path passed to demo.py"| LOAD
    LOAD -->|"Normalized Tensors"| MODEL
    "Image Sequence" -.-> DIR
    "Preprocessed Tensors" -.-> LOAD
```

### Inference Context Diagram
This diagram bridges the conceptual "Frame Stream" to the internal KV Cache management used when processing example datasets.

```mermaid
graph LR
    subgraph "Natural Language Space"
        "Sequential Frames"
        "Temporal Context"
    end

    subgraph "Code Entity Space"
        FRAME["example/oxford/000XXX.png"]
        KVC["FlashInferKVCacheManager"]
        ATTN["FlashInferAttention"]
    end

    FRAME -->|"inference_streaming"| KVC
    KVC -->|"paged_kv_cache"| ATTN
    "Sequential Frames" -.-> FRAME
    "Temporal Context" -.-> KVC
```

## Usage in Demo Script

To run the LingBot-Map demo on these datasets, point the `--image_dir` argument to the respective folder.

```bash
# Example for the Church sequence
python demo.py --image_dir example/church/ --checkpoint weights/gct_stream.pth
```

For a full reference of CLI arguments available for these datasets, see [Demo Script and CLI Reference](#1.2).

## Detailed Sequence Documentation

The following child pages provide specific details for each dataset, including frame-by-frame characteristics and optimal configuration parameters for inference.

*   **[Church Sequence](#6.1)**: Details the 286-frame architectural sequence, including scene characteristics and specific visualization settings.
*   **[Oxford and University4 Sequences](#6.2)**: Covers the larger 320+ frame outdoor sequences, highlighting the geometric challenges of urban and campus environments.

Sources: [example/church/000000.png:1-10](), [example/church/000010.png:1-10]()

---

