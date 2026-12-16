<!-- source: DeepWiki mcp.deepwiki.com · repo dataelement/bisheng · extra page Client Chat UI · fetched 2026-11-22 -->

# Client Chat UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/backend/bisheng/dsh/api/endpoints/settings.py](src/backend/bisheng/dsh/api/endpoints/settings.py)
- [src/backend/bisheng/workstation/api/endpoints/knowledge.py](src/backend/bisheng/workstation/api/endpoints/knowledge.py)
- [src/backend/bisheng/workstation/domain/services/media_cover_service.py](src/backend/bisheng/workstation/domain/services/media_cover_service.py)
- [src/backend/test/workstation/test_upload_video_cover.py](src/backend/test/workstation/test_upload_video_cover.py)
- [src/frontend/client/src/api/chatApi.ts](src/frontend/client/src/api/chatApi.ts)
- [src/frontend/client/src/components/Chat/AiChatInput.tsx](src/frontend/client/src/components/Chat/AiChatInput.tsx)
- [src/frontend/client/src/components/Chat/AiChatMessages.tsx](src/frontend/client/src/components/Chat/AiChatMessages.tsx)
- [src/frontend/client/src/components/Chat/AiMessageBubble.tsx](src/frontend/client/src/components/Chat/AiMessageBubble.tsx)
- [src/frontend/client/src/components/Chat/AiModelSelect.tsx](src/frontend/client/src/components/Chat/AiModelSelect.tsx)
- [src/frontend/client/src/components/Chat/ChatView.tsx](src/frontend/client/src/components/Chat/ChatView.tsx)
- [src/frontend/client/src/components/Chat/HeaderTitle.tsx](src/frontend/client/src/components/Chat/HeaderTitle.tsx)
- [src/frontend/client/src/components/Chat/Input/AgentToolSelector.tsx](src/frontend/client/src/components/Chat/Input/AgentToolSelector.tsx)
- [src/frontend/client/src/components/Chat/Input/AttachmentBar.tsx](src/frontend/client/src/components/Chat/Input/AttachmentBar.tsx)
- [src/frontend/client/src/components/Chat/Input/ChatFormTools.tsx](src/frontend/client/src/components/Chat/Input/ChatFormTools.tsx)
- [src/frontend/client/src/components/Chat/Input/ChatKnowledge.tsx](src/frontend/client/src/components/Chat/Input/ChatKnowledge.tsx)
- [src/frontend/client/src/components/Chat/Input/KnowledgeListPanel.tsx](src/frontend/client/src/components/Chat/Input/KnowledgeListPanel.tsx)
- [src/frontend/client/src/components/Chat/Input/attachmentBarPlacement.test.ts](src/frontend/client/src/components/Chat/Input/attachmentBarPlacement.test.ts)
- [src/frontend/client/src/components/Chat/Messages/DeepThinkingGroup.tsx](src/frontend/client/src/components/Chat/Messages/DeepThinkingGroup.tsx)
- [src/frontend/client/src/components/Chat/Messages/MinimalHoverButtons.tsx](src/frontend/client/src/components/Chat/Messages/MinimalHoverButtons.tsx)
- [src/frontend/client/src/components/Chat/Messages/SiblingSwitch.tsx](src/frontend/client/src/components/Chat/Messages/SiblingSwitch.tsx)
- [src/frontend/client/src/components/Chat/Messages/ThinkingContent.tsx](src/frontend/client/src/components/Chat/Messages/ThinkingContent.tsx)
- [src/frontend/client/src/components/Chat/Messages/ToolCallDisplay.tsx](src/frontend/client/src/components/Chat/Messages/ToolCallDisplay.tsx)
- [src/frontend/client/src/components/Chat/attachments/MediaAttachmentChip.tsx](src/frontend/client/src/components/Chat/attachments/MediaAttachmentChip.tsx)
- [src/frontend/client/src/components/Chat/attachments/UploadAttachmentThumbnail.tsx](src/frontend/client/src/components/Chat/attachments/UploadAttachmentThumbnail.tsx)
- [src/frontend/client/src/components/Conversations/Convo.tsx](src/frontend/client/src/components/Conversations/Convo.tsx)
- [src/frontend/client/src/components/Conversations/ConvoOptions/ConvoOptions.tsx](src/frontend/client/src/components/Conversations/ConvoOptions/ConvoOptions.tsx)
- [src/frontend/client/src/components/Conversations/ConvoOptions/useDeleteConversationConfirm.ts](src/frontend/client/src/components/Conversations/ConvoOptions/useDeleteConversationConfirm.ts)
- [src/frontend/client/src/components/Conversations/Fork.tsx](src/frontend/client/src/components/Conversations/Fork.tsx)
- [src/frontend/client/src/components/Conversations/HoverToggle.tsx](src/frontend/client/src/components/Conversations/HoverToggle.tsx)
- [src/frontend/client/src/components/Linsight/Input/ContextChips.tsx](src/frontend/client/src/components/Linsight/Input/ContextChips.tsx)
- [src/frontend/client/src/components/Linsight/Input/KnowledgeSpaceSelect.tsx](src/frontend/client/src/components/Linsight/Input/KnowledgeSpaceSelect.tsx)
- [src/frontend/client/src/components/Linsight/Input/ModelSelector.tsx](src/frontend/client/src/components/Linsight/Input/ModelSelector.tsx)
- [src/frontend/client/src/components/Linsight/Input/PlusMenu.tsx](src/frontend/client/src/components/Linsight/Input/PlusMenu.tsx)
- [src/frontend/client/src/components/Linsight/Input/SkillSelector.tsx](src/frontend/client/src/components/Linsight/Input/SkillSelector.tsx)
- [src/frontend/client/src/components/Linsight/Input/TaskModeInput.tsx](src/frontend/client/src/components/Linsight/Input/TaskModeInput.tsx)
- [src/frontend/client/src/components/Linsight/Input/TaskModeToggle.tsx](src/frontend/client/src/components/Linsight/Input/TaskModeToggle.tsx)
- [src/frontend/client/src/components/Linsight/Input/ToolsSelect.tsx](src/frontend/client/src/components/Linsight/Input/ToolsSelect.tsx)
- [src/frontend/client/src/components/Nav/Nav.tsx](src/frontend/client/src/components/Nav/Nav.tsx)
- [src/frontend/client/src/components/Nav/NewChat.tsx](src/frontend/client/src/components/Nav/NewChat.tsx)
- [src/frontend/client/src/components/ui/CommentDialog.tsx](src/frontend/client/src/components/ui/CommentDialog.tsx)
- [src/frontend/client/src/components/ui/ExpandableSearchField.tsx](src/frontend/client/src/components/ui/ExpandableSearchField.tsx)
- [src/frontend/client/src/components/ui/Select.test.tsx](src/frontend/client/src/components/ui/Select.test.tsx)
- [src/frontend/client/src/components/ui/Select.tsx](src/frontend/client/src/components/ui/Select.tsx)
- [src/frontend/client/src/hooks/useAiChat.test.ts](src/frontend/client/src/hooks/useAiChat.test.ts)
- [src/frontend/client/src/hooks/useAiChat.ts](src/frontend/client/src/hooks/useAiChat.ts)
- [src/frontend/client/src/hooks/useAiChatSSE.ts](src/frontend/client/src/hooks/useAiChatSSE.ts)
- [src/frontend/client/src/hooks/usePrefersMobileLayout.tsx](src/frontend/client/src/hooks/usePrefersMobileLayout.tsx)
- [src/frontend/client/src/main.jsx](src/frontend/client/src/main.jsx)
- [src/frontend/client/src/mobile.css](src/frontend/client/src/mobile.css)
- [src/frontend/client/src/pages/Subscription/Article/AddToKnowledgeModal.tsx](src/frontend/client/src/pages/Subscription/Article/AddToKnowledgeModal.tsx)
- [src/frontend/client/src/pages/appChat/appUtils/skillMethod.ts](src/frontend/client/src/pages/appChat/appUtils/skillMethod.ts)
- [src/frontend/client/src/pages/appChat/components/AppSidebarConvoItem.tsx](src/frontend/client/src/pages/appChat/components/AppSidebarConvoItem.tsx)
- [src/frontend/client/src/pages/appChat/components/InputFiles.tsx](src/frontend/client/src/pages/appChat/components/InputFiles.tsx)
- [src/frontend/client/src/pages/appChat/components/MessageRunlog.tsx](src/frontend/client/src/pages/appChat/components/MessageRunlog.tsx)
- [src/frontend/client/src/pages/appChat/useFileDropAndPaste.ts](src/frontend/client/src/pages/appChat/useFileDropAndPaste.ts)
- [src/frontend/client/src/utils/mediaAttachmentUtils.ts](src/frontend/client/src/utils/mediaAttachmentUtils.ts)
- [src/frontend/platform/src/components/bs-comp/chatComponent/MessageBs.tsx](src/frontend/platform/src/components/bs-comp/chatComponent/MessageBs.tsx)
- [src/frontend/platform/src/components/bs-comp/chatComponent/MessageButtons.tsx](src/frontend/platform/src/components/bs-comp/chatComponent/MessageButtons.tsx)
- [src/frontend/platform/src/components/bs-comp/chatComponent/MessagePanne.tsx](src/frontend/platform/src/components/bs-comp/chatComponent/MessagePanne.tsx)
- [src/frontend/platform/src/components/bs-comp/chatComponent/index.tsx](src/frontend/platform/src/components/bs-comp/chatComponent/index.tsx)
- [src/frontend/platform/src/components/bs-comp/chatComponent/messageStore.ts](src/frontend/platform/src/components/bs-comp/chatComponent/messageStore.ts)
- [src/frontend/platform/src/controllers/dshRequestCompatibility.test.ts](src/frontend/platform/src/controllers/dshRequestCompatibility.test.ts)
- [src/frontend/platform/src/index.tsx](src/frontend/platform/src/index.tsx)
- [src/frontend/platform/src/pages/BuildPage/flow/FlowChat/Chat.tsx](src/frontend/platform/src/pages/BuildPage/flow/FlowChat/Chat.tsx)
- [src/frontend/platform/src/pages/BuildPage/flow/FlowChat/ChatMessages.tsx](src/frontend/platform/src/pages/BuildPage/flow/FlowChat/ChatMessages.tsx)
- [src/frontend/platform/src/pages/BuildPage/flow/FlowChat/ChatPane.tsx](src/frontend/platform/src/pages/BuildPage/flow/FlowChat/ChatPane.tsx)
- [src/frontend/platform/src/pages/BuildPage/flow/FlowChat/MessageBs.tsx](src/frontend/platform/src/pages/BuildPage/flow/FlowChat/MessageBs.tsx)
- [src/frontend/platform/src/pages/BuildPage/flow/FlowChat/MessageBsChoose.tsx](src/frontend/platform/src/pages/BuildPage/flow/FlowChat/MessageBsChoose.tsx)
- [src/frontend/platform/src/pages/BuildPage/flow/FlowChat/messageStore.ts](src/frontend/platform/src/pages/BuildPage/flow/FlowChat/messageStore.ts)
- [src/frontend/platform/src/pages/DshLogin/dshLoginPage.test.tsx](src/frontend/platform/src/pages/DshLogin/dshLoginPage.test.tsx)
- [src/frontend/platform/src/pages/DshLogin/index.tsx](src/frontend/platform/src/pages/DshLogin/index.tsx)
- [src/frontend/platform/src/pages/SystemPage/dsh/SettingsPanel.tsx](src/frontend/platform/src/pages/SystemPage/dsh/SettingsPanel.tsx)
- [src/frontend/platform/src/types/flow/index.ts](src/frontend/platform/src/types/flow/index.ts)
- [src/frontend/platform/src/util/utils.ts](src/frontend/platform/src/util/utils.ts)
- [src/frontend/platform/src/utils/dshLoginReturn.test.ts](src/frontend/platform/src/utils/dshLoginReturn.test.ts)
- [src/frontend/platform/src/utils/loginReturnTo.ts](src/frontend/platform/src/utils/loginReturnTo.ts)

</details>



This page details the client-side components that form the chat user interface in Bisheng. It covers the main `ChatView` component, how messages are rendered in bubbles, the display of deep-thinking processes and tool calls, the chat input area with its various selectors (knowledge, tools, models), attachment handling, and the conversation list.

## ChatView Component

The `ChatView` component [src/frontend/client/src/components/Chat/ChatView.tsx:66-66]() is the central orchestrator for the chat interface. It manages the overall state of a conversation, including messages, input text, selected knowledge bases, tools, and the active chat model. It integrates various sub-components to provide a complete chat experience.

### State Management

`ChatView` utilizes React's `useState` and Recoil for managing its state:
*   `inputText`: The current text in the chat input box [src/frontend/client/src/components/Chat/ChatView.tsx:73-73]().
*   `taskMode`: A global Recoil atom (`taskModeState`) that determines if the chat is in task mode [src/frontend/client/src/components/Chat/ChatView.tsx:80-80](). This allows for persistent task mode state across different views due to `KeepAlive` caching.
*   `chatModel`: The currently selected chat model, managed by a Recoil atom (`store.chatModel`) [src/frontend/client/src/components/Chat/ChatView.tsx:84-84]().
*   `selectedOrgKbs`: A Recoil atom (`store.selectedOrgKbs`) storing the selected organizational knowledge bases [src/frontend/client/src/components/Chat/ChatView.tsx:85-85]().
*   `selectedAgentTools`: A Recoil atom (`store.selectedAgentTools`) for selected agent tools [src/frontend/client/src/components/Chat/ChatView.tsx:86-86]().
*   `searchType`: A Recoil atom (`store.searchType`) for the type of search (e.g., web search) [src/frontend/client/src/components/Chat/ChatView.tsx:88-88]().

### Data Flow

The `ChatView` component interacts with several hooks and APIs to fetch and manage data:
*   `useAiChat`: A custom hook [src/frontend/client/src/hooks/useAiChat.ts:98-98]() that handles core chat logic, including message submission, SSE lifecycle, and managing messages for different conversations.
*   `useGetBsConfig`: Fetches the Bisheng configuration [src/frontend/client/src/components/Chat/ChatView.tsx:82-82](), which includes available models, knowledge bases, and tools.
*   `useGetOrgToolList`: Retrieves a list of organizational tools/knowledge bases, filtering for visibility [src/frontend/client/src/components/Chat/ChatView.tsx:98-107]().
*   `useChatModelResolution`: Resolves the appropriate chat model based on the current mode (daily or task) and user/admin defaults [src/frontend/client/src/hooks/useChatModelResolution.ts:34-34]().

### Core Rendering

`ChatView` renders the following main sections:
*   `AiChatMessages`: Displays the list of messages in the conversation [src/frontend/client/src/components/Chat/AiChatMessages.tsx:1-1]().
*   `AiChatInput`: Provides the input area for sending messages, along with selectors for models, knowledge bases, and tools [src/frontend/client/src/components/Chat/AiChatInput.tsx:1-1]().
*   `PinnedTaskPanel` and `WorkspacePanel`: Components related to the Linsight task mode, displayed when active [src/frontend/client/src/components/Chat/ChatView.tsx:12-13]().

```mermaid
graph TD
    ChatView["ChatView (src/frontend/client/src/components/Chat/ChatView.tsx)"]
    ChatView --> AiChatMessages["AiChatMessages (src/frontend/client/src/components/Chat/AiChatMessages.tsx)"]
    ChatView --> AiChatInput["AiChatInput (src/frontend/client/src/components/Chat/AiChatInput.tsx)"]
    ChatView --> PinnedTaskPanel["PinnedTaskPanel (src/frontend/client/src/components/Linsight/Execution/PinnedTaskPanel.tsx)"]
    ChatView --> WorkspacePanel["WorkspacePanel (src/frontend/client/src/components/Linsight/Artifacts/WorkspacePanel.tsx)"]

    AiChatInput --> AiModelSelect["AiModelSelect (src/frontend/client/src/components/Chat/AiModelSelect.tsx)"]
    AiChatInput --> ChatKnowledge["ChatKnowledge (src/frontend/client/src/components/Chat/Input/ChatKnowledge.tsx)"]
    AiChatInput --> AgentToolSelector["AgentToolSelector (src/frontend/client/src/components/Chat/Input/AgentToolSelector.tsx)"]
    AiChatInput --> InputFiles["InputFiles (src/frontend/client/src/pages/appChat/components/InputFiles.tsx)"]
    AiChatInput --> TaskModeToggle["TaskModeToggle (src/frontend/client/src/components/Linsight/Input/TaskModeToggle.tsx)"]
    AiChatInput --> SkillSelector["SkillSelector (src/frontend/client/src/components/Linsight/Input/SkillSelector.tsx)"]
    AiChatInput --> AttachmentBar["AttachmentBar (src/frontend/client/src/components/Chat/Input/AttachmentBar.tsx)"]

    AiChatMessages --> AiMessageBubble["AiMessageBubble (src/frontend/client/src/components/Chat/AiMessageBubble.tsx)"]
    AiMessageBubble --> DeepThinkingGroup["DeepThinkingGroup (src/frontend/client/src/components/Chat/Messages/DeepThinkingGroup.tsx)"]
    AiMessageBubble --> ToolCallDisplay["ToolCallDisplay (src/frontend/client/src/components/Chat/Messages/ToolCallDisplay.tsx)"]
    AiMessageBubble --> Markdown["Markdown (src/frontend/client/src/components/Chat/Messages/Content/Markdown.tsx)"]
    AiMessageBubble --> UploadedFileList["UploadedFileList (src/frontend/client/src/components/Chat/AiMessageBubble.tsx)"]

    ChatView -- "uses" --> useAiChat["useAiChat (src/frontend/client/src/hooks/useAiChat.ts)"]
    ChatView -- "uses" --> useGetBsConfig["useGetBsConfig (src/frontend/client/src/hooks/queries/data-provider.ts)"]
    ChatView -- "uses" --> useChatModelResolution["useChatModelResolution (src/frontend/client/src/hooks/useChatModelResolution.ts)"]
    ChatView -- "uses" --> taskModeState["taskModeState (src/frontend/client/src/store/linsight.ts)"]
    ChatView -- "uses" --> store.chatModel["store.chatModel (src/frontend/client/src/store/index.ts)"]
    ChatView -- "uses" --> store.selectedOrgKbs["store.selectedOrgKbs (src/frontend/client/src/store/index.ts)"]
    ChatView -- "uses" --> store.selectedAgentTools["store.selectedAgentTools (src/frontend/client/src/store/index.ts)"]
```
**Diagram: ChatView Component Structure and Dependencies**

Sources:
*   [src/frontend/client/src/components/Chat/ChatView.tsx]()
*   [src/frontend/client/src/hooks/useAiChat.ts]()
*   [src/frontend/client/src/components/Chat/AiChatMessages.tsx]()
*   [src/frontend/client/src/components/Chat/AiChatInput.tsx]()
*   [src/frontend/client/src/store/linsight.ts]()
*   [src/frontend/client/src/store/index.ts]()

## Message Bubbles

Individual chat messages are rendered by the `AiMessageBubble` component [src/frontend/client/src/components/Chat/AiMessageBubble.tsx:1-1](). This component is responsible for displaying user and assistant messages, including their content, attachments, and any associated metadata like feedback buttons or regeneration options.

### Message Structure

The `ChatMessage` interface [src/frontend/client/src/api/chatApi.ts:122-177]() defines the structure of a message, including:
*   `messageId`, `parentMessageId`, `conversationId`: Identifiers for message hierarchy and conversation.
*   `sender`: "user" or "assistant".
*   `text`: The main content of the message.
*   `error`, `errorCode`, `errorText`, `errorType`, `errorDetail`: Fields for displaying error states.
*   `files`: An array of attached files.
*   `citations`: References to external sources.
*   `events`: An ordered log of `AgentEvent`s [src/frontend/client/src/api/chatApi.ts:105-120]() for agent-native rendering, including `thinking` segments and `tool_call`s.

### Rendering Content

`AiMessageBubble` conditionally renders different types of content:
*   **Markdown**: The primary text content is rendered using the `Markdown` component [src/frontend/client/src/components/Chat/Messages/Content/Markdown.tsx]() to support rich text formatting.
*   **Attachments**: User-uploaded files are displayed using `UploadedFileList` [src/frontend/client/src/components/Chat/AiMessageBubble.tsx:53-130](). This includes `MessageImage` for image files and `MediaAttachmentChip` or `ChatHistoryFileRow` for other file types.
*   **Deep Thinking and Tool Calls**: These are special rendering cases for assistant messages.

### Deep Thinking and Tool Call Rendering

When an assistant message involves complex processing, `AiMessageBubble` displays these steps:
*   **Deep Thinking**: `DeepThinkingGroup` [src/frontend/client/src/components/Chat/Messages/DeepThinkingGroup.tsx]() and `ThinkingContent` [src/frontend/client/src/components/Chat/Messages/ThinkingContent.tsx]() components are used to visualize the "thinking" phases of the AI agent. These components process `AgentEvent`s of type `"thinking"` [src/frontend/client/src/api/chatApi.ts:106-114]() to show the agent's internal monologue or reasoning process.
*   **Tool Calls**: `ToolCallDisplay` [src/frontend/client/src/components/Chat/Messages/ToolCallDisplay.tsx]() renders the details of tools invoked by the agent. This component processes `AgentEvent`s of type `"tool_call"` [src/frontend/client/src/api/chatApi.ts:115-115](), displaying the tool's name, arguments, and results or errors.

```mermaid
graph TD
    ChatMessage["ChatMessage (src/frontend/client/src/api/chatApi.ts)"]
    AiMessageBubble["AiMessageBubble (src/frontend/client/src/components/Chat/AiMessageBubble.tsx)"]

    AiMessageBubble -- "renders text" --> Markdown["Markdown (src/frontend/client/src/components/Chat/Messages/Content/Markdown.tsx)"]
    AiMessageBubble -- "renders files" --> UploadedFileList["UploadedFileList (src/frontend/client/src/components/Chat/AiMessageBubble.tsx)"]
    UploadedFileList --> MessageImage["MessageImage (src/frontend/client/src/components/Chat/Messages/Content/MessageImage.tsx)"]
    UploadedFileList --> MediaAttachmentChip["MediaAttachmentChip (src/frontend/client/src/components/Chat/attachments/MediaAttachmentChip.tsx)"]
    UploadedFileList --> ChatHistoryFileRow["ChatHistoryFileRow (src/frontend/client/src/components/Chat/attachments/ChatHistoryFileRow.tsx)"]

    ChatMessage -- "contains events[]" --> AgentEvent["AgentEvent (src/frontend/client/src/api/chatApi.ts)"]
    AgentEvent -- "type: 'thinking'" --> DeepThinkingGroup["DeepThinkingGroup (src/frontend/client/src/components/Chat/Messages/DeepThinkingGroup.tsx)"]
    DeepThinkingGroup --> ThinkingContent["ThinkingContent (src/frontend/client/src/components/Chat/Messages/ThinkingContent.tsx)"]
    AgentEvent -- "type: 'tool_call'" --> ToolCallDisplay["ToolCallDisplay (src/frontend/client/src/components/Chat/Messages/ToolCallDisplay.tsx)"]

    AiMessageBubble -- "provides feedback" --> MessageFeedbackButtons["MessageFeedbackButtons (src/frontend/client/src/components/Chat/MessageFeedbackButtons.tsx)"]
    AiMessageBubble -- "provides copy" --> CopyButton["CopyButton (src/frontend/client/src/components/Chat/MessageCopyButton.tsx)"]
    AiMessageBubble -- "provides TTS" --> TextToSpeechButton["TextToSpeechButton (src/frontend/client/src/components/Voice/TextToSpeechButton.tsx)"]
```
**Diagram: AiMessageBubble Rendering Flow**

Sources:
*   [src/frontend/client/src/components/Chat/AiMessageBubble.tsx]()
*   [src/frontend/client/src/api/chatApi.ts]()
*   [src/frontend/client/src/components/Chat/Messages/DeepThinkingGroup.tsx]()
*   [src/frontend/client/src/components/Chat/Messages/ThinkingContent.tsx]()
*   [src/frontend/client/src/components/Chat/Messages/ToolCallDisplay.tsx]()

## Chat Input

The `AiChatInput` component [src/frontend/client/src/components/Chat/AiChatInput.tsx:1-1]() provides the user interface for typing messages and interacting with various chat features. It's a memoized component to optimize re-renders.

### Features

The `AiChatInputFeatures` interface [src/frontend/client/src/components/Chat/AiChatInput.tsx:42-53]() defines configurable features:
*   `modelSelect`: Model selection dropdown.
*   `knowledgeBase`: Knowledge base selector.
*   `tools`: Tool selector.
*   `fileUpload`: File attachment functionality.
*   `voiceInput`: Speech-to-text input.
*   `taskModeEntry`: Entry point for task mode.
*   `taskMode`: Indicates if the input is specifically for task mode.

### Input Elements

1.  **Textarea**: `TextareaAutosize` [src/frontend/client/src/components/ui/TextareaAutosize.tsx]() allows for multi-line input that automatically adjusts its height.
2.  **Send Button**: Triggers the `onSend` callback [src/frontend/client/src/components/Chat/AiChatInput.tsx:104-104]() to send the message.
3.  **Stop Button**: Appears when `isStreaming` or `taskRunning` is true, allowing the user to stop the AI's generation [src/frontend/client/src/components/Chat/AiChatInput.tsx:105-105]().

### Selectors

The input bar integrates several selectors:

#### Model Selector

`AiModelSelect` [src/frontend/client/src/components/Chat/AiModelSelect.tsx:1-1]() allows users to choose the AI model for the conversation.
*   It displays a dropdown with available models (`options`) [src/frontend/client/src/components/Chat/AiModelSelect.tsx:13-13]().
*   `uniqueOptions` memoization ensures no duplicate models are shown [src/frontend/client/src/components/Chat/AiModelSelect.tsx:31-45]().
*   It handles automatic selection of a default model if the current `value` is invalid or missing [src/frontend/client/src/components/Chat/AiModelSelect.tsx:56-71]().

#### Knowledge Base Selector

`ChatKnowledge` [src/frontend/client/src/components/Chat/Input/ChatKnowledge.tsx:1-1]() provides functionality to select knowledge spaces and organizational knowledge bases.
*   It supports two variants: `'plus'` for file upload and task mode entry, and `'knowledge'` for direct knowledge selection [src/frontend/client/src/components/Chat/Input/ChatKnowledge.tsx:73-76]().
*   It fetches and categorizes knowledge spaces using `useCategorizedKnowledgeSpaces` [src/frontend/client/src/components/Chat/Input/ChatKnowledge.tsx:133-136]().
*   Organizational KBs are fetched via `useGetOrgToolPages` [src/frontend/client/src/components/Chat/Input/ChatKnowledge.tsx:153-158]() and sorted based on admin configuration [src/frontend/client/src/components/Chat/Input/ChatKnowledge.tsx:169-173]().

#### Tool Selector

`AgentToolSelector` [src/frontend/client/src/components/Chat/Input/AgentToolSelector.tsx:1-1]() is used to select agent tools.
*   It displays available tools grouped by categories [src/frontend/client/src/components/Chat/Input/AgentToolSelector.tsx:41-41]().
*   Tools are initialized based on `default_checked` flags from the `bsConfig` [src/frontend/client/src/components/Chat/Input/AgentToolSelector.tsx:67-87]().
*   Users can toggle tool groups on/off using switches [src/frontend/client/src/components/Chat/Input/AgentToolSelector.tsx:101-120]().
*   The deprecated `ChatToolDown` [src/frontend/client/src/components/Chat/Input/ChatFormTools.tsx:27-96]() is used for older configurations without the new agent tool structure, primarily for web search.

### Attachments

File attachments are handled by `InputFiles` [src/frontend/client/src/pages/appChat/components/InputFiles.tsx:1-1]().
*   It supports single file uploads and folder uploads (for task mode) [src/frontend/client/src/pages/appChat/components/InputFiles.tsx:142-142]().
*   Files are uploaded via `uploadChatFile` API [src/frontend/client/src/pages/appChat/components/InputFiles.tsx:4-4]().
*   It displays upload progress and thumbnails for attached files [src/frontend/client/src/pages/appChat/components/InputFiles.tsx:7-8]().
*   The `AttachmentBar` [src/frontend/client/src/components/Chat/Input/AttachmentBar.tsx]() component renders the selected knowledge bases, tools, and uploaded files as chips above the input textarea.

```mermaid
graph TD
    AiChatInput["AiChatInput (src/frontend/client/src/components/Chat/AiChatInput.tsx)"]
    AiChatInput --> TextareaAutosize["TextareaAutosize (src/frontend/client/src/components/ui/TextareaAutosize.tsx)"]
    AiChatInput --> SendButton["Send Button"]
    AiChatInput --> StopButton["Stop Button"]

    AiChatInput -- "modelSelect" --> AiModelSelect["AiModelSelect (src/frontend/client/src/components/Chat/AiModelSelect.tsx)"]
    AiChatInput -- "knowledgeBase" --> ChatKnowledge["ChatKnowledge (src/frontend/client/src/components/Chat/Input/ChatKnowledge.tsx)"]
    AiChatInput -- "tools" --> AgentToolSelector["AgentToolSelector (src/frontend/client/src/components/Chat/Input/AgentToolSelector.tsx)"]
    AiChatInput -- "fileUpload" --> InputFiles["InputFiles (src/frontend/client/src/pages/appChat/components/InputFiles.tsx)"]
    AiChatInput -- "voiceInput" --> SpeechToTextComponent["SpeechToTextComponent (src/frontend/client/src/components/Voice/SpeechToText.tsx)"]
    AiChatInput -- "taskModeEntry" --> TaskModeToggle["TaskModeToggle (src/frontend/client/src/components/Linsight/Input/TaskModeToggle.tsx)"]
    AiChatInput -- "taskMode" --> SkillSelector["SkillSelector (src/frontend/client/src/components/Linsight/Input/SkillSelector.tsx)"]

    AiChatInput --> AttachmentBar["AttachmentBar (src/frontend/client/src/components/Chat/Input/AttachmentBar.tsx)"]
    AttachmentBar -- "displays" --> SelectedKnowledgeChips["Selected Knowledge Chips"]
    AttachmentBar -- "displays" --> SelectedToolChips["Selected Tool Chips"]
    AttachmentBar -- "displays" --> UploadedFileChips["Uploaded File Chips"]

    ChatKnowledge -- "fetches" --> useCategorizedKnowledgeSpaces["useCategorizedKnowledgeSpaces (src/frontend/client/src/hooks/useCategorizedKnowledgeSpaces.ts)"]
    ChatKnowledge -- "fetches" --> useGetOrgToolPages["useGetOrgToolPages (src/frontend/client/src/hooks/queries/data-provider.ts)"]
    AgentToolSelector -- "uses" --> store.selectedAgentTools["store.selectedAgentTools (src/frontend/client/src/store/index.ts)"]
    InputFiles -- "uploads via" --> uploadChatFile["uploadChatFile (src/frontend/client/src/api/apps.ts)"]
```
**Diagram: AiChatInput Structure and Interactions**

Sources:
*   [src/frontend/client/src/components/Chat/AiChatInput.tsx]()
*   [src/frontend/client/src/components/Chat/AiModelSelect.tsx]()
*   [src/frontend/client/src/components/Chat/Input/ChatKnowledge.tsx]()
*   [src/frontend/client/src/components/Chat/Input/AgentToolSelector.tsx]()
*   [src/frontend/client/src/pages/appChat/components/InputFiles.tsx]()
*   [src/frontend/client/src/components/Chat/Input/AttachmentBar.tsx]()
*   [src/frontend/client/src/components/Chat/Input/ChatFormTools.tsx]()

## Conversation List

The conversation list is typically displayed in a sidebar, allowing users to switch between different chat sessions.

### `Nav` Component

The main navigation component `Nav` [src/frontend/client/src/components/Nav/Nav.tsx]() renders the sidebar, which includes the list of conversations.

### `NewChat` Component

The `NewChat` component [src/frontend/client/src/components/Nav/NewChat.tsx:1-1]() provides buttons to start a new conversation or a new task.
*   `handleNewTask`: Initiates a new conversation in task mode [src/frontend/client/src/components/Nav/NewChat.tsx:102-118](). It sets the global `taskModeState` Recoil atom to `true` and navigates to `/c/new`.
*   `clickHandler`: Initiates a new regular conversation [src/frontend/client/src/components/Nav/NewChat.tsx:120-137](). It sets `taskModeState` to `false` and navigates to `/c/new`.

### `Convo` Component

Individual conversation items in the list are rendered by the `Convo` component [src/frontend/client/src/components/Conversations/Convo.tsx](). This component displays the conversation title, an icon, and handles selection and deletion of conversations.

```mermaid
graph TD
    Nav["Nav (src/frontend/client/src/components/Nav/Nav.tsx)"]
    Nav --> NewChat["NewChat (src/frontend/client/src/components/Nav/NewChat.tsx)"]
    Nav --> ConversationList["Conversation List"]
    ConversationList --> Convo["Convo (src/frontend/client/src/components/Conversations/Convo.tsx)"]

    NewChat -- "starts new chat" --> useNewConvo["useNewConvo (src/frontend/client/src/hooks/useNewConvo.ts)"]
    NewChat -- "sets task mode" --> taskModeState["taskModeState (src/frontend/client/src/store/linsight.ts)"]
    NewChat -- "navigates to" --> ChatView["ChatView (src/frontend/client/src/components/Chat/ChatView.tsx)"]
```
**Diagram: Conversation List Flow**

Sources:
*   [src/frontend/client/src/components/Nav/Nav.tsx]()
*   [src/frontend/client/src/components/Nav/NewChat.tsx]()
*   [src/frontend/client/src/components/Conversations/Convo.tsx]()
*   [src/frontend/client/src/store/linsight.ts]()

---

