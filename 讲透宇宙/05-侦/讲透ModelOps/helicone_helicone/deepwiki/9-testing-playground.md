<!-- source: DeepWiki mcp.deepwiki.com · repo helicone/helicone · page 9 Testing Playground · fetched 2026-11-28 -->

# Testing Playground

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/components/templates/playground/chatPlayground.tsx](web/components/templates/playground/chatPlayground.tsx)
- [web/components/templates/playground/chatRow.tsx](web/components/templates/playground/chatRow.tsx)
- [web/components/templates/playground/functionButton.tsx](web/components/templates/playground/functionButton.tsx)
- [web/components/templates/playground/playgroundPage.tsx](web/components/templates/playground/playgroundPage.tsx)
- [web/components/templates/playground/resizeTextArea.tsx](web/components/templates/playground/resizeTextArea.tsx)
- [web/pages/api/anthropic/chat/index.ts](web/pages/api/anthropic/chat/index.ts)
- [web/pages/api/open_ai/chat/index.ts](web/pages/api/open_ai/chat/index.ts)
- [web/pages/playground.tsx](web/pages/playground.tsx)
- [web/services/hooks/playground.tsx](web/services/hooks/playground.tsx)
- [web/services/lib/providers/anthropic.ts](web/services/lib/providers/anthropic.ts)
- [web/services/lib/providers/openAI.ts](web/services/lib/providers/openAI.ts)

</details>



The Testing Playground is an interactive interface for testing and experimenting with LLM prompts across multiple models and providers. It allows users to replay existing requests, modify prompts, compare responses across models, and experiment with various parameters like temperature and max tokens.

For information about prompt management and versioning, see [Prompts & Experiments](#8). For broader request observability features, see [Request Observability](#6).

## Architecture Overview

The playground system consists of a React-based frontend interface that communicates with multiple LLM providers through dedicated API endpoints. The architecture supports both request replay from existing data and new prompt experimentation.

```mermaid
graph TB
    subgraph "Frontend Components"
        PlaygroundPage["PlaygroundPage"]
        ChatPlayground["ChatPlayground"]
        ChatRow["ChatRow"]
        FunctionButton["FunctionButton"]
    end
    
    subgraph "Hooks & Services"
        usePlaygroundPage["usePlaygroundPage"]
        fetchOpenAI["fetchOpenAI"]
        fetchAnthropic["fetchAnthropic"]
    end
    
    subgraph "API Endpoints"
        OpenAIAPI["/api/open_ai/chat"]
        AnthropicAPI["/api/anthropic/chat"]
    end
    
    subgraph "LLM Providers"
        OpenAI["OpenAI API"]
        Anthropic["Anthropic API"]
    end
    
    PlaygroundPage --> usePlaygroundPage
    PlaygroundPage --> ChatPlayground
    ChatPlayground --> ChatRow
    ChatPlayground --> fetchOpenAI
    ChatPlayground --> fetchAnthropic
    ChatRow --> FunctionButton
    
    fetchOpenAI --> OpenAIAPI
    fetchAnthropic --> AnthropicAPI
    
    OpenAIAPI --> OpenAI
    AnthropicAPI --> Anthropic
```

Sources: [web/components/templates/playground/playgroundPage.tsx:1-656](), [web/components/templates/playground/chatPlayground.tsx:1-651](), [web/services/hooks/playground.tsx:1-150]()

## User Interface Components

The playground interface is organized into a main content area with a chat interface and a configuration sidebar. The system supports both request replay and new prompt creation workflows.

```mermaid
graph TB
    subgraph "PlaygroundPage Layout"
        AuthHeader["AuthHeader with RequestID Input"]
        MainContent["Main Content Area"]
        ConfigSidebar["Configuration Sidebar"]
    end
    
    subgraph "Main Content"
        ChatInterface["ChatPlayground Interface"]
        LoadingState["Loading State"]
        NoDataState["No Data State"]
        NonChatState["Non-Chat Request State"]
    end
    
    subgraph "Configuration Panel"
        ModelSelect["MultiSelect Models"]
        TemperatureSlider["Temperature Control"]
        MaxTokensSlider["Max Tokens Control"]
        ToolsSection["Tools Configuration"]
        APIKeyInput["Provider API Key Input"]
    end
    
    subgraph "Chat Interface Components"
        ChatRows["ChatRow Components"]
        AddMessageBtn["Add Message Button"]
        PreviewBtn["Preview Payload Button"]
        ResetBtn["Reset Button"]
        SubmitBtn["Submit Button"]
    end
    
    PlaygroundPage --> AuthHeader
    PlaygroundPage --> MainContent
    PlaygroundPage --> ConfigSidebar
    
    MainContent --> ChatInterface
    MainContent --> LoadingState
    MainContent --> NoDataState
    MainContent --> NonChatState
    
    ConfigSidebar --> ModelSelect
    ConfigSidebar --> TemperatureSlider
    ConfigSidebar --> MaxTokensSlider
    ConfigSidebar --> ToolsSection
    ConfigSidebar --> APIKeyInput
    
    ChatInterface --> ChatRows
    ChatInterface --> AddMessageBtn
    ChatInterface --> PreviewBtn
    ChatInterface --> ResetBtn
    ChatInterface --> SubmitBtn
```

Sources: [web/components/templates/playground/playgroundPage.tsx:180-555](), [web/components/templates/playground/chatPlayground.tsx:506-647]()

## Request Flow and Data Processing

The playground processes requests through multiple stages: request loading, model configuration, prompt execution, and response handling. It supports both single and multi-model execution with latency tracking.

```mermaid
sequenceDiagram
    participant User as "User"
    participant PlaygroundPage as "PlaygroundPage"
    participant usePlaygroundPage as "usePlaygroundPage Hook"
    participant ChatPlayground as "ChatPlayground"
    participant Provider as "LLM Provider APIs"
    
    User->>PlaygroundPage: "Enter Request ID"
    PlaygroundPage->>usePlaygroundPage: "debouncedRequestId"
    usePlaygroundPage->>usePlaygroundPage: "getChat(requests)"
    usePlaygroundPage-->>PlaygroundPage: "{chat, isChat, tools, data}"
    
    User->>ChatPlayground: "Configure Models & Submit"
    ChatPlayground->>ChatPlayground: "handleSubmit(history)"
    
    loop "For Each Selected Model"
        ChatPlayground->>Provider: "API Request with Messages"
        Provider-->>ChatPlayground: "Response + Latency"
    end
    
    ChatPlayground->>ChatPlayground: "Update Chat with Responses"
    ChatPlayground-->>User: "Display Multi-Model Results"
```

Sources: [web/services/hooks/playground.tsx:103-149](), [web/components/templates/playground/chatPlayground.tsx:105-240]()

## Model Configuration and Selection

The playground supports multiple LLM providers and models, including fine-tuned models when API keys are provided. Model selection is handled through a multi-select interface with provider-specific configurations.

### Supported Providers and Models

| Provider | Configuration | Special Handling |
|----------|--------------|------------------|
| OpenAI | Temperature, Max Tokens, Tools | O1/O3 models exclude temperature/max_tokens |
| Anthropic | Temperature, Max Tokens | System messages converted to system parameter |
| Fine-tuned | User API Key Required | Fetched via `useFineTuneModels` hook |

The `playgroundModels` array from the cost package provides the base model list, which is extended with fine-tuned models when API keys are provided.

Sources: [web/components/templates/playground/playgroundPage.tsx:66-76](), [web/components/templates/playground/playgroundPage.tsx:625-655]()

## Chat Interface and Message Management

The chat interface handles complex message structures including text, images, and tool calls. Each message can be edited, minimized, copied, or deleted through the `ChatRow` component.

### Message Types and Content Handling

The system supports multiple content types within messages:

- **Text Content**: Plain string content with markdown rendering
- **Image Content**: File uploads or URL references with preview
- **Tool Calls**: Function call results with JSON formatting
- **Mixed Content**: Arrays combining text and images

```mermaid
graph TB
    subgraph "ChatRow Component States"
        ViewMode["View Mode"]
        EditMode["Edit Mode with MarkdownEditor"]
        MinimizedMode["Minimized Mode (100 chars)"]
    end
    
    subgraph "Content Type Handling"
        TextContent["Text Content"]
        ImageContent["Image Content"]
        ToolCalls["Tool Calls"]
        MixedContent["Mixed Content Array"]
    end
    
    subgraph "Message Actions"
        RoleButton["RoleButton (system/user/assistant)"]
        EditBtn["Edit Toggle"]
        MinimizeBtn["Minimize Toggle"]
        CopyBtn["Copy to Clipboard"]
        DeleteBtn["Delete Message"]
    end
    
    ChatRow --> ViewMode
    ChatRow --> EditMode
    ChatRow --> MinimizedMode
    
    ChatRow --> TextContent
    ChatRow --> ImageContent
    ChatRow --> ToolCalls
    ChatRow --> MixedContent
    
    ChatRow --> RoleButton
    ChatRow --> EditBtn
    ChatRow --> MinimizeBtn
    ChatRow --> CopyBtn
    ChatRow --> DeleteBtn
```

Sources: [web/components/templates/playground/chatRow.tsx:191-537](), [web/components/templates/playground/chatRow.tsx:288-416]()

## Tools and Function Calling

The playground supports OpenAI function calling through a tools configuration interface. Users can add, edit, and delete function definitions through the `FunctionButton` component.

### Function Tool Management

Tools are managed as `ChatCompletionTool[]` objects with the following capabilities:

- **Add Default Tool**: Inserts a weather function template
- **Edit Function**: JSON editor with validation via `MarkdownEditor`
- **Delete Function**: Removes tool from current tools array
- **Validation**: Ensures valid JSON before saving

The default tool template demonstrates the expected structure:

```typescript
{
  type: "function",
  function: {
    name: "get_current_weather",
    description: "Get the current weather in a given location",
    parameters: {
      type: "object",
      properties: {
        location: { type: "string", description: "The city and state, e.g. San Francisco, CA" },
        unit: { type: "string", enum: ["celsius", "fahrenheit"] }
      },
      required: ["location"]
    }
  }
}
```

Sources: [web/components/templates/playground/playgroundPage.tsx:457-525](), [web/components/templates/playground/functionButton.tsx:1-88]()

## Provider Integration and API Endpoints

The playground integrates with multiple LLM providers through dedicated API endpoints that handle authentication, request formatting, and response processing.

### OpenAI Integration

The OpenAI integration supports both standard and fine-tuned models through the `/api/open_ai/chat` endpoint:

**Request Processing:**
- Authentication via `getSSRHeliconeAuthClient`
- API key resolution (user-provided → admin → environment)
- Special handling for O1/O3 models (no temperature/max_tokens)
- Request routing through Helicone proxy

**Headers Configuration:**
```typescript
defaultHeaders: {
  "OpenAI-Organization": "",
  "Helicone-Property-Tag": "experiment",
  "Helicone-Auth": `Bearer ${process.env.TEST_HELICONE_API_KEY}`,
  "user": user.data.id,
  "Helicone-Property-RequestId": requestId,
}
```

### Anthropic Integration

The Anthropic integration handles system message conversion and message filtering through `/api/anthropic/chat`:

**Message Processing:**
- System messages extracted and passed as `system` parameter
- Message array filtered to remove system role messages
- Temperature and max_tokens always included (no special model handling)

Sources: [web/pages/api/open_ai/chat/index.ts:1-86](), [web/pages/api/anthropic/chat/index.ts:1-103](), [web/services/lib/providers/openAI.ts:1-45](), [web/services/lib/providers/anthropic.ts:1-31]()

## Access Control and Feature Gating

The playground is restricted to paid tier users and includes demo account protection. Access control is enforced at multiple levels:

### Tier-Based Access

```typescript
const hasAccess = useMemo(() => {
  return org?.currentOrg?.tier != "free";
}, [org?.currentOrg?.tier]);
```

When access is denied, users see a `FeatureUpgradeCard` with playground preview and upgrade prompts.

### API Endpoint Protection

Both OpenAI and Anthropic endpoints include:
- User authentication via `getSSRHeliconeAuthClient`
- Demo email blocking (`DEMO_EMAIL` constant)
- Unauthorized request rejection with 401 status

Sources: [web/components/templates/playground/playgroundPage.tsx:90-93](), [web/components/templates/playground/playgroundPage.tsx:180-193](), [web/pages/api/open_ai/chat/index.ts:17-26](), [web/pages/api/anthropic/chat/index.ts:58-65]()

---

