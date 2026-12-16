<!-- source: DeepWiki mcp.deepwiki.com · repo mckaywrigley/chatbot-ui · page 5 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/sidebar/items/presets/create-preset.tsx](components/sidebar/items/presets/create-preset.tsx)
- [components/sidebar/sidebar-switcher.tsx](components/sidebar/sidebar-switcher.tsx)
- [components/ui/textarea-autosize.tsx](components/ui/textarea-autosize.tsx)
- [components/utility/profile-settings.tsx](components/utility/profile-settings.tsx)
- [components/workspace/workspace-settings.tsx](components/workspace/workspace-settings.tsx)
- [lib/export-old-data.ts](lib/export-old-data.ts)
- [lib/server/server-chat-helpers.ts](lib/server/server-chat-helpers.ts)
- [supabase/types.ts](supabase/types.ts)

</details>



## Purpose and Scope

This document provides a technical overview of the Chatbot UI's user interface components and structure. It covers the main user interface elements, their organization, and key interactions between them. For information on chat functionality, see [Chat System](#3), and for details on file handling, see [File and Retrieval System](#4).

## UI Architecture Overview

The Chatbot UI implements a modern React component-based architecture with a focus on modularity and reusability. The UI is structured around a workspace concept that organizes user interactions.

```mermaid
graph TD
    subgraph "UI Architecture"
        WorkspaceLayout["Workspace Layout"] --> SidebarNavigation["Sidebar Navigation"]
        WorkspaceLayout --> ContentArea["Content Area"]
        WorkspaceLayout --> SettingsPanels["Settings Panels"]
        
        SidebarNavigation --> SidebarSwitcher["SidebarSwitcher"]
        SidebarNavigation --> SidebarItems["Sidebar Items"]
        
        ContentArea --> ChatInterface["Chat Interface"]
        ContentArea --> FileDisplay["File Display"]
        ContentArea --> AssistantInterface["Assistant Interface"]
        ContentArea --> ToolInterface["Tool Interface"]
        
        SettingsPanels --> ProfileSettings["Profile Settings"]
        SettingsPanels --> WorkspaceSettings["Workspace Settings"]
    end
```

Sources: [components/sidebar/sidebar-switcher.tsx](), [components/utility/profile-settings.tsx](), [components/workspace/workspace-settings.tsx]()

## Sidebar Navigation System

The sidebar allows users to navigate between different content types through a vertical tab system. The `SidebarSwitcher` component provides the core navigation functionality.

```mermaid
graph TD
    subgraph "Sidebar Navigation"
        SidebarSwitcher["SidebarSwitcher Component"] --> TabsList["TabsList"]
        
        TabsList --> ChatTab["SidebarSwitchItem\n(contentType: chats)"]
        TabsList --> PresetsTab["SidebarSwitchItem\n(contentType: presets)"]
        TabsList --> PromptsTab["SidebarSwitchItem\n(contentType: prompts)"]
        TabsList --> ModelsTab["SidebarSwitchItem\n(contentType: models)"]
        TabsList --> FilesTab["SidebarSwitchItem\n(contentType: files)"]
        TabsList --> CollectionsTab["SidebarSwitchItem\n(contentType: collections)"]
        TabsList --> AssistantsTab["SidebarSwitchItem\n(contentType: assistants)"]
        TabsList --> ToolsTab["SidebarSwitchItem\n(contentType: tools)"]
        
        SidebarSwitcher --> BottomSection["Bottom Section"]
        BottomSection --> ProfileSettingsTrigger["ProfileSettings Trigger"]
    end
```

Sources: [components/sidebar/sidebar-switcher.tsx:18-93]()

Each tab represents a different content type and is rendered with a distinctive icon. The constant `SIDEBAR_ICON_SIZE` (value: 28) is used to maintain consistent icon sizes across the sidebar. When a tab is selected, it triggers the `onContentTypeChange` callback to update the displayed content.

## Settings Panels

The UI includes two primary settings panels accessible from the main interface:

1. Profile Settings
2. Workspace Settings

### Profile Settings

The `ProfileSettings` component provides a comprehensive interface for managing user profile information and API keys:

```mermaid
graph TD
    subgraph "ProfileSettings"
        ProfileSettings["ProfileSettings Component"] --> Sheet["Sheet Component"]
        
        Sheet --> SheetTrigger["SheetTrigger\n(User Image/Icon)"]
        Sheet --> SheetContent["SheetContent"]
        
        SheetContent --> Tabs["Tabs Component"]
        Tabs --> ProfileTab["Profile Tab"]
        Tabs --> APIKeysTab["API Keys Tab"]
        
        ProfileTab --> Username["Username Input"]
        ProfileTab --> ProfileImage["ImagePicker"]
        ProfileTab --> DisplayName["Display Name Input"]
        ProfileTab --> ProfileContext["TextareaAutosize"]
        
        APIKeysTab --> OpenAISettings["OpenAI/Azure Settings"]
        APIKeysTab --> AnthropicKey["Anthropic API Key"]
        APIKeysTab --> GoogleKey["Google Gemini API Key"]
        APIKeysTab --> MistralKey["Mistral API Key"]
        APIKeysTab --> GroqKey["Groq API Key"]
        APIKeysTab --> PerplexityKey["Perplexity API Key"]
        APIKeysTab --> OpenRouterKey["OpenRouter API Key"]
        
        SheetContent --> FooterActions["Footer Actions"]
        FooterActions --> ThemeSwitcher["ThemeSwitcher"]
        FooterActions --> ExportButton["Export Button"]
        FooterActions --> SaveButton["Save Button"]
    end
```

Sources: [components/utility/profile-settings.tsx:46-763]()

The ProfileSettings component features:

- Tab-based organization for categorizing settings
- Username field with availability checking
- Profile image selection with preview
- API key management for multiple LLM providers
- Environment-aware display (hides fields if keys are set via environment variables)
- Theme switching functionality
- Data export capabilities

The panel is implemented as a Sheet (slide-in panel) that can be toggled by clicking the user's profile image or icon.

### Workspace Settings

The `WorkspaceSettings` component allows users to configure workspace-specific settings:

```mermaid
graph TD
    subgraph "WorkspaceSettings"
        WorkspaceSettings["WorkspaceSettings Component"] --> Sheet["Sheet Component"]
        
        Sheet --> SheetTrigger["SheetTrigger\n(Settings Icon)"]
        Sheet --> SheetContent["SheetContent"]
        
        SheetContent --> Tabs["Tabs Component"]
        Tabs --> MainTab["Main Tab"]
        Tabs --> DefaultsTab["Defaults Tab"]
        
        MainTab --> WorkspaceName["Workspace Name Input"]
        MainTab --> WorkspaceImage["ImagePicker"]
        MainTab --> WorkspaceInstructions["TextareaAutosize"]
        
        DefaultsTab --> ChatSettingsForm["ChatSettingsForm"]
        
        ChatSettingsForm --> ModelSelect["Model Selection"]
        ChatSettingsForm --> PromptInput["Prompt Input"]
        ChatSettingsForm --> TemperatureSlider["Temperature Control"]
        ChatSettingsForm --> ContextLengthInput["Context Length"]
        ChatSettingsForm --> ProfileContextToggle["Include Profile Context"]
        ChatSettingsForm --> WorkspaceInstructionsToggle["Include Workspace Instructions"]
        ChatSettingsForm --> EmbeddingsProviderSelect["Embeddings Provider"]
        
        SheetContent --> FooterActions["Footer Actions"]
        FooterActions --> DeleteWorkspace["DeleteWorkspace Button"]
        FooterActions --> SaveButton["Save Button"]
    end
```

Sources: [components/workspace/workspace-settings.tsx:31-300]()

The WorkspaceSettings component provides:

- Tab-based organization for workspace settings
- Workspace name and image management
- Instructions field for providing context to the AI
- Default chat settings for the workspace
- DeleteWorkspace functionality for non-home workspaces

Like the ProfileSettings, the WorkspaceSettings is implemented as a Sheet that can be toggled by clicking a settings icon.

## Reusable UI Components

The Chatbot UI utilizes several reusable components to maintain consistency across the interface:

### TextareaAutosize

The `TextareaAutosize` component extends the standard textarea with automatic height adjustment:

```mermaid
graph TD
    subgraph "TextareaAutosize"
        Component["TextareaAutosize Component"] --> ReactComponent["ReactTextareaAutosize"]
        
        Component --> Props["Component Props"]
        Props --> Value["value: string"]
        Props --> OnValueChange["onValueChange: function"]
        Props --> MinRows["minRows: number"]
        Props --> MaxRows["maxRows: number"]
        Props --> MaxLength["maxLength: number"]
        Props --> EventHandlers["Event Handlers"]
    end
```

Sources: [components/ui/textarea-autosize.tsx:1-56]()

### Form Limit Displays

The `LimitDisplay` component shows character usage and limits for text inputs, helping users stay within defined constraints.

### Image Picker

The `ImagePicker` component facilitates image selection and preview for profile images and workspace images.

## Creation Interfaces

The UI includes specialized interfaces for creating various content types. For example, the `CreatePreset` component:

```mermaid
graph TD
    subgraph "CreatePreset"
        CreatePreset["CreatePreset Component"] --> SidebarCreateItem["SidebarCreateItem"]
        
        CreatePreset --> NameInput["Name Input Field"]
        CreatePreset --> ChatSettingsForm["ChatSettingsForm"]
        
        SidebarCreateItem --> ContentTypeHandler["Content Type Handler"]
        SidebarCreateItem --> FormRenderer["Form Renderer"]
        SidebarCreateItem --> SubmitHandler["Submit Handler"]
    end
```

Sources: [components/sidebar/items/presets/create-preset.tsx:1-82]()

Similar creation interfaces exist for other content types (chats, prompts, models, files, etc.), each with fields specific to the content type.

## Data Management

The UI includes functionality for data management:

### Data Export

The `exportLocalStorageAsJSON` function allows users to export their local storage data as a JSON file:

```mermaid
flowchart TD
    subgraph "exportLocalStorageAsJSON"
        Start["Function Call"] --> CollectData["Collect LocalStorage Data"]
        CollectData --> CreateJSON["Convert to JSON"]
        CreateJSON --> CreateBlob["Create Blob"]
        CreateBlob --> CreateURL["Create Object URL"]
        CreateURL --> TriggerDownload["Trigger Download"]
        TriggerDownload --> Cleanup["Clean Up Resources"]
    end
```

Sources: [lib/export-old-data.ts:1-22]()

This functionality is accessible from the ProfileSettings panel.

## Database Schema and UI Interaction

The UI components interact with a Supabase database that follows this schema:

```mermaid
erDiagram
    users ||--o{ profiles : has
    profiles ||--o{ workspaces : creates
    workspaces ||--o{ chats : contains
    workspaces ||--o{ folders : contains
    chats ||--o{ messages : contains
    folders ||--o{ files : contains
    folders ||--o{ collections : contains
    folders ||--o{ presets : contains
    folders ||--o{ assistants : contains
    folders ||--o{ models : contains
    files ||--o{ file_items : contains
    
    users {
        string id PK
        string email
    }
    
    profiles {
        string id PK
        string user_id FK
        string username
        string display_name
        string image_url
        string profile_context
        string openai_api_key
        string anthropic_api_key
        string google_gemini_api_key
        string mistral_api_key
        string groq_api_key
        string perplexity_api_key
        string openrouter_api_key
    }
    
    workspaces {
        string id PK
        string user_id FK
        string name
        string description
        string instructions
        string image_path
        string default_model
        string default_prompt
        number default_temperature
        number default_context_length
        boolean include_profile_context
        boolean include_workspace_instructions
        string embeddings_provider
        boolean is_home
    }
```

Sources: [supabase/types.ts:1-1087]()

The UI components use this schema to store and retrieve user profile information, workspace settings, and content items. The TypeScript types defined in `supabase/types.ts` ensure type safety when interacting with the database.

## Environment-Aware Configuration

The UI is designed to work with API keys provided either through environment variables or user input. The `server-chat-helpers.ts` file contains functions that handle this logic:

```mermaid
flowchart TD
    subgraph "API Key Management"
        GetServerProfile["getServerProfile()"] --> User["Get User"]
        User --> FetchProfile["Fetch Profile"]
        FetchProfile --> AddAPIKeys["addApiKeysToProfile()"]
        
        AddAPIKeys --> CheckEnvVars["Check Environment Variables"]
        CheckEnvVars --> ReturnProfile["Return Enhanced Profile"]
    end
```

Sources: [lib/server/server-chat-helpers.ts:1-74]()

This approach allows for flexible deployment options:
- Self-hosted instances can configure system-wide API keys
- Individual users can provide their own API keys through the ProfileSettings interface

## Theme Support

The UI includes a `ThemeSwitcher` component that allows users to toggle between light and dark themes. This component is integrated into the ProfileSettings panel, providing easy access to theme customization.

---

