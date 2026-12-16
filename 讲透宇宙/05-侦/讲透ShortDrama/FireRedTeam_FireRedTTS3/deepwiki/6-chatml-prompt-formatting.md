<!-- source: DeepWiki mcp.deepwiki.com · repo FireRedTeam/FireRedTTS3 · page 6 ChatML Prompt Formatting · fetched 2026-11-12 -->

# ChatML Prompt Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fireredtts3/llm/fireredtts3_instruct.py
- fireredtts3/utils/chatml.py

</details>



The `FireRedTTS3Instruct` model utilizes a multimodal ChatML (Chat Markup Language) format to represent text instructions, audio latent sequences, and Chain-of-Thought (CoT) reasoning. The formatting logic resides in `fireredtts3/utils/chatml.py`, which transforms raw text and latent lengths into structured strings compatible with the Qwen3 backbone [fireredtts3/utils/chatml.py:1-118]().

## Multimodal ChatML Structure

The system uses a standard ChatML structure consisting of `<|im_start|>` and `<|im_end|>` tags to delineate roles (`system`, `user`, `assistant`) [fireredtts3/utils/chatml.py:64-75](). Audio latents are represented as sequences of placeholder tokens wrapped in start-of-speech (`<|sosp|>`) and end-of-speech (`<|eosp|>`) tags [fireredtts3/utils/chatml.py:73]().

### Latent Padding Tokens
To allow the LLM to process and generate audio patches, specific placeholder tokens are used in the prompt string. These are later replaced by actual latent embeddings in the model's `PatchEncoder` [fireredtts3/llm/fireredtts3_instruct.py:107-115]().

| Token Symbol | ID | Constant Name | Purpose |
|:---|:---|:---|:---|
| `<|image_pad|>` | 151655 | `CHATML_LATENT_IN_PAD_SYM` | Placeholder for input audio latents (e.g., reference prompts) [fireredtts3/utils/chatml.py:4-5](). |
| `<|video_pad|>` | 151656 | `CHATML_LATENT_OUT_PAD_SYM` | Placeholder for output audio latents to be generated [fireredtts3/utils/chatml.py:6-7](). |

### The `convert_to_chatml` Function
The core utility `convert_to_chatml` constructs the message list and joins them into a single string. It automatically appends a `/no_think` suffix to user inputs for Qwen3 compatibility and wraps the assistant's response in `<think>` tags for Instruct tasks [fireredtts3/utils/chatml.py:29-47]().

**Sources:** [fireredtts3/utils/chatml.py:10-77](), [fireredtts3/llm/fireredtts3_instruct.py:22-29]()

## Task-Specific Prompt Composition

FireRedTTS3 supports four primary instruction-driven tasks. Each task has a specialized composition function that formats the prompt to guide the LLM's behavior.

### 1. Text-to-Speech (TTS) / Zero-Shot Cloning
The `compose_generate_input_tts` function prepares the model for standard synthesis using a reference audio prompt.

*   **Instruction:** "Convert text to speech."
*   **Logic:** It treats the reference audio as an output target prefix to maintain continuity in the AR loop [fireredtts3/utils/chatml.py:85-88]().

### 2. Voice Design
Used for generating audio from natural language descriptions (e.g., "A deep, raspy male voice").

*   **Instruction:** Chinese prompt requesting voice attribute extraction followed by synthesis.
*   **Logic:** It starts the assistant response with `<|sot|>` (start-of-text) to trigger the CoT reasoning phase where the model describes the voice before generating audio [fireredtts3/utils/chatml.py:91-98]().

### 3. Semantic Editing
Handles insertion, deletion, or substitution of speech content.

*   **Instruction:** "Identify the content of the audio."
*   **Logic:** It includes `latent_in_len` to place the source audio in the `user` message, allowing the model to "listen" before editing [fireredtts3/utils/chatml.py:101-108]().

### 4. Acoustic Editing
Modifies prosodic features like speed, pitch, or volume without changing the text content.

*   **Instruction:** Direct user instruction (e.g., "Speak faster").
*   **Logic:** Places source audio in the input and prepares the output buffer for a new latent sequence [fireredtts3/utils/chatml.py:111-117]().

**Sources:** [fireredtts3/utils/chatml.py:80-117]()

## Data Flow: From Text to Embeddings

The following diagrams illustrate how natural language instructions and audio placeholders are transformed into the tensor space required by the `FireRedTTS3InstructCore`.

### Prompt Construction Flow
This diagram shows how `fireredtts3/utils/chatml.py` bridges the gap between natural language strings and the formatted ChatML structure.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserText["User Text/Instruction"]
        RefAudio["Reference Audio Latents"]
    end

    subgraph "Code Entity Space (chatml.py)"
        C_TTS["compose_generate_input_tts()"]
        C_VD["compose_generate_input_voice_design()"]
        C_SE["compose_generate_input_semantic_edit()"]
        Conv["convert_to_chatml()"]
    end

    UserText --> C_TTS
    UserText --> C_VD
    UserText --> C_SE
    
    C_TTS --> Conv
    C_VD --> Conv
    C_SE --> Conv

    Conv --> ChatMLString["Formatted ChatML String"]
    ChatMLString --> Tokenizer["load_text_tokenizer()"]
    Tokenizer --> TokenIDs["Token ID Sequence"]
```
**Sources:** [fireredtts3/utils/chatml.py:80-117](), [fireredtts3/utils/text_tokenizer.py:113-134]()

### Multimodal Embedding Integration
This diagram details how the `FireRedTTS3InstructCore` processes the formatted ChatML tokens, specifically handling the transition from placeholder tokens to audio latent embeddings.

```mermaid
graph LR
    subgraph "Token Sequence"
        T_SYS["System Prompt Tokens"]
        T_USR["User Text Tokens"]
        T_PAD["CHATML_LATENT_IN_PAD_ID"]
        T_ASST["Assistant CoT Tokens"]
    end

    subgraph "FireRedTTS3InstructCore Logic"
        LLM_Emb["backbone_llm.model.embed_tokens"]
        P_Enc["PatchEncoder"]
        Cat["torch.cat (Embedding Space)"]
    end

    T_SYS --> LLM_Emb
    T_USR --> LLM_Emb
    T_ASST --> LLM_Emb
    
    T_PAD -- "Index Lookup" --> LatentData["RedAE Latent Patches"]
    LatentData --> P_Enc
    
    LLM_Emb --> Cat
    P_Enc --> Cat
    
    Cat --> Backbone["backbone_llm.model.forward()"]
```
**Sources:** [fireredtts3/llm/fireredtts3_instruct.py:101-152](), [fireredtts3/utils/chatml.py:5-7]()

## Handling CoT and Special Tokens

The ChatML implementation specifically manages the transition between text reasoning and audio generation using special control tokens:

1.  **`<|sot|>` / `<|eot|>`**: Wraps the semantic text or Chain-of-Thought reasoning generated by the LLM [fireredtts3/utils/chatml.py:47]().
2.  **`/no_think`**: A mandatory suffix for Qwen3-Instruct models to ensure correct behavior during the user-to-assistant transition [fireredtts3/utils/chatml.py:29]().
3.  **Tag Removal**: The `compose_generate_input_*` functions frequently use `.removesuffix()` to strip trailing `<|im_end|>` or `<|eosp|>` tags. This allows the autoregressive generation to start exactly at the point where the model needs to begin producing content (either text reasoning or audio latents) [fireredtts3/utils/chatml.py:87, 97, 107, 116]().

**Sources:** [fireredtts3/utils/chatml.py:29-117]()

---

