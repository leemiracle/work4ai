<!-- source: DeepWiki mcp.deepwiki.com · repo andrewyng/aisuite · page 10 TypeScript/JavaScript Client · fetched 2026-11-19 -->

# TypeScript/JavaScript Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite-js/README.md](aisuite-js/README.md)
- [aisuite-js/examples/deepgram.ts](aisuite-js/examples/deepgram.ts)
- [aisuite-js/package.json](aisuite-js/package.json)
- [aisuite-js/src/client.ts](aisuite-js/src/client.ts)
- [aisuite-js/src/core/base-asr-provider.ts](aisuite-js/src/core/base-asr-provider.ts)
- [aisuite-js/src/index.ts](aisuite-js/src/index.ts)
- [aisuite-js/src/providers/index.ts](aisuite-js/src/providers/index.ts)
- [aisuite-js/src/types/providers.ts](aisuite-js/src/types/providers.ts)
- [aisuite-js/tests/client.test.ts](aisuite-js/tests/client.test.ts)

</details>



## Purpose and Scope

This document covers the **aisuite-js** TypeScript/JavaScript client library, a parallel implementation of the aisuite unified AI provider interface for Node.js and TypeScript environments. It provides chat completions and audio transcription capabilities across multiple LLM and ASR providers with strong static typing [aisuite-js/package.json:1-6]().

For Python implementation details, see [Overview](#1). For provider-specific documentation, see [Providers](#9). For general concepts like the `"provider:model"` format, refer to [Core Architecture](#3).

**Note**: The TypeScript client currently supports a **subset** of Python features. Specifically, it lacks:
- MCP (Model Context Protocol) integration
- Automatic multi-turn tool execution
- Advanced tool calling features
- Several providers available in Python (AWS Bedrock, Azure, Google Vertex AI, etc.)

## Installation and Setup

### Package Installation

The aisuite-js library is published to NPM as `aisuite` [aisuite-js/package.json:2]():

```bash
npm install aisuite
```

The package requires Node.js version 16.0.0 or higher and TypeScript 4.5.0 or higher as a peer dependency [aisuite-js/package.json:29-31](), [aisuite-js/package.json:55-57]().

### Basic Configuration

The `Client` class is initialized with a `ProviderConfigs` object that specifies which providers to enable [aisuite-js/src/client.ts:24-26]():

```typescript
import { Client } from 'aisuite';

const client = new Client({
  openai: {
    apiKey: process.env.OPENAI_API_KEY!,
  },
  anthropic: {
    apiKey: process.env.ANTHROPIC_API_KEY!,
  },
  deepgram: {
    apiKey: process.env.DEEPGRAM_API_KEY!,
  }
});
```

Each provider configuration accepts an `apiKey` and optional `baseURL` [aisuite-js/src/types/providers.ts:1-34]().

**Sources:** [aisuite-js/src/client.ts:20-56](), [aisuite-js/src/types/providers.ts:1-34](), [aisuite-js/package.json:1-72]()

## Client Architecture

The `Client` class maintains separate provider registries for chat and ASR capabilities [aisuite-js/src/client.ts:21-22]().

### Code Entity Relationship Diagram

This diagram maps the internal architecture of the TypeScript client.

```mermaid
graph TB
    subgraph "Client Initialization"
        Client["Client<br/>(src/client.ts:20)"]
        ProviderConfigs["ProviderConfigs<br/>(src/types/providers.ts:1)"]
    end
    
    subgraph "Provider Registries"
        ChatProviders["chatProviders<br/>Map&lt;string, Provider&gt;<br/>(src/client.ts:21)"]
        ASRProviders["asrProviders<br/>Map&lt;string, ASRProvider&gt;<br/>(src/client.ts:22)"]
    end
    
    subgraph "Chat Providers"
        OpenAI["OpenAIProvider<br/>(src/providers/openai.ts)"]
        Anthropic["AnthropicProvider<br/>(src/providers/anthropic.ts)"]
        Mistral["MistralProvider<br/>(src/providers/mistral.ts)"]
        Groq["GroqProvider<br/>(src/providers/groq.ts)"]
    end
    
    subgraph "ASR Providers"
        OpenAIASR["OpenAIProvider<br/>(src/providers/openai.ts)"]
        Deepgram["DeepgramASRProvider<br/>(src/asr-providers/deepgram.ts)"]
    end
    
    subgraph "API Surface"
        ChatAPI["chat.completions.create<br/>(src/client.ts:58)"]
        AudioAPI["audio.transcriptions.create<br/>(src/client.ts:96)"]
    end
    
    ProviderConfigs --> Client
    Client --> ChatProviders
    Client --> ASRProviders
    
    ChatProviders --> OpenAI
    ChatProviders --> Anthropic
    ChatProviders --> Mistral
    ChatProviders --> Groq
    
    ASRProviders --> OpenAIASR
    ASRProviders --> Deepgram
    
    Client --> ChatAPI
    Client --> AudioAPI
    
    ChatAPI --> ChatProviders
    AudioAPI --> ASRProviders
```

**Sources:** [aisuite-js/src/client.ts:20-56](), [aisuite-js/src/types/providers.ts:1-7]()

## Chat Completions API

The `chat.completions.create` method handles both streaming and non-streaming requests by parsing the model string via `parseModel` and routing to the appropriate provider [aisuite-js/src/client.ts:58-94]().

### Request Execution Diagram

```mermaid
sequenceDiagram
    participant User
    participant Client["Client<br/>(src/client.ts)"]
    participant Parser["parseModel<br/>(src/core/model-parser.ts)"]
    participant Provider["Provider Instance"]
    
    User->>Client: chat.completions.create({model: "openai:gpt-4", ...})
    
    Client->>Parser: parseModel("openai:gpt-4")
    Parser-->>Client: {provider: "openai", model: "gpt-4"}
    
    Client->>Client: chatProviders.get("openai")
    
    alt stream: false
        Client->>Provider: chatCompletion({model: "gpt-4", ...})
        Provider-->>Client: ChatCompletionResponse
        Client-->>User: ChatCompletionResponse
    else stream: true
        Client->>Provider: streamChatCompletion({model: "gpt-4", ...})
        Provider-->>Client: AsyncIterable&lt;ChatCompletionChunk&gt;
        Client-->>User: AsyncIterable&lt;ChatCompletionChunk&gt;
    end
```

**Sources:** [aisuite-js/src/client.ts:60-92](), [aisuite-js/src/core/model-parser.ts:1-20]()

### Usage Examples

- **Non-Streaming**: Returns a `ChatCompletionResponse` containing the model output and token usage [aisuite-js/tests/client.test.ts:174-198]().
- **Streaming**: Returns an `AsyncIterable<ChatCompletionChunk>` when `stream: true` is passed in the request [aisuite-js/tests/client.test.ts:200-226]().
- **Tool Calling**: Supports the standard OpenAI `tools` format, though users must manually process `tool_calls` in the response [aisuite-js/examples/tool-calling.ts:1-108]().

## Audio Transcriptions API

The `audio.transcriptions.create` method provides a unified interface for ASR providers like OpenAI Whisper and Deepgram [aisuite-js/src/client.ts:96-120]().

### Transcription Workflow

Providers implement the `ASRProvider` interface, which requires a `transcribe` method [aisuite-js/src/core/base-asr-provider.ts:7-22](). Providers normalize their specific API outputs into a standard `TranscriptionResult` containing `text`, `language`, and optional `words` or `segments` [aisuite-js/src/types/index.ts:1-250]().

**Supported File Inputs:**
- `Buffer`: In-memory audio data [aisuite-js/examples/deepgram.ts:31-34]().
- `Uint8Array`: Typed array audio data.
- `string`: File path (automatically read by providers).

**Sources:** [aisuite-js/src/client.ts:96-120](), [aisuite-js/src/core/base-asr-provider.ts:7-22](), [aisuite-js/examples/deepgram.ts:31-41]()

## Type Definitions

The library provides comprehensive TypeScript interfaces for all requests and responses.

| Interface | Purpose | Source |
|-----------|---------|--------|
| `ChatCompletionRequest` | Parameters for LLM chat requests | [src/types/index.ts]() |
| `ChatCompletionResponse` | Unified LLM response format | [src/types/index.ts]() |
| `TranscriptionRequest` | Parameters for ASR requests | [src/types/index.ts]() |
| `TranscriptionResult` | Unified ASR response format | [src/types/index.ts]() |
| `ProviderConfigs` | Configuration for all enabled providers | [src/types/providers.ts:1-7]() |

**Sources:** [aisuite-js/src/types/index.ts](), [aisuite-js/src/types/providers.ts:1-34]()

## Comparison with Python Version

The TypeScript client is designed for high-performance Node.js environments but currently tracks a subset of the Python library's features.

| Feature | TypeScript | Python |
|---------|-----------|--------|
| Chat Providers | OpenAI, Anthropic, Mistral, Groq | 13+ Providers |
| ASR Providers | OpenAI, Deepgram | OpenAI, Deepgram, Google |
| Streaming | ✅ | ✅ |
| Tool Calling | Manual | Automatic Multi-turn |
| MCP Support | ❌ | ✅ |
| Strong Typing | ✅ (Native) | ⚠️ (Type Hints) |

**Sources:** [aisuite-js/package.json:22-28](), [aisuite-js/src/client.ts:28-56]()

---

