<!-- source: DeepWiki mcp.deepwiki.com · repo axolotl-ai-cloud/axolotl · page 4 Prompt Processing · fetched 2026-11-19 -->

# Prompt Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/axolotl/datasets.py](src/axolotl/datasets.py)
- [src/axolotl/prompt_strategies/alpaca_chat.py](src/axolotl/prompt_strategies/alpaca_chat.py)
- [src/axolotl/prompt_strategies/alpaca_w_system.py](src/axolotl/prompt_strategies/alpaca_w_system.py)
- [src/axolotl/prompt_strategies/context_qa.py](src/axolotl/prompt_strategies/context_qa.py)
- [src/axolotl/prompt_strategies/user_defined.py](src/axolotl/prompt_strategies/user_defined.py)
- [src/axolotl/prompt_tokenizers.py](src/axolotl/prompt_tokenizers.py)
- [src/axolotl/prompters.py](src/axolotl/prompters.py)
- [src/axolotl/utils/data/work_queue.py](src/axolotl/utils/data/work_queue.py)
- [src/axolotl/utils/tokenization.py](src/axolotl/utils/tokenization.py)
- [tests/fixtures/conversation.json](tests/fixtures/conversation.json)
- [tests/fixtures/conversation.tokenized.json](tests/fixtures/conversation.tokenized.json)
- [tests/test_prompt_tokenizers.py](tests/test_prompt_tokenizers.py)
- [tests/test_prompters.py](tests/test_prompters.py)
- [tests/utils/data/test_work_queue.py](tests/utils/data/test_work_queue.py)

</details>



Prompt processing transforms raw dataset examples into tokenized sequences suitable for language model training. This pipeline handles diverse dataset formats (instruction-based, conversational, tool-calling), applies formatting templates, tokenizes text, and generates label masks to control loss calculation [src/axolotl/prompt_tokenizers.py:1-67](), [src/axolotl/prompters.py:26-31]().

For details on dataset preparation and caching, see [Dataset Preparation](#3.3).

---

## Overview

The prompt processing system bridges raw training examples and model-ready token tensors. It is organized into several hierarchical subsystems that handle specific dataset types, conversational templates, tokenization strategies, masking rules, and sequence batching.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RawData["RawDataset<br/>JSON/JSONL/Parquet"]
        UserPrompts["User Prompts & Conversations"]
    end

    subgraph "CodeEntitySpace"
        Prompter["Prompter / AlpacaPrompter<br/>src/axolotl/prompters.py"]
        Strategy["PromptTokenizingStrategy<br/>src/axolotl/prompt_tokenizers.py"]
        DatasetWrapper["TokenizedPromptDataset<br/>src/axolotl/datasets.py"]
        Sampler["MultipackBatchSampler<br/>src/axolotl/utils/samplers.py"]
    end

    RawData --> Prompter
    UserPrompts --> Prompter
    Prompter --> Strategy
    Strategy --> DatasetWrapper
    DatasetWrapper --> Sampler
```

**Prompt Processing System Overview**

The architecture maps raw natural language inputs through Axolotl's prompter and strategy classes into tokenized datasets and packed batches.

**Sources**: [src/axolotl/prompt_tokenizers.py:1-67](), [src/axolotl/prompters.py:26-31](), [src/axolotl/datasets.py:18-42]()

---

## 4.1. Prompt Strategies

Prompt strategies define how specific dataset formats are parsed and converted into prompt strings. The codebase implements a hierarchy of `Prompter` classes [src/axolotl/prompters.py:26-104]() and `PromptTokenizingStrategy` classes [src/axolotl/prompt_tokenizers.py:43-67]() to support formats like Alpaca, OpenAssistant, Jeopardy, and custom instruction sets [src/axolotl/prompt_tokenizers.py:162-221]().

For deep technical details on prompter hierarchies, strategy loading mechanisms, and dataset format mappings, see [Prompt Strategies](#4.1).

**Sources**: [src/axolotl/prompt_tokenizers.py:43-221](), [src/axolotl/prompters.py:26-104]()

---

## 4.2. Chat Templates

For multi-turn conversations and instruction tuning with standard chat formats, Axolotl utilizes `ChatTemplatePrompter` and chat-specific tokenizing strategies [src/axolotl/prompt_strategies/chat_template.py:28-151](). These components handle message transformations, Jinja2 template rendering, role mappings (`human`, `gpt`, `user`, `assistant`), tool calling integrations, and thinking block parsing (`split_thinking`) [src/axolotl/prompt_strategies/chat_template.py:61-128]().

For comprehensive documentation on Jinja template handling, role configurations, and tool calls, see [Chat Templates](#4.2).

**Sources**: [src/axolotl/prompt_strategies/chat_template.py:28-151]()

---

## 4.3. Tokenization & Label Masking

Tokenization converts formatted strings into `input_ids` via Hugging Face tokenizers while generating corresponding `labels` and `attention_mask` tensors [src/axolotl/prompt_tokenizers.py:73-105](). Axolotl applies fine-grained label masking using `IGNORE_INDEX` (-100) to control training behavior via flags like `train_on_inputs`, role-based filtering (`roles_to_train`), and token-level offsets (`training_detail`) [src/axolotl/prompt_tokenizers.py:133-141](), [src/axolotl/prompt_strategies/chat_template.py:158-253]().

For full details on tokenization workflows, label masking configurations, and tokenizer loading, see [Tokenization & Label Masking](#4.3).

**Sources**: [src/axolotl/prompt_tokenizers.py:73-141](), [src/axolotl/prompt_strategies/chat_template.py:158-253]()

---

## 4.4. Sample Packing

To maximize training efficiency and avoid padding waste, Axolotl supports sample packing. Short tokenized sequences are concatenated together up to the maximum sequence length using bin-packing algorithms managed by `MultipackBatchSampler`, supporting efficient multi-sequence batching and streaming datasets [src/axolotl/datasets.py:18-88]().

For detailed mechanics on bin packing algorithms, packing efficiency, and batch fetchers, see [Sample Packing](#4.4).

**Sources**: [src/axolotl/datasets.py:18-88]()

---

