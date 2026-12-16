<!-- source: DeepWiki mcp.deepwiki.com · repo ai-shifu/ChatALL · page 3 Bot System · fetched 2026-11-19 -->

# Bot System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bots/Bot.js](src/bots/Bot.js)
- [src/bots/SparkBot.js](src/bots/SparkBot.js)

</details>



The Bot System is the core architecture that enables ChatALL to communicate with multiple AI services simultaneously. It provides a unified interface for sending prompts to various AI models and processing their responses, whether they are web-based services or API-based models.

For information about creating new bot integrations, see [Adding New Bots](#5.2).

## Overview

The Bot System consists of a base class hierarchy, a bot registry, message handling mechanisms, and integration with the state management system. It supports different types of AI services through specialized bot implementations while maintaining a consistent interface for the rest of the application.

### System Architecture Diagram

```mermaid
graph TD
    User["User"] -->|"enters prompt"| ChatInterface["Chat Interface"]
    ChatInterface -->|"sendPrompt action"| VuexStore["Vuex Store"]
    VuexStore -->|"calls all[]"| BotsIndex["bots/index.js"]
    BotsIndex -->|"returns instances"| BotInstances["Bot.getInstance()"]
    VuexStore -->|"calls sendPrompt()"| BotInstances
    
    BotInstances -->|"calls _sendPrompt()"| ConcreteBot["SparkBot, OpenAIAPIBot, etc."]
    ConcreteBot -->|"HTTP/SSE requests"| AIServices["External AI APIs"]
    AIServices -->|"streaming response"| ConcreteBot
    ConcreteBot -->|"onUpdateResponse()"| VuexStore
    VuexStore -->|"reactive updates"| ChatInterface
    
    subgraph "Bot Registry (bots/index.js)"
        AllBots["all[] array"]
        BotTags["botTags object"]
        GetBotByClassName["getBotByClassName()"]
    end
    
    subgraph "Base Classes"
        BotJS["Bot.js"]
        LangChainBot["LangChainBot.js"]  
        GradioBot["GradioBot.js"]
    end
    
    BotsIndex -->|"exports"| AllBots
    BotsIndex -->|"exports"| BotTags
    BotsIndex -->|"exports"| GetBotByClassName
```

Sources:
- [src/bots/index.js:1-239]()
- [src/bots/Bot.js:1-307]()
- [src/bots/SparkBot.js:1-131]()

## Bot Class Hierarchy

The Bot System is built around a class hierarchy that defines common behavior while allowing specialized implementations for different AI services.

### Bot Class Hierarchy

```mermaid
classDiagram
    class Bot {
        +static _brandId: string
        +static _className: string  
        +static _model: string
        +static _logoFilename: string
        +static _isDarkLogo: boolean
        +static _loginUrl: string
        +static _userAgent: string
        +static _lock: AsyncLock
        +static _isAvailable: boolean
        +static _settingsComponent: string
        +static _outputFormat: string
        +disabled: boolean
        +getInstance()
        +getLogo()
        +getBrandName()
        +getModelName() 
        +getFullname()
        +sendPrompt(prompt, onUpdateResponse, callbackParam)
        +_sendPrompt(prompt, onUpdateResponse, callbackParam)*
        +checkAvailability()
        +_checkAvailability()*
        +createChatContext()
        +getChatContext(createIfNotExists)
        +setChatContext(context)
        +acquireLock(key, lockedFn, onLockUnavailable)
    }
    
    class SparkBot {
        +static _brandId: "spark"
        +static _className: "SparkBot"
        +static _logoFilename: "spark-logo.png"
        +static _loginUrl: "https://xinghuo.xfyun.cn/"
        +static _lock: AsyncLock
        +getGtToken()
        +_checkAvailability()
        +createChatContext()
        +_sendPrompt(prompt, onUpdateResponse, callbackParam)
    }
    
    class LoginError {
        +name: "LoginError"
        +message: string
    }
    
    Bot <|-- SparkBot
    Error <|-- LoginError
```

Sources:
- [src/bots/Bot.js:5-307]()
- [src/bots/SparkBot.js:8-131]()

### Base Bot Class

The `Bot` class in [src/bots/Bot.js:5-307]() provides the foundation for all bot implementations. It defines static properties, abstract methods, and common functionality.

#### Static Properties

| Property | Type | Purpose | Example |
|----------|------|---------|---------|
| `_brandId` | string | i18n key for bot name | `"spark"` |
| `_className` | string | Class identifier | `"SparkBot"` |
| `_model` | string | Model identifier | `"text-davinci-002"` |
| `_logoFilename` | string | Logo file in public/bots/ | `"spark-logo.png"` |
| `_loginUrl` | string | Login page URL | `"https://xinghuo.xfyun.cn/"` |
| `_lock` | AsyncLock | Concurrency control | `new AsyncLock()` |
| `_isAvailable` | boolean | Availability status | `true/false` |
| `_settingsComponent` | string | Settings Vue component | `"SparkBotSettings.vue"` |

#### Core Methods

The `sendPrompt()` method [src/bots/Bot.js:172-218]() orchestrates the entire prompt sending flow:

1. **Availability Check**: Uses `isAvailable()` to verify bot status
2. **Lock Acquisition**: Calls `acquireLock()` for concurrent request management
3. **Delegate to Implementation**: Calls abstract `_sendPrompt()` method
4. **Error Handling**: Wraps errors with user-friendly messages using `wrapCollapsedSection()`

Abstract methods that subclasses must implement:
- `_sendPrompt(prompt, onUpdateResponse, callbackParam)` [src/bots/Bot.js:167-169]()
- `_checkAvailability()` [src/bots/Bot.js:231-233]()

#### Example Implementation (SparkBot)

```mermaid
sequenceDiagram
    participant User as "User"
    participant SparkBot as "SparkBot"
    participant XinghuoAPI as "xinghuo.xfyun.cn"
    participant SSE as "SSE Stream"
    
    User->>SparkBot: "_sendPrompt(prompt)"
    SparkBot->>SparkBot: "getChatContext()"
    SparkBot->>SparkBot: "getGtToken()"
    SparkBot->>XinghuoAPI: "POST /iflygpt-chat/u/chat_message/chat"
    XinghuoAPI->>SSE: "SSE stream"
    
    loop "Stream Response"
        SSE->>SparkBot: "event.data"
        SparkBot->>SparkBot: "Buffer.from(event.data, 'base64')"
        SparkBot->>User: "onUpdateResponse(callbackParam, {content, done: false})"
    end
    
    SSE->>SparkBot: "<end>"
    SparkBot->>User: "onUpdateResponse(callbackParam, {done: true})"
```

Sources:
- [src/bots/Bot.js:5-307]()
- [src/bots/SparkBot.js:8-131]()

## Bot Registry

The bot registry manages all available bot implementations and provides methods to access and categorize them.

```mermaid
graph TD
    BotRegistry["Bot Registry (bots/index.js)"]
    BotRegistry -->|"registers"| AllBots["all[] Array"]
    BotRegistry -->|"exports"| BotTags["botTags Categories"]
    
    subgraph "Bot Instances"
        OpenAIAPIBot["OpenAI API Bots"]
        BingChatBot["Bing Chat Bots"]
        ClaudeAPIBot["Claude API Bots"]
        OtherBots["Other Bots"]
    end
    
    AllBots -->|"contains"| OpenAIAPIBot
    AllBots -->|"contains"| BingChatBot
    AllBots -->|"contains"| ClaudeAPIBot
    AllBots -->|"contains"| OtherBots
    
    subgraph "Bot Categories"
        FreeBots["Free Bots"]
        PaidBots["Paid Bots"]
        APIBots["API Bots"]
        OpenSourceBots["Open Source Bots"]
    end
    
    BotTags -->|"contains"| FreeBots
    BotTags -->|"contains"| PaidBots
    BotTags -->|"contains"| APIBots
    BotTags -->|"contains"| OpenSourceBots
```

The bot registry in ChatALL:

1. Creates singleton instances of all available bots
2. Provides a method (`getBotByClassName`) to retrieve bots by their class name
3. Categorizes bots by type (free, paid, API, open source, etc.)
4. Handles bot disabling when needed

Sources:
- [src/bots/index.js:1-239]()

## Communication Flow

When a user sends a prompt, the following sequence occurs within the Bot System:

### Communication Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant ChatInterface as "Chat Interface"
    participant VuexStore as "Vuex Store"  
    participant BotsIndex as "bots/index.js"
    participant BotInstance as "Bot.sendPrompt()"
    participant ConcreteBot as "SparkBot._sendPrompt()"
    participant AIService as "xinghuo.xfyun.cn"
    
    User->>ChatInterface: "Enter prompt"
    ChatInterface->>VuexStore: "dispatch('sendPrompt', prompt)"
    VuexStore->>BotsIndex: "bots.all.filter(enabled)"
    BotsIndex-->>VuexStore: "selected bot instances"
    
    loop "For each enabled bot"
        VuexStore->>BotInstance: "bot.sendPrompt(prompt, onUpdateResponse, callbackParam)"
        BotInstance->>BotInstance: "isAvailable() check"
        BotInstance->>BotInstance: "acquireLock('sendPrompt', ...)"
        BotInstance->>ConcreteBot: "_sendPrompt(prompt, onUpdateResponse, callbackParam)"
        ConcreteBot->>AIService: "SSE POST request"
        
        loop "Stream response chunks"
            AIService-->>ConcreteBot: "event.data (base64)"
            ConcreteBot->>ConcreteBot: "Buffer.from(event.data, 'base64')"
            ConcreteBot-->>VuexStore: "onUpdateResponse(callbackParam, {content, done: false})"
            VuexStore-->>ChatInterface: "reactive state update"
        end
        
        AIService-->>ConcreteBot: "event.data === '<end>'"
        ConcreteBot-->>VuexStore: "onUpdateResponse(callbackParam, {done: true})"
    end
```

The `onUpdateResponse` callback pattern allows real-time streaming updates to the UI without blocking the main thread.

Sources:
- [src/bots/Bot.js:172-218]()
- [src/bots/SparkBot.js:64-129]()

## Chat Context Management

The Bot System handles persistence of conversation context for multi-turn interactions with AI services. Each bot can define its own structure for context.

### Chat Context Management

```mermaid
graph TD
    BotGetChatContext["Bot.getChatContext()"] -->|"reads from"| ChatsGetCurrentChat["Chats.getCurrentChat()"]
    ChatsGetCurrentChat -->|"returns chat.contexts[className]"| ExistingContext["Existing Context"]
    BotGetChatContext -->|"if null, calls"| BotCreateChatContext["Bot.createChatContext()"]
    
    BotCreateChatContext -->|"SparkBot: POST /create-chat-list"| XinghuoAPI["xinghuo.xfyun.cn"]
    XinghuoAPI -->|"returns response.data.id"| ChatId["Chat ID"]
    ChatId -->|"stored via"| BotSetChatContext["Bot.setChatContext()"]
    
    BotSetChatContext -->|"commit('setChatContext')"| VuexStore["Vuex Store"]  
    VuexStore -->|"updates chat.contexts[botClassname]"| IndexedDB["IndexedDB"]
    
    ExistingContext -->|"used in"| SendPrompt["_sendPrompt()"]
    ChatId -->|"used in"| SendPrompt
```

#### Context Structure by Bot Type

| Bot Type | Context Structure | Example |
|----------|------------------|---------|
| SparkBot | Chat ID (integer) | `42` |
| OpenAIAPIBot | Conversation array | `[{role: "user", content: "..."}, ...]` |
| BingChatBot | Conversation object | `{conversationId: "...", clientId: "..."}` |

The `getChatContext()` method [src/bots/Bot.js:254-263]() automatically creates new contexts when `createIfNotExists=true`.

Sources:
- [src/bots/Bot.js:254-274]()
- [src/bots/SparkBot.js:32-44]()

## Bot Types

ChatALL implements various bot types to interact with different AI services:

### 1. API-Based Bots

Typically extend `LangChainBot` and use API keys to communicate with AI services.

Examples:
- OpenAI API bots
- Claude API bots
- Gemini API bots

These bots handle API authentication, rate limiting, and streaming responses directly from the service APIs.

### 2. Web-Based Bots

Use browser interactions to communicate with AI services that don't have public APIs.

Examples:
- Bing Chat (Microsoft Copilot)
- ChatGPT via web interface
- Claude via web interface

These bots often require more complex interaction patterns, including browser session management and HTML parsing.

### 3. Specialized Bots

Bots with unique requirements that don't fit into the above categories.

Examples:
- Gradio App Bot (for connecting to Hugging Face Spaces)
- Custom protocol bots

### Bot Registry Structure

The bot registry in [src/bots/index.js:1-239]() exports several key structures:

#### Main Exports

```mermaid
graph TD
    BotsIndex["bots/index.js"] -->|"exports"| AllArray["all[]"]
    BotsIndex -->|"exports"| BotTags["botTags{}"]
    BotsIndex -->|"exports"| GetBotByClassName["getBotByClassName()"]
    
    AllArray -->|"contains instances"| BotInstances["Bot.getInstance() calls"]
    BotTags -->|"categorizes by"| Categories["free, paid, api, openSource, madeInChina"]
    GetBotByClassName -->|"finds by"| ClassName["bot._className property"]
    
    subgraph "Bot Categories"
        Free["botTags.free[]"]
        Paid["botTags.paid[]"] 
        API["botTags.api[]"]
        OpenSource["botTags.openSource[]"]
        MadeInChina["botTags.madeInChina[]"]
    end
    
    Categories -->|"includes"| Free
    Categories -->|"includes"| Paid
    Categories -->|"includes"| API
    Categories -->|"includes"| OpenSource
    Categories -->|"includes"| MadeInChina
```

#### Bot Categories in `botTags`

| Category | Description | Bot Classes |
|----------|-------------|-------------|
| `free` | No payment required | `BingChatBot`, `HuggingChatBot`, `LMSYSBot` |
| `paid` | Requires subscription | `ChatGPTBot`, `ClaudeBot` |
| `api` | Uses official APIs | `OpenAIAPIBot`, `ClaudeAPIBot`, `GeminiAPIBot` |
| `openSource` | Open source models | `HuggingChatBot`, `GradioAppBot` |
| `madeInChina` | Chinese AI services | `SparkBot`, `QianWenBot`, `ERNIEBot` |

The `getBotByClassName(className)` function provides lookup by the static `_className` property.

Sources:
- [src/bots/index.js:1-239]()

## Integration with UI and State Management

The Bot System integrates with the application's UI through Vuex state management:

```mermaid
graph TD
    UI["UI Components"] -->|"trigger"| Actions["Vuex Actions"]
    Actions -->|"commit"| Mutations["Vuex Mutations"]
    Actions -->|"call"| BotSystem["Bot System"]
    BotSystem -->|"update"| Mutations
    Mutations -->|"change"| State["Vuex State"]
    State -->|"reflect in"| UI
    
    subgraph "Bot-Related State"
        Messages["Messages"]
        BotSettings["Bot Settings"]
        BotAvailability["Bot Availability"]
        ChatContexts["Chat Contexts"]
    end
    
    State -.->|"includes"| BotRelatedState["Bot-Related State"]
    BotRelatedState -.->|"contains"| Messages
    BotRelatedState -.->|"contains"| BotSettings
    BotRelatedState -.->|"contains"| BotAvailability
    BotRelatedState -.->|"contains"| ChatContexts
```

The main integration points include:

1. Bot settings are stored in Vuex and accessed through settings components
2. Bot availability is checked and updated in the store
3. Messages are stored and updated through Vuex actions and mutations
4. Chat contexts are persisted in the store and database

Sources:
- [src/store/index.js:25-143]()
- [src/components/SettingsModal.vue:144-174]()
- [src/App.vue:1-424]()

## Bot Settings

Each bot has a dedicated settings component for configuring its behavior. The settings are accessed through the settings modal and stored in the Vuex store.

```mermaid
graph TD
    SettingsModal["SettingsModal"] -->|"contains"| BotSettingsTabs["Bot Settings Tabs"]
    BotSettingsTabs -->|"includes"| OpenAISettings["OpenAI API Settings"]
    BotSettingsTabs -->|"includes"| ClaudeSettings["Claude API Settings"]
    BotSettingsTabs -->|"includes"| BingSettings["Bing Chat Settings"]
    BotSettingsTabs -->|"includes"| OtherSettings["Other Bot Settings"]
    
    BotSettingsTabs -->|"interacts with"| VuexStore["Vuex Store"]
    VuexStore -->|"stores"| APIKeys["API Keys"]
    VuexStore -->|"stores"| BotConfigurations["Bot Configurations"]
    VuexStore -->|"stores"| UserPreferences["User Preferences"]
```

Example of bot settings management:

```javascript
// In a bot settings component
computed: {
  ...mapState(["openaiApi"]),
  apiKey: {
    get() {
      return this.openaiApi.apiKey;
    },
    set(value) {
      this.$store.commit("setOpenaiApi", { apiKey: value });
    }
  }
}
```

Sources:
- [src/components/SettingsModal.vue:144-174]()
- [src/components/BotSettings/ChatGPTBotSettings.vue:1-59]()

## Internationalization

The Bot System supports internationalization for bot names, model names, and error messages through the i18n system:

```mermaid
graph TD
    Bot["Bot Class"] -->|"uses"| I18n["i18n System"]
    I18n -->|"loads"| Translations["Translation Files"]
    Translations -->|"contain"| BotNames["Bot Names"]
    Translations -->|"contain"| ModelNames["Model Names"]
    Translations -->|"contain"| ErrorMessages["Error Messages"]
    
    subgraph "Translation Files"
        EN["en.json"]
        ZH["zh.json"]
        OtherLang["Other Languages"]
    end
```

Bot-related translations are organized by bot brand ID:

```json
{
  "bot": {
    "notAvailable": "The bot is not available because not login or not configured correctly.",
    "waiting": "Waiting for other { botName } request(s) to complete..."
  },
  "openaiApi": {
    "name": "OpenAI API",
    "gpt-35-turbo": "gpt-3.5-turbo",
    "gpt-4": "gpt-4"
  }
}
```

Sources:
- [src/i18n/locales/en.json:95-105]()
- [src/i18n/locales/zh.json:95-105]()
- [src/i18n/index.js:1-46]()

## Error Handling

The Bot System includes comprehensive error handling to manage common issues like:

1. Authentication failures
2. Rate limiting
3. Network errors
4. Service unavailability

Errors are presented to users with appropriate context and guidance:

### Error Handling

```mermaid
graph TD
    BotSendPrompt["Bot.sendPrompt()"] -->|"try/catch"| ErrorHandling["Error Handling"]
    ErrorHandling -->|"instanceof LoginError"| LoginError["LoginError class"]
    ErrorHandling -->|"other errors"| GenericError["Generic Error"]
    
    LoginError -->|"creates message"| LoginMessage["error.requireLogin i18n"]
    LoginMessage -->|"includes"| LoginHyperlink["getLoginHyperlink()"]
    LoginHyperlink -->|"creates"| TargetWindow["target='innerWindow'"]
    
    GenericError -->|"calls"| WrapCollapsedSection["wrapCollapsedSection()"]
    WrapCollapsedSection -->|"creates"| ErrorDetails["<details><summary>Error</summary><pre>"]
    
    LoginMessage -->|"calls"| OnUpdateResponse["onUpdateResponse(callbackParam, {content, done: true})"]
    ErrorDetails -->|"calls"| OnUpdateResponse
```

#### Error Types and Handling

| Error Type | Handler | Output |
|------------|---------|--------|
| `LoginError` | [src/bots/Bot.js:206-210]() | Login prompt with clickable URL |
| Network/SSE errors | [src/bots/Bot.js:285-293]() | Cloudflare challenge detection |
| Generic errors | [src/bots/Bot.js:276-283]() | Collapsible error section |

#### LoginError Class

The `LoginError` class [src/bots/Bot.js:301-306]() extends the built-in `Error` class with a specific `name` property for `instanceof` checks.

Example from SparkBot error handling:
```javascript
// In SparkBot._sendPrompt()
if (chatId === 0) {
  reject(new Error(i18n.global.t("bot.failedToCreateConversation")));
}
```

Sources:
- [src/bots/Bot.js:204-218]()
- [src/bots/Bot.js:276-306]()
- [src/bots/SparkBot.js:69-71]()

## Conclusion

The Bot System is a flexible and extensible architecture that allows ChatALL to connect to a wide variety of AI services. Its key strengths include:

1. A unified interface for diverse AI services
2. Support for both API and web-based models
3. Robust error handling and user feedback
4. Integration with the application state management
5. Internationalization support

This architecture makes it straightforward to add new bot integrations as new AI services become available.

---

