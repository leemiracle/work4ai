<!-- source: DeepWiki mcp.deepwiki.com · repo StarTrail-org/PixelRAG · page 6 Model Training · fetched 2026-11-13 -->

# 6. Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demos/quickstart.ipynb](demos/quickstart.ipynb)
- [train/README.md](train/README.md)
- [train/docs/natural_filtered_v2.md](train/docs/natural_filtered_v2.md)
- [train/docs/synthetic_data_pipeline.md](train/docs/synthetic_data_pipeline.md)

</details>



This section provides a high-level overview of the LoRA fine-tuning sub-project for the `Qwen3-VL-Embedding-2B` model. The goal is to adapt this vision-language model for effective visual document retrieval within the PixelRAG system, specifically reaching a peak QA score of approximately 0.785 on the `miniv8` test set [train/README.md:7-10]().

The `train` component of PixelRAG is managed as a separate `uv` project with its own pinned environment, including specific versions of PyTorch (`2.9.1+cu129`), `transformers` (`4.57.1`), and cuDNN (`9.20.0.48`) [train/README.md:100-106](). This isolation ensures numerical stability and prevents dependency conflicts with the core rendering or serving pipelines.

For detailed information on the synthetic data generation process, refer to the [Synthetic Training Data Pipeline](#6.1) page. For specifics on the fine-tuning recipes and environment setup, see the [SFT Training Recipes](#6.2) page.

## Training Workflow Overview

The fine-tuning process transitions from raw Wikipedia screenshots to a specialized embedding space where visual features (like tables and charts) are mapped to natural language queries.

### Visual to Code Entity Mapping
The following diagram illustrates how the conceptual training stages map to specific scripts and data entities within the `train/` directory.

```mermaid
graph LR
    subgraph "Natural Language & Visual Space"
        "User Queries"
        "Wikipedia Tiles"
    end

    subgraph "Code Entity Space (train/)"
        "Wikipedia Tiles" --> "generate_query_pairs.py"
        "generate_query_pairs.py" --> "raw_query_pairs.jsonl"
        "raw_query_pairs.jsonl" --> "filter_self_contained.py"
        "filter_self_contained.py" --> "mine_hard_negatives.py"
        "mine_hard_negatives.py" --> "screenshot-training-natural-filtered-v2"
        "screenshot-training-natural-filtered-v2" --> "LlamaFactory SFT"
    end

    subgraph "Model Space"
        "LlamaFactory SFT" --> "PeftModel"
        "PeftModel" --> "adapter_model.safetensors"
    end
```
Sources: [train/docs/synthetic_data_pipeline.md:14-67](), [train/README.md:34-45]()

## Synthetic Training Data Pipeline

The synthetic data generation pipeline is the engine for creating the `screenshot-training-natural-filtered-v2` dataset. This pipeline produces approximately 115,593 high-quality query-screenshot-chunk pairs with a join success rate of 100% [train/docs/natural_filtered_v2.md:81-97]().

The pipeline consists of two primary tracks:
1. **Visual Query Pipeline**: Uses Gemini (e.g., `gemini-2.0-flash-001`) to read screenshot chunks and generate Q/A pairs, followed by rigorous filtering for naturalness and style fit using scripts like `clean_queries_simpleqa_style.py` [train/docs/synthetic_data_pipeline.md:16-46](), [train/docs/natural_filtered_v2.md:68-73]().
2. **Text Warmup Pipeline**: Generates text-only Q/A pairs from `text_baseline.db` to provide a baseline alignment before visual training begins [train/docs/synthetic_data_pipeline.md:48-66]().

For a detailed breakdown of the filtering logic and Hugging Face upload procedures, see [Synthetic Training Data Pipeline](#6.1).

Sources: [train/docs/synthetic_data_pipeline.md:1-67](), [train/docs/natural_filtered_v2.md:1-114]()

## SFT Training Recipes

The Supervised Fine-Tuning (SFT) recipes utilize the LlamaFactory framework to apply LoRA (Low-Rank Adaptation) to the `Qwen3-VL-Embedding-2B` base model [train/README.md:7-10]().

### SFT Execution Flow
This diagram shows the relationship between the training configuration and the resulting model artifacts.

```mermaid
graph TD
    "train_hn.jsonl" --> "prepare_sft_data.py"
    "prepare_sft_data.py" --> "LlamaFactory"
    "YAML Recipes" --> "LlamaFactory"
    "LlamaFactory" --> "ckpt200/adapter_config.json"
    "LlamaFactory" --> "ckpt200/adapter_model.safetensors"
    "ckpt200/adapter_model.safetensors" --> "PeftModel.from_pretrained()"
```
Sources: [train/README.md:18-45](), [train/docs/synthetic_data_pipeline.md:1-10]()

The training configuration focuses on **ViT LoRA + text warmup + hard negatives** [train/README.md:8-9](). The best overall checkpoint released is `lora_vit/ckpt200`, which is a standard PEFT adapter of approximately 102 MB [train/README.md:24-27]().

For an in-depth explanation of the YAML recipe variants (2x/3x/5x/9x) and environment pins, please visit [SFT Training Recipes](#6.2). For model evaluation helpers (`eval_baseline.py`, `eval_multiimage.py`) and vLLM configs, see [Training Evaluation Scripts](#6.3).

Sources: [train/README.md:7-45](), [train/docs/synthetic_data_pipeline.md:1-10]()

---

