<!-- source: DeepWiki mcp.deepwiki.com · repo kellyvv/PhoneClaw · page 7 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App/PhoneClawApp.swift](App/PhoneClawApp.swift)
- [App/piz_compressed.exr](App/piz_compressed.exr)
- [App/studio_env.hdr](App/studio_env.hdr)
- [Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png](Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png)

</details>



The User Interface (UI) layer of PhoneClaw is built using SwiftUI, providing the visual and interactive components of the application. This section offers a high-level overview of the main UI areas, including the primary chat interface, the design system, and various configuration views. For detailed information on each component, please refer to the linked child pages.

## UI Architecture Overview

The PhoneClaw UI is primarily centered around the `ContentView`, which serves as the main chat interface. This view orchestrates the display of messages, user input mechanisms, and the rendering of assistant responses. Beyond the core chat experience, the application includes dedicated views for managing settings and permissions, as well as a robust design system (`Theme`) to ensure a consistent look and feel.

The application's entry point is defined in `PhoneClawApp.swift`, where `ContentView` is instantiated as the root view of the `WindowGroup` [App/PhoneClawApp.swift:28-30]().

```mermaid
graph TD
    A[PhoneClawApp] --> B{WindowGroup}
    B --> C[ContentView]
    C --> D[Chat Interface]
    C --> E[Settings & Configuration]
    C --> F[Theme Design System]

    D --> D1[Message List]
    D --> D2[Input Controls]
    D --> D3[Response Rendering]

    E --> E1[ConfigurationsView]
    E --> E2[SkillsManagerView]
    E --> E3[AppPermissions]

    F --> F1[Design Tokens]
    F --> F2[Styling]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
```
Sources:
- [App/PhoneClawApp.swift:28-30]()

## Chat Interface & Response Rendering

The core of the PhoneClaw user experience is the chat interface, primarily managed by `ContentView`. This area is responsible for displaying the conversation history, handling various forms of user input (text, voice, images, files), and rendering the assistant's responses in a rich and interactive manner. Assistant messages can include Markdown, skill cards, "THINK" blocks, and audio waveforms.

For a comprehensive breakdown of the `ContentView` architecture, including message list management, voice input mechanisms (hold-to-talk, ASR warmup), photo/file pickers, scroll management, and the `ResponseUI` component for rendering diverse assistant messages, see [Chat Interface & Response Rendering](#7.1).

## Settings, Permissions & Skills Manager

Beyond the main chat, PhoneClaw provides several views for user configuration and management. These include `ConfigurationsView` for general settings like model selection and backend toggling, `SkillsManagerView` for enabling or disabling agent skills, and `AppPermissions` for handling system-level permissions (e.g., calendar, contacts, microphone). The application's visual consistency is maintained through the `Theme` design token system, which centralizes styling definitions.

For an in-depth look at `ConfigurationsView`, `SkillsManagerView`, `AppPermissions` flows, and the `Theme` design token system, refer to [Settings, Permissions & Skills Manager](#7.2).

```mermaid
graph TD
    A[User Interaction] --> B[ContentView]
    B --> C[Chat Interface]
    B --> D[Settings & Configuration]

    C --> C1[Message Input]
    C --> C2[Message Display]
    C --> C3[ResponseUI]

    D --> D1[ConfigurationsView]
    D --> D2[SkillsManagerView]
    D --> D3[AppPermissions]

    D1 --> D1a[Model Selection]
    D1 --> D1b[Backend Toggle]
    D1 --> D1c[System Prompt Editor]

    D2 --> D2a[Enable/Disable Skills]
    D2 --> D2b[Reload Skills]

    D3 --> D3a[Microphone Permission]
    D3 --> D3b[Camera Permission]
    D3 --> D3c[Calendar Permission]
    D3 --> D3d[Contacts Permission]
    D3 --> D3e[Health Permission]

    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:1px
    style D fill:#ccf,stroke:#333,stroke-width:1px
```
Sources:
- [App/PhoneClawApp.swift:28-30]()

---

