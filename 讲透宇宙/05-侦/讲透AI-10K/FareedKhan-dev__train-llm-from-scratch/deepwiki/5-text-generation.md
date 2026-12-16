<!-- source: DeepWiki mcp.deepwiki.com · repo FareedKhan-dev/train-llm-from-scratch · page 5 Text Generation · fetched 2026-11-19 -->

# Text Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/09_inference.md](docs/09_inference.md)
- [scripts/generate_text.py](scripts/generate_text.py)

</details>



This document explains how the text generation system works in the `train-llm-from-scratch` repository. It covers the process of using a trained transformer model to generate new text based on an initial prompt, supporting both raw base model continuation and instruction-tuned chat interactions.

## Overview

The text generation system allows users to perform inference with trained language models. The system has evolved from a simple raw continuation script to a more robust inference layer capable of handling multiple post-training stages (SFT, DPO, PPO, GRPO).

```mermaid
flowchart LR
    subgraph "Text Generation Pipeline"
        A["Input Prompt"] --> B["Tokenization (tiktoken)"]
        B --> C["Context Tensor"]
        C --> D["Transformer.generate()"]
        D --> E["Autoregressive Loop"]
        E --> F["Generated IDs"]
        F --> G["Detokenization"]
        G --> H["Output Text"]
    end
```

Sources: [scripts/generate_text.py:14-54](), [docs/09_inference.md:18-30]()

## Generation Components

The text generation functionality is implemented through several scripts and classes depending on the model's training stage:

1.  **Transformer.generate()**: The core autoregressive method within the model architecture.
2.  **generate_text.py**: The legacy script for raw continuation from base model checkpoints.
3.  **chat.py / inference.py**: The advanced inference suite that handles chat templates and sampling parameters.

```mermaid
classDiagram
    class "Transformer" {
        +generate(idx, max_new_tokens)
    }
    
    class "generate_text.py" {
        +load_checkpoint(model_path, device)
        +generate_text(model_path, input_text, max_new_tokens)
    }

    class "inference.py" {
        +load_model_from_ckpt(ckpt_path)
        +generate_reply(model, user_text, raw)
    }
    
    "generate_text.py" --> "Transformer" : calls
    "inference.py" --> "Transformer" : calls
```

Sources: [src/models/transformer.py:96-114](), [scripts/generate_text.py:31-49](), [docs/09_inference.md:36-55]()

## Core Generation Logic

The `generate` method in the `Transformer` class implements the standard autoregressive loop. It generates tokens one at a time by cropping the sequence to the `context_length` and sampling from the model's predicted logits.

| Logic Step | Code Implementation |
| :--- | :--- |
| **Context Cropping** | `idx_cond = idx[:, -self.context_length:]` |
| **Forward Pass** | `logits, _ = self(idx_cond)` |
| **Logit Selection** | `logits = logits[:, -1, :]` |
| **Sampling** | `idx_next = torch.multinomial(F.softmax(logits, dim=-1), num_samples=1)` |
| **Concatenation** | `idx = torch.cat((idx, idx_next), dim=1)` |

Sources: [src/models/transformer.py:96-114]()

## Checkpoint Loading and Compatibility

The system supports loading checkpoints from various training stages. The inference logic is designed to be defensive, handling `module.` prefixes from Distributed Data Parallel (DDP) and `transformer.` prefixes from reward-head models.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        P["User Prompt"]
        C["Model Checkpoint (.pt)"]
    end

    subgraph "Code Entity Space"
        C --> L["load_checkpoint() / load_model_from_ckpt()"]
        L --> S["state_dict cleanup (removeprefix)"]
        S --> T["Transformer.load_state_dict()"]
        P --> E["tiktoken.encode_ordinary()"]
        E --> G["Transformer.generate()"]
        G --> D["tiktoken.decode()"]
    end

    D --> O["Final Response"]
```

Sources: [scripts/generate_text.py:8-12](), [docs/09_inference.md:36-45](), [scripts/generate_text.py:38-44]()

## Chat vs. Raw Generation

The repository distinguishes between raw text continuation and instruction-following "chat" mode.

### Raw Continuation
Used for base models. The input text is treated as a prefix, and the model continues the sequence without any structural formatting. This is the default behavior of `scripts/generate_text.py`.

### Chat Mode
Used for SFT, DPO, PPO, and GRPO models. The input is wrapped in a chat template (e.g., `<|user|>\n...\n<|assistant|>\n`) before being passed to the model. The inference logic also handles the removal of EOT (End of Text) terminators during decoding.

Sources: [docs/09_inference.md:47-67](), [scripts/generate_text.py:41-52]()

## Sampling Controls

While the base `Transformer.generate` uses simple multinomial sampling, the advanced inference suite (used in `scripts/chat.py`) introduces standard sampling "knobs":

*   **Greedy**: Deterministic argmax selection, ideal for math and evaluation.
*   **Temperature**: Scales logits to control randomness (higher = more diverse).
*   **Top-P / Top-K**: Truncates the probability distribution to remove the "long tail" of unlikely tokens.

Sources: [docs/09_inference.md:86-91]()

## Usage Examples

### Using the Legacy Script
```bash
python scripts/generate_text.py \
    --model_path checkpoints/model_final.pt \
    --input_text "The future of AI is" \
    --max_new_tokens 50
```

### Using the Advanced Chat Interface
```bash
# For instruction-tuned models
python scripts/chat.py --ckpt checkpoints/sft_model.pt --prompt "Explain gravity"

# For base model raw continuation
python scripts/chat.py --ckpt checkpoints/base_model.pt --raw --prompt "Once upon a time"
```

Sources: [scripts/generate_text.py:56-65](), [docs/09_inference.md:71-81]()

---

