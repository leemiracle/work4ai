<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM2-6B · extra page Streamlit Web Demo · fetched 2026-11-19 -->

# Streamlit Web Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/web-demo2.gif](resources/web-demo2.gif)
- [web_demo2.py](web_demo2.py)

</details>



## Purpose and Scope

This document describes the Streamlit-based web demonstration interface implemented in [web_demo2.py](). The Streamlit demo provides an interactive chat interface with real-time parameter adjustment and streaming response display. It differs from the Gradio implementation (see [3.1.1](#3.1.1)) by using Streamlit's native components and session state management for conversation persistence.

The implementation focuses on three core aspects: session state management for conversation history and KV cache, interactive parameter sliders for inference control, and streaming chat responses with real-time updates.

**Sources**: [web_demo2.py:1-71]()

---

## System Architecture

The Streamlit demo follows a simple single-page application structure where all components are defined in linear execution order. The following diagram illustrates the component hierarchy and initialization sequence:

### Component Initialization Flow

```mermaid
flowchart TD
    Init["web_demo2.py execution"]
    
    Init --> PageConfig["st.set_page_config()<br/>page_title='ChatGLM2-6b 演示'<br/>page_icon=':robot:'<br/>layout='wide'"]
    
    PageConfig --> CacheFunc["@st.cache_resource<br/>get_model()"]
    
    CacheFunc --> LoadTokenizer["AutoTokenizer.from_pretrained()<br/>'THUDM/chatglm2-6b'<br/>trust_remote_code=True"]
    
    CacheFunc --> LoadModel["AutoModel.from_pretrained()<br/>'THUDM/chatglm2-6b'<br/>.cuda()<br/>.eval()"]
    
    LoadTokenizer --> ModelTuple["Return (tokenizer, model)"]
    LoadModel --> ModelTuple
    
    ModelTuple --> Title["st.title('ChatGLM2-6B')"]
    
    Title --> Sidebar["Sidebar Sliders:<br/>max_length<br/>top_p<br/>temperature"]
    
    Sidebar --> SessionInit["Session State Init:<br/>st.session_state.history<br/>st.session_state.past_key_values"]
    
    SessionInit --> ChatDisplay["Chat Message Display Loop"]
    
    ChatDisplay --> InputArea["st.text_area()<br/>label='用户命令输入'"]
    
    InputArea --> Button["st.button('发送')"]
    
    Button --> StreamLogic["Streaming Response Logic<br/>model.stream_chat()"]
```

**Sources**: [web_demo2.py:1-71]()

---

## Model Loading and Caching

The demo uses Streamlit's `@st.cache_resource` decorator to cache the model and tokenizer, ensuring they are loaded only once regardless of user interactions that trigger page reruns.

### get_model() Function

The `get_model()` function [web_demo2.py:12-20]() performs the following operations:

1. **Tokenizer Loading**: Initializes `AutoTokenizer.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True)` [web_demo2.py:14]()
2. **Model Loading**: Loads `AutoModel.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True).cuda()` [web_demo2.py:15]()
3. **Evaluation Mode**: Sets the model to evaluation mode with `model.eval()` [web_demo2.py:19]()
4. **Returns**: Tuple of `(tokenizer, model)` [web_demo2.py:20]()

The `@st.cache_resource` decorator ensures this function executes only on the first run, with subsequent page reruns reusing the cached model instance.

### Multi-GPU Support

For multi-GPU deployments, the code includes commented instructions [web_demo2.py:16-18]() to replace the single-GPU loading:

```python
# from utils import load_model_on_gpus
# model = load_model_on_gpus("THUDM/chatglm2-6b", num_gpus=2)
```

This approach uses the `load_model_on_gpus` function from `utils.py` (see [3.4.4](#3.4.4)) to distribute the model across multiple GPUs.

**Sources**: [web_demo2.py:12-23]()

---

## User Interface Components

### Page Configuration

The interface initializes with `st.set_page_config()` [web_demo2.py:5-9]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `page_title` | `"ChatGLM2-6b 演示"` | Browser tab title |
| `page_icon` | `":robot:"` | Emoji favicon |
| `layout` | `'wide'` | Full-width layout mode |

**Sources**: [web_demo2.py:5-9]()

### Parameter Sliders

Three sidebar sliders provide real-time control over inference parameters [web_demo2.py:27-35]():

| Parameter | Slider Code | Range | Default | Step |
|-----------|-------------|-------|---------|------|
| `max_length` | `st.sidebar.slider('max_length', 0, 32768, 8192, step=1)` | 0-32768 | 8192 | 1 |
| `top_p` | `st.sidebar.slider('top_p', 0.0, 1.0, 0.8, step=0.01)` | 0.0-1.0 | 0.8 | 0.01 |
| `temperature` | `st.sidebar.slider('temperature', 0.0, 1.0, 0.8, step=0.01)` | 0.0-1.0 | 0.8 | 0.01 |

These parameters are passed directly to `model.stream_chat()` during inference [web_demo2.py:64-65]().

**Sources**: [web_demo2.py:27-35]()

### Chat Interface Layout

The chat interface comprises three main visual components [web_demo2.py:43-55]():

1. **History Display**: Iterates through `st.session_state.history` to render previous messages using `st.chat_message()` [web_demo2.py:43-47]()
2. **Current Message Placeholders**: Creates empty placeholders for user input and assistant response [web_demo2.py:48-51]()
3. **Input Area**: `st.text_area(label="用户命令输入", height=100, placeholder="请在这儿输入您的命令")` [web_demo2.py:53-55]()
4. **Submit Button**: `st.button("发送", key="predict")` [web_demo2.py:57]()

**Sources**: [web_demo2.py:43-58]()

---

## Session State Management

Streamlit's session state mechanism maintains conversation continuity across page reruns. The demo manages two critical state variables:

### State Initialization

The code initializes session state on first run [web_demo2.py:37-41]():

```python
if 'history' not in st.session_state:
    st.session_state.history = []

if 'past_key_values' not in st.session_state:
    st.session_state.past_key_values = None
```

### State Variables

| Variable | Type | Purpose | Initial Value |
|----------|------|---------|---------------|
| `st.session_state.history` | `List[Tuple[str, str]]` | Stores conversation turns as (query, response) tuples | `[]` |
| `st.session_state.past_key_values` | Model cache object or None | Stores KV cache for efficient multi-turn dialogue | `None` |

### State Updates

After each streaming response completes, the session state is updated [web_demo2.py:69-70]():

```python
st.session_state.history = history
st.session_state.past_key_values = past_key_values
```

These updates ensure the conversation history and KV cache persist across user interactions, enabling efficient multi-turn dialogue without recomputing previous context.

**Sources**: [web_demo2.py:37-41](), [web_demo2.py:61-70]()

---

## Streaming Response Flow

The streaming mechanism provides real-time response updates as the model generates tokens. The following diagram maps the execution flow from button click to state persistence:

### Stream Chat Execution Diagram

```mermaid
flowchart TD
    Button["st.button('发送') clicked<br/>button == True"]
    
    Button --> Display["input_placeholder.markdown(prompt_text)<br/>Display user input"]
    
    Display --> LoadState["Retrieve from session state:<br/>history = st.session_state.history<br/>past_key_values = st.session_state.past_key_values"]
    
    LoadState --> StreamCall["model.stream_chat(<br/>  tokenizer,<br/>  prompt_text,<br/>  history,<br/>  past_key_values=past_key_values,<br/>  max_length=max_length,<br/>  top_p=top_p,<br/>  temperature=temperature,<br/>  return_past_key_values=True<br/>)"]
    
    StreamCall --> Iterator["Generator yields:<br/>(response, history, past_key_values)"]
    
    Iterator --> UpdateUI["message_placeholder.markdown(response)<br/>Update on each token"]
    
    UpdateUI --> CheckDone{"More tokens?"}
    
    CheckDone -->|Yes| Iterator
    
    CheckDone -->|No| SaveState["st.session_state.history = history<br/>st.session_state.past_key_values = past_key_values"]
    
    SaveState --> Complete["Response complete<br/>State persisted"]
```

### Streaming Implementation Details

The streaming loop [web_demo2.py:62-67]() iterates over the generator returned by `model.stream_chat()`:

1. **Generator Invocation**: Calls `model.stream_chat()` with current parameters and state [web_demo2.py:62-66]()
2. **Iteration**: Each iteration yields `(response, history, past_key_values)` [web_demo2.py:62]()
3. **Real-time Update**: `message_placeholder.markdown(response)` updates the displayed response incrementally [web_demo2.py:67]()
4. **Final State**: After iteration completes, the final `history` and `past_key_values` are persisted to session state [web_demo2.py:69-70]()

The `return_past_key_values=True` parameter [web_demo2.py:66]() ensures the model returns the KV cache for efficient subsequent turns. This enables the model to avoid recomputing attention for previous dialogue context, reducing latency and memory usage in multi-turn conversations.

**Sources**: [web_demo2.py:59-70]()

---

## Comparison with Gradio Implementation

The following table contrasts key differences between the Streamlit and Gradio implementations:

| Aspect | Streamlit (web_demo2.py) | Gradio (web_demo.py) |
|--------|--------------------------|----------------------|
| **State Management** | `st.session_state.history` and `st.session_state.past_key_values` | Function return values passed through Gradio state components |
| **Caching Mechanism** | `@st.cache_resource` decorator | Python global variables |
| **Parameter Controls** | `st.sidebar.slider()` for inline adjustment | Gradio `Slider` components in accordion |
| **Text Formatting** | Native Markdown via `st.markdown()` | `mdtex2html` utility for LaTeX/code rendering |
| **Chat Display** | `st.chat_message()` with avatar parameter | `gr.Chatbot()` component |
| **Streaming Update** | `placeholder.markdown()` in loop | `yield` to Gradio chatbot component |

For detailed information on the Gradio implementation, see [3.1.1](#3.1.1).

**Sources**: [web_demo2.py:1-71]()

---

## Deployment

To launch the Streamlit demo:

```bash
streamlit run web_demo2.py
```

The application will start on the default Streamlit port (typically 8501) and open in the default browser. The interface provides immediate access to the chat functionality with adjustable parameters in the sidebar.

For production deployments with specific port or host configurations, use:

```bash
streamlit run web_demo2.py --server.port 8080 --server.address 0.0.0.0
```

**Sources**: [web_demo2.py:1-71]()

---

