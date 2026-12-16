<!-- source: DeepWiki mcp.deepwiki.com · repo wangrongding/wechat-bot · page 6 AI Service Integration · fetched 2026-11-19 -->

# AI Service Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [src/wechaty/serve.js](src/wechaty/serve.js)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of the AI service integration architecture in the wechat-bot system. It describes how the bot connects to and interacts with multiple external AI providers through a unified interface, the configuration requirements for each service, and the common integration patterns implemented across the codebase.

For detailed information about specific AI service implementations, refer to these related pages:
- [OpenAI/ChatGPT Integration](#6.1)
- [Xunfei Integration](#6.2)
- [Kimi Integration](#6.3)
- [DeepSeek Integration](#6.4)
- [302.ai Integration](#6.5)
- [Dify Integration](#6.6)
- [Other AI Services](#6.7)

## Service Router Architecture

The core of the AI service integration is the `getServe` function within `src/wechaty/serve.js`. This function acts as a central router that selects the appropriate AI service implementation based on the provided `serviceType` parameter.

### AI Service Router Diagram

```mermaid
graph TD
    subgraph "Message Handler"
        msg["Incoming WeChat Message"]
        handler["Message Processing Logic"]
        response["Response to User"]
    end
    
    subgraph "src/wechaty/serve.js"
        getServe["getServe(serviceType)"]
    end
    
    subgraph "AI Service Implementations"
        getGptReply["getGptReply()"]
        getDoubaoReply["getDoubaoReply()"]
        getDeepseekReply["getDeepseekReply()"]
        getKimiReply["getKimiReply()"]
        getXunfeiReply["getXunfeiReply()"]
        getDeepSeekFreeReply["getDeepSeekFreeReply()"]
        get302AiReply["get302AiReply()"]
        getDifyReply["getDifyReply()"]
        getOllamaReply["getOllamaReply()"]
        getTongyiReply["getTongyiReply()"]
        getClaudeReply["getClaudeReply()"]
    end
    
    msg --> handler
    handler --> getServe
    getServe -->|"serviceType='ChatGPT'"| getGptReply
    getServe -->|"serviceType='doubao'"| getDoubaoReply
    getServe -->|"serviceType='deepseek'"| getDeepseekReply
    getServe -->|"serviceType='Kimi'"| getKimiReply
    getServe -->|"serviceType='Xunfei'"| getXunfeiReply
    getServe -->|"serviceType='deepseek-free'"| getDeepSeekFreeReply
    getServe -->|"serviceType='302AI'"| get302AiReply
    getServe -->|"serviceType='dify'"| getDifyReply
    getServe -->|"serviceType='ollama'"| getOllamaReply
    getServe -->|"serviceType='tongyi'"| getTongyiReply
    getServe -->|"serviceType='claude'"| getClaudeReply
    
    getGptReply --> response
    getDoubaoReply --> response
    getDeepseekReply --> response
    getKimiReply --> response
    getXunfeiReply --> response
    getDeepSeekFreeReply --> response
    get302AiReply --> response
    getDifyReply --> response
    getOllamaReply --> response
    getTongyiReply --> response
    getClaudeReply --> response
```

Sources: [src/wechaty/serve.js:1-45]()

The `getServe` function implements a simple switch statement to route requests to the appropriate service:

```javascript
export function getServe(serviceType) {
  switch (serviceType) {
    case 'ChatGPT':
      return getGptReply
    case 'doubao':
      return getDoubaoReply
    case 'deepseek':
      return getDeepseekReply
    case 'Kimi':
      return getKimiReply
    case 'Xunfei':
      return getXunfeiReply
    case 'deepseek-free':
      return getDeepSeekFreeReply
    case '302AI':
      return get302AiReply
    case 'dify':
      return getDifyReply
    case 'ollama':
      return getOllamaReply
    case 'tongyi':
      return getTongyiReply
    case 'claude':
      return getClaudeReply
    default:
      return getGptReply
  }
}
```

Sources: [src/wechaty/serve.js:18-45]()

## Supported AI Services

The wechat-bot currently integrates with the following AI services:

| Service Type | Function | Description | Config Prefix |
|--------------|----------|-------------|--------------|
| `ChatGPT` | `getGptReply` | OpenAI's GPT models | `OPENAI_` |
| `doubao` | `getDoubaoReply` | ByteDance's AI model | `DOUBAO_` |
| `deepseek` | `getDeepseekReply` | DeepSeek AI models | `DEEPSEEK_` |
| `Kimi` | `getKimiReply` | Moonshot AI's models | `KIMI_` |
| `Xunfei` | `getXunfeiReply` | iFlytek's AI models | `XUNFEI_` |
| `deepseek-free` | `getDeepSeekFreeReply` | Free tier of DeepSeek AI | `DEEPSEEK_FREE_` |
| `302AI` | `get302AiReply` | 302 AI service | `_302AI_` |
| `dify` | `getDifyReply` | Dify.AI platform | `DIFY_` |
| `ollama` | `getOllamaReply` | Local Ollama models | `OLLAMA_` |
| `tongyi` | `getTongyiReply` | Alibaba's Tongyi Qianwen | `TONGYI_` |
| `claude` | `getClaudeReply` | Anthropic's Claude | `CLAUDE_` |

Sources: [src/wechaty/serve.js:1-11]()

Each service implementation is located in its own directory within the source code and exports a function that follows a consistent interface pattern.

## Configuration System

### Environment Variables

AI service integrations rely on environment variables defined in the `.env` file. The `.env.example` file provides a template with all required variables for each supported service.

### Configuration Structure Diagram

```mermaid
graph TD
    subgraph "Environment Configuration"
        envFile[".env File"]
        envExample[".env.example Template"]
    end
    
    subgraph "Configuration Categories"
        apiKeys["API Keys & Credentials"]
        apiUrls["API Endpoints & URLs"]
        modelParams["Model Parameters"]
        systemPrompts["System Prompts"]
        serviceType["SERVICE_TYPE Variable"]
    end
    
    subgraph "Service Implementations"
        getGptReply["getGptReply()"]
        getDoubaoReply["getDoubaoReply()"]
        getDeepseekReply["getDeepseekReply()"]
        getKimiReply["getKimiReply()"]
        getXunfeiReply["getXunfeiReply()"]
        otherServices["Other Service Functions"]
    end
    
    envExample --> envFile
    
    envFile --> apiKeys
    envFile --> apiUrls
    envFile --> modelParams
    envFile --> systemPrompts
    envFile --> serviceType
    
    apiKeys --> getGptReply
    apiKeys --> getDoubaoReply
    apiKeys --> getDeepseekReply
    apiKeys --> getKimiReply
    apiKeys --> getXunfeiReply
    apiKeys --> otherServices
    
    apiUrls --> getGptReply
    apiUrls --> getDoubaoReply
    apiUrls --> getDeepseekReply
    apiUrls --> getXunfeiReply
    apiUrls --> otherServices
    
    modelParams --> getGptReply
    modelParams --> getDoubaoReply
    modelParams --> getDeepseekReply
    modelParams --> getXunfeiReply
    modelParams --> otherServices
    
    systemPrompts --> getGptReply
    systemPrompts --> getDoubaoReply
    systemPrompts --> getDeepseekReply
    systemPrompts --> getXunfeiReply
    systemPrompts --> otherServices
    
    serviceType --> getServe["getServe() Function"]
```

Sources: [.env.example:1-108]()

### Common Configuration Pattern

Each AI service typically requires these configuration elements:

1. **API Keys/Credentials**: Authentication tokens for the service
2. **API Endpoint URLs**: Service endpoints (sometimes with proxy support)
3. **Model Selection**: Specific model identifier to use
4. **System Messages**: Prompts that define the AI's behavior and character

For example, the OpenAI configuration includes:

```
OPENAI_API_KEY='your-api-key'
OPENAI_PROXY_URL='https://openai.xxxx.com/v1/'
OPENAI_MODEL='gpt-4o'
OPENAI_SYSTEM_MESSAGE='You are a personal assistant.'
```

Sources: [.env.example:3-7]()

### Service Selection

The `SERVICE_TYPE` environment variable determines which AI service is used by default:

```
SERVICE_TYPE='ChatGPT'  # Or 'Kimi', 'Xunfei', etc.
```

If not specified, the system defaults to OpenAI's GPT implementation as defined in the `getServe` function's default case.

Sources: [.env.example:107-108](), [src/wechaty/serve.js:42-44]()

## Request/Response Flow

The integration between the message handler and AI services follows this sequence:

```mermaid
sequenceDiagram
    participant User as "WeChat User"
    participant Handler as "Message Handler"
    participant Router as "getServe() Function"
    participant AIService as "AI Service Implementation"
    participant ExternalAPI as "External AI API"
    
    User->>Handler: Sends message text
    Handler->>Router: Calls getServe(serviceType)
    Router->>Handler: Returns appropriate service function
    Handler->>AIService: Calls function with message text
    AIService->>AIService: Formats request
    AIService->>ExternalAPI: Sends API request
    ExternalAPI->>AIService: Returns AI response
    AIService->>AIService: Processes/formats response
    AIService->>Handler: Returns response text
    Handler->>User: Delivers response
```

Sources: [src/wechaty/serve.js:18-45]()

This architecture provides several advantages:

1. **Uniform Interface**: All AI services expose a consistent function signature
2. **Service Isolation**: Each implementation is self-contained
3. **Dynamic Selection**: Services can be changed via configuration
4. **Extensibility**: New services can be added without modifying core message handling code

## Common Implementation Pattern

While each AI service has specific implementation details, they generally follow a consistent pattern:

1. Import necessary dependencies
2. Load configuration from environment variables
3. Define a main function (e.g., `getXxxReply`) that processes messages and returns responses
4. Handle API interactions and error cases

A typical implementation follows this structure:

```javascript
// Import dependencies
import { fetchWithTimeout } from '../utils/index.js'

// Load configuration from environment variables
const API_KEY = process.env.XXX_API_KEY
const API_URL = process.env.XXX_API_URL
const MODEL = process.env.XXX_MODEL

// Main service function that follows the common interface
export async function getXxxReply(message, conversationId) {
  try {
    // Format request according to service API requirements
    const requestBody = {
      model: MODEL,
      messages: [{ role: 'user', content: message }],
      // Other API-specific parameters
    }
    
    // Make API request
    const response = await fetchWithTimeout(API_URL, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${API_KEY}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(requestBody)
    })
    
    // Process response
    const data = await response.json()
    return data.choices[0].message.content
    
  } catch (error) {
    console.error('Error calling service:', error)
    return 'Sorry, I encountered an error processing your request.'
  }
}
```

This pattern ensures consistency across different service implementations while allowing for service-specific customizations.

## Adding New AI Services

To add a new AI service to the system:

1. Create a dedicated directory and implementation file for the service
2. Implement the service API client with the standard interface
3. Add appropriate environment variables to the `.env.example` file
4. Update the `getServe` function in `src/wechaty/serve.js` to include the new service

Example implementation steps:

1. Create a new file: `src/new-service/index.js`
2. Update `serve.js` with:

```javascript
import { getNewServiceReply } from '../new-service/index.js'

export function getServe(serviceType) {
  switch (serviceType) {
    // Existing cases...
    case 'NewService':
      return getNewServiceReply
    default:
      return getGptReply
  }
}
```

3. Add configuration variables to `.env.example`:

```
# New Service configuration
NEW_SERVICE_API_KEY=''
NEW_SERVICE_URL=''
NEW_SERVICE_MODEL=''
NEW_SERVICE_SYSTEM_MESSAGE='You are a helpful assistant.'
```

## Troubleshooting Integration Issues

Common issues when working with AI service integrations include:

- **API Key Authentication**: Verify API keys are correctly set and valid
- **Rate Limiting**: Implement appropriate retry logic and respect service limits
- **Network Errors**: Check connectivity to API endpoints, especially when using proxies
- **Model Availability**: Ensure the specified model is available on the service
- **Configuration Errors**: Check that all required environment variables are properly set
- **Response Format Changes**: Stay updated with API changes from service providers

When troubleshooting, reviewing the service implementation code and the service provider's documentation can help identify and resolve specific issues.

## Conclusion

The AI Service Integration layer in the wechat-bot system provides a flexible and extensible architecture for connecting to various AI services. The router-based design allows for easy switching between different providers while maintaining a consistent interface for the rest of the application.

The modular approach ensures that adding support for new AI services is straightforward and doesn't require changes to the core message handling logic. This design makes the wechat-bot highly adaptable to emerging AI technologies and services.

Sources: [src/wechaty/serve.js:1-45](), [.env.example:1-108]()

---

