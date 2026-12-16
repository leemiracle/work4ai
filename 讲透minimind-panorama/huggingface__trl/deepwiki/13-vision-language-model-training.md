<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/trl · page 13 Vision-Language Model Training · fetched 2026-11-26 -->

# Vision-Language Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_dpo_trainer.py](tests/test_dpo_trainer.py)
- [tests/test_kto_trainer.py](tests/test_kto_trainer.py)
- [tests/test_reward_trainer.py](tests/test_reward_trainer.py)
- [tests/test_sft_trainer.py](tests/test_sft_trainer.py)
- [tests/test_utils.py](tests/test_utils.py)
- [trl/trainer/dpo_trainer.py](trl/trainer/dpo_trainer.py)
- [trl/trainer/kto_trainer.py](trl/trainer/kto_trainer.py)
- [trl/trainer/reward_trainer.py](trl/trainer/reward_trainer.py)
- [trl/trainer/sft_trainer.py](trl/trainer/sft_trainer.py)
- [trl/trainer/utils.py](trl/trainer/utils.py)

</details>



This page documents the vision-language model (VLM) training infrastructure in TRL, supporting supervised fine-tuning (SFT), direct preference optimization (DPO), and other alignment algorithms for multimodal models. 

## SCOPING: This page has child pages

This is a PARENT page. For deep technical details, please refer to the following child pages:
- **[VLM Data Processing](#13.1)** — Detail `DataCollatorForVisionLanguageModeling` and `DataCollatorForVisionPreference`, on-the-fly image processing, `split_pixel_values_by_grid`, `image_grid_thw` handling, and `skip_prepare_dataset`.
- **[VLM Training Examples](#13.2)** — Cover VLM example directories (`sft_qwen3_vl`, `sft_gemma3_vision`, `sft_ministral3_vl`, `grpo_qwen3_vl`, `grpo_visual_math`, `gspo_visual_math`, `mpo_visual_preferences`, `online_dpo_visual_math`, `sft_visual_chat`).

---

## Overview of the VLM Training Pipeline

Training vision-language models diverges from text-only model training due to the need for on-the-fly image processing and structured multimodal message formatting. Rather than pre-tokenizing large image datasets, TRL handles image loading and tensor conversion dynamically during batch collation.

For detailed data collator implementations, grid partitioning, and tensor reshaping logic, see [VLM Data Processing](#13.1).

```mermaid
flowchart TD
    RawDataset[""Dataset\n(trl/data_utils.py)""] -->|"prepare_multimodal_messages"| StructuredMsgs[""Structured Messages\n(role/content blocks)""]
    StructuredMsgs --> Collator[""DataCollatorForVisionLanguageModeling\n(trl/trainer/sft_trainer.py)""]
    Collator -->|"processor.apply_chat_template"| TokenizedBatch[""Tokenized Batch\n(input_ids, pixel_values, labels)""]
    TokenizedBatch --> Trainer[""SFTTrainer / DPOTrainer\n(Forward Pass)""]
```
Sources: [trl/data_utils.py:32-109](), [trl/trainer/sft_trainer.py:258-473]()

---

## Multimodal Message Preparation

Multimodal inputs require structuring conversation history into interleaved text and image blocks before passing them to Hugging Face processor chat templates. TRL provides utilities in `trl/data_utils.py` to standardize message formatting across different model families.

### `prepare_multimodal_messages`

The `prepare_multimodal_messages` function transforms standard string content fields into typed block structures containing image placeholders and text fragments [trl/data_utils.py:32-109]().

```mermaid
flowchart LR
    InputMessages[""Raw Messages\n(trl/data_utils.py)""] --> Transform[""prepare_multimodal_messages\n(trl/data_utils.py)""]
    Transform --> OutputBlocks[""Typed Content Blocks\n(type:image, type:text)""]
```
Sources: [trl/data_utils.py:32-109]()

---

## Data Collators for Vision Models

TRL provides specialized collators that accept a Hugging Face `ProcessorMixin` instance to process text and images concurrently at batch construction time:
- `DataCollatorForVisionLanguageModeling` in [trl/trainer/sft_trainer.py:258-473]() handles SFT batches for VLMs.
- `DataCollatorForVisionPreference` in [trl/trainer/dpo_trainer.py:37-42]() handles preference pairs containing images for DPO and KTO training.

For complete coverage of grid handling, image tensor splitting, and token-type ID alignment, see [VLM Data Processing](#13.1).

---

## Model Loading and Trainer Integration

Vision-language models use Transformers' `AutoModelForImageTextToText` architecture class instead of standard causal language models [trl/trainer/utils.py:50](). Both `SFTTrainer` and `DPOTrainer` automatically detect VLM mode when the `processing_class` parameter is an instance of `ProcessorMixin` [trl/trainer/sft_trainer.py:645-661]().

### VLM Training Restrictions

Due to architectural constraints in multimodal batching and position ID generation, certain features are restricted when training VLMs:
- **Packing (`packing=True`)**: Not supported for VLMs due to non-homogeneous sequence structures [trl/trainer/sft_trainer.py:682-684]().
- **Padding-Free Mode (`padding_free=True`)**: Not yet implemented for multimodal sequence flattening [trl/trainer/sft_trainer.py:686-688]().
- **Assistant-Only Loss**: Not yet supported for multimodal prompt formatting [trl/trainer/sft_trainer.py:690-692]().
- **Completion-Only Loss**: Supported under prompt-completion dataset formats, but restricted in standard language modeling data configurations [trl/trainer/sft_trainer.py:694-696]().

---

## VLM Training Examples

TRL provides reference scripts and configurations covering major open-source VLM families such as Qwen2.5-VL, Gemma 3, and Ministral-VL across SFT, DPO, and GRPO algorithms.

For a comprehensive catalog of example scripts, directory layouts, and execution commands, see [VLM Training Examples](#13.2).

---

## Component Architecture

The following diagram maps high-level VLM training concepts to their corresponding TRL code entities:

```mermaid
flowchart LR
    subgraph NaturalLanguage["Natural Language Space"]
        Dir1["VLM SFT & DPO Training"]
        Dir2["Multimodal Preprocessing"]
    end

    subgraph CodeSpace["Code Entity Space"]
        Fn1["prepare_multimodal_messages\n(trl/data_utils.py)"]
        Cl1["DataCollatorForVisionLanguageModeling\n(trl/trainer/sft_trainer.py)"]
        Cl2["DataCollatorForVisionPreference\n(trl/trainer/dpo_trainer.py)"]
        Tr1["SFTTrainer\n(trl/trainer/sft_trainer.py)"]
        Tr2["DPOTrainer\n(trl/trainer/dpo_trainer.py)"]
    end

    Dir2 --> Fn1
    Dir1 --> Cl1
    Dir1 --> Cl2
    Cl1 --> Tr1
    Cl2 --> Tr2
```
Sources: [trl/data_utils.py:32-109](), [trl/trainer/sft_trainer.py:258-473](), [trl/trainer/dpo_trainer.py:37-42]()

---

