<!-- source: DeepWiki mcp.deepwiki.com · repo patchy631/ai-engineering-hub · page 6 Multimodal Applications · fetched 2026-11-19 -->

# Multimodal Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gemma3-ocr/README.md](gemma3-ocr/README.md)
- [gemma3-ocr/app.py](gemma3-ocr/app.py)
- [gemma3-ocr/assets/gemma3.png](gemma3-ocr/assets/gemma3.png)
- [llama-ocr/app.py](llama-ocr/app.py)
- [local-chatgpt/README.md](local-chatgpt/README.md)
- [local-chatgpt/app.py](local-chatgpt/app.py)
- [local-chatgpt/video-demo.mp4](local-chatgpt/video-demo.mp4)

</details>



This section covers applications that handle multiple media types including vision, audio, and text processing. These systems combine different input modalities (images, text, voice) with AI models to create comprehensive interactive experiences.

For RAG-based voice applications, see [Voice-Enabled and Document RAG](#2.5). For MCP-based audio processing tools, see [Audio Analysis Toolkit](#5.3).

## Architecture Overview

Multimodal applications in this repository follow a common pattern of combining web-based interfaces with local AI models through the Ollama service. These applications primarily focus on vision-language tasks, enabling users to upload images and receive structured text responses.

```mermaid
graph TB
    subgraph "User Interface Layer"
        streamlit["Streamlit Apps"]
        chainlit["Chainlit Apps"]
    end
    
    subgraph "Model Service Layer"
        ollama["Ollama Service"]
    end
    
    subgraph "Vision Models"
        llama_vision["llama3.2-vision"]
        gemma_vision["gemma3:12b"]
    end
    
    subgraph "Input Processing"
        pil["PIL Image Processing"]
        file_upload["File Upload Handler"]
    end
    
    subgraph "Applications"
        llama_ocr["llama-ocr/app.py"]
        gemma_ocr["gemma3-ocr/app.py"]
        local_chat["local-chatgpt/app.py"]
    end
    
    streamlit --> llama_ocr
    streamlit --> gemma_ocr
    chainlit --> local_chat
    
    llama_ocr --> pil
    gemma_ocr --> pil
    local_chat --> pil
    
    llama_ocr --> ollama
    gemma_ocr --> ollama
    local_chat --> ollama
    
    ollama --> llama_vision
    ollama --> gemma_vision
    
    file_upload --> pil
```

Sources: [llama-ocr/app.py:1-67](), [gemma3-ocr/app.py:1-67](), [local-chatgpt/app.py:1-64]()

## Common Components and Patterns

### Model Integration Pattern

All multimodal applications use a consistent pattern for integrating with vision models through Ollama:

```mermaid
graph LR
    subgraph "ollama.chat() Integration"
        chat_call["ollama.chat()"]
        model_param["model parameter"]
        messages_param["messages parameter"]
        images_param["images in message"]
    end
    
    subgraph "Message Structure"
        role["role: 'user'"]
        content["content: prompt text"]
        images["images: [file.getvalue()]"]
    end
    
    subgraph "Response Processing"
        response["response object"]
        message_content["response.message.content"]
        session_state["st.session_state storage"]
    end
    
    chat_call --> model_param
    chat_call --> messages_param
    messages_param --> role
    messages_param --> content
    messages_param --> images
    
    chat_call --> response
    response --> message_content
    message_content --> session_state
```

Sources: [llama-ocr/app.py:41-52](), [gemma3-ocr/app.py:44-55](), [local-chatgpt/app.py:38-44]()

### UI Framework Comparison

| Framework | Applications | Key Features | State Management |
|-----------|-------------|--------------|------------------|
| **Streamlit** | `llama-ocr`, `gemma3-ocr` | File uploader, session state, sidebar layout | `st.session_state` |
| **Chainlit** | `local-chatgpt` | Message streaming, chat interface, element handling | `cl.user_session` |

## OCR Applications

### Llama OCR Implementation

The Llama OCR application uses the `llama3.2-vision` model for text extraction from images:

```mermaid
graph TD
    subgraph "llama-ocr/app.py Flow"
        page_config["st.set_page_config()"]
        sidebar["st.sidebar"]
        file_uploader["st.file_uploader()"]
        image_display["st.image()"]
        extract_button["st.button('Extract Text')"]
        
        subgraph "Processing"
            pil_open["Image.open()"]
            ollama_call["ollama.chat(model='llama3.2-vision')"]
            session_store["st.session_state['ocr_result']"]
        end
        
        subgraph "Output"
            markdown_display["st.markdown()"]
        end
    end
    
    page_config --> sidebar
    sidebar --> file_uploader
    file_uploader --> image_display
    image_display --> extract_button
    extract_button --> pil_open
    pil_open --> ollama_call
    ollama_call --> session_store
    session_store --> markdown_display
```

Sources: [llama-ocr/app.py:7-12](), [llama-ocr/app.py:28-57]()

### Gemma OCR Implementation

The Gemma OCR application provides similar functionality using the `gemma3:12b` model:

Key differences from Llama OCR:
- Uses `gemma3:12b` model instead of `llama3.2-vision` [gemma3-ocr/app.py:45]()
- Includes custom branding with base64-encoded logo [gemma3-ocr/app.py:16-18]()
- Identical UI structure and processing flow

```mermaid
graph LR
    subgraph "Model Configuration"
        llama_model["'llama3.2-vision'"]
        gemma_model["'gemma3:12b'"]
    end
    
    subgraph "Shared Components"
        streamlit_ui["Streamlit UI"]
        pil_processing["PIL Image Processing"]
        ollama_service["Ollama Service"]
        markdown_output["Markdown Output"]
    end
    
    subgraph "Applications"
        llama_app["llama-ocr/app.py"]
        gemma_app["gemma3-ocr/app.py"]
    end
    
    llama_app --> llama_model
    gemma_app --> gemma_model
    
    llama_model --> ollama_service
    gemma_model --> ollama_service
    
    llama_app --> streamlit_ui
    gemma_app --> streamlit_ui
    
    streamlit_ui --> pil_processing
    pil_processing --> ollama_service
    ollama_service --> markdown_output
```

Sources: [llama-ocr/app.py:42](), [gemma3-ocr/app.py:45]()

## Local Chat Implementations

### Local ChatGPT with Vision

The local ChatGPT implementation provides a conversational interface with vision capabilities using Chainlit:

```mermaid
graph TD
    subgraph "local-chatgpt/app.py Architecture"
        start_chat["@cl.on_chat_start"]
        message_handler["@cl.on_message"]
        tool_step["@cl.step(type='tool')"]
        
        subgraph "Session Management"
            user_session["cl.user_session.set()"]
            interaction_history["interaction list"]
        end
        
        subgraph "Message Processing"
            message_obj["cl.Message"]
            elements_filter["image elements filter"]
            ollama_integration["ollama.chat(model='llama3.2-vision')"]
        end
        
        subgraph "Streaming Response"
            stream_token["msg.stream_token()"]
            send_message["msg.send()"]
        end
    end
    
    start_chat --> user_session
    user_session --> interaction_history
    
    message_handler --> message_obj
    message_obj --> elements_filter
    elements_filter --> tool_step
    
    tool_step --> ollama_integration
    ollama_integration --> stream_token
    stream_token --> send_message
```

Sources: [local-chatgpt/app.py:4-14](), [local-chatgpt/app.py:25-44](), [local-chatgpt/app.py:47-63]()

### Key Implementation Details

#### Conversation State Management
The application maintains conversation history in `cl.user_session`:
- Initial system message: `"You are a helpful assistant."` [local-chatgpt/app.py:11]()
- Conversation history stored as message list [local-chatgpt/app.py:8-13]()

#### Image Handling
- Filters uploaded files for image types: `"image" in file.mime` [local-chatgpt/app.py:50]()
- Passes image paths to the `tool()` function [local-chatgpt/app.py:53]()
- Integrates images into message structure [local-chatgpt/app.py:30-36]()

#### Response Streaming
- Character-by-character streaming for real-time display [local-chatgpt/app.py:60-61]()
- Immediate message updates through `msg.stream_token()` [local-chatgpt/app.py:21-22]()

Sources: [local-chatgpt/app.py:4-64]()

## Integration Patterns

### Error Handling Strategy

All applications implement consistent error handling for model interactions:

```python
try:
    response = ollama.chat(...)
    st.session_state['ocr_result'] = response.message.content
except Exception as e:
    st.error(f"Error processing image: {str(e)}")
```

Sources: [llama-ocr/app.py:40-54](), [gemma3-ocr/app.py:43-57]()

### Session State Management

| Application | State Key | Purpose |
|-------------|-----------|---------|
| `llama-ocr` | `'ocr_result'` | Stores extracted text content |
| `gemma3-ocr` | `'ocr_result'` | Stores extracted text content |
| `local-chatgpt` | `'interaction'` | Maintains conversation history |

### Model Configuration

```mermaid
graph LR
    subgraph "Model Selection"
        llama_vision["llama3.2-vision"]
        gemma_vision["gemma3:12b"]
    end
    
    subgraph "Capabilities"
        ocr_task["OCR Text Extraction"]
        chat_task["Conversational AI"]
        vision_task["Image Understanding"]
    end
    
    subgraph "Use Cases"
        document_processing["Document Processing"]
        interactive_chat["Interactive Chat"]
        content_analysis["Content Analysis"]
    end
    
    llama_vision --> ocr_task
    llama_vision --> chat_task
    gemma_vision --> ocr_task
    
    ocr_task --> document_processing
    chat_task --> interactive_chat
    vision_task --> content_analysis
```

Sources: [llama-ocr/app.py:42](), [gemma3-ocr/app.py:45](), [local-chatgpt/app.py:38]()

---

