<!-- source: DeepWiki mcp.deepwiki.com · repo ai-shifu/ChatALL · page 4 User Guide · fetched 2026-11-19 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/BotSettings/AzureOpenAIAPIBotSettings.vue](src/components/BotSettings/AzureOpenAIAPIBotSettings.vue)
- [src/components/BotSettings/CommonBotSettings.vue](src/components/BotSettings/CommonBotSettings.vue)
- [src/components/BotSettings/GradioAppBotSettings.vue](src/components/BotSettings/GradioAppBotSettings.vue)
- [src/components/BotSettings/OpenAIAPIBotSettings.vue](src/components/BotSettings/OpenAIAPIBotSettings.vue)
- [src/components/BotSettings/PhindBotSettings.vue](src/components/BotSettings/PhindBotSettings.vue)
- [src/components/BotSettings/WenxinQianfanBotSettings.vue](src/components/BotSettings/WenxinQianfanBotSettings.vue)
- [src/components/BotSettings/settings.const.js](src/components/BotSettings/settings.const.js)

</details>



This guide covers how to use ChatALL effectively, explaining the interface, features, and workflows to help you get the most out of the application. ChatALL allows you to send prompts to multiple AI bots simultaneously, compare their responses, and manage your conversations.

For information about developing or extending ChatALL, see the [Development Guide](#5).

## Interface Overview

ChatALL's interface is designed to make it easy to interact with multiple AI bots simultaneously:

```mermaid
graph TB
    subgraph "ChatALL Main Interface"
        HeaderBar["Header Bar"]
        ChatMessagesArea["Chat Messages Area"]
        FooterBar["Footer Bar (User Input)"]
        ChatDrawer["Chat Drawer (Multiple Chats)"]
    end
    
    HeaderBar --> FindBtn["Find Button"]
    HeaderBar --> ClearMessagesBtn["Clear Messages Button"]
    HeaderBar --> SettingsBtn["Settings Button"]
    HeaderBar --> ShortcutGuideBtn["Shortcut Guide Button"]
    HeaderBar --> ChatDrawerBtn["Chat Drawer Toggle"]
    HeaderBar --> ColumnView["Column View Selectors"]
    
    ChatMessagesArea --> UserPrompt["User Prompt"]
    ChatMessagesArea --> BotResponses["Bot Responses"]
    ChatMessagesArea --> ResponseActions["Response Actions (Highlight/Delete)"]
    
    FooterBar --> PromptTextarea["Prompt Textarea"]
    FooterBar --> SendPromptBtn["Send Prompt Button"]
    FooterBar --> BotLogos["Bot Selection Icons"]
    FooterBar --> BotsMenuBtn["Bots Menu Button"]
    FooterBar --> PromptManagementBtn["Prompt Management"]
    
    ChatDrawer --> NewChatListItem["New Chat Button"]
    ChatDrawer --> ChatDrawerItems["Chat List Items"]
```

Sources: [src/components/Footer/FooterBar.vue:1-531](), [src/components/Footer/BotsMenu.vue:1-146](), [src/components/ChatDrawer/ChatDrawer.vue:1-113]()

## Basic Usage

### Sending Prompts and Receiving Responses

The primary workflow in ChatALL involves these steps:

```mermaid
sequenceDiagram
    participant User
    participant FooterBar as "FooterBar.vue"
    participant Store as "Vuex Store"
    participant Bots as "Bot Instances"
    participant AI as "AI Services"
    
    User->>FooterBar: Type prompt in PromptTextarea
    User->>FooterBar: Select bots via BotLogo components
    User->>FooterBar: Click SendPromptBtn/Press Enter
    
    FooterBar->>Store: dispatch("sendPrompt")
    Note over Store: Prompt and bot list passed to store
    
    Store->>Bots: For each selected bot
    
    loop Each Bot
        Bots->>AI: Send prompt to API/Web
        AI-->>Bots: Stream responses
        Bots-->>Store: Update responses in store
        Store-->>User: Display in ChatMessagesArea
    end
```

1. Type your question or request in the text area at the bottom of the window
2. Select which AI bots to use by clicking their icons in the footer bar
3. Click "Send Prompt" or press Enter
4. View the responses as they stream in from each selected bot

Sources: [src/components/Footer/FooterBar.vue:270-301]()

## Bot Settings and Configuration

ChatALL provides comprehensive configuration options for each bot through its settings system. To access bot settings, click the settings button in the header bar and navigate to the specific bot you want to configure.

### Settings System Architecture

The settings system is built around a common interface that supports multiple input types:

```mermaid
graph TB
    subgraph "Bot Settings Architecture"
        CommonBotSettings["CommonBotSettings.vue"]
        SettingsConst["settings.const.js"]
        BotSpecificSettings["Bot-Specific Settings"]
    end
    
    subgraph "Setting Types (Type enum)"
        TypeText["Type.Text (0)"]
        TypeSlider["Type.Slider (1)"]
        TypeSelect["Type.Select (2)"]
        TypeCombobox["Type.Combobox (3)"]
        TypeCheckbox["Type.Checkbox (4)"]
    end
    
    subgraph "Bot Settings Components"
        OpenAISettings["OpenAIAPIBotSettings.vue"]
        AzureSettings["AzureOpenAIAPIBotSettings.vue"]
        WenxinSettings["WenxinQianfanBotSettings.vue"]
        GradioSettings["GradioAppBotSettings.vue"]
        PhindSettings["PhindBotSettings.vue"]
    end
    
    CommonBotSettings --> SettingsConst
    SettingsConst --> TypeText
    SettingsConst --> TypeSlider
    SettingsConst --> TypeSelect
    SettingsConst --> TypeCombobox
    SettingsConst --> TypeCheckbox
    
    BotSpecificSettings --> OpenAISettings
    BotSpecificSettings --> AzureSettings
    BotSpecificSettings --> WenxinSettings
    BotSpecificSettings --> GradioSettings
    BotSpecificSettings --> PhindSettings
    
    OpenAISettings --> CommonBotSettings
    AzureSettings --> CommonBotSettings
    WenxinSettings --> CommonBotSettings
    GradioSettings --> CommonBotSettings
    PhindSettings --> CommonBotSettings
```

Sources: [src/components/BotSettings/CommonBotSettings.vue:1-189](), [src/components/BotSettings/settings.const.js:1-8]()

### Common Setting Types

Each bot can use different types of configuration inputs:

| Setting Type | Purpose | Example Use Cases |
|-------------|---------|-------------------|
| `Type.Text` | Text input fields | API keys, URLs, deployment names |
| `Type.Slider` | Numeric sliders with min/max | Temperature (0-2), past rounds (0-10) |
| `Type.Select` | Dropdown selection | Model selection, conversation modes |
| `Type.Combobox` | Editable dropdown | Custom model names with suggestions |
| `Type.Checkbox` | Boolean toggles | Feature enable/disable flags |

Sources: [src/components/BotSettings/settings.const.js:1-8](), [src/components/BotSettings/CommonBotSettings.vue:10-101]()

### API-Based Bot Configuration

For bots that use official APIs, you typically need to configure:

#### OpenAI API Bot Settings
- **API Key**: Your OpenAI API key (format: `sk-...`)
- **Temperature**: Response randomness (0.0 = deterministic, 2.0 = very random)
- **Past Rounds**: Number of previous conversation rounds to include (0-10)
- **Alternative URL**: Custom API endpoint for proxies or compatible services

#### Azure OpenAI API Settings
- **Azure API Key**: Your Azure OpenAI resource key
- **Instance Name**: Azure OpenAI resource instance name
- **Deployment Name**: Model deployment name in Azure
- **API Version**: Azure OpenAI API version to use
- **Temperature**: Response randomness (0.0-2.0)
- **Past Rounds**: Conversation context length (0-10)

#### Chinese AI Services (Example: Wenxin Qianfan)
- **API Key**: Service API key
- **Secret Key**: Service secret key for authentication
- **Past Rounds**: Context window size (0-10)

Sources: [src/components/BotSettings/OpenAIAPIBotSettings.vue:17-54](), [src/components/BotSettings/AzureOpenAIAPIBotSettings.vue:16-64](), [src/components/BotSettings/WenxinQianfanBotSettings.vue:15-40]()

### Web-Based Bot Configuration

Some bots access services through web interfaces and require different configuration:

#### Gradio App Bot Settings
- **URL**: Gradio application URL (e.g., `https://*.hf.space`, `http://127.0.0.1:7861`)
- **Function Index**: Gradio function index to call (typically `0`)

#### Model Selection Bots
Some services allow model selection:
- **Model**: Choose from available models (e.g., "Phind Model", "GPT-3.5-Turbo", "GPT-4")

Sources: [src/components/BotSettings/GradioAppBotSettings.vue:16-33](), [src/components/BotSettings/PhindBotSettings.vue:15-22]()

### Configuration Best Practices

1. **API Keys**: Store your API keys securely. ChatALL stores them locally and marks them as secrets in the UI
2. **Temperature Settings**: Start with 0.7-1.0 for balanced responses. Use lower values (0.0-0.3) for factual queries, higher values (1.0-2.0) for creative tasks
3. **Past Rounds**: Higher values provide better context but use more tokens. Start with 3-5 rounds for most conversations
4. **Alternative URLs**: Use custom endpoints for proxy services or self-hosted models that implement OpenAI-compatible APIs

### Settings Persistence

Bot settings are automatically saved to your local configuration and persist between sessions. The `CommonBotSettings` component handles:
- Real-time validation of slider inputs
- Automatic saving to Vuex store via mutation types (e.g., `setOpenaiApi`, `setAzureOpenaiApi`)
- Localized setting titles and descriptions through the i18n system

Sources: [src/components/BotSettings/CommonBotSettings.vue:132-142](), [src/components/BotSettings/CommonBotSettings.vue:168-182]()

### Bot Selection

You can control which bots receive your prompts:

1. **Quick Selection**: Click bot icons in the footer to toggle them on/off
2. **Bots Menu**: Click the three dots icon to see all available bots
3. **Keyboard Shortcuts**: Use Ctrl+1 through Ctrl+9 to toggle favorite bots
4. **Context Menu**: Right-click in the bot area for options to enable/disable all bots

Sources: [src/components/Footer/FooterBar.vue:85-102](), [src/components/Footer/BotsMenu.vue:1-146](), [src/components/ShortcutGuide/shortcut.const.js:140-210]()

### Working with Responses

Each bot response appears in the chat area. You can:

- **Highlight** a useful response by hovering over it and clicking the star icon
- **Delete** an unwanted response using the trash icon
- **Copy** response text using the copy icon
- **Compare** responses side-by-side using the column view options (1, 2, or 3 columns)

Sources: [README.md:75-76]()

## Managing Chats

ChatALL supports multiple conversation threads:

```mermaid
graph TB
    subgraph "Chat Management System"
        ChatDrawer["ChatDrawer.vue"]
        ChatDrawerItem["ChatDrawerItem.vue"]
        Store["Vuex Store (currentChatIndex)"]
        DB["IndexedDB (Chats/Messages)"]
    end
    
    ChatDrawer --> NewChatBtn["New Chat Button"]
    ChatDrawer --> ChatItems["Chat Items List"]
    
    ChatItems --> ChatDrawerItem
    ChatDrawerItem --> EditChat["Edit Button (Rename)"]
    ChatDrawerItem --> DeleteChat["Delete Button"]
    
    ChatDrawerItem --> Store
    Store --> DB
    
    User --> ChatDrawerItem
    ChatDrawerItem --"selectChat()"--> Store
    NewChatBtn --"onAddChat()"--> Store
    Store --"Updated Chat List"--> ChatDrawer
```

### Creating and Switching Chats

1. Open the chat drawer by clicking the drawer icon in the header or pressing Ctrl+D
2. Create a new chat by clicking "New Chat" or pressing Ctrl+N
3. Switch between chats by clicking on them in the drawer

Sources: [src/components/ChatDrawer/ChatDrawer.vue:1-113](), [src/components/ChatDrawer/ChatDrawerItem.vue:1-135](), [src/components/ShortcutGuide/shortcut.const.js:67-84]()

### Editing and Deleting Chats

- **Rename**: Click the pencil icon next to a chat, enter a new name, and confirm
- **Delete**: Click the trash icon next to a chat and confirm deletion

Note: The first prompt you send in a new chat will automatically become its title unless you manually rename it.

Sources: [src/components/ChatDrawer/ChatDrawerItem.vue:1-135](), [src/components/Footer/FooterBar.vue:411-420]()

## Prompt Management

ChatALL allows you to save and reuse prompts:

```mermaid
graph TB
    subgraph "Prompt Management System"
        PromptMgmtBtn["PromptManagementBtn"]
        PromptModal["PromptModal.vue"]
        Store["Vuex Store (prompts)"]
    end
    
    PromptMgmtBtn --> PromptModal
    PromptModal --> Search["Search Field"]
    PromptModal --> PromptList["Prompt List (DataTable)"]
    PromptModal --> AddBtn["Add Prompt Button"]
    PromptModal --> LanguageSelect["Language Selector"]
    
    PromptList --> UsePrompt["Click to Use"]
    PromptList --> EditPrompt["Edit Button"]
    PromptList --> PinPrompt["Pin/Star Button"]
    PromptList --> DeletePrompt["Delete Button"]
    
    AddBtn --> AddEditDialog["Add/Edit Dialog"]
    EditPrompt --> AddEditDialog
    
    AddEditDialog --> Store
    Store --> PromptList
```

### Saving and Using Prompts

1. Click the prompt management button (next to the text area) or press Ctrl+P
2. To add a new prompt:
   - Click "Add Prompt"
   - Enter a title and prompt text
   - Click "Done"
3. To use a saved prompt:
   - Find it in the list (you can search or filter by language)
   - Click on it to insert into the input field

### Managing Prompts

- **Pin**: Click the star icon to pin/unpin a prompt (pinned prompts appear at the top)
- **Edit**: Click the pencil icon to modify a prompt
- **Delete**: Click the trash icon to remove a prompt
- **Filter by Language**: Use the language selector to show prompts in a specific language

Sources: [src/components/PromptModal.vue:1-288](), [src/components/Footer/FooterBar.vue:107-113](), [src/components/ShortcutGuide/shortcut.const.js:86-94]()

## Advanced Features

### Keyboard Shortcuts

ChatALL provides numerous keyboard shortcuts for efficient operation:

| Action | Shortcut |
|--------|----------|
| Show all shortcuts | Ctrl+/ or Cmd+/ |
| Focus prompt textarea | Ctrl+K or Cmd+K |
| Find in chat | Ctrl+F or Cmd+F |
| Clear messages | Ctrl+E or Cmd+E |
| Settings | Ctrl+, or Cmd+, |
| Toggle bot menu | Ctrl+Tab |
| Toggle chat drawer | Ctrl+D or Cmd+D |
| New chat | Ctrl+N or Cmd+N |
| Prompt management | Ctrl+P or Cmd+P |
| Browse prompt history | Ctrl+↑/↓ or Cmd+↑/↓ |
| Column view (1/2/3) | F1 / F2 / F3 |
| Toggle favorite bots 1-9 | Ctrl+1 through Ctrl+9 |

Press Ctrl+/ (or Cmd+/ on macOS) to see all available shortcuts with visual guides.

Sources: [src/components/ShortcutGuide/shortcut.const.js:1-211](), [src/components/ShortcutGuide/ShortcutGuide.vue:1-129](), [README.md:80]()

### Multi-Column View

Change how responses are displayed:
- Click the column buttons in the header
- Use F1, F2, or F3 function keys
- This allows for easier side-by-side comparison of responses

Sources: [src/components/ShortcutGuide/shortcut.const.js:119-138](), [README.md:76]()

### Custom Actions

Actions are powerful tools for processing multiple bot responses:

1. Go to Settings > Chat
2. In the Actions section, click "Add Action"
3. Configure:
   - **Name**: Descriptive name for the action (e.g., "Summarize")
   - **Prefix**: Text to appear before processed responses
   - **Template**: How each response should be formatted using {botName} and {botResponse} variables
   - **Suffix**: Text to appear after processed responses
4. Use the action by selecting responses and choosing your custom action

Example: Create a summary action that compares different bot responses in a table format.

Sources: [src/components/ChatSetting.vue:42-83](), [src/components/ChatAction.vue:1-199](), [src/helpers/template-helper.js:1-39]()

### Export/Import Data

To backup or transfer your chat history and settings:

1. Go to Settings > Chat
2. Use the Export button to save your data
3. Use the Import button to restore from a backup file

Sources: [src/components/ChatSetting.vue:17-40](), [README.md:82-84]()

## Supported AI Bots

ChatALL supports a wide range of AI bots through both API access and web interfaces:

| Bot | Access Method | Notes |
|-----|---------------|-------|
| ChatGPT | Web & API | Includes web browsing, Azure OpenAI service |
| Claude | Web & API | Anthropic's AI assistant |
| Gemini | Web & API | Google's AI model |
| Copilot (Bing Chat) | Web | Microsoft's AI assistant |
| Baidu ERNIE | API | Chinese language model |
| Cohere Command | API | Various specialized models |
| Groq Cloud | API | High-performance inference |
| xAI Grok | API | Elon Musk's AI company |
| Many others | Web | Including Character.AI, HuggingChat, Perplexity, etc. |

For web-based bots, you'll need:
1. A valid account for the service
2. To log in through ChatALL's interface

For API-based bots, you'll need:
1. A valid API key
2. To enter it in the bot's settings in ChatALL

Note: Web-based connections (marked with "Web Access") are inherently less reliable as service providers regularly update their interfaces. API connections are recommended for consistent performance.

Sources: [README.md:29-63](), [README.md:67-69]()

## Quick Tips

- **Quick-prompt mode**: Send a new prompt without waiting for previous responses to complete
- **Find text**: Use Ctrl+F to search within the chat
- **Prompt history**: Press Ctrl+↑/↓ to cycle through previously sent prompts
- **Drag to reorder**: Rearrange bot icons in the footer by dragging them
- **Right-click menu**: Right-click in the bot area for options to enable/disable all bots

Sources: [README.md:73-84](), [src/components/FindModal.vue:1-152](), [src/components/Footer/FooterBar.vue:385-408]()

## Troubleshooting

If you encounter issues:

1. **Refresh**: Press Ctrl+R or Cmd+R
2. **Restart**: Exit ChatALL and run it again
3. **Re-login**: Open settings and click the login/logout link for problematic bots
4. **Create a new chat**: Sometimes starting fresh helps resolve issues

If problems persist, you can reset ChatALL by deleting its data directory:
- Windows: `C:\Users\<user>\AppData\Roaming\chatall\`
- Linux: `/home/<user>/.config/chatall/`
- macOS: `/Users/<user>/Library/Application Support/chatall/`

Sources: [README.md:135-152]()

## System Requirements

ChatALL is a client application, not a proxy. To use it effectively, you need:

1. Working accounts and/or API tokens for the bots you wish to use
2. Reliable network connections to these services
3. Windows, macOS, or Linux operating system

Sources: [README.md:102-107]()

---

