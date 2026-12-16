<!-- source: DeepWiki mcp.deepwiki.com · repo chathub-dev/chathub · page 3 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/components/Chat/ConversationPanel.tsx](src/app/components/Chat/ConversationPanel.tsx)
- [src/app/components/Layout.tsx](src/app/components/Layout.tsx)
- [src/app/components/Sidebar/index.tsx](src/app/components/Sidebar/index.tsx)
- [src/app/hooks/use-chat.ts](src/app/hooks/use-chat.ts)
- [src/app/pages/MultiBotChatPanel.tsx](src/app/pages/MultiBotChatPanel.tsx)
- [src/app/pages/SingleBotChatPanel.tsx](src/app/pages/SingleBotChatPanel.tsx)
- [src/app/state/index.ts](src/app/state/index.ts)

</details>



This document provides a technical overview of the ChatHub user interface system. It covers the main UI components, their relationships, and how they interact with the chat bots and state management. For information about specific bot implementations, see [Bot System](#2).

## UI Architecture Overview

The ChatHub user interface follows a component-based architecture built with React. The UI is structured hierarchically, with a main Layout component containing the Sidebar for navigation and the main content area for displaying different panels.

```mermaid
graph TD
    subgraph "Layout Structure"
        Layout["Layout Component"]
        Layout --> Sidebar["Sidebar Navigation"]
        Layout --> ContentArea["Main Content Area (Outlet)"]
    end
    
    subgraph "Content Pages"
        ContentArea --> MultiBotChat["MultiBotChatPanel"]
        ContentArea --> SingleBotChat["SingleBotChatPanel"]
        ContentArea --> SettingsPage["Settings Page"]
        ContentArea --> PremiumPage["Premium Page"]
    end
    
    subgraph "Conversation Components"
        MultiBotChat & SingleBotChat --> ConversationPanel["ConversationPanel"]
        ConversationPanel --> ChatMessageList["ChatMessageList"]
        ConversationPanel --> ChatMessageInput["ChatMessageInput"]
        ConversationPanel --> Controls["Control Components"]
    end
    
    Controls --> HistoryDialog["HistoryDialog"]
    Controls --> ShareDialog["ShareDialog"]
    Controls --> WebAccessCheckbox["WebAccessCheckbox"]
```

Sources:
- [src/app/components/Layout.tsx:9-26]()
- [src/app/components/Sidebar/index.tsx:38-134]()
- [src/app/components/Chat/ConversationPanel.tsx:34-159]()

## Layout and Navigation

The main layout of ChatHub is defined in the `Layout` component, which establishes a grid structure for the application. It contains the `Sidebar` component for navigation and the `Outlet` component from React Router for displaying the main content.

```mermaid
graph TD
    subgraph "Layout Component"
        Layout["Layout (Layout.tsx)"]
        Layout --> Sidebar["Sidebar (Sidebar/index.tsx)"]
        Layout --> Outlet["Outlet (Content Area)"]
        Layout --> ModalSystem["Modal System"]
    end
    
    subgraph "Sidebar Components"
        Sidebar --> NavLinks["Navigation Links"]
        Sidebar --> BottomActions["Bottom Actions"]
        
        NavLinks --> AllInOneLink["All-In-One Link"]
        NavLinks --> BotLinks["Individual Bot Links"]
        
        BottomActions --> PremiumEntry["PremiumEntry"]
        BottomActions --> IconButtons["Icon Buttons"]
    end
    
    subgraph "Modal Components"
        ModalSystem --> DiscountModal["DiscountModal"]
        ModalSystem --> PremiumModal["PremiumModal"]
        ModalSystem --> ReleaseNotesModal["ReleaseNotesModal"]
    end
```

The `Layout` component uses Jotai atoms (`themeColorAtom` and `followArcThemeAtom`) to manage theme colors. The `Sidebar` component contains navigation links to the All-In-One view and individual chat bots, which are generated dynamically based on the enabled bots.

Sources:
- [src/app/components/Layout.tsx:9-26]()
- [src/app/components/Sidebar/index.tsx:38-134]()
- [src/app/state/index.ts:27-34]()

## Conversation Panels

The conversation panels are the core UI components for interacting with chat bots. There are two main types:

1. **SingleBotChatPanel**: For interacting with a single chat bot
2. **MultiBotChatPanel**: For interacting with multiple chat bots simultaneously

### Single Bot Chat Panel

The `SingleBotChatPanel` component renders a single conversation panel for the specified bot. It uses the `useChat` hook to manage the chat state and interactions with the bot.

```mermaid
graph TD
    subgraph "SingleBotChatPanel"
        SingleBotPanel["SingleBotChatPanel (SingleBotChatPanel.tsx)"]
        SingleBotPanel --> UseChat["useChat hook"]
        SingleBotPanel --> Conversation["ConversationPanel"]
        
        UseChat --> ChatState["Chat State (chatFamily atom)"]
        UseChat --> BotInstance["Bot Instance"]
        
        Conversation --> SendMessage["sendMessage"]
        Conversation --> StopGenerating["stopGenerating"]
        Conversation --> ResetConversation["resetConversation"]
    end
```

The `SingleBotChatPanel` is a simple component that essentially passes through the chat state and functions from the `useChat` hook to the `ConversationPanel` component.

Sources:
- [src/app/pages/SingleBotChatPanel.tsx:10-27]()
- [src/app/hooks/use-chat.ts:12-138]()

### Multi-Bot Chat Panel

The `MultiBotChatPanel` component is more complex, supporting different layouts for displaying multiple bots side by side. It uses the `layoutAtom` to determine which layout to display:

```mermaid
graph TD
    subgraph "MultiBotChatPanel Structure"
        MultiBot["MultiBotChatPanel"]
        MultiBot --> LayoutValue["layoutAtom value"]
        
        LayoutValue --> |"2"| TwoPanel["TwoBotChatPanel"]
        LayoutValue --> |"3"| ThreePanel["ThreeBotChatPanel"]
        LayoutValue --> |"4"| FourPanel["FourBotChatPanel"]
        LayoutValue --> |"sixGrid"| SixPanel["SixBotChatPanel"]
        LayoutValue --> |"imageInput"| ImagePanel["ImageInputPanel"]
        
        TwoPanel & ThreePanel & FourPanel & SixPanel & ImagePanel --> GeneralPanel["GeneralChatPanel"]
        
        GeneralPanel --> ConversationPanels["Multiple ConversationPanel components"]
        GeneralPanel --> SharedInput["Shared ChatMessageInput"]
    end
```

Each specific panel layout (like `TwoBotChatPanel`) creates the appropriate number of chat instances using the `useChat` hook and passes them to the `GeneralChatPanel` component, which renders multiple `ConversationPanel` components in a grid layout with a shared input at the bottom.

Sources:
- [src/app/pages/MultiBotChatPanel.tsx:35-186]()
- [src/app/pages/MultiBotChatPanel.tsx:188-213]()

## The Conversation Panel Component

The `ConversationPanel` component is the most important UI component for chat interactions. It renders a complete chat interface including:

1. A header with bot information and control buttons
2. The message list
3. The message input area

```mermaid
graph TD
    subgraph "ConversationPanel Component"
        ConversationPanel["ConversationPanel (ConversationPanel.tsx)"]
        
        ConversationPanel --> Header["Header Section"]
        ConversationPanel --> MessageList["ChatMessageList"]
        ConversationPanel --> InputSection["Input Section"]
        ConversationPanel --> Dialogs["Dialogs"]
        
        Header --> BotInfo["Bot Info (avatar, name)"]
        Header --> WebAccess["WebAccessCheckbox"]
        Header --> ControlButtons["Control Buttons (share, clear, history)"]
        
        InputSection --> Divider["Divider"]
        InputSection --> MessageInput["ChatMessageInput"]
        InputSection --> ActionButton["Action Button (send/stop)"]
        
        Dialogs --> ShareDialog["ShareDialog"]
        Dialogs --> HistoryDialog["HistoryDialog"]
    end
```

The `ConversationPanel` receives props that include:
- `botId`: The ID of the bot
- `bot`: The bot instance
- `messages`: The list of messages
- `onUserSendMessage`: Function to send a message
- `generating`: Boolean indicating if the bot is generating a response
- `stopGenerating`: Function to stop generation
- `resetConversation`: Function to reset the conversation
- `mode`: Display mode ('full' or 'compact')
- `onSwitchBot`: Optional function to switch bots in multi-bot view

Sources:
- [src/app/components/Chat/ConversationPanel.tsx:22-32]()
- [src/app/components/Chat/ConversationPanel.tsx:34-159]()

## State Management

ChatHub uses Jotai for state management. The UI state is managed using atoms for chat state, theme, sidebar collapse state, and layout configuration.

```mermaid
graph LR
    subgraph "UI State Atoms"
        chatFamily["chatFamily (chat state atom family)"]
        themeAtoms["Theme Atoms (themeColorAtom, followArcThemeAtom)"]
        layoutAtom["layoutAtom (multi-panel layout)"]
        sidebarAtom["sidebarCollapsedAtom"]
        modalAtoms["Modal Atoms (showPremiumModalAtom, etc.)"]
    end
    
    subgraph "UI Components"
        ConversationComponents["Conversation Components"]
        LayoutComponents["Layout Components"]
        SidebarComponent["Sidebar Component"]
        MultiBotPanel["MultiBotChatPanel"]
    end
    
    chatFamily <--> ConversationComponents
    themeAtoms <--> LayoutComponents
    sidebarAtom <--> SidebarComponent
    layoutAtom <--> MultiBotPanel
    modalAtoms <--> LayoutComponents
```

### Chat State Management

The chat state is managed through the `chatFamily` atom family, which creates individual atoms for each bot and page combination. The `useChat` hook provides a clean interface for components to interact with this state.

The chat state includes:
- The bot instance
- The message history
- Generation state (if a message is being generated)
- The abort controller for canceling generation
- A unique conversation ID

The `useChat` hook returns an object with functions for sending messages, resetting the conversation, and stopping message generation.

Sources:
- [src/app/state/index.ts:13-25]()
- [src/app/hooks/use-chat.ts:12-138]()

### Layout and Theme State

The UI layout configuration is stored in atoms:
- `layoutAtom`: Controls the layout of the multi-bot chat panel (2, 3, 4, 6 panels, or image input mode)
- `themeColorAtom`: Stores the theme color
- `followArcThemeAtom`: Controls whether to follow the Arc browser theme
- `sidebarCollapsedAtom`: Tracks whether the sidebar is collapsed

These atoms use `atomWithStorage` from Jotai, which persists the state values in browser storage.

Sources:
- [src/app/state/index.ts:27-31]()
- [src/app/pages/MultiBotChatPanel.tsx:20]()

## Message Input and Display

The chat interface includes components for inputting messages and displaying the conversation history.

### ChatMessageInput Component

The `ChatMessageInput` component provides a text input for sending messages to bots. It supports features like:
- Text input with auto-focus
- Image input for bots that support it
- Custom action buttons (Send or Stop buttons)
- Different display modes (full or compact)

### ChatMessageList Component

The `ChatMessageList` component displays the conversation history as a scrollable list of messages. Each message is rendered using a `ChatMessageCard` component, which supports:
- Markdown rendering for bot responses
- Error display and actions
- User message display with optional image attachments

Sources:
- [src/app/components/Chat/ConversationPanel.tsx:134-150]()

## Panel Layouts

The multi-bot chat panel supports several different layouts, controlled by the `layoutAtom`:

| Layout Value | Description |
|--------------|-------------|
| 2 | Two bots side by side |
| 3 | Three bots in a grid |
| 4 | Four bots in a 2×2 grid |
| 'sixGrid' | Six bots in a 3×2 grid |
| 'imageInput' | Three specific bots with image input support |

Each layout is implemented as a separate component that creates the appropriate number of chat instances and passes them to the `GeneralChatPanel` component.

Sources:
- [src/app/pages/MultiBotChatPanel.tsx:137-186]()
- [src/app/pages/MultiBotChatPanel.tsx:188-202]()

## UI Interaction Flow

The following diagram illustrates the data flow during a typical user interaction with the chat interface:

```mermaid
sequenceDiagram
    participant User
    participant Input as "ChatMessageInput"
    participant Panel as "ConversationPanel"
    participant Hook as "useChat Hook"
    participant Bot as "Bot Instance"
    participant State as "Chat State (Jotai)"
    participant List as "ChatMessageList"
    
    User->>Input: Types message and clicks Send
    Input->>Panel: onSubmit(input, image?)
    Panel->>Hook: sendMessage(input, image?)
    Hook->>State: Add user message and empty bot message
    Hook->>Bot: sendMessage(params)
    State-->>List: Update with new messages
    Bot->>Hook: Stream response chunks
    Hook->>State: Update bot message text
    State-->>List: Update with new bot text
    List-->>User: Display updated messages
```

This flow shows how user actions propagate through the component hierarchy and state management system to create a responsive chat interface.

Sources:
- [src/app/hooks/use-chat.ts:28-84]()
- [src/app/components/Chat/ConversationPanel.tsx:48-53]()

## Conclusion

The ChatHub UI system provides a flexible framework for interacting with multiple AI chat services through a common interface. The component-based architecture with React and Jotai for state management allows for modular development and extension. The key components are the Layout, Sidebar, and ConversationPanel, which work together to create a seamless user experience.

For information about the specific bot implementations that integrate with this UI, see [Bot System](#2). For details about the settings interface, see [Settings and Configuration](#4).

---

