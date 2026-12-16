<!-- source: DeepWiki mcp.deepwiki.com · repo LostRuins/koboldcpp · extra page llama.cpp Svelte WebUI (tools/ui) · fetched 2026-11-19 -->

# llama.cpp Svelte WebUI (tools/ui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embd_res/lcpp.gz.embd](embd_res/lcpp.gz.embd)
- [tools/ui/.env.example](tools/ui/.env.example)
- [tools/ui/.gitignore](tools/ui/.gitignore)
- [tools/ui/.storybook/main.ts](tools/ui/.storybook/main.ts)
- [tools/ui/package-lock.json](tools/ui/package-lock.json)
- [tools/ui/package.json](tools/ui/package.json)
- [tools/ui/pwa-assets-dark.config.ts](tools/ui/pwa-assets-dark.config.ts)
- [tools/ui/pwa-assets.config.ts](tools/ui/pwa-assets.config.ts)
- [tools/ui/src/app.css](tools/ui/src/app.css)
- [tools/ui/src/app.d.ts](tools/ui/src/app.d.ts)
- [tools/ui/src/lib/components/app/chat/ChatAttachments/ChatAttachmentsList/ChatAttachmentsListItem/ChatAttachmentsListItem.svelte](tools/ui/src/lib/components/app/chat/ChatAttachments/ChatAttachmentsList/ChatAttachmentsListItem/ChatAttachmentsListItem.svelte)
- [tools/ui/src/lib/components/app/chat/ChatAttachments/ChatAttachmentsList/ChatAttachmentsListItem/ChatAttachmentsListItemThumbnailImage.svelte](tools/ui/src/lib/components/app/chat/ChatAttachments/ChatAttachmentsList/ChatAttachmentsListItem/ChatAttachmentsListItemThumbnailImage.svelte)
- [tools/ui/src/lib/components/app/chat/ChatForm/ChatForm.svelte](tools/ui/src/lib/components/app/chat/ChatForm/ChatForm.svelte)
- [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddDropdown.svelte](tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddDropdown.svelte)
- [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddReasoningSubmenu.svelte](tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddReasoningSubmenu.svelte)
- [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddSheet.svelte](tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddSheet.svelte)
- [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddToolsSubmenu.svelte](tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddToolsSubmenu.svelte)
- [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionsAdd.svelte](tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionsAdd.svelte)
- [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionModels.svelte](tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionModels.svelte)
- [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormPickers/ChatFormPickerMcpPrompts/ChatFormPickerMcpPrompts.svelte](tools/ui/src/lib/components/app/chat/ChatForm/ChatFormPickers/ChatFormPickerMcpPrompts/ChatFormPickerMcpPrompts.svelte)
- [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessage.svelte](tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessage.svelte)
- [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageAssistant/ChatMessageAssistant.svelte](tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageAssistant/ChatMessageAssistant.svelte)
- [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlock.svelte](tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlock.svelte)
- [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlockEditFile.svelte](tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlockEditFile.svelte)
- [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlockGetInfo.svelte](tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlockGetInfo.svelte)
- [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlockReadFile.svelte](tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlockReadFile.svelte)
- [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlockReadMedia.svelte](tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlockReadMedia.svelte)
- [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlockWriteFile.svelte](tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlockWriteFile.svelte)
- [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageUser/ChatMessageUserBubble.svelte](tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageUser/ChatMessageUserBubble.svelte)
- [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessageAgenticContent.svelte](tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessageAgenticContent.svelte)
- [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessages.svelte](tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessages.svelte)
- [tools/ui/src/lib/components/app/chat/ChatScreen/ChatScreen.svelte](tools/ui/src/lib/components/app/chat/ChatScreen/ChatScreen.svelte)
- [tools/ui/src/lib/components/app/chat/ChatScreen/ChatScreenActionScrollDown.svelte](tools/ui/src/lib/components/app/chat/ChatScreen/ChatScreenActionScrollDown.svelte)
- [tools/ui/src/lib/components/app/chat/ChatScreen/ChatScreenGreeting.svelte](tools/ui/src/lib/components/app/chat/ChatScreen/ChatScreenGreeting.svelte)
- [tools/ui/src/lib/components/app/chat/index.ts](tools/ui/src/lib/components/app/chat/index.ts)
- [tools/ui/src/lib/components/app/content/CollapsibleContentBlock.svelte](tools/ui/src/lib/components/app/content/CollapsibleContentBlock.svelte)
- [tools/ui/src/lib/components/app/content/CollapsibleTerminalBlock.svelte](tools/ui/src/lib/components/app/content/CollapsibleTerminalBlock.svelte)
- [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte](tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte)
- [tools/ui/src/lib/components/app/content/MarkdownContent/markdown-content.css](tools/ui/src/lib/components/app/content/MarkdownContent/markdown-content.css)
- [tools/ui/src/lib/components/app/content/MarkdownContent/markdown-handlers.ts](tools/ui/src/lib/components/app/content/MarkdownContent/markdown-handlers.ts)
- [tools/ui/src/lib/components/app/content/MarkdownContent/markdown-processor.ts](tools/ui/src/lib/components/app/content/MarkdownContent/markdown-processor.ts)
- [tools/ui/src/lib/components/app/content/MarkdownContent/markdown-utils.ts](tools/ui/src/lib/components/app/content/MarkdownContent/markdown-utils.ts)
- [tools/ui/src/lib/components/app/content/MarkdownContent/plugins/rehype/code-block-utils.ts](tools/ui/src/lib/components/app/content/MarkdownContent/plugins/rehype/code-block-utils.ts)
- [tools/ui/src/lib/components/app/content/MarkdownContent/plugins/rehype/enhance-code-blocks.ts](tools/ui/src/lib/components/app/content/MarkdownContent/plugins/rehype/enhance-code-blocks.ts)
- [tools/ui/src/lib/components/app/content/MarkdownContent/plugins/rehype/enhance-mermaid-blocks.ts](tools/ui/src/lib/components/app/content/MarkdownContent/plugins/rehype/enhance-mermaid-blocks.ts)
- [tools/ui/src/lib/components/app/content/MarkdownContent/plugins/rehype/enhance-svg-blocks.ts](tools/ui/src/lib/components/app/content/MarkdownContent/plugins/rehype/enhance-svg-blocks.ts)
- [tools/ui/src/lib/components/app/content/MarkdownContent/plugins/rehype/mermaid-pre.ts](tools/ui/src/lib/components/app/content/MarkdownContent/plugins/rehype/mermaid-pre.ts)
- [tools/ui/src/lib/components/app/content/MarkdownContent/plugins/rehype/pre-transform.ts](tools/ui/src/lib/components/app/content/MarkdownContent/plugins/rehype/pre-transform.ts)
- [tools/ui/src/lib/components/app/content/MermaidPreview.svelte](tools/ui/src/lib/components/app/content/MermaidPreview.svelte)
- [tools/ui/src/lib/components/app/content/SyntaxHighlightedCode.svelte](tools/ui/src/lib/components/app/content/SyntaxHighlightedCode.svelte)
- [tools/ui/src/lib/components/app/dialogs/DialogMcpServerAddNew.svelte](tools/ui/src/lib/components/app/dialogs/DialogMcpServerAddNew.svelte)
- [tools/ui/src/lib/components/app/dialogs/DialogModelNotAvailable.svelte](tools/ui/src/lib/components/app/dialogs/DialogModelNotAvailable.svelte)
- [tools/ui/src/lib/components/app/mcp/McpServerCard/McpServerCard.svelte](tools/ui/src/lib/components/app/mcp/McpServerCard/McpServerCard.svelte)
- [tools/ui/src/lib/components/app/mcp/McpServerCard/McpServerCardEditForm.svelte](tools/ui/src/lib/components/app/mcp/McpServerCard/McpServerCardEditForm.svelte)
- [tools/ui/src/lib/components/app/mcp/McpServerForm.svelte](tools/ui/src/lib/components/app/mcp/McpServerForm.svelte)
- [tools/ui/src/lib/components/app/models/ModelLoadHighlight.svelte](tools/ui/src/lib/components/app/models/ModelLoadHighlight.svelte)
- [tools/ui/src/lib/components/app/models/ModelsSelectorDropdown.svelte](tools/ui/src/lib/components/app/models/ModelsSelectorDropdown.svelte)
- [tools/ui/src/lib/components/app/models/ModelsSelectorOption.svelte](tools/ui/src/lib/components/app/models/ModelsSelectorOption.svelte)
- [tools/ui/src/lib/components/app/models/ModelsSelectorSheet.svelte](tools/ui/src/lib/components/app/models/ModelsSelectorSheet.svelte)
- [tools/ui/src/lib/components/app/navigation/SidebarNavigation/SidebarNavigation.svelte](tools/ui/src/lib/components/app/navigation/SidebarNavigation/SidebarNavigation.svelte)
- [tools/ui/src/lib/components/app/settings/SettingsChat/SettingsChatToolsTab.svelte](tools/ui/src/lib/components/app/settings/SettingsChat/SettingsChatToolsTab.svelte)
- [tools/ui/src/lib/components/app/settings/SettingsMcpServers.svelte](tools/ui/src/lib/components/app/settings/SettingsMcpServers.svelte)
- [tools/ui/src/lib/constants/agentic.constants.ts](tools/ui/src/lib/constants/agentic.constants.ts)
- [tools/ui/src/lib/constants/index.ts](tools/ui/src/lib/constants/index.ts)
- [tools/ui/src/lib/constants/supported-file-types.constants.ts](tools/ui/src/lib/constants/supported-file-types.constants.ts)
- [tools/ui/src/lib/enums/chat.enums.ts](tools/ui/src/lib/enums/chat.enums.ts)
- [tools/ui/src/lib/enums/files.enums.ts](tools/ui/src/lib/enums/files.enums.ts)
- [tools/ui/src/lib/enums/index.ts](tools/ui/src/lib/enums/index.ts)
- [tools/ui/src/lib/enums/keyboard.enums.ts](tools/ui/src/lib/enums/keyboard.enums.ts)
- [tools/ui/src/lib/enums/reasoning-effort.enums.ts](tools/ui/src/lib/enums/reasoning-effort.enums.ts)
- [tools/ui/src/lib/enums/ui.enums.ts](tools/ui/src/lib/enums/ui.enums.ts)
- [tools/ui/src/lib/hooks/use-auto-scroll.svelte.ts](tools/ui/src/lib/hooks/use-auto-scroll.svelte.ts)
- [tools/ui/src/lib/hooks/use-chat-form-pickers.svelte.ts](tools/ui/src/lib/hooks/use-chat-form-pickers.svelte.ts)
- [tools/ui/src/lib/hooks/use-keyboard-shortcuts.svelte.ts](tools/ui/src/lib/hooks/use-keyboard-shortcuts.svelte.ts)
- [tools/ui/src/lib/hooks/use-models-selector.svelte.ts](tools/ui/src/lib/hooks/use-models-selector.svelte.ts)
- [tools/ui/src/lib/hooks/use-reasoning-menu.svelte.ts](tools/ui/src/lib/hooks/use-reasoning-menu.svelte.ts)
- [tools/ui/src/lib/hooks/use-tools-panel.svelte.ts](tools/ui/src/lib/hooks/use-tools-panel.svelte.ts)
- [tools/ui/src/lib/services/chat.service.ts](tools/ui/src/lib/services/chat.service.ts)
- [tools/ui/src/lib/services/mcp.service.ts](tools/ui/src/lib/services/mcp.service.ts)
- [tools/ui/src/lib/services/migration.service.ts](tools/ui/src/lib/services/migration.service.ts)
- [tools/ui/src/lib/services/models.service.ts](tools/ui/src/lib/services/models.service.ts)
- [tools/ui/src/lib/stores/agentic/index.svelte.ts](tools/ui/src/lib/stores/agentic/index.svelte.ts)
- [tools/ui/src/lib/stores/tools.svelte.ts](tools/ui/src/lib/stores/tools.svelte.ts)
- [tools/ui/src/lib/types/api.d.ts](tools/ui/src/lib/types/api.d.ts)
- [tools/ui/src/lib/types/chat.d.ts](tools/ui/src/lib/types/chat.d.ts)
- [tools/ui/src/lib/types/index.ts](tools/ui/src/lib/types/index.ts)
- [tools/ui/src/lib/types/mcp.d.ts](tools/ui/src/lib/types/mcp.d.ts)
- [tools/ui/src/lib/types/models.d.ts](tools/ui/src/lib/types/models.d.ts)
- [tools/ui/src/lib/types/reasoning.ts](tools/ui/src/lib/types/reasoning.ts)
- [tools/ui/src/lib/types/tools.d.ts](tools/ui/src/lib/types/tools.d.ts)
- [tools/ui/src/lib/utils/branching.ts](tools/ui/src/lib/utils/branching.ts)
- [tools/ui/src/lib/utils/cap-img-size.ts](tools/ui/src/lib/utils/cap-img-size.ts)
- [tools/ui/src/lib/utils/file-type.ts](tools/ui/src/lib/utils/file-type.ts)
- [tools/ui/src/lib/utils/formatters.ts](tools/ui/src/lib/utils/formatters.ts)
- [tools/ui/src/lib/utils/heic-to-jpeg.ts](tools/ui/src/lib/utils/heic-to-jpeg.ts)
- [tools/ui/src/lib/utils/index.ts](tools/ui/src/lib/utils/index.ts)
- [tools/ui/src/lib/utils/jpeg-orientation.ts](tools/ui/src/lib/utils/jpeg-orientation.ts)
- [tools/ui/src/lib/utils/mcp.ts](tools/ui/src/lib/utils/mcp.ts)
- [tools/ui/src/lib/utils/process-uploaded-files.ts](tools/ui/src/lib/utils/process-uploaded-files.ts)
- [tools/ui/src/lib/utils/progress.ts](tools/ui/src/lib/utils/progress.ts)
- [tools/ui/src/routes/(chat)/+page.svelte](tools/ui/src/routes/(chat)/+page.svelte)
- [tools/ui/src/routes/(chat)/chat/[id]/+page.svelte](tools/ui/src/routes/(chat)/chat/[id]/+page.svelte)
- [tools/ui/src/routes/+layout.svelte](tools/ui/src/routes/+layout.svelte)
- [tools/ui/tests/client/cap-img-size.svelte.test.ts](tools/ui/tests/client/cap-img-size.svelte.test.ts)
- [tools/ui/tests/client/components/ChatFormPickersHarness.svelte](tools/ui/tests/client/components/ChatFormPickersHarness.svelte)
- [tools/ui/tests/stories/ModelsSelector.stories.svelte](tools/ui/tests/stories/ModelsSelector.stories.svelte)
- [tools/ui/tests/stories/SidebarNavigation.stories.svelte](tools/ui/tests/stories/SidebarNavigation.stories.svelte)
- [tools/ui/tests/stories/a11y/ChatScreenForm.a11y.stories.svelte](tools/ui/tests/stories/a11y/ChatScreenForm.a11y.stories.svelte)
- [tools/ui/tests/unit/classify-tool-result.test.ts](tools/ui/tests/unit/classify-tool-result.test.ts)
- [tools/ui/tests/unit/jpeg-orientation.test.ts](tools/ui/tests/unit/jpeg-orientation.test.ts)
- [tools/ui/tests/unit/mcp-service.test.ts](tools/ui/tests/unit/mcp-service.test.ts)
- [tools/ui/tests/unit/parse-mcp-server-settings.test.ts](tools/ui/tests/unit/parse-mcp-server-settings.test.ts)
- [tools/ui/vite.config.ts](tools/ui/vite.config.ts)

</details>



The `llama.cpp Svelte WebUI` located in `tools/ui` is a modern, responsive web interface designed for interacting with the `llama.cpp` server. It provides a chat-based experience, model selection, configuration settings, and advanced features like agentic reasoning and multi-modal input. This page details its architecture, key components, and build process.

## Project Layout

The Svelte WebUI project is structured as a standard SvelteKit application.
- `src/routes`: Defines the application's pages and routing. The primary chat interface is handled by `src/routes/(chat)/+page.svelte`().
- `src/lib`: Contains reusable components, stores, services, utilities, and constants.
  - `src/lib/components`: Svelte components for UI elements.
  - `src/lib/stores`: Svelte stores for managing application state.
  - `src/lib/services`: Classes encapsulating API interactions and business logic.
  - `src/lib/utils`: Helper functions.
  - `src/lib/constants`: Global constants.
  - `src/lib/enums`: TypeScript enums.
  - `src/lib/types`: TypeScript type definitions.
- `src/app.css`: Global CSS styles [tools/ui/src/app.css]().
- `static`: Static assets like images and favicons.
- `tests`: Unit and end-to-end tests.
- `vite.config.ts`: Vite configuration for building and development [tools/ui/vite.config.ts]().
- `package.json`: Project dependencies and scripts [tools/ui/package.json]().

Sources: [tools/ui/src/routes/+layout.svelte:1-352](), [tools/ui/src/app.css](), [tools/ui/vite.config.ts](), [tools/ui/package.json:1-112]()

## Stores and Services

The UI leverages Svelte's reactivity model with a centralized state management approach using stores and services.

### Stores

Svelte stores are used to manage global application state. Key stores include:
- `settingsStore`: Manages user preferences and configuration, persisted locally [tools/ui/src/routes/+layout.svelte:29](). It handles syncing with server defaults [tools/ui/src/routes/+layout.svelte:219-221]().
- `chatStore`: Manages chat conversations, messages, and streaming state [tools/ui/src/routes/+layout.svelte:23](). It can sync remote running streams [tools/ui/src/routes/+layout.svelte:187]().
- `conversationsStore`: Manages the list of conversations, including creation and navigation [tools/ui/src/routes/+layout.svelte:24]().
- `modelsStore`: Manages available models and their properties [tools/ui/src/routes/+layout.svelte:26]().
- `mcpStore`: Manages Model Context Protocol (MCP) server connections and resources [tools/ui/src/routes/+layout.svelte:25]().
- `serverStore`: Holds server-side properties and configuration [tools/ui/src/routes/+layout.svelte:28]().
- `tabsStore`: Manages open chat tabs, especially when conversation tabs are enabled [tools/ui/src/routes/+layout.svelte:30]().
- `deviceStore`: Provides information about the user's device, such as system theme [tools/ui/src/routes/+layout.svelte:25]().
- `versionStore`: Stores application version information [tools/ui/src/routes/+layout.svelte:31]().
- `toolsStore`: Manages the registry of available tools (server, browser, MCP, custom) and their enablement status [tools/ui/src/lib/stores/tools.svelte.ts:1-716]().

The stores are initialized via `initStores()` [tools/ui/src/routes/+layout.svelte:33]().

### Services

Services encapsulate business logic and API interactions, often consumed by stores.
- `RouterService`: Handles navigation within the SvelteKit application [tools/ui/src/routes/+layout.svelte:21]().
- `ChatService`: Provides stateless methods for chat completion, streaming, and managing server slots [tools/ui/src/lib/services/chat.service.ts:1-1668](). It handles SSE parsing and resume logic.
- `MCPService`: Implements the client-side of the Model Context Protocol (MCP) for connecting to MCP servers, listing tools, prompts, and resources, and executing tool calls [tools/ui/src/lib/services/mcp.service.ts:1-1291]().
- `ToolsService`: Provides methods for interacting with the `/tools` API endpoint to fetch server-side tool definitions [tools/ui/src/lib/stores/tools.svelte.ts:29]().
- `MigrationService`: Handles data migrations for local storage and IndexedDB when the application version updates [tools/ui/src/lib/services/migration.service.ts]().

```mermaid
graph TD
    subgraph "Svelte WebUI (tools/ui)"
        A[+layout.svelte] --> B(initStores())
        B --> C[settingsStore]
        B --> D[chatStore]
        B --> E[conversationsStore]
        B --> F[modelsStore]
        B --> G[mcpStore]
        B --> H[serverStore]
        B --> I[tabsStore]
        B --> J[deviceStore]
        B --> K[versionStore]
        B --> L[toolsStore]

        D --> ChatService
        G --> MCPService
        L --> ToolsService
        A --> RouterService
        A --> MigrationService

        subgraph "Chat Screen"
            CS[ChatScreen.svelte] --> D
            CS --> E
            CS --> F
            CS --> G
            CS --> H
            CS --> L
            CS --> ChatForm
            CS --> ChatMessages
            CS --> SidebarNavigation
        end

        subgraph "Chat Form"
            ChatForm[ChatForm.svelte] --> ChatFormActions
            ChatFormActions[ChatFormActions.svelte] --> ChatFormActionAdd
            ChatFormActionAdd[ChatFormActionAddDropdown.svelte] --> ChatFormActionAddReasoningSubmenu
            ChatFormActionAdd --> ChatFormActionAddToolsSubmenu
            ChatFormActionAdd --> McpLogo
            ChatFormActionAdd --> F
            ChatFormActionAdd --> G
            ChatFormActionAdd --> L
        end

        subgraph "Chat Messages"
            ChatMessages[ChatMessages.svelte] --> ChatMessage
            ChatMessage[ChatMessage.svelte] --> MarkdownContent
            ChatMessage --> ChatMessageAgenticContent
            ChatMessageAgenticContent --> ChatMessageReasoningBlock
            ChatMessageAgenticContent --> ChatMessageToolCallBlock
        end
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style CS fill:#f9f,stroke:#333,stroke-width:2px
    style ChatForm fill:#f9f,stroke:#333,stroke-width:2px
    style ChatMessages fill:#f9f,stroke:#333,stroke-width:2px
    style ChatMessage fill:#f9f,stroke:#333,stroke-width:2px
    style MarkdownContent fill:#f9f,stroke:#333,stroke-width:2px
    style ChatMessageAgenticContent fill:#f9f,stroke:#333,stroke-width:2px
    style ChatFormActionAdd fill:#f9f,stroke:#333,stroke-width:2px
    style ChatFormActions fill:#f9f,stroke:#333,stroke-width:2px
    style SidebarNavigation fill:#f9f,stroke:#333,stroke-width:2px
    style McpLogo fill:#f9f,stroke:#333,stroke-width:2px
    style ChatFormActionAddReasoningSubmenu fill:#f9f,stroke:#333,stroke-width:2px
    style ChatFormActionAddToolsSubmenu fill:#f9f,stroke:#333,stroke-width:2px
    style ChatMessageReasoningBlock fill:#f9f,stroke:#333,stroke-width:2px
    style ChatMessageToolCallBlock fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Core Svelte WebUI Architecture**

Sources: [tools/ui/src/routes/+layout.svelte:23-31](), [tools/ui/src/routes/+layout.svelte:33](), [tools/ui/src/routes/+layout.svelte:187](), [tools/ui/src/routes/+layout.svelte:219-221](), [tools/ui/src/lib/services/chat.service.ts:1-1668](), [tools/ui/src/lib/services/mcp.service.ts:1-1291](), [tools/ui/src/lib/stores/tools.svelte.ts:1-716](), [tools/ui/src/lib/services/migration.service.ts]()

## Chat Screen and Messages

The main user interface is the chat screen, implemented by `ChatScreen.svelte` [tools/ui/src/lib/components/app/chat/ChatScreen/ChatScreen.svelte](). It orchestrates the `ChatForm` for input and `ChatMessages` for displaying conversation history.

### Chat Form
The `ChatForm.svelte` component [tools/ui/src/lib/components/app/chat/ChatForm/ChatForm.svelte]() handles user input. It includes:
- A rich text editor for message composition.
- An "Add" button (`ChatFormActionAddDropdown.svelte` or `ChatFormActionAddSheet.svelte`) [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddDropdown.svelte:1-158](), [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddSheet.svelte]() that provides options for:
    - Adding files (images, audio, video, text, PDF) [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddDropdown.svelte:107-130]().
    - Adding a system message [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddDropdown.svelte:134-143]().
    - Accessing reasoning settings (`ChatFormActionAddReasoningSubmenu.svelte`) [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddReasoningSubmenu.svelte]().
    - Managing tools (`ChatFormActionAddToolsSubmenu.svelte`) [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddToolsSubmenu.svelte]().
    - Configuring MCP servers [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddDropdown.svelte:148-153]().
- A model selector (`ChatFormActionModels.svelte`) [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionModels.svelte]() for choosing the active model.

### Chat Messages
The `ChatMessages.svelte` component [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessages.svelte]() displays the conversation history. Each message is rendered by `ChatMessage.svelte` [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessage.svelte]().
- **User Messages**: Rendered by `ChatMessageUserBubble.svelte` [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageUser/ChatMessageUserBubble.svelte]().
- **Assistant Messages**: Rendered by `ChatMessageAssistant.svelte` [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageAssistant/ChatMessageAssistant.svelte](). These can contain:
    - Markdown content (`MarkdownContent.svelte`) [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:1-913]().
    - Agentic content (`ChatMessageAgenticContent.svelte`) [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessageAgenticContent.svelte:1-269]() for displaying reasoning steps and tool calls.
        - `ChatMessageReasoningBlock.svelte`: Displays the LLM's thought process [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessageReasoningBlock.svelte]().
        - `ChatMessageToolCallBlock.svelte`: Displays tool calls and their results [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlock.svelte](). This includes editing files via `ChatMessageToolCallBlockEditFile.svelte` [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlockEditFile.svelte]().

Sources: [tools/ui/src/lib/components/app/chat/ChatScreen/ChatScreen.svelte](), [tools/ui/src/lib/components/app/chat/ChatForm/ChatForm.svelte](), [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddDropdown.svelte:1-158](), [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddSheet.svelte](), [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddReasoningSubmenu.svelte](), [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddToolsSubmenu.svelte](), [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionModels.svelte](), [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessages.svelte](), [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessage.svelte](), [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageUser/ChatMessageUserBubble.svelte](), [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageAssistant/ChatMessageAssistant.svelte](), [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:1-913](), [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessageAgenticContent.svelte:1-269](), [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessageReasoningBlock.svelte](), [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlock.svelte](), [tools/ui/src/lib/components/app/chat/ChatMessages/ChatMessage/ChatMessageToolCall/ChatMessageToolCallBlockEditFile.svelte]()

## Markdown Rendering

The `MarkdownContent.svelte` component [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:1-913]() is responsible for rendering markdown content, including advanced features:
- **Syntax Highlighting**: Uses `highlight.js` to highlight code blocks. It dynamically loads themes based on the UI's dark/light mode [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:154-165]().
- **LaTeX Rendering**: Supports LaTeX math expressions using `rehype-katex` [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:79]().
- **Mermaid Diagrams**: Renders Mermaid diagrams within code blocks [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:52](). It provides a preview dialog (`DialogMermaidPreview`) [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:14]().
- **Code Block Actions**: Includes "Copy to Clipboard" and "Preview" buttons for code blocks [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:11-13]().
- **Streaming Content**: Optimized to handle streaming markdown, incrementally rendering new chunks and caching stable blocks [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:122-124](). It detects incomplete code blocks during streaming [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:73]().
- **SVG Rendering**: Supports live rendering of SVG code blocks during streaming [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:75-87]().

```mermaid
graph TD
    A[MarkdownContent.svelte] --> B{Markdown String}
    B -- "Preprocess LaTeX" --> C[preprocessLaTeX()]
    C -- "Detect Incomplete Code Block" --> D[detectIncompleteCodeBlock()]
    D -- "Get Markdown Processor" --> E[getMarkdownProcessor()]
    E -- "Transform MDAST Node" --> F[transformMdastNode()]
    F -- "Cache Result" --> G[transformCache]
    F -- "Highlight Code" --> H[highlightCode()]
    H -- "Load Highlight Theme" --> I[loadHighlightTheme()]
    F -- "Sanitize SVG" --> J[sanitizeSvg()]
    J -- "Mount SVG Shadow" --> K[mountSvgShadow()]
    A -- "Rendered Blocks" --> L[HTML Output]
    L -- "Code Block Actions" --> M[ActionIconCopyToClipboard]
    L -- "Code Block Actions" --> N[CodeBlockActions]
    N -- "Preview Code" --> O[DialogCodePreview]
    N -- "Preview Mermaid" --> P[DialogMermaidPreview]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#f9f,stroke:#333,stroke-width:2px
    style O fill:#f9f,stroke:#333,stroke-width:2px
    style P fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Markdown Rendering Pipeline**

Sources: [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:1-913](), [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:11-14](), [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:52](), [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:73](), [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:75-87](), [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:79](), [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:122-124](), [tools/ui/src/lib/components/app/content/MarkdownContent/MarkdownContent.svelte:154-165]()

## Model Selector

The model selector, typically found in `ChatFormActionModels.svelte` [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionModels.svelte](), allows users to choose the active model for a conversation.
- It displays available models from `modelsStore`.
- In router mode, it can also manage reasoning settings, which are otherwise handled by the "Add" button dropdown [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddDropdown.svelte:100-105]().
- Each model option is rendered by `ModelsSelectorOption.svelte` [tools/ui/src/lib/components/app/models/ModelsSelectorOption.svelte]().

Sources: [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionModels.svelte](), [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddDropdown.svelte:100-105](), [tools/ui/src/lib/components/app/models/ModelsSelectorOption.svelte]()

## MCP Settings

The Model Context Protocol (MCP) settings allow users to configure and connect to external MCP servers. This functionality is exposed through the "MCP Servers" option in the chat form's "Add" dropdown [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddDropdown.svelte:148-153]().
- The `mcpStore` manages the state of MCP connections [tools/ui/src/lib/stores/mcp/index.svelte]().
- The `MCPService` handles the underlying protocol interactions, including:
    - Connecting to servers using WebSocket, StreamableHTTP, or SSE transports [tools/ui/src/lib/services/mcp.service.ts:173-218]().
    - Listing available tools and prompts [tools/ui/src/lib/services/mcp.service.ts:19-20]().
    - Executing tool calls [tools/ui/src/lib/services/mcp.service.ts:99-143]().
    - Requesting completion suggestions for prompt arguments or resource URIs [tools/ui/src/lib/services/mcp.service.ts:155-172]().
- Tools discovered via MCP are integrated into the `toolsStore` [tools/ui/src/lib/stores/tools.svelte.ts:89-99]().

Sources: [tools/ui/src/lib/components/app/chat/ChatForm/ChatFormActions/ChatFormActionAdd/ChatFormActionAddDropdown.svelte:148-153](), [tools/ui/src/lib/stores/mcp/index.svelte](), [tools/ui/src/lib/services/mcp.service.ts:19-20](), [tools/ui/src/lib/services/mcp.service.ts:99-143](), [tools/ui/src/lib/services/mcp.service.ts:155-172](), [tools/ui/src/lib/services/mcp.service.ts:173-218](), [tools/ui/src/lib/stores/tools.svelte.ts:89-99]()

## Build and Packaging into `lcpp.gz.embd`

The Svelte WebUI is built using Vite and SvelteKit.
- The `package.json` defines build scripts, including `npm run build` which first runs `build-pwa-assets` and then `vite build` [tools/ui/package.json:7]().
- `build-pwa-assets` uses `@vite-pwa/assets-generator` to create PWA assets [tools/ui/package.json:8]().
- The `vite.config.ts` [tools/ui/vite.config.ts]() configures the build process, using `@sveltejs/adapter-static` to generate static HTML, CSS, and JavaScript files.
- After the build, the static assets are compressed into `lcpp.gz.embd`. This file is then embedded directly into the `koboldcpp` executable, making the UI self-contained within the server binary. This allows the UI to be served directly by the `llama.cpp` server without requiring a separate web server.

Sources: [tools/ui/package.json:7-8](), [tools/ui/vite.config.ts](), `embd_res/lcpp.gz.embd`

## Tests and Stories

The `tools/ui` project includes a comprehensive testing setup:
- **Unit Tests**: Written using Vitest, located in `tests/unit`. For example, `mcp-service.test.ts` contains unit tests for the `MCPService` [tools/ui/tests/unit/mcp-service.test.ts]().
- **End-to-End (E2E) Tests**: Written using Playwright, located in `tests/e2e`.
- **Storybook Stories**: Used for UI component development and testing, located in `tests/stories`. For example, `ChatScreenForm.a11y.stories.svelte` provides accessibility stories for the chat form [tools/ui/tests/stories/a11y/ChatScreenForm.a11y.stories.svelte]().
- The `package.json` defines scripts for running various test suites: `test`, `test:e2e`, `test:client`, `test:unit`, `test:pwa`, `test:ui` [tools/ui/package.json:17-24]().

Sources: [tools/ui/package.json:17-24](), [tools/ui/tests/unit/mcp-service.test.ts](), [tools/ui/tests/stories/a11y/ChatScreenForm.a11y.stories.svelte]()

---

