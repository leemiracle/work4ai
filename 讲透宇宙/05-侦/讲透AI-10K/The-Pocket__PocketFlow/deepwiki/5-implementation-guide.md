<!-- source: DeepWiki mcp.deepwiki.com · repo The-Pocket/PocketFlow · page 5 Implementation Guide · fetched 2026-11-19 -->

# Implementation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursorrules](.cursorrules)
- [docs/guide.md](docs/guide.md)
- [docs/utility_function/chunking.md](docs/utility_function/chunking.md)
- [docs/utility_function/embedding.md](docs/utility_function/embedding.md)
- [docs/utility_function/llm.md](docs/utility_function/llm.md)
- [docs/utility_function/text_to_speech.md](docs/utility_function/text_to_speech.md)
- [docs/utility_function/vector.md](docs/utility_function/vector.md)
- [docs/utility_function/websearch.md](docs/utility_function/websearch.md)

</details>



This page provides practical implementation guidance for the utility functions and integration components that PocketFlow applications rely on. These are the building blocks that nodes call during their `exec()` phase to interact with external services, LLMs, databases, and APIs.

**Scope**: This page covers implementation patterns for individual utility functions and integration components. For the overall development methodology, see [Agentic Coding Methodology](#4). For complete application examples, see [Cookbook Examples](#6). For specific integration topics, see the child pages on [LLM Integration](#5.1), [External Tool Integration](#5.2), [Model Context Protocol (MCP)](#5.3), [Vector Operations and Embeddings](#5.4), and [Real-Time Streaming](#5.5).

---

## Utility Functions in PocketFlow Architecture

PocketFlow deliberately excludes built-in utility functions. Instead, applications implement their own utilities tailored to their specific needs. This design principle enables vendor neutrality, flexibility, and optimization control.

### Architecture Overview

```mermaid
graph TB
    subgraph Application["Application Layer"]
        Node1["Node.exec()"]
        Node2["Node.exec()"]
        Node3["Node.exec()"]
    end
    
    subgraph Utilities["Utility Layer (User-Implemented)"]
        LLM["call_llm()"]
        Search["search_web()"]
        Embed["get_embedding()"]
        Chunk["text_chunking()"]
    end
    
    subgraph External["External Services"]
        OpenAI["OpenAI API"]
        Anthropic["Anthropic API"]
        Brave["Brave Search"]
        FAISS["FAISS Index"]
        NLTK["NLTK Library"]
    end
    
    Node1 --> LLM
    Node2 --> Search
    Node3 --> Embed
    Node3 --> Chunk
    
    LLM --> OpenAI
    LLM --> Anthropic
    Search --> Brave
    Embed --> OpenAI
    Chunk --> NLTK
```

**Diagram: Utility Function Architecture**

Sources: [docs/guide.md:58-90](), [docs/utility_function/llm.md:13-94](), [docs/utility_function/websearch.md:9-19]()

### Characteristics of Utility Functions

| Characteristic | Description | Example |
|---|---|---|
| **External Interface** | Interact with services outside the PocketFlow graph | `call_llm()`, `search_web()`, `get_embedding()` |
| **No Graph State** | Do not access the shared store directly | Parameters passed from `Node.exec()` |
| **Idempotent** | Safe to retry on failure | LLM calls, API requests |
| **Testable** | Include standalone test via `if __name__ == "__main__"` | [docs/guide.md:85-88]() |
| **Single Responsibility** | One file per API/service | `utils/call_llm.py`, `utils/websearch.py` |

Sources: [docs/guide.md:58-92](), [.cursorrules:58-92]()

---

## Basic LLM Wrapper Pattern

The most common utility function is `call_llm()`, which wraps LLM API calls. The basic pattern separates client initialization from the call interface.

### Minimal Implementation

```mermaid
graph LR
    Prompt["prompt: str"] --> CallLLM["call_llm()"]
    CallLLM --> Client["OpenAI Client"]
    Client --> API["GPT-4o API"]
    API --> Response["response: str"]
    Response --> CallLLM
    CallLLM --> Return["return response"]
```

**Diagram: Basic LLM Wrapper Flow**

**Pattern Structure:**

| Component | Purpose | Example |
|---|---|---|
| **API Key Management** | Secure credential storage | `api_key="YOUR_API_KEY_HERE"` |
| **Client Initialization** | Create API client | `OpenAI(api_key=...)` |
| **Request Construction** | Format messages | `[{"role": "user", "content": prompt}]` |
| **Response Extraction** | Extract text from response | `r.choices[0].message.content` |
| **Test Harness** | Verify functionality | `if __name__ == "__main__"` block |

Sources: [docs/utility_function/llm.md:13-26](), [docs/guide.md:74-88]()

### Multi-Provider Support Pattern

PocketFlow supports any provider through simple wrappers. For details, see [LLM Integration](#5.1).

| Provider | Implementation Snippet | Source |
|---|---|---|
| **OpenAI** | `client.chat.completions.create(model="gpt-4o", ...)` | [docs/utility_function/llm.md:15-22]() |
| **Anthropic** | `client.messages.create(model="claude-sonnet-4-0", ...)` | [docs/utility_function/llm.md:32-42]() |
| **Google** | `client.models.generate_content(model='gemini-2.5-pro', ...)` | [docs/utility_function/llm.md:46-54]() |
| **Ollama** | `ollama.chat(model="llama2", ...)` | [docs/utility_function/llm.md:74-81]() |
| **DeepSeek** | `OpenAI(base_url="https://api.deepseek.com", ...)` | [docs/utility_function/llm.md:85-93]() |

Sources: [docs/utility_function/llm.md:13-94]()

---

## Error Handling Strategy

PocketFlow's built-in retry mechanism works best when utilities **do not** catch exceptions. Let exceptions propagate to the Node, which will retry according to `max_retries` and `wait` parameters.

### Exception Propagation Pattern

```mermaid
graph TB
    NodeExec["Node.exec()"]
    Utility["Utility Function"]
    API["External API"]
    
    NodeExec -->|"call utility"| Utility
    Utility -->|"no try/except"| API
    API -->|"exception"| Utility
    Utility -->|"propagate"| NodeExec
    
    NodeExec --> Retry{retry < max_retries}
    Retry -->|"yes"| Wait["time.sleep(wait)"]
    Wait --> NodeExec
```

**Diagram: Error Handling and Propagation**

**Anti-pattern** (avoid this):
```python
# ❌ Don't do this in utilities
def call_llm(prompt):
    try:
        return client.chat.completions.create(...)
    except Exception:
        return "Error occurred"  # Prevents PocketFlow's retry mechanism
```

**Correct pattern**:
```python
# ✅ Let exceptions propagate
def call_llm(prompt):
    # No try/except - let Node handle retries
    return client.chat.completions.create(...)
```

Sources: [docs/guide.md:91-92](), [.cursorrules:91-92]()

---

## Vector and Embedding Operations

RAG systems require embedding generation and vector search. For details, see [Vector Operations and Embeddings](#5.4).

### Embedding Integration

PocketFlow recommends implementing `get_embedding` as a utility. Common providers include OpenAI (`text-embedding-ada-002`), Google Vertex AI, and AWS Bedrock.

| Provider | Client / Library | Output | Source |
|---|---|---|---|
| **OpenAI** | `openai.OpenAI` | `np.array` (float32) | [docs/utility_function/embedding.md:31-44]() |
| **Vertex AI** | `vertexai.preview.language_models` | `emb[0]` | [docs/utility_function/embedding.md:61-70]() |
| **Hugging Face** | `requests.post(API_URL, ...)` | `res.json()[0]` | [docs/utility_function/embedding.md:95-104]() |

### Vector Search Tools

Popular solutions for indexing and retrieval include:
- **FAISS**: Local, high-performance L2/Inner Product search [docs/utility_function/vector.md:29-49]()
- **Chroma**: Open-source, persistent vector database [docs/utility_function/vector.md:173-191]()
- **Pinecone/Qdrant**: Managed cloud vector databases [docs/utility_function/vector.md:52-107]()

Sources: [docs/utility_function/embedding.md:1-116](), [docs/utility_function/vector.md:1-219]()

---

## Text Chunking Strategies

Chunking is a critical utility for RAG and long-context processing. For details, see [Vector Operations and Embeddings](#5.4).

| Strategy | Implementation | Pros/Cons | Source |
|---|---|---|---|
| **Naive (Fixed-Size)** | `text[i : i + size]` | Simple, but breaks sentences | [docs/utility_function/chunking.md:22-31]() |
| **Sentence-Based** | `nltk.sent_tokenize(text)` | Maintains coherence | [docs/utility_function/chunking.md:35-46]() |
| **Paragraph-Based** | Split by `\n\n` | Preserves structure | [docs/utility_function/chunking.md:52]() |

Sources: [docs/utility_function/chunking.md:1-54]()

---

## Caching Strategies

Caching LLM responses improves performance and reduces costs, but conflicts with Node retry mechanisms if not handled carefully.

### Cache-Aware Pattern

```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def cached_call(prompt):
    # Actual implementation
    pass

def call_llm(prompt, use_cache):
    if use_cache:
        return cached_call(prompt)
    # Bypass cache for retries
    return cached_call.__wrapped__(prompt)

class SummarizeNode(Node):
    def exec(self, text):
        # Use cache only if it's the first attempt (cur_retry == 0)
        return call_llm(f"Summarize: {text}", self.cur_retry == 0)
```

Sources: [docs/utility_function/llm.md:115-145]()

---

## External Tool Integration

PocketFlow agents interact with the world through utility functions like web search and TTS. For details, see [External Tool Integration](#5.2).

### Web Search Providers
- **Google Custom Search**: Paid, high quality [docs/utility_function/websearch.md:23-40]()
- **Brave Search**: Developer-friendly API [docs/utility_function/websearch.md:75-92]()
- **DuckDuckGo**: Free, limited data [docs/utility_function/websearch.md:59-72]()

### Text-to-Speech (TTS)
- **ElevenLabs**: High-quality neural voices [docs/utility_function/text_to_speech.md:89-106]()
- **Amazon Polly**: Scalable, reliable [docs/utility_function/text_to_speech.md:21-36]()
- **Google Cloud TTS**: Extensive language support [docs/utility_function/text_to_speech.md:39-51]()

Sources: [docs/utility_function/websearch.md:1-112](), [docs/utility_function/text_to_speech.md:1-106]()

---

## Implementation Roadmap

For more detailed information on specific implementation topics, visit the following child pages:

- **[LLM Integration](#5.1)**: Multi-provider support, chat history, and caching.
- **[External Tool Integration](#5.2)**: Web search, API wrappers, and custom toolkits.
- **[Model Context Protocol (MCP)](#5.3)**: Standardized tool interfaces and MCP servers.
- **[Vector Operations and Embeddings](#5.4)**: RAG pipelines, chunking, and indexing.
- **[Real-Time Streaming](#5.5)**: WebSocket, SSE, and interactive response handling.
- **[Visualization and Debugging](#5.6)**: Observability, Mermaid diagrams, and tracing.
- **[Agent-to-Agent (A2A) Protocol](#5.7)**: JSON-RPC communication and task management.

---

