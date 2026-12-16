<!-- source: DeepWiki mcp.deepwiki.com · repo arc53/DocsGPT · page 5 Extensions and Integrations · fetched 2026-11-13 -->

# Extensions and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/next.config.js](docs/next.config.js)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [docs/pages/Extensions/chat-widget.mdx](docs/pages/Extensions/chat-widget.mdx)
- [docs/pages/_app.mdx](docs/pages/_app.mdx)
- [docs/pages/index.mdx](docs/pages/index.mdx)
- [docs/theme.config.jsx](docs/theme.config.jsx)
- [extensions/react-widget/package-lock.json](extensions/react-widget/package-lock.json)
- [extensions/react-widget/package.json](extensions/react-widget/package.json)
- [extensions/react-widget/publish.sh](extensions/react-widget/publish.sh)
- [extensions/react-widget/src/components/DocsGPTWidget.tsx](extensions/react-widget/src/components/DocsGPTWidget.tsx)
- [extensions/react-widget/src/components/SearchBar.tsx](extensions/react-widget/src/components/SearchBar.tsx)
- [extensions/react-widget/src/types/index.ts](extensions/react-widget/src/types/index.ts)
- [extensions/react-widget/src/utils/helper.ts](extensions/react-widget/src/utils/helper.ts)
- [frontend/.env.development](frontend/.env.development)
- [frontend/src/assets/arrow-full-right.svg](frontend/src/assets/arrow-full-right.svg)
- [frontend/src/assets/notification-bg.jpg](frontend/src/assets/notification-bg.jpg)
- [frontend/src/components/Notification.tsx](frontend/src/components/Notification.tsx)

</details>



This page provides a comprehensive overview of the ways you can extend and integrate with DocsGPT. We will explore the available extensions like the React Widget and Discord Bot, as well as integration methods through API keys and webhooks. This documentation is intended for developers who want to incorporate DocsGPT's document Q&A capabilities into their own applications or platforms.

## Integration Architecture Overview

Below is a high-level diagram showing how external systems can interact with DocsGPT through various integration points:

```mermaid
graph TD
    subgraph "External Systems"
        WEB["External Websites"]
        DC["Discord Server"]
        CUSTOM["Custom Applications"]
        TOOLS["External Tool APIs"]
    end
    
    subgraph "Integration Layer"
        WIDGET["React Widget"]
        DISCORD["Discord Bot"]
        API_KEYS["API Keys"]
        SEARCH["SearchBar Component"]
    end
    
    subgraph "DocsGPT Core"
        API["DocsGPT API Server"]
        DB[(MongoDB)]
        VEC[(Vector Stores)]
        LLM["LLM Provider"]
    end
    
    WEB <--> WIDGET
    DC <--> DISCORD
    CUSTOM <--> API_KEYS
    
    WIDGET <--> API
    DISCORD <--> API
    API_KEYS <--> API
    SEARCH <--> API
    
    API <--> DB
    API <--> VEC
    API <--> LLM
    API <--> TOOLS
```

Sources:
- extensions/react-widget/src/components/DocsGPTWidget.tsx
- extensions/discord/bot.py
- frontend/src/modals/CreateAPIKeyModal.tsx

## 5.1 React Widget

The React Widget is a customizable chat component that can be embedded in any website to provide DocsGPT's question-answering capabilities directly to users.

### Installation

The widget can be installed from npm:

```bash
npm install docsgpt
# or
yarn add docsgpt
```

### Component Structure

```mermaid
classDiagram
    class DocsGPTWidget {
        +render()
    }
    
    class WidgetCore {
        -conversations: Query[]
        -status: Status
        -handleFeedback()
        -stream()
        -scrollIntoView()
    }
    
    class SearchBar {
        -results: Result[]
        -loading: boolean
        -handleSearch()
        -openWidget()
    }
    
    DocsGPTWidget --> WidgetCore: uses
    SearchBar --> WidgetCore: opens
```

### Basic Usage

```javascript
import { DocsGPTWidget } from 'docsgpt';

function MyApp() {
  return (
    <div>
      <DocsGPTWidget 
        apiHost="https://gptcloud.arc53.com"
        apiKey="your-api-key"
        theme="light"
        size="medium"
      />
    </div>
  );
}
```

### Configuration Options

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `apiHost` | string | "https://gptcloud.arc53.com" | API endpoint for DocsGPT |
| `apiKey` | string | - | API key for authentication |
| `avatar` | string | - | URL for the avatar image |
| `title` | string | "Get AI assistance" | Widget title |
| `description` | string | "DocsGPT's AI Chatbot is here to help" | Widget description |
| `size` | string or object | "small" | Widget size ("small", "medium", "large" or custom) |
| `theme` | string | "dark" | Widget theme ("light" or "dark") |
| `collectFeedback` | boolean | true | Enable feedback collection |
| `showSources` | boolean | true | Show source documents |
| `defaultOpen` | boolean | false | Open widget by default |

### SearchBar Component

The widget package also includes a SearchBar component for quick document search functionality:

```javascript
import { SearchBar } from 'docsgpt';

function MySearchComponent() {
  return (
    <SearchBar 
      apiHost="https://gptcloud.arc53.com"
      apiKey="your-api-key"
      theme="dark"
      placeholder="Search documentation..."
      width="300px"
    />
  );
}
```

Sources:
- extensions/react-widget/src/components/DocsGPTWidget.tsx
- extensions/react-widget/src/components/SearchBar.tsx
- extensions/react-widget/src/types/index.ts
- extensions/react-widget/package.json

## 5.2 Discord Bot

The Discord Bot integration allows users to interact with DocsGPT directly through Discord channels, making documentation accessible within team communication platforms.

### Bot Architecture

```mermaid
sequenceDiagram
    participant User as "Discord User"
    participant Bot as "DocsGPT Discord Bot"
    participant API as "DocsGPT API"
    participant DB as "Vector Store"
    
    User->>Bot: "!start" or "@mention query"
    Bot->>API: generate_answer(question, history, conversation_id)
    API->>DB: Query relevant documents
    DB->>API: Return document chunks
    API->>Bot: JSON response with answer
    Bot->>User: Display formatted answer
```

### Setup and Configuration

The Discord bot requires the following environment variables:

```
DISCORD_TOKEN=your_discord_bot_token
API_BASE=https://gptcloud.arc53.com  # or your custom DocsGPT instance
API_KEY=your_docsgpt_api_key
```

### Commands and Usage

The bot supports the following commands:

- `!start` - Begin a new conversation
- `!custom_help` - Display help information
- Direct message or mention with query - Ask a question

### Conversation Management

The bot maintains conversation history per user to provide context-aware answers:

```python
# Conversation history is stored in a dictionary by user ID
conversation_histories = {}

# When a user sends a message
user_id = message.author.id
if user_id not in conversation_histories:
    conversation_histories[user_id] = {
        "history": [],
        "conversation_id": None
    }

# Update conversation with new message
conversation = conversation_histories[user_id]
conversation["history"].append({"prompt": content})
```

The bot also handles message chunking for large responses, as Discord has a 2000 character limit per message.

Sources:
- extensions/discord/bot.py

## 5.3 API Keys and Integration

DocsGPT provides an API service that allows developers to integrate its document retrieval and question-answering capabilities into their own applications.

### API Key Management

API keys can be created and managed through the DocsGPT web interface:

```mermaid
graph TD
    A["Settings Panel"] --> B["API Keys Tab"]
    B --> C["Create New API Key"]
    C --> D["Configure Key Parameters"]
    D --> E["Save API Key"]
    E --> F["Copy and Store API Key"]
```

When creating an API key, you can specify:

1. A name for the API key
2. The knowledge source/document to query
3. The prompt template to use
4. The number of document chunks to retrieve per query

### Integration Flow

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant API as "DocsGPT API"
    participant VectorDB as "Vector Database"
    participant LLM as "LLM Provider"
    
    Client->>API: POST /api/answer with API key
    API->>VectorDB: Retrieve relevant chunks
    VectorDB->>API: Return document chunks
    API->>LLM: Generate answer with context
    LLM->>API: Return generated answer
    API->>Client: JSON response or stream
```

### API Endpoints

The main endpoint for question answering is:

`POST /api/answer`

Request format:
```json
{
  "question": "How do I integrate the React widget?",
  "api_key": "your-api-key",
  "history": [{"prompt": "previous question", "response": "previous answer"}],
  "conversation_id": "optional-conversation-id"
}
```

Response format:
```json
{
  "answer": "The detailed answer to your question...",
  "conversation_id": "conversation-id",
  "sources": [{"title": "Source title", "text": "Source text", "source": "Source URL"}]
}
```

### Streaming API

DocsGPT supports streaming responses for a better user experience. The client can receive partial responses as they're generated:

```javascript
// Example of using streaming API from the widget component
async function fetchAnswerStreaming(params) {
  const { question, apiKey, apiHost, history, conversationId, onEvent } = params;
  
  const response = await fetch(`${apiHost}/api/stream`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      question,
      api_key: apiKey,
      history,
      conversation_id: conversationId
    })
  });
  
  // Handle server-sent events
  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    const chunk = decoder.decode(value);
    onEvent(new MessageEvent('message', { data: chunk }));
  }
}
```

Sources:
- frontend/src/modals/CreateAPIKeyModal.tsx
- frontend/src/modals/SaveAPIKeyModal.tsx
- extensions/react-widget/src/components/DocsGPTWidget.tsx

## Tools System

DocsGPT includes a tools system that allows it to connect with external services and APIs, extending its capabilities beyond the knowledge base.

### Tools Architecture

```mermaid
graph TD
    subgraph "DocsGPT Settings"
        TM["Tools Management"]
        TC["Tool Configuration"]
    end
    
    subgraph "Tool System"
        AT["Available Tools"]
        UT["User Tools"]
        ACTION["Tool Actions"]
    end
    
    subgraph "External Services"
        EXT_API["External APIs"]
    end
    
    TM --> AT
    AT --> TC
    TC --> UT
    UT --> ACTION
    ACTION --> EXT_API
```

### Adding Tools

Tools can be added through the Settings > Tools interface:

1. Navigate to the Tools section
2. Click "Add Tool"
3. Select a tool from the available options
4. Configure authentication (API keys)
5. Configure actions and parameters
6. Enable/disable the tool

### Tool Configuration

Each tool can have:
- Authentication configuration (API keys, tokens)
- Specific actions that can be triggered
- Parameters for each action
- Status (enabled/disabled)

```javascript
// Example of a tool configuration
{
  name: "api_tool",
  displayName: "API Tool",
  description: "Connect to external API endpoints",
  config: { token: "api_key_here" },
  actions: [
    {
      name: "get_weather",
      description: "Get weather information",
      active: true,
      parameters: {
        properties: {
          location: {
            type: "string",
            description: "City name",
            filled_by_llm: true
          }
        }
      }
    }
  ],
  status: true
}
```

Sources:
- frontend/src/settings/Tools.tsx
- frontend/src/modals/AddToolModal.tsx
- frontend/src/modals/ConfigToolModal.tsx
- frontend/src/settings/ToolConfig.tsx

## LLM Provider Integration

DocsGPT supports multiple Large Language Model (LLM) providers, allowing you to choose the best model for your use case.

### Supported Providers

```mermaid
graph TD
    subgraph "LLM Abstraction Layer"
        BL["BaseLLM Abstract Class"]
    end
    
    subgraph "LLM Implementations"
        OPENAI["OpenAILLM"]
        GOOGLE["GoogleLLM"]
        ANTHROPIC["AnthropicLLM"]
        HUGGINGFACE["HuggingFaceLLM"]
        LLAMACPP["LlamaCpp"]
        AZURE["AzureOpenAILLM"]
        GROQ["GroqLLM"]
        NOVITA["NovitaLLM"]
    end
    
    BL --> OPENAI
    BL --> GOOGLE
    BL --> ANTHROPIC
    BL --> HUGGINGFACE
    BL --> LLAMACPP
    BL --> AZURE
    BL --> GROQ
    BL --> NOVITA
```

### Configuration

The setup script (`setup.sh`) provides an interactive way to configure the LLM provider:

```bash
./setup.sh
```

The script offers four main options:
1. Use DocsGPT Public API Endpoint
2. Serve Local (with Ollama)
3. Connect Local Inference Engine
4. Connect Cloud API Provider

For example, to configure Novita as the LLM provider:

```bash
# Environment variables set in .env
API_KEY=your_novita_api_key
LLM_NAME=novita
MODEL_NAME=deepseek/deepseek-r1
VITE_API_STREAMING=true
```

### LLM Implementation Example

Here's how the Novita provider is implemented:

```python
class NovitaLLM(BaseLLM):
    def __init__(self, api_key=None, user_api_key=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.client = OpenAI(api_key=api_key, base_url="https://api.novita.ai/v3/openai")
        self.api_key = api_key
        self.user_api_key = user_api_key

    def _raw_gen(self, baseself, model, messages, stream=False, tools=None, **kwargs):
        if tools:
            response = self.client.chat.completions.create(
                model=model, messages=messages, stream=stream, tools=tools, **kwargs
            )
            return response.choices[0]
        else:
            response = self.client.chat.completions.create(
                model=model, messages=messages, stream=stream, **kwargs
            )
            return response.choices[0].message.content
```

Sources:
- setup.sh
- application/llm/novita.py

## Publishing Extensions

For developers maintaining or extending the React widget, DocsGPT provides a publishing script to release new versions:

```bash
./publish.sh [version-type]
```

Where `version-type` can be:
- `patch` - for minor bug fixes (default)
- `minor` - for new features
- `major` - for breaking changes
- Specific version number (e.g., `0.6.0`)

The script handles publishing both the HTML bundle and React component library.

Sources:
- extensions/react-widget/publish.sh

## Conclusion

DocsGPT offers multiple integration options that make it adaptable to various use cases and platforms. Whether you need to embed a Q&A widget on your website, create a Discord bot for your team, or build a custom application using the API, DocsGPT provides the necessary tools and interfaces to make integration seamless.

For implementation details, refer to the specific component documentation and code examples provided in this guide.

---

