<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM2-6B · extra page Gradio Web Demo · fetched 2026-11-19 -->

# Gradio Web Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/web-demo.gif](resources/web-demo.gif)
- [utils.py](utils.py)
- [web_demo.py](web_demo.py)

</details>



## Purpose and Scope

This page documents the Gradio-based web interface implementation in [web_demo.py](). The Gradio Web Demo provides an interactive browser-based chat interface for ChatGLM2-6B with real-time streaming responses, markdown/LaTeX rendering, and configurable inference parameters. For the alternative Streamlit-based implementation, see [3.1.2](#3.1.2). For general deployment options beyond web interfaces, see [3](#3).

**Sources:** [web_demo.py:1-108]()

---

## System Architecture

The Gradio demo implements a three-layer architecture: model loading, text processing, and UI presentation.

```mermaid
graph TB
    subgraph "Model Loading Layer"
        ModelInit["AutoModel.from_pretrained()<br/>[web_demo.py:7]"]
        TokenizerInit["AutoTokenizer.from_pretrained()<br/>[web_demo.py:6]"]
        SingleGPU["Single GPU: .cuda()<br/>[web_demo.py:7]"]
        MultiGPU["Multi-GPU: load_model_on_gpus()<br/>[utils.py:45-59]"]
        
        ModelInit --> SingleGPU
        ModelInit --> MultiGPU
    end
    
    subgraph "Text Processing Layer"
        UserInput["User Input"]
        ParseText["parse_text()<br/>[web_demo.py:30-60]"]
        MDTex["mdtex2html.convert()<br/>[web_demo.py:21-22]"]
        PostProcess["gr.Chatbot.postprocess<br/>[web_demo.py:16-24]"]
        
        UserInput --> ParseText
        ParseText --> MDTex
        MDTex --> PostProcess
    end
    
    subgraph "Inference Layer"
        Predict["predict()<br/>[web_demo.py:63-71]"]
        StreamChat["model.stream_chat()<br/>[web_demo.py:65-68]"]
        PastKV["past_key_values<br/>State[None]"]
        History["history<br/>State[[]]"]
        
        Predict --> StreamChat
        StreamChat --> PastKV
        StreamChat --> History
    end
    
    subgraph "UI Layer"
        Chatbot["gr.Chatbot()<br/>[web_demo.py:85]"]
        InputBox["gr.Textbox()<br/>[web_demo.py:89-90]"]
        SubmitBtn["gr.Button('Submit')<br/>[web_demo.py:92]"]
        EmptyBtn["gr.Button('Clear History')<br/>[web_demo.py:94]"]
        Sliders["Sliders: max_length, top_p, temperature<br/>[web_demo.py:95-97]"]
    end
    
    SingleGPU --> Predict
    MultiGPU --> Predict
    TokenizerInit --> StreamChat
    
    SubmitBtn --> Predict
    Predict --> Chatbot
    EmptyBtn --> ResetState["reset_state()<br/>[web_demo.py:78-79]"]
    ResetState --> Chatbot
    ResetState --> History
    ResetState --> PastKV
    
    Chatbot --> PostProcess
    InputBox --> ParseText
```

**Sources:** [web_demo.py:1-108](), [utils.py:45-59]()

---

## Model Loading Strategies

The demo supports two model loading configurations: single-GPU and multi-GPU deployment.

### Single-GPU Configuration

The default configuration loads the model on a single GPU using `.cuda()`:

```python
# web_demo.py:6-7
tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True)
model = AutoModel.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True).cuda()
```

This requires approximately 13GB VRAM for FP16 precision or 6GB VRAM with INT4 quantization.

### Multi-GPU Configuration

For systems with multiple GPUs, users can uncomment lines [web_demo.py:8-10]() and modify `num_gpus`:

```python
# web_demo.py:9-10
from utils import load_model_on_gpus
model = load_model_on_gpus("THUDM/chatglm2-6b", num_gpus=2)
```

The `load_model_on_gpus` function [utils.py:45-59]() distributes model layers across GPUs using the `accelerate` library:

| Component | GPU Assignment | Rationale |
|-----------|----------------|-----------|
| `transformer.embedding.word_embeddings` | GPU 0 | Avoid device mismatch on Linux |
| `transformer.rotary_pos_emb` | GPU 0 | Used with embeddings |
| `transformer.encoder.layers.{0-27}` | Distributed evenly | 28 transformer layers |
| `transformer.encoder.final_layernorm` | GPU 0 | Final processing layer |
| `transformer.output_layer` | GPU 0 | Output projection |
| `lm_head` | GPU 0 | Language model head |

The `auto_configure_device_map` function [utils.py:8-42]() calculates layer distribution: with 30 total layers (28 transformer + 2 overhead), each GPU receives `30 / num_gpus` layers. GPU 0 always hosts embeddings and output layers to prevent device mismatch errors documented in [utils.py:16-22]().

**Sources:** [web_demo.py:6-11](), [utils.py:8-59]()

---

## UI Component Structure

The Gradio interface uses `gr.Blocks` to compose a multi-component layout:

```mermaid
graph TB
    Blocks["gr.Blocks<br/>[web_demo.py:82]"]
    
    subgraph "Main Layout"
        Header["gr.HTML: ChatGLM2-6B Title<br/>[web_demo.py:83]"]
        ChatArea["gr.Chatbot<br/>[web_demo.py:85]"]
        
        subgraph "Row Layout [web_demo.py:86]"
            subgraph "Column scale=4"
                TextInput["gr.Textbox<br/>placeholder='Input...'<br/>lines=10<br/>[web_demo.py:89-90]"]
                Submit["gr.Button('Submit')<br/>variant='primary'<br/>[web_demo.py:92]"]
            end
            
            subgraph "Column scale=1"
                Clear["gr.Button('Clear History')<br/>[web_demo.py:94]"]
                MaxLen["gr.Slider: max_length<br/>range: 0-32768<br/>default: 8192<br/>[web_demo.py:95]"]
                TopP["gr.Slider: top_p<br/>range: 0-1<br/>default: 0.8<br/>[web_demo.py:96]"]
                Temp["gr.Slider: temperature<br/>range: 0-1<br/>default: 0.95<br/>[web_demo.py:97]"]
            end
        end
        
        subgraph "State Components"
            HistState["gr.State: history = [[]]<br/>[web_demo.py:99]"]
            PKVState["gr.State: past_key_values = None<br/>[web_demo.py:100]"]
        end
    end
    
    Blocks --> Header
    Blocks --> ChatArea
    Blocks --> TextInput
    Blocks --> Submit
    Blocks --> Clear
    Blocks --> MaxLen
    Blocks --> TopP
    Blocks --> Temp
    Blocks --> HistState
    Blocks --> PKVState
```

### Component Details

| Component | Type | Configuration | Purpose |
|-----------|------|---------------|---------|
| `chatbot` | `gr.Chatbot` | Default styling | Displays conversation history |
| `user_input` | `gr.Textbox` | `lines=10`, `show_label=False` | Multi-line input field |
| `submitBtn` | `gr.Button` | `variant="primary"` | Triggers inference |
| `emptyBtn` | `gr.Button` | Default styling | Clears conversation state |
| `max_length` | `gr.Slider` | Range: 0-32768, Default: 8192 | Maximum token output length |
| `top_p` | `gr.Slider` | Range: 0-1, Default: 0.8 | Nucleus sampling threshold |
| `temperature` | `gr.Slider` | Range: 0-1, Default: 0.95 | Sampling temperature |
| `history` | `gr.State` | Initial: `[]` | Conversation history list |
| `past_key_values` | `gr.State` | Initial: `None` | KV cache for efficiency |

**Sources:** [web_demo.py:82-100]()

---

## Text Formatting Pipeline

The demo implements a two-stage text processing pipeline to render markdown, LaTeX, and code blocks properly in the browser.

### Stage 1: parse_text Function

```mermaid
flowchart TD
    Input["Raw text input"]
    Split["Split by newline<br/>[web_demo.py:32]"]
    FilterEmpty["Filter empty lines<br/>[web_demo.py:33]"]
    
    Input --> Split
    Split --> FilterEmpty
    
    subgraph "Line Processing Loop [web_demo.py:35-58]"
        CheckBacktick{"Line contains '```'?"}
        ToggleCode["Toggle code block state<br/>count += 1<br/>[web_demo.py:36-37]"]
        
        OpenBlock["Opening: <pre><code class='language-X'><br/>[web_demo.py:40]"]
        CloseBlock["Closing: <br></code></pre><br/>[web_demo.py:42]"]
        
        InsideCode{"Inside code block?"}
        EscapeChars["Escape HTML entities:<br/>&lt; &gt; &nbsp; &ast; etc.<br/>[web_demo.py:46-57]"]
        AddBreak["Prepend <br> tag<br/>[web_demo.py:58]"]
        
        CheckBacktick -->|Yes| ToggleCode
        ToggleCode -->|Odd count| OpenBlock
        ToggleCode -->|Even count| CloseBlock
        
        CheckBacktick -->|No| InsideCode
        InsideCode -->|Yes| EscapeChars
        EscapeChars --> AddBreak
        InsideCode -->|No| AddBreak
    end
    
    FilterEmpty --> CheckBacktick
    AddBreak --> Join["Join processed lines<br/>[web_demo.py:59]"]
    Join --> HTMLOutput["HTML-formatted text"]
```

The `parse_text` function [web_demo.py:30-60]() is sourced from [ChuanhuChatGPT](https://github.com/GaiZhenbiao/ChuanhuChatGPT/) and performs:

1. **Code block detection**: Tracks opening/closing ``` markers with a counter
2. **Language tagging**: Extracts language identifier (e.g., `python`) from opening marker
3. **HTML escaping**: Inside code blocks, escapes 11 special characters to prevent rendering issues:
   - `<` → `&lt;`, `>` → `&gt;`
   - ` ` (space) → `&nbsp;`
   - `*` → `&ast;`, `_` → `&lowbar;`, `-` → `&#45;`
   - `.` → `&#46;`, `!` → `&#33;`
   - `(` → `&#40;`, `)` → `&#41;`, `$` → `&#36;`

**Sources:** [web_demo.py:30-60]()

### Stage 2: mdtex2html Conversion

The `postprocess` override [web_demo.py:16-24]() monkey-patches `gr.Chatbot.postprocess` to apply `mdtex2html.convert()` to all messages and responses:

```python
# web_demo.py:20-23
y[i] = (
    None if message is None else mdtex2html.convert((message)),
    None if response is None else mdtex2html.convert(response),
)
```

This converts markdown and LaTeX syntax (e.g., `$$equation$$`) to rendered HTML. The conversion happens in the Gradio display layer, independent of model inference.

**Sources:** [web_demo.py:16-27]()

---

## Streaming Inference Pipeline

The `predict` function implements real-time streaming responses using `model.stream_chat`:

```mermaid
sequenceDiagram
    participant User
    participant SubmitBtn
    participant predict
    participant parse_text
    participant model_stream_chat
    participant chatbot
    participant gr_State
    
    User->>SubmitBtn: Click Submit
    SubmitBtn->>predict: predict(input, chatbot, params...)
    predict->>parse_text: parse_text(input)
    parse_text-->>predict: HTML-formatted input
    
    predict->>chatbot: Append (formatted_input, "")
    
    predict->>model_stream_chat: stream_chat(tokenizer, input, history,<br/>past_key_values, max_length,<br/>top_p, temperature)
    
    loop For each generated token chunk
        model_stream_chat-->>predict: (response, history, past_key_values)
        predict->>parse_text: parse_text(response)
        parse_text-->>predict: HTML-formatted response
        predict->>chatbot: Update chatbot[-1] = (input, formatted_response)
        predict-->>User: Yield chatbot update (streaming)
    end
    
    predict->>gr_State: Update history State
    predict->>gr_State: Update past_key_values State
    predict-->>SubmitBtn: Return final state
```

### Key Implementation Details

The `predict` function [web_demo.py:63-71]() operates as follows:

1. **Input preparation** [web_demo.py:64]():
   ```python
   chatbot.append((parse_text(input), ""))
   ```
   Adds user input with empty placeholder response

2. **Stream iteration** [web_demo.py:65-68]():
   ```python
   for response, history, past_key_values in model.stream_chat(tokenizer, input, history, 
                                                                 past_key_values=past_key_values,
                                                                 return_past_key_values=True,
                                                                 max_length=max_length, 
                                                                 top_p=top_p,
                                                                 temperature=temperature):
   ```
   - `return_past_key_values=True`: Enables KV cache reuse across turns
   - Parameters (`max_length`, `top_p`, `temperature`) passed from sliders

3. **Live updates** [web_demo.py:69]():
   ```python
   chatbot[-1] = (parse_text(input), parse_text(response))
   ```
   Updates last chat entry with progressively generated response

4. **State yielding** [web_demo.py:71]():
   ```python
   yield chatbot, history, past_key_values
   ```
   Returns updated state on each iteration for real-time display

**Sources:** [web_demo.py:63-71]()

---

## State Management

The demo maintains conversation state using three Gradio State components:

### State Components

| State Variable | Type | Initialization | Purpose |
|----------------|------|----------------|---------|
| `chatbot` | `gr.Chatbot` | `[]` (implicit) | UI display of conversation pairs |
| `history` | `gr.State` | `[]` [web_demo.py:99]() | List of (user, assistant) message tuples |
| `past_key_values` | `gr.State` | `None` [web_demo.py:100]() | Cached attention key-value tensors |

### Event Handlers

```mermaid
graph LR
    subgraph "Submit Event [web_demo.py:102-104]"
        Submit["submitBtn.click"]
        Predict["predict()"]
        ResetInput["reset_user_input()"]
        
        Submit -->|Inputs: user_input, chatbot,<br/>max_length, top_p, temperature,<br/>history, past_key_values| Predict
        Predict -->|Outputs: chatbot,<br/>history, past_key_values| Submit
        Submit --> ResetInput
        ResetInput -->|Output: user_input| Submit
    end
    
    subgraph "Clear Event [web_demo.py:106]"
        Empty["emptyBtn.click"]
        Reset["reset_state()"]
        
        Empty --> Reset
        Reset -->|Outputs: chatbot=[],<br/>history=[],<br/>past_key_values=None| Empty
    end
```

### State Reset Functions

**`reset_user_input`** [web_demo.py:74-75]():
```python
def reset_user_input():
    return gr.update(value='')
```
Clears the input textbox after submission.

**`reset_state`** [web_demo.py:78-79]():
```python
def reset_state():
    return [], [], None
```
Returns empty chatbot display, empty history list, and null KV cache.

### State Flow During Conversation

1. **Initial state**: `history=[]`, `past_key_values=None`
2. **First turn**: `model.stream_chat` receives empty history, returns populated history and KV cache
3. **Subsequent turns**: Previous `past_key_values` enables efficient inference without recomputing prior turns
4. **Clear action**: `reset_state()` reinitializes all state to defaults

**Sources:** [web_demo.py:74-79](), [web_demo.py:99-106]()

---

## Inference Configuration Parameters

The three slider components control `model.stream_chat` behavior:

### Parameter Specifications

| Parameter | Range | Default | Step | Description |
|-----------|-------|---------|------|-------------|
| `max_length` | 0 - 32768 | 8192 | 1 | Maximum total tokens (input + output). Set to 32768 for full context window capability |
| `top_p` | 0.0 - 1.0 | 0.8 | 0.01 | Nucleus sampling: cumulative probability threshold. Lower = more focused, higher = more diverse |
| `temperature` | 0.0 - 1.0 | 0.95 | 0.01 | Sampling temperature. Lower = more deterministic, higher = more random |

### Parameter Effect on Generation

```mermaid
graph TD
    MaxLength["max_length<br/>[web_demo.py:95]"]
    TopP["top_p<br/>[web_demo.py:96]"]
    Temperature["temperature<br/>[web_demo.py:97]"]
    
    MaxLength -->|Controls| OutputLen["Maximum output length<br/>Truncates after max_length tokens"]
    
    TopP -->|Controls| Diversity["Response diversity<br/>0.1: Very focused<br/>0.8: Balanced (default)<br/>1.0: Maximum diversity"]
    
    Temperature -->|Controls| Randomness["Sampling randomness<br/>0.1: Near-deterministic<br/>0.95: Creative (default)<br/>1.0: Maximum randomness"]
    
    OutputLen --> StreamChat["model.stream_chat()<br/>[web_demo.py:65-68]"]
    Diversity --> StreamChat
    Randomness --> StreamChat
```

These parameters are passed directly to `model.stream_chat` [web_demo.py:67-68]():
```python
max_length=max_length, top_p=top_p, temperature=temperature
```

**Sources:** [web_demo.py:95-97](), [web_demo.py:65-68]()

---

## Launch Configuration

The demo starts with [web_demo.py:108]():

```python
demo.queue().launch(share=False, inbrowser=True)
```

### Launch Parameters

| Method/Parameter | Value | Effect |
|------------------|-------|--------|
| `.queue()` | Default | Enables request queuing for concurrent users |
| `share` | `False` | Disables public Gradio share link (local only) |
| `inbrowser` | `True` | Automatically opens browser tab on launch |

To enable public access via Gradio's temporary URL, set `share=True`. The demo runs on default port 7860 and prints:
```
Running on local URL:  http://127.0.0.1:7860
```

For deployment scripts with additional configurations (e.g., P-Tuning checkpoint loading), see the `ptuning/web_demo.sh` script referenced in [4.1.2](#4.1.2).

**Sources:** [web_demo.py:108]()

---

## Dependencies

The Gradio demo requires:

| Package | Purpose | Import Location |
|---------|---------|-----------------|
| `transformers` | `AutoModel`, `AutoTokenizer` | [web_demo.py:1]() |
| `gradio` | UI framework | [web_demo.py:2]() |
| `mdtex2html` | Markdown/LaTeX to HTML conversion | [web_demo.py:3]() |
| `torch` | Tensor operations, `.cuda()` | Implicit via transformers |
| `accelerate` | Multi-GPU distribution (optional) | [utils.py:50]() |

Install via:
```bash
pip install gradio mdtex2html
```

For multi-GPU support, additionally install:
```bash
pip install accelerate
```

**Sources:** [web_demo.py:1-4](), [utils.py:50]()

---

