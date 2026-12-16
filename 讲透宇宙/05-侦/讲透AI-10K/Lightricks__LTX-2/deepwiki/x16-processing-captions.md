<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · extra page Processing Captions · fetched 2026-11-19 -->

# Processing Captions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/scripts/process_captions.py](packages/ltx-trainer/scripts/process_captions.py)

</details>



## Purpose and Scope

This page documents the caption preprocessing pipeline implemented in `process_captions.py` [packages/ltx-trainer/scripts/process_captions.py:1-12](). This script processes text captions from metadata files and generates precomputed text embeddings using the Gemma text encoder. These embeddings are saved to disk as `.pt` files and consumed during training to avoid expensive recomputation of text encodings during every epoch.

For video encoding and latent computation, see **5.2.2 Processing Videos and Audio**. For complete audio-video dataset orchestration, see **5.2.3 Complete Dataset Processing**. Additionally, for automated caption generation using multimodal models like Qwen-Omni or Gemini, see the `ltx_trainer.captioning` module [packages/ltx-trainer/src/ltx_trainer/captioning.py:1-20]().

**Sources:** [packages/ltx-trainer/scripts/process_captions.py:1-12](), [packages/ltx-trainer/src/ltx_trainer/captioning.py:1-20]()

## Processing Workflow

The caption processing pipeline transforms raw text captions into precomputed embeddings through the following stages:

### Caption Processing Data Flow
```mermaid
graph TB
    Input["Metadata File<br/>(CSV/JSON/JSONL)"]
    
    subgraph "CaptionsDataset [packages/ltx-trainer/scripts/process_captions.py]"
        LoadData["_load_caption_data()<br/>Parse metadata file"]
        CleanLLM["_clean_llm_prefixes()<br/>Remove LLM phrases<br/>(optional)"]
        AddTrigger["Prepend lora_trigger<br/>(optional)"]
        BuildIndex["Build output_paths<br/>and prompts lists"]
    end
    
    subgraph "Text Encoding [ltx_core.text_encoders.gemma]"
        LoadGemma["load_text_encoder()<br/>Load GemmaTextEncoder<br/>(bfloat16 or 8-bit)"]
        CreateDL["DataLoader<br/>batch_size=1"]
        PreprocessText["text_encoder._preprocess_text()<br/>Tokenize & encode"]
        MoveToCPU["Move to CPU<br/>.cpu().contiguous()"]
    end
    
    subgraph "Output Storage"
        CreateDirs["Create output directories<br/>Maintain folder structure"]
        SavePT["torch.save()<br/>prompt_embeds.pt<br/>prompt_attention_mask.pt"]
    end
    
    Input --> LoadData
    LoadData --> CleanLLM
    CleanLLM --> BuildIndex
    BuildIndex --> AddTrigger
    
    AddTrigger --> CreateDL
    LoadGemma --> PreprocessText
    CreateDL --> PreprocessText
    PreprocessText --> MoveToCPU
    MoveToCPU --> CreateDirs
    CreateDirs --> SavePT
```

**Workflow Steps:**

1. **Load metadata**: Parse CSV/JSON/JSONL file containing captions and media paths [packages/ltx-trainer/scripts/process_captions.py:146-155]().
2. **Clean prefixes**: Optionally remove common LLM-generated phrases like "This video shows" [packages/ltx-trainer/scripts/process_captions.py:213-220]().
3. **Add trigger**: Optionally prepend LoRA trigger word for activation during inference [packages/ltx-trainer/scripts/process_captions.py:139-144]().
4. **Encode text**: Load `GemmaTextEncoder` and process captions through `_preprocess_text()` [packages/ltx-trainer/scripts/process_captions.py:308-316]().
5. **Save embeddings**: Store tensors to disk maintaining the original folder structure [packages/ltx-trainer/scripts/process_captions.py:317-334]().

**Sources:** [packages/ltx-trainer/scripts/process_captions.py:137-334](), [packages/ltx-trainer/src/ltx_trainer/model_loader.py:39-40]()

## CaptionsDataset Class

The `CaptionsDataset` class implements a PyTorch `Dataset` for caption-only preprocessing workflows [packages/ltx-trainer/scripts/process_captions.py:89-97](). It is responsible for mapping media paths to relative `.pt` output paths to ensure alignment with video/audio latents during training [packages/ltx-trainer/scripts/process_captions.py:157-166]().

### CaptionsDataset Architecture
```mermaid
classDiagram
    class CaptionsDataset {
        +Path dataset_file
        +str caption_column
        +str lora_trigger
        +list output_paths
        +list prompts
        +__len__()
        +__getitem__(index)
        -_load_caption_data()
        -_embedding_output_path(media_path)
        -_clean_llm_prefixes()
    }
    
    class CSVLoader {
        -_load_caption_data_from_csv()
    }
    
    class JSONLoader {
        -_load_caption_data_from_json()
        -_load_caption_data_from_jsonl()
    }

    CaptionsDataset ..> CSVLoader : uses
    CaptionsDataset ..> JSONLoader : uses
```

### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dataset_file` | `str \| Path` | Required | Path to metadata file (CSV/JSON/JSONL) [packages/ltx-trainer/scripts/process_captions.py:118]() |
| `caption_column` | `str` | Required | Column/key name containing caption text [packages/ltx-trainer/scripts/process_captions.py:119]() |
| `media_column` | `str` | `"media_path"` | Column/key name containing media file paths [packages/ltx-trainer/scripts/process_captions.py:120]() |
| `lora_trigger` | `str \| None` | `None` | Trigger word to prepend to captions [packages/ltx-trainer/scripts/process_captions.py:121]() |
| `remove_llm_prefixes` | `bool` | `False` | Whether to strip LLM-generated prefixes [packages/ltx-trainer/scripts/process_captions.py:131]() |

**Sources:** [packages/ltx-trainer/scripts/process_captions.py:89-133]()

## Text Preprocessing

### LLM Prefix Removal
When `remove_llm_prefixes=True`, the dataset strips common LLM-generated prefixes to focus the model on descriptive content [packages/ltx-trainer/scripts/process_captions.py:213-220]().

**Common Prefixes Removed:**
The script defines `COMMON_LLM_START_PHRASES` [packages/ltx-trainer/scripts/process_captions.py:69-80]() which includes phrases like "In the video,", "Caption:", and combinations of beginning phrases (e.g., "This video") and continuation words (e.g., "shows") [packages/ltx-trainer/scripts/process_captions.py:47-67]().

### LoRA Trigger Addition
If `lora_trigger` is provided, it is prepended to the prompt in `__getitem__` [packages/ltx-trainer/scripts/process_captions.py:139-144]():
```python
prompt = self.lora_trigger + self.prompts[index]
```

**Sources:** [packages/ltx-trainer/scripts/process_captions.py:47-80,139-144,213-220]()

## Text Encoding Pipeline

### 8-bit Gemma Loading
To reduce GPU memory usage during preprocessing, the script supports loading the Gemma text encoder in 8-bit precision using `bitsandbytes`. This is orchestrated via `load_text_encoder` [packages/ltx-trainer/scripts/process_captions.py:39]().

The loading logic handles device placement based on the execution state to avoid collisions in multi-GPU environments. Memory management is further supported by utilities in `gpu_utils.py`, which provide functions like `free_gpu_memory()` to clear the CUDA cache during intensive processing [packages/ltx-trainer/src/ltx_trainer/gpu_utils.py:15-27]().

### Embedding Generation
The script calls `text_encoder._preprocess_text()` to obtain raw embeddings before any connector application [packages/ltx-trainer/scripts/process_captions.py:308-316](). Note that the Gemma tokenizer does not support batched tokenization, so `batch_size` is forced to 1 [packages/ltx-trainer/scripts/process_captions.py:279-285]().

| Tensor | Description |
|--------|-------------|
| `prompt_embeds` | Raw features from Gemma hidden states [packages/ltx-trainer/scripts/process_captions.py:312]() |
| `prompt_attention_mask` | Mask for variable sequence lengths [packages/ltx-trainer/scripts/process_captions.py:312]() |

**Sources:** [packages/ltx-trainer/scripts/process_captions.py:268-316](), [packages/ltx-trainer/src/ltx_trainer/gpu_utils.py:15-27](), [packages/ltx-trainer/src/ltx_trainer/model_loader.py:39-40]()

## Output Format

### Directory Structure
The script maintains the original relative folder structure of the media files inside the specified `output-dir` [packages/ltx-trainer/scripts/process_captions.py:317-321](). This ensures that the training data loader can easily find corresponding video and text latents.

### Saved Tensors
Embeddings are saved as a dictionary in a `.pt` file [packages/ltx-trainer/scripts/process_captions.py:323-329]():
```python
embedding_data = {
    "prompt_embeds": prompt_embeds[0].cpu().contiguous(),
    "prompt_attention_mask": prompt_attention_mask[0].cpu().contiguous(),
}
torch.save(embedding_data, output_file)
```

**Sources:** [packages/ltx-trainer/scripts/process_captions.py:317-334]()

## Automated Captioning (Optional)

Before processing captions with `process_captions.py`, users may need to generate them. The `ltx_trainer.captioning` module provides automated captioning for audio-visual media [packages/ltx-trainer/src/ltx_trainer/captioning.py:1-7]().

### MediaCaptioningModel Interface
```mermaid
classDiagram
    class MediaCaptioningModel {
        <<abstract>>
        +str instruction
        +caption(path, **kwargs)* str
        #_resolve_instruction(path) str
        #_is_image_file(path) bool
        #_is_video_file(path) bool
    }
    class QwenOmniCaptioner {
        +caption(path, **kwargs) str
    }
    class GeminiFlashCaptioner {
        +caption(path, **kwargs) str
    }
    MediaCaptioningModel <|-- QwenOmniCaptioner
    MediaCaptioningModel <|-- GeminiFlashCaptioner
```

The system supports two primary backends:
1. **Qwen-Omni**: Runs via a local vLLM server [packages/ltx-trainer/src/ltx_trainer/captioning.py:148-150]().
2. **Gemini Flash**: Uses the Google Cloud cloud API [packages/ltx-trainer/src/ltx_trainer/captioning.py:110]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/captioning.py:1-150]()

## Command-Line Interface

The script uses `typer` to expose a CLI [packages/ltx-trainer/scripts/process_captions.py:82-86]().

### Key Arguments
- `dataset_file`: Path to the metadata file (CSV, JSON, or JSONL) [packages/ltx-trainer/scripts/process_captions.py:338]().
- `--output-dir`: Where to save the generated `.pt` files [packages/ltx-trainer/scripts/process_captions.py:341]().
- `--model-path`: Path to the LTX-2 transformer checkpoint [packages/ltx-trainer/scripts/process_captions.py:345]().
- `--text-encoder-path`: Path to the Gemma model folder [packages/ltx-trainer/scripts/process_captions.py:349]().
- `--load-text-encoder-in-8bit`: Enable 8-bit quantization for the text encoder [packages/ltx-trainer/scripts/process_captions.py:380]().

**Sources:** [packages/ltx-trainer/scripts/process_captions.py:336-383]()

---

