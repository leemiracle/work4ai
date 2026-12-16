<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image-2.1 · extra page Reference Inference with Transformers (run_transformers.py) · fetched 2026-11-18 -->

# Reference Inference with Transformers (run_transformers.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_rewrite/run_transformers.py](prompt_rewrite/run_transformers.py)

</details>



## Purpose and Scope

The `prompt_rewrite/run_transformers.py` script provides the reference Hugging Face implementation for prompt enhancement tasks (`t2i` and `edit`) under batch size 1 [prompt_rewrite/run_transformers.py:1-16](). It serves as a clear, hackable execution path that avoids heavy serving frameworks, using standard transformers primitives like `AutoProcessor` and `AutoModelForImageTextToText` [prompt_rewrite/run_transformers.py:12-16](). This page documents its core components, including multimodal token type management, custom logit penalties, and command-line interfaces.

Sources:
- `prompt_rewrite/run_transformers.py:1-16`

---

## Model Loading and Initialization

The script utilizes Hugging Face's `AutoProcessor` and `AutoModelForImageTextToText` to load both text-only (`t2i`) and multimodal (`edit`) checkpoints uniformly [prompt_rewrite/run_transformers.py:12-15](). Because the processor acts as a tokenizer superset for this architecture, text-only tasks share the exact same code path [prompt_rewrite/run_transformers.py:12-15]().

In `main()`, model weights are loaded with `low_cpu_mem_usage=True` to stream weights directly into the target data type (`bfloat16`, `float16`, or `float32`) without incurring a full-precision CPU memory duplication penalty [prompt_rewrite/run_transformers.py:137-143]().

```mermaid
graph TD
    A["CLIArguments"] --> B["core.get_profile"]
    B --> C["core.load_cases"]
    C --> D["AutoProcessor.from_pretrained"]
    C --> E["AutoModelForImageTextToText.from_pretrained"]
    D --> F["ProcessorInstance"]
    E --> G["ModelInstance"]
    F --> H["rewrite()"]
    G --> H
```
*Figure 1: Initialization and model loading data flow.*

Sources:
- `prompt_rewrite/run_transformers.py:12-15`
- `prompt_rewrite/run_transformers.py:137-143`

---

## Tokenization, Chat Templates, and Multimodal Token Types (`mm_token_type_ids`)

Within the `rewrite()` function, messages are formatted and tokenized via the processor's chat template engine [prompt_rewrite/run_transformers.py:57-64]().

```mermaid
graph TD
    A["messages"] --> B["processor.apply_chat_template"]
    B --> C["inputs['input_ids']"]
    C --> D{"mm_token_type_ids in inputs?"}
    D -- "No" --> E["processor.create_mm_token_type_ids"]
    D -- "Yes" --> F["ReadyForGeneration"]
    E --> F
```
*Figure 2: Multimodal token preparation pipeline.*

The Qwen-Image-2.1 architecture marks image spans using `mm_token_type_ids` to compute Multimodal Rotary Position Embeddings (M-RoPE) [prompt_rewrite/run_transformers.py:66-68](). Because tokenizer/processor versions vary in whether they populate `mm_token_type_ids` automatically during `apply_chat_template`, the script explicitly checks for its presence and constructs it if missing [prompt_rewrite/run_transformers.py:66-70]().

Sources:
- `prompt_rewrite/run_transformers.py:57-70`

---

## Custom Logits Processing (`PresencePenalty`)

Hugging Face `transformers` does not include a native vLLM-style `presence_penalty` [prompt_rewrite/run_transformers.py:32-39](). Standard alternatives like `repetition_penalty` apply multiplicative math and penalize prompt tokens [prompt_rewrite/run_transformers.py:36-37](). 

To match production behavior (especially for the `t2i` profile which applies a presence penalty of 1.5), `run_transformers.py` defines a custom `LogitsProcessor` subclass called `PresencePenalty` [prompt_rewrite/run_transformers.py:32-51]().

```mermaid
graph TD
    A["LogitsProcessorList"] --> B["PresencePenalty.__call__"]
    B --> C["ExtractGeneratedTokens"]
    C --> D["IdentifyUniqueTokens"]
    D --> E["SubtractPenaltyFromScores"]
    E --> F["ReturnModifiedScores"]
```
*Figure 3: Logits processing execution flow via PresencePenalty.*

The `PresencePenalty` class isolates generated token IDs past the prompt length boundary, identifies unique tokens, and subtracts a constant scalar from their logits [prompt_rewrite/run_transformers.py:41-50]().

Sources:
- `prompt_rewrite/run_transformers.py:32-51`

---

## Execution Loop and CLI Arguments

The CLI accepts parameters for task routing, checkpoint resolution, input data files, and generation hyperparameters [prompt_rewrite/run_transformers.py:92-116](). Unset sampling CLI parameters automatically fall back to the task profile defaults (`profile.temperature`, `profile.top_p`, `profile.top_k`, `profile.presence_penalty`, `profile.max_new_tokens`) [prompt_rewrite/run_transformers.py:105-125]().

```mermaid
graph TD
    A["NaturalLanguageSpace: CLI Input"] -->|"--task t2i --ckpt ... --input ..."| B(CodeEntitySpace: main)
    B -->|"--presence-penalty"| C(CodeEntitySpace: PresencePenalty)
    B -->|"--max-new-tokens --temperature"| D(CodeEntitySpace: rewrite)
    D -->|"processor.apply_chat_template"| E(CodeEntitySpace: AutoModelForImageTextToText.generate)
    E --> F(CodeEntitySpace: core.split_thinking)
    F --> G["NaturalLanguageSpace: JSONL Output Record"]
```
*Figure 4: Bridge from Natural Language space CLI configuration to execution code entities.*

During the iteration loop over input cases, images are loaded, message structures are compiled, and generation outputs are split into thinking blocks and final rewritten prompts [prompt_rewrite/run_transformers.py:147-151]().

Sources:
- `prompt_rewrite/run_transformers.py:92-125`
- `prompt_rewrite/run_transformers.py:147-151`

---

