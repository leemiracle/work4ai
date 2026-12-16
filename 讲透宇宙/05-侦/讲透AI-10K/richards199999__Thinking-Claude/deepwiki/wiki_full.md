# Page: Thinking Claude Overview

# Thinking Claude Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [extensions/chrome/package.json](extensions/chrome/package.json)
- [extensions/chrome/public/manifest.json](extensions/chrome/public/manifest.json)
- [extensions/chrome/scripts/check-version-sync.ts](extensions/chrome/scripts/check-version-sync.ts)
- [model_instructions/changelog.md](model_instructions/changelog.md)
- [model_instructions/v5.1-extensive-20241201.md](model_instructions/v5.1-extensive-20241201.md)

</details>



This page provides a comprehensive overview of the Thinking Claude system, its architecture, components, and how they interact to enhance Claude AI's reasoning capabilities and user experience. The system consists of two primary components: a model-guiding Thinking Protocol and a Chrome extension that formats Claude's thinking process.

For installation instructions and setup details, see [Installation and Setup](#1.2). For technical details of the Chrome extension's architecture, see [Chrome Extension Architecture](#2).

## System Purpose and Components

Thinking Claude enhances Claude's reasoning process and makes the AI's thinking more transparent to users. It accomplishes this through:

1. **Thinking Protocol**: A comprehensive set of instructions that guides Claude to think deeply and systematically before responding
2. **Chrome Extension**: A tool that formats Claude's thinking process into readable, collapsible blocks in the browser interface

```mermaid
graph TD
    subgraph "Thinking Claude System"
        TP["Thinking Protocol"] -->|"guides reasoning"| CAI["Claude AI"]
        CE["Chrome Extension"] -->|"formats output"| CAI
    end
    
    subgraph "User Interaction"
        User -->|"sends queries"| CAI
        CAI -->|"displays thinking process"| User
    end
```

Sources: [README.md:21-26](), [model_instructions/v5.1-extensive-20241201.md:1-11]()

## System Architecture

The Thinking Claude system integrates with the Claude.ai web interface through a Chrome extension that observes and enhances Claude's responses, with instructions that guide Claude's thinking process.

```mermaid
graph TD
    subgraph "User Interaction"
        User["User"] --> ClaudeAI["Claude.ai Web Interface"]
    end
    
    subgraph "Thinking Claude System"
        ChromeExt["Chrome Extension v3.2.3"] -->|"formats thinking"| ClaudeAI
        ModelInst["Thinking Protocol v5.1"] -->|"guides reasoning"| ClaudeAI
    end
    
    subgraph "Extension Components"
        ChromeExt --> EM["ExtensionManager"]
        EM --> FM["FeatureManager"]
        FM --> TBF["ThinkingBlockFeature"]
        MOS["MutationObserverService"] --> TBF
    end
```

Sources: [extensions/chrome/public/manifest.json:1-30](), [README.md:27-37]()

## Chrome Extension Overview

The Chrome extension monitors the Claude.ai interface and formats Claude's thinking process into collapsible blocks. It's currently at version 3.2.3 and is designed specifically for the Claude.ai web application.

```mermaid
flowchart LR
    subgraph "Chrome Extension"
        CS["content.js"] -->|"initializes"| EM["ExtensionManager"]
        EM -->|"registers"| FM["FeatureManager"]
        FM -->|"manages"| TBF["ThinkingBlockFeature"]
        MOS["MutationObserverService"] -->|"observes DOM"| TBF
    end
    
    subgraph "Claude.ai Interface"
        TBF -->|"enhances"| TB["Thinking Blocks"]
        MOS -->|"watches"| CAI["Claude.ai DOM"]
    end
```

Key extension features:
- Makes Claude's thinking process easy to read
- Enables folding/unfolding of different thought sections
- Provides one-click copy functionality
- Works automatically with new messages
- Integrates with the Claude.ai interface

Sources: [extensions/chrome/public/manifest.json:1-30](), [README.md:72-77]()

## Thinking Protocol Structure

The Thinking Protocol instructs Claude to engage in a comprehensive thinking process before responding. The protocol is structured with XML-like tags that define different components of the thinking process.

```mermaid
graph TD
    TP["Thinking Protocol"] --> BG["basic_guidelines"]
    TP --> ATF["adaptive_thinking_framework"]
    TP --> CTS["core_thinking_sequence"]
    TP --> VQC["verification_quality_control"]
    TP --> ATT["advanced_thinking_techniques"]
    
    CTS --> IE["initial_engagement"]
    CTS --> PA["problem_analysis"]
    CTS --> MHG["multiple_hypotheses_generation"]
    CTS --> NDF["natural_discovery_flow"]
    CTS --> TV["testing_and_verification"]
    CTS --> ERC["error_recognition_correction"]
    CTS --> KS["knowledge_synthesis"]
```

The protocol guides Claude to:
1. Express thinking in a code block with 'thinking' header
2. Think in a raw, organic stream-of-consciousness way
3. Flow naturally between ideas and knowledge
4. Process each query with appropriate complexity
5. Adapt depth of analysis based on query complexity

Sources: [model_instructions/v5.1-extensive-20241201.md:1-206]()

## User Workflow

The typical user workflow combines the Chrome extension with the Thinking Protocol custom instructions in Claude.

```mermaid
sequenceDiagram
    actor User
    participant Extension as "Thinking Claude Extension"
    participant Claude as "Claude.ai"

    User->>Extension: Install extension
    User->>Claude: Configure with Thinking Protocol
    User->>Claude: Send query
    Claude->>Claude: Process with Thinking Protocol
    Claude->>Extension: Return response with thinking
    Extension->>Claude: Format thinking into blocks
    Claude->>User: Display formatted response
    User->>Claude: Interact with thinking blocks
```

The workflow consists of:
1. Installing the Chrome extension
2. Setting up Claude with the Thinking Protocol custom instructions
3. Interacting with Claude normally
4. Viewing Claude's formatted thinking process in collapsible blocks

Sources: [README.md:99-107]()

## Version Management and Integration

The project maintains version synchronization between package.json and manifest.json using a script to ensure consistency.

```mermaid
flowchart LR
    subgraph "Version Management"
        Package["package.json\nversion: 3.2.3"] --> Script["check-version-sync.ts"]
        Manifest["manifest.json\nversion: 3.2.3"] --> Script
        Script -->|"verifies match"| Build["Build Process"]
    end
    
    subgraph "Extension Integration"
        Build -->|"generates"| Dist["dist/"]
        Dist -->|"loaded as"| Ext["Chrome Extension"]
        Ext -->|"enhances"| Claude["Claude.ai"]
    end
```

The version check script [extensions/chrome/scripts/check-version-sync.ts:1-57]() ensures that the version numbers specified in package.json and manifest.json match before building the extension.

Sources: [extensions/chrome/package.json:1-4](), [extensions/chrome/public/manifest.json:1-4](), [extensions/chrome/scripts/check-version-sync.ts:31-49]()

## Why Use Thinking Claude

The Thinking Claude system provides several benefits:

| Benefit | Description |
|---------|-------------|
| Better Reasoning | Gets more thorough and well-thought-out responses |
| Transparency | Shows how Claude arrives at its conclusions |
| Improved Organization | Manages long conversations more effectively |
| Quality Control | Benefits from built-in verification steps |

Sources: [README.md:108-114]()

## Conclusion

Thinking Claude combines a sophisticated thinking protocol with a user-friendly Chrome extension to enhance Claude AI's reasoning capabilities and make its thinking process more transparent and accessible to users. The system is designed with modern architecture principles and provides a seamless integration with the Claude.ai web application.

Sources: [README.md:21-30](), [model_instructions/v5.1-extensive-20241201.md:1-11]()

---

# Page: Project Goals and Features

# Project Goals and Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [extensions/changelog.md](extensions/changelog.md)
- [extensions/chrome/src/components/instruction-selector/index.tsx](extensions/chrome/src/components/instruction-selector/index.tsx)
- [extensions/chrome/src/hooks/use-model-instructions.ts](extensions/chrome/src/hooks/use-model-instructions.ts)
- [model_instructions/changelog.md](model_instructions/changelog.md)
- [model_instructions/v5.1-extensive-20241201.md](model_instructions/v5.1-extensive-20241201.md)

</details>



This document provides an overview of the specific goals of the Thinking Claude project and details the key features implemented in the Chrome extension. For information about installation procedures, see [Installation and Setup](#1.2).

## Project Purpose

Thinking Claude is designed to enhance interactions with Claude AI by:

1. Guiding Claude to follow a more comprehensive thinking process before responding
2. Making Claude's thinking process more readable and manageable in the browser interface

The project aims to improve the quality, transparency, and usability of Claude's responses by showing users how Claude reaches its conclusions.

Sources: [README.md:3-27]()

## Core Project Goals

```mermaid
graph TD
    subgraph "Primary Goals"
        B["Enhance Reasoning"] --> Q["Better Quality Responses"]
        T["Increase Transparency"] --> U["Show Claude's Thought Process"]
        U["Show Claude's Thought Process"] --> O["Improve Organization"]
        O["Improve Organization"] --> M["Manage Long Conversations"]
    end
    
    subgraph "Implementation Approaches"
        TP["Thinking Protocol"] --> B
        TP --> T
        CE["Chrome Extension"] --> U
        CE --> O
    end
    
    style TP stroke-width:2px
    style CE stroke-width:2px
```

The Thinking Claude project has four primary goals:

1. **Better Reasoning**: Guide Claude to produce more thorough and well-thought-out responses through structured thinking
2. **Transparency**: Allow users to see how Claude arrives at its conclusions
3. **Improved Organization**: Make complex thought processes easier to navigate
4. **Quality Control**: Implement verification steps that Claude can follow to improve response quality

These goals address common challenges users face when working with large language models, including opacity of reasoning and difficulty managing complex responses.

Sources: [README.md:108-113]()

## Main Components

The project consists of two primary components that work together to enhance Claude AI:

1. **Thinking Protocol**: A comprehensive set of instructions that guides Claude to think deeply and systematically before responding
2. **Chrome Extension**: A browser tool that makes Claude's thinking process more readable and manageable in the user interface

Sources: [README.md:23-26]()

## Chrome Extension Features

```mermaid
graph TD
    subgraph "Extension Features"
        TBF["Thinking Block Feature"] --> F["Format Thinking Process"]
        TBF --> C["Collapsible Sections"]
        TBF --> CP["Copy Functionality"]
        ISF["Instruction Selector Feature"] --> S["Select Model Instructions"]
        ISF --> I["Insert Instructions"]
        ISF --> P["Preview Instructions"]
    end
    
    subgraph "Claude.ai Interface"
        F --> R["Readable Thought Process"]
        C --> N["Navigation of Complex Thoughts"]
        CP --> E["Easy Extraction of Content"]
        S --> A["Apply Different Thinking Styles"]
        I --> T["Insert Selected Protocol"]
        P --> V["View Instruction Details"]
    end
    
    style TBF stroke-width:2px
    style ISF stroke-width:2px
```

### Thinking Block Feature

The Thinking Block Feature is a core component that formats Claude's thinking process into readable, interactive blocks:

- **Formatting**: Automatically formats Claude's thinking process with clear visual separation
- **Collapsible Sections**: Allows users to fold and unfold different parts of Claude's thoughts
- **Copy Functionality**: Enables one-click copying of any section of Claude's thinking

This feature makes Claude's thinking process more accessible and easier to navigate, especially for lengthy responses with complex reasoning paths.

Sources: [README.md:73-77](), [extensions/changelog.md:95-106]()

### Instruction Selector Feature

Added in version 3.2.0, the Instruction Selector Feature allows users to quickly choose and apply pre-defined thinking instructions to Claude:

- **Instruction Selection**: Provides a dropdown interface to choose from different versions of the Thinking Protocol
- **Preview Capability**: Shows descriptions of each instruction set before selection
- **Quick Application**: Inserts the selected instruction directly into Claude's input field

The Instruction Selector simplifies the process of applying different thinking protocols to Claude, eliminating the need for manual copying and pasting of instructions.

```mermaid
sequenceDiagram
    participant User
    participant IS as "Instruction Selector"
    participant API as "GitHub API"
    participant CI as "Claude Input"
    
    User->>IS: Click selector dropdown
    IS->>API: Fetch available instructions
    API-->>IS: Return instruction list
    IS->>API: Fetch instruction content
    API-->>IS: Return instruction text
    IS-->>User: Display available instructions
    User->>IS: Select instruction
    IS->>CI: Insert instruction text
    CI-->>User: Display inserted instruction
```

Sources: [extensions/changelog.md:14-26](), [extensions/chrome/src/components/instruction-selector/index.tsx:44-172](), [extensions/chrome/src/hooks/use-model-instructions.ts:17-164]()

## Thinking Protocol Features

While detailed documentation of the Thinking Protocol is covered in [Protocol Structure and Components](#3.1), the key features of the protocol include:

- **Comprehensive Thinking Process**: Guides Claude through a structured thinking sequence
- **Multiple Versions**: Different versions available for various use cases and complexity levels
- **Adaptive Framework**: Scales depth of analysis based on query complexity and context
- **Natural Discovery Flow**: Encourages a natural progression of thoughts that builds to insights
- **Verification Mechanisms**: Includes self-checking procedures to ensure response quality

The protocol is continuously evolved, with each version bringing improvements to Claude's thinking process.

Sources: [README.md:63-65](), [model_instructions/v5.1-extensive-20241201.md:1-793](), [model_instructions/changelog.md:1-50]()

## Feature Interaction Map

```mermaid
graph LR
    subgraph "User Interaction"
        User["User"]
        CI["Claude Input"]
        CO["Claude Output"]
    end
    
    subgraph "Extension Components"
        EM["ExtensionManager"]
        FM["FeatureManager"]
        TBF["ThinkingBlockFeature"]
        ISF["InstructionSelectorFeature"]
        MOS["MutationObserverService"]
    end
    
    subgraph "Thinking Protocol"
        TP["Thinking Protocol"]
        V["Protocol Versions"]
    end
    
    User -->|"Selects instruction"| ISF
    ISF -->|"Fetches from GitHub"| V
    ISF -->|"Inserts into"| CI
    CI -->|"Contains"| TP
    TP -->|"Guides"| CO
    CO -->|"Contains thinking blocks"| MOS
    MOS -->|"Detects"| TBF
    TBF -->|"Formats"| CO
    CO -->|"Viewed by"| User
    
    EM -->|"Manages"| FM
    FM -->|"Coordinates"| TBF
    FM -->|"Coordinates"| ISF
    FM -->|"Uses"| MOS
    
    style EM stroke-width:2px
    style FM stroke-width:2px
    style TBF stroke-width:2px
    style ISF stroke-width:2px
    style TP stroke-width:2px
```

This diagram shows how the extension components interact with both the user interface and the Thinking Protocol. The ExtensionManager and FeatureManager coordinate the ThinkingBlockFeature and InstructionSelectorFeature, which in turn enhance Claude's input and output interfaces.

Sources: [extensions/changelog.md:78-92](), [extensions/chrome/src/components/instruction-selector/index.tsx:1-43](), [extensions/chrome/src/hooks/use-model-instructions.ts:1-16]()

## Benefits for Users

The integration of the Chrome extension and Thinking Protocol provides several key benefits:

| Benefit | Description |
|---------|-------------|
| Enhanced Reasoning | More thorough and well-thought-out responses |
| Transparency | Visibility into Claude's reasoning process |
| Efficient Navigation | Easy navigation through complex thought processes |
| Content Extraction | Simple copying of useful sections |
| Instruction Flexibility | Quick switching between different thinking protocols |
| Quality Assurance | Built-in verification steps for improved response quality |

These benefits make Claude more effective for complex tasks that require detailed reasoning and explanation.

Sources: [README.md:108-113]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [extensions/chrome/.gitignore](extensions/chrome/.gitignore)
- [extensions/chrome/.markdownlint-cli2.jsonc](extensions/chrome/.markdownlint-cli2.jsonc)
- [extensions/chrome/.markdownlintignore](extensions/chrome/.markdownlintignore)
- [extensions/chrome/README.md](extensions/chrome/README.md)
- [extensions/chrome/package.json](extensions/chrome/package.json)
- [extensions/chrome/public/manifest.json](extensions/chrome/public/manifest.json)
- [extensions/chrome/scripts/check-version-sync.ts](extensions/chrome/scripts/check-version-sync.ts)
- [model_instructions/changelog.md](model_instructions/changelog.md)
- [model_instructions/v5.1-extensive-20241201.md](model_instructions/v5.1-extensive-20241201.md)

</details>



This page provides a comprehensive guide for installing the Thinking Claude Chrome extension and configuring Claude with the Thinking Protocol. These instructions will help you enhance Claude's thinking process, making it more transparent and structured.

For information about the project goals and features, see [Project Goals and Features](#1.1). For details about the Chrome extension architecture, see [Chrome Extension Architecture](#2).

## Prerequisites

Before starting the installation process, ensure you have:

- Google Chrome web browser installed
- Access to a Claude.ai account (works with both Free and Pro versions)
- Claude 3.5 Sonnet model available in your account

```mermaid
flowchart TD
    A["Prerequisites Check"] --> B{"Chrome\nInstalled?"}
    B -->|"No"| C["Install Chrome"]
    B -->|"Yes"| D{"Claude.ai\nAccount?"}
    D -->|"No"| E["Create Claude\nAccount"]
    D -->|"Yes"| F{"Claude 3.5\nSonnet Available?"}
    F -->|"Yes"| G["Ready for\nInstallation"]
    F -->|"No"| H["Switch to Claude 3.5\nSonnet Model"]
    C --> B
    E --> D
    H --> F
```

Sources: [README.md:11-11]()

## Chrome Extension Installation

Thinking Claude can be installed in three different ways. The manual installation method (Option 2) is recommended as it provides the most up-to-date version.

### Option 1: Chrome Web Store Installation

> Note: The Chrome Web Store version may not be the latest.

1. Visit the [Chrome Web Store](https://chromewebstore.google.com/detail/thinking-claude/ncjafpbbndpggfhfgjngkcimeaciahpo)
2. Click "Add to Chrome"
3. Confirm the installation when prompted

### Option 2: Manual Installation (Recommended)

1. Download the latest version (currently v3.2.3) from the [Releases Page](https://github.com/richards199999/Thinking-Claude/releases)
2. Unzip the downloaded file
3. Open Chrome and navigate to `chrome://extensions/`
4. Enable "Developer mode" using the toggle in the top-right corner
5. Click "Load unpacked"
6. Select the unzipped `dist` folder

### Option 3: Build from Source

For developers who want to build the extension locally:

1. Clone the repository:
   ```bash
   git clone https://github.com/richards199999/Thinking-Claude.git
   cd Thinking-Claude/extensions/chrome
   ```

2. Install dependencies:
   ```bash
   bun install
   ```

3. Build the extension:
   ```bash
   bun run build
   ```

4. Follow steps 3-6 from Option 2 to load the extension

```mermaid
flowchart TD
    subgraph "Installation Options"
        A["Choose\nInstallation Method"]
        A --> B["Option 1:\nChrome Web Store"]
        A --> C["Option 2:\nManual Installation\n(Recommended)"]
        A --> D["Option 3:\nBuild from Source"]
        
        B --> B1["Visit Chrome\nWeb Store"]
        B1 --> B2["Click 'Add to Chrome'"]
        B2 --> B3["Confirm Installation"]
        
        C --> C1["Download Latest\nRelease"]
        C1 --> C2["Unzip File"]
        C2 --> C3["Open Chrome\nExtensions Page"]
        C3 --> C4["Enable Developer\nMode"]
        C4 --> C5["Load Unpacked\nExtension"]
        
        D --> D1["Clone Repository"]
        D1 --> D2["Install Dependencies"]
        D2 --> D3["Build Extension"]
        D3 --> C3
    end
    
    B3 --> E["Verify Installation"]
    C5 --> E
    
    E --> F["Extension Icon\nVisible in Toolbar"]
    F --> G["Visit Claude.ai\nto Confirm"]
```

Sources: [README.md:79-91](), [extensions/chrome/README.md:9-27](), [extensions/chrome/README.md:29-60](), [extensions/chrome/public/manifest.json:1-30]()

### Verifying Installation

To verify that the extension is properly installed:

1. Check that the Thinking Claude icon appears in your Chrome toolbar
2. Visit [Claude.ai](https://claude.ai) and start a new conversation
3. The extension should automatically activate when Claude responds

## Configuring Claude with Thinking Protocol

The Thinking Protocol is a set of instructions that guides Claude to think more comprehensively before responding. After installing the extension, you need to configure Claude to use this protocol.

### Understanding Protocol Versions

The Thinking Protocol has several versions with different capabilities:

| Version | Description | Best For |
|---------|-------------|----------|
| v5.1-extensive-20241201 | Most comprehensive protocol with detailed instructions | Deep thinking tasks, complex problems |
| v5.1-20241125 | Standard protocol without examples | General use |
| v5-lite-20241124 | Streamlined protocol | Quick interactions, simpler tasks |
| v4-20241118 | Previous generation protocol | Alternative if v5 has issues |

Sources: [model_instructions/changelog.md:1-50]()

### Applying the Protocol to Claude

To configure Claude with the Thinking Protocol:

1. Visit [Claude.ai](https://claude.ai)
2. Click on "Choose style" selector at the bottom of the input box
3. Click on "Create & Edit Styles"
4. Click on "Create Custom Style"
5. Click on "Describe style manually"
6. Click on "Start from scratch"
7. Click on "Use custom instructions (advanced)"
8. Copy and paste the content of your desired protocol version from the `model_instructions/` folder
9. Save the custom style with a name like "Thinking Claude v5.1"
10. Select this style when starting new conversations

```mermaid
sequenceDiagram
    participant User as "User"
    participant Claude as "Claude.ai Interface"
    participant Extension as "Thinking Claude Extension"
    
    User->>+Claude: Visit Claude.ai
    User->>+Claude: Click "Choose style"
    Claude->>User: Show style options
    User->>+Claude: Click "Create & Edit Styles"
    Claude->>User: Show style editor
    User->>+Claude: Click "Create Custom Style"
    User->>+Claude: Click "Describe style manually"
    User->>+Claude: Click "Start from scratch"
    User->>+Claude: Click "Use custom instructions (advanced)"
    User->>+Claude: Paste protocol content from model_instructions folder
    User->>+Claude: Save custom style with name "Thinking Claude v5.1"
    User->>+Claude: Start new conversation with selected style
    User->>+Claude: Send message
    Claude->>Claude: Process with Thinking Protocol
    Claude->>Extension: Return response with thinking
    Extension->>Claude: Format thinking process
    Claude->>User: Display formatted response with collapsible thinking blocks
```

Sources: [README.md:100-107](), [model_instructions/v5.1-extensive-20241201.md:1-1000]()

## Using the Extension

Once the extension is installed and configured:

1. Start a conversation with Claude using the custom style you created
2. Ask questions or provide tasks as normal
3. Claude will respond with its thinking process formatted in collapsible blocks
4. You can expand or collapse these thinking blocks to see Claude's reasoning
5. Use the copy button to easily copy specific sections of Claude's thinking

```mermaid
flowchart TD
    subgraph "Extension Components"
        ExtensionManager["ExtensionManager\n(Core Component)"]
        FeatureManager["FeatureManager\n(Handles Features)"]
        ThinkingBlock["ThinkingBlockFeature\n(Formats Thinking)"]
        InstructionSelector["InstructionSelectorFeature\n(Provides Instructions)"]
        MutationObserver["MutationObserverService\n(Watches DOM Changes)"]
        
        ExtensionManager --> FeatureManager
        FeatureManager --> ThinkingBlock
        FeatureManager --> InstructionSelector
        MutationObserver --> ThinkingBlock
        MutationObserver --> InstructionSelector
    end
    
    subgraph "User Interaction"
        User["User"] --> ClaudeInterface["Claude.ai Interface"]
        ClaudeInterface <--> ThinkingBlock
        ClaudeInterface <--> InstructionSelector
        User --> ThinkingExpansion["Expand/Collapse\nThinking Blocks"]
        ThinkingExpansion --> ThinkingBlock
    end
```

Sources: [README.md:66-78]()

## Troubleshooting

### Common Installation Issues

- **Extension not appearing in Chrome**: Make sure Developer mode is enabled and you've loaded the correct folder
- **Version mismatch errors**: Ensure `package.json` and `manifest.json` have matching versions
- **Build errors**: If building from source, verify you have Bun installed correctly

### Configuration Issues

- **Custom style not applying**: Make sure you've saved the custom style and selected it for your conversation
- **Thinking blocks not appearing**: Refresh the page or restart your conversation
- **Old version of protocol**: Check the [model_instructions/changelog.md]() for the latest protocol version

### Getting Help

If you encounter issues not covered in this guide:

- Check the [GitHub repository](https://github.com/richards199999/Thinking-Claude) for updates
- Visit the repository issues section to report problems or check for known issues
- Refer to the extension's changelog for recent updates and fixes

Sources: [extensions/chrome/scripts/check-version-sync.ts:1-56](), [extensions/chrome/README.md:251-255]()

---

# Page: Chrome Extension Architecture

# Chrome Extension Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/chrome/package.json](extensions/chrome/package.json)
- [extensions/chrome/public/manifest.json](extensions/chrome/public/manifest.json)
- [extensions/chrome/scripts/check-version-sync.ts](extensions/chrome/scripts/check-version-sync.ts)
- [extensions/chrome/src/content/index.ts](extensions/chrome/src/content/index.ts)
- [extensions/chrome/src/content/v3/managers/extension-manager.ts](extensions/chrome/src/content/v3/managers/extension-manager.ts)
- [extensions/chrome/src/types/index.ts](extensions/chrome/src/types/index.ts)

</details>



This document provides a comprehensive overview of the Thinking Claude Chrome extension's architecture, technical design patterns, and component interactions. The page focuses on the extension's internal structure, component relationships, and operational flow, serving as a reference for developers working with the codebase.

For information about specific features implemented in the extension, see [Extension and Feature Managers](#2.1), [Thinking Block Feature](#2.2), and [Instruction Selector Feature](#2.3).

## Overview

The Thinking Claude Chrome extension is built using a modular, component-based architecture following modern JavaScript/TypeScript patterns. The extension enhances Claude.ai's interface by providing a structured way to visualize Claude's thinking process and offering convenient instruction selection.

```mermaid
graph TD
    subgraph "Chrome Extension Components"
        Man["manifest.json"] -->|defines| CS["Content Script"]
        Man -->|defines| BS["Background Script"]
        
        CS -->|initializes| EM["ExtensionManager"]
        EM -->|manages| FM["FeatureManager"]
        
        subgraph "Services"
            MOS["MutationObserverService"]
        end
        
        subgraph "Features"
            TB["TCThinkingBlock"]
            IS["TCInstructionSelector"]
        end
        
        FM -->|registers & initializes| TB
        FM -->|registers & initializes| IS
        
        MOS -->|provides DOM updates to| TB
        MOS -->|provides DOM updates to| IS
    end
    
    subgraph "Claude.ai Web Interface"
        UR["User Response"] ---|enhanced by| TB
        UI["User Input"] ---|enhanced by| IS
    end
```

Sources: [extensions/chrome/public/manifest.json:1-30](), [extensions/chrome/src/content/index.ts:1-19](), [extensions/chrome/src/content/v3/managers/extension-manager.ts:1-71]()

## Manifest and Configuration

The extension uses Chrome's Manifest V3 format, which defines its permissions, resources, and entry points.

### Key Configuration Elements

```mermaid
graph TD
    subgraph "manifest.json Components"
        M["Manifest V3"] -->|defines| MD["Metadata"]
        M -->|configures| P["Permissions"]
        M -->|registers| SW["Service Worker"]
        M -->|registers| CS["Content Scripts"]
        
        MD -->|includes| Name["Name: Thinking Claude"]
        MD -->|includes| Ver["Version: 3.2.3"]
        MD -->|includes| Desc["Description"]
        
        P -->|requests| Storage["storage"]
        P -->|requests| WebNav["webNavigation"] 
        P -->|requests| Tabs["tabs"]
        
        CS -->|matches| URL["https://*.claude.ai/*"]
        CS -->|loads| JS["content.js"]
        CS -->|loads| CSS["content.css"]
    end
```

The manifest defines:
- Content scripts that run on Claude.ai domains
- Required permissions (storage, webNavigation, tabs)
- Background service worker for handling browser events
- Extension metadata and icons

Sources: [extensions/chrome/public/manifest.json:1-30]()

## Core Architecture

The extension follows a hierarchical component architecture with clearly defined responsibilities.

```mermaid
classDiagram
    class ExtensionManager {
        -featureManager: FeatureManager
        -defaultMutationObserver: MutationObserverService
        -inputObserver: MutationObserverService
        -isInitialized: boolean
        +initialize(): void
        +cleanup(): void
        -registerFeatures(): void
    }
    
    class FeatureManager {
        -features: Map<string, Feature>
        +register(feature: Feature): void
        +initialize(): void
        +cleanup(): void
    }
    
    class MutationObserverService {
        -observer: MutationObserver
        -config: MutationObserverInit
        -debounceTime: number
        +observe(target: Node, callback: Function): void
        +cleanup(): void
    }
    
    class Feature {
        <<interface>>
        +id: string
        +initialize(): void|Function
    }
    
    class TCThinkingBlock {
        +id: string
        -observer: MutationObserverService
        +initialize(): void
    }
    
    class TCInstructionSelector {
        +id: string
        -observer: MutationObserverService
        +initialize(): void
    }
    
    ExtensionManager --> FeatureManager : manages
    ExtensionManager --> MutationObserverService : uses
    FeatureManager --> Feature : registers
    TCThinkingBlock ..|> Feature : implements
    TCInstructionSelector ..|> Feature : implements
    TCThinkingBlock --> MutationObserverService : uses
    TCInstructionSelector --> MutationObserverService : uses
```

Sources: [extensions/chrome/src/content/v3/managers/extension-manager.ts:1-71](), [extensions/chrome/src/types/index.ts:1-12]()

### Extension Manager

The `ExtensionManager` serves as the central orchestrator for the entire extension. It:

1. Creates and manages instances of service objects
2. Registers and manages features through the `FeatureManager`
3. Handles initialization timing and cleanup
4. Coordinates reinitialization when navigation occurs

```typescript
class ExtensionManager {
  private featureManager: FeatureManager
  private defaultMutationObserver: MutationObserverService
  private inputObserver: MutationObserverService
  private isInitialized = false
  
  // Methods for extension lifecycle management
}
```

Sources: [extensions/chrome/src/content/v3/managers/extension-manager.ts:10-71]()

### Feature Management

The `FeatureManager` provides a standardized way to register, initialize, and clean up extension features. Each feature must implement the `Feature` interface, which requires:

- A unique identifier (`id`)
- An `initialize()` method that can optionally return a cleanup function

This approach allows for a plug-and-play architecture where features can be added, removed, or disabled without changing the core extension logic.

Sources: [extensions/chrome/src/types/index.ts:3-9](), [extensions/chrome/src/content/v3/managers/extension-manager.ts:32-36]()

## Initialization Sequence

The extension follows a controlled initialization sequence to ensure proper setup.

```mermaid
sequenceDiagram
    participant CS as "Content Script"
    participant EM as "ExtensionManager"
    participant FM as "FeatureManager" 
    participant MOS as "MutationObserverService"
    participant F as "Features"
    
    CS->>+EM: new ExtensionManager()
    CS->>+EM: initialize()
    
    alt document still loading
        EM->>EM: Add DOMContentLoaded listener
    else document already loaded
        EM->>EM: Initialize immediately
    end
    
    EM->>FM: new FeatureManager()
    EM->>MOS: Create MutationObserver instances
    EM->>EM: registerFeatures()
    
    loop For each feature
        EM->>FM: register(feature)
        FM->>FM: Store feature in Map
    end
    
    EM->>FM: initialize()
    
    loop For each registered feature
        FM->>F: initialize()
        F->>MOS: Set up observers
        F-->>FM: Return cleanup function (optional)
    end
    
    Note over EM: Extension fully initialized
    
    CS->>CS: Listen for ROUTE_CHANGED events
    
    alt Route changes
        CS->>EM: cleanup()
        EM->>FM: cleanup()
        FM->>F: Run cleanup functions
        CS->>EM: initialize()
    end
```

Sources: [extensions/chrome/src/content/index.ts:5-19](), [extensions/chrome/src/content/v3/managers/extension-manager.ts:41-60]()

## MutationObserver Service

The extension uses the `MutationObserverService` to efficiently detect and respond to changes in the Claude.ai DOM. This service is crucial for the reactive nature of the extension, allowing features to respond to dynamic content updates.

Two primary observer instances are used:
1. `defaultMutationObserver`: General-purpose observer for most DOM changes
2. `inputObserver`: Specialized observer configured for input-related DOM changes with debouncing

The service abstracts the complexity of working with the native MutationObserver API, providing a simpler interface for features to use.

Sources: [extensions/chrome/src/content/v3/managers/extension-manager.ts:16-23]()

## Features

The extension implements two primary features:

1. **TCThinkingBlock**: Formats Claude's thinking process into collapsible, readable blocks
2. **TCInstructionSelector**: Provides an interface for selecting and applying pre-defined instructions

Each feature is registered with the `FeatureManager` and provided with the appropriate `MutationObserverService` instance to detect relevant DOM changes.

```mermaid
graph TD
    subgraph "Feature Registration Flow"
        EM["ExtensionManager"] -->|"registerFeatures()"| FM["FeatureManager"]
        EM -->|"creates"| MOS1["defaultMutationObserver"]
        EM -->|"creates"| MOS2["inputObserver"]
        
        FM -->|"register()"| TB["new TCThinkingBlock(defaultMutationObserver)"]
        FM -->|"register()"| IS["new TCInstructionSelector(inputObserver)"]
        
        TB -->|"observes"| Claude1["Claude.ai Response DOM"]
        IS -->|"observes"| Claude2["Claude.ai Input DOM"]
    end
```

Sources: [extensions/chrome/src/content/v3/managers/extension-manager.ts:30-36]()

## Build and Versioning

The extension maintains synchronized versioning between `package.json` and `manifest.json` to ensure consistency. A verification script (`check-version-sync.ts`) validates this consistency during the build process.

The project uses Webpack for bundling and TypeScript for type safety, with a comprehensive set of development scripts defined in `package.json`.

Sources: [extensions/chrome/scripts/check-version-sync.ts:1-57](), [extensions/chrome/package.json:6-21]()

## Extension Lifecycle Management

The extension implements proper lifecycle management to avoid memory leaks and ensure clean state transitions:

```mermaid
flowchart TD
    subgraph "Extension Lifecycle"
        Init["initialize()"] -->|"First load"| Register["registerFeatures()"]
        Register --> InitFeatures["featureManager.initialize()"]
        
        RouteChange["Route Change Detected"] --> Cleanup["cleanup()"]
        Cleanup --> CleanFeatures["featureManager.cleanup()"]
        CleanFeatures --> CleanObservers["observers.cleanup()"]
        CleanObservers --> Init
    end
```

When a navigation event occurs within Claude.ai:
1. The background script detects the navigation and sends a message
2. The content script receives the message and triggers the cleanup process
3. All features are properly cleaned up, and observers disconnected
4. The extension is reinitialized for the new page

Sources: [extensions/chrome/src/content/index.ts:10-19](), [extensions/chrome/src/content/v3/managers/extension-manager.ts:62-70]()

## Integration with Claude.ai

The extension is specifically designed to integrate with the Claude.ai web interface, targeting specific DOM elements through content scripts. The manifest specifies that content scripts should be injected only on Claude.ai domains:

```json
"matches": ["https://*.claude.ai/*"]
```

This targeted approach ensures the extension only activates on the appropriate sites and correctly enhances the Claude experience without interfering with other websites.

Sources: [extensions/chrome/public/manifest.json:11-11]()

## Summary

The Thinking Claude Chrome extension architecture follows a modular, maintainable design pattern that:

1. Separates concerns through manager classes, services, and feature implementations
2. Uses the observer pattern to react to DOM changes efficiently
3. Implements proper lifecycle management to prevent memory leaks
4. Follows a plug-and-play approach for feature management
5. Maintains synchronized versioning across configuration files

This architecture allows for scalable extension development while maintaining clean integration with the Claude.ai platform.

---

# Page: Extension and Feature Managers

# Extension and Feature Managers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/chrome/src/background/index.ts](extensions/chrome/src/background/index.ts)
- [extensions/chrome/src/content/index.ts](extensions/chrome/src/content/index.ts)
- [extensions/chrome/src/content/v3/features/base-feature.ts](extensions/chrome/src/content/v3/features/base-feature.ts)
- [extensions/chrome/src/content/v3/features/thinking-block/index.ts](extensions/chrome/src/content/v3/features/thinking-block/index.ts)
- [extensions/chrome/src/content/v3/features/thinking-block/process-thinking-block.ts](extensions/chrome/src/content/v3/features/thinking-block/process-thinking-block.ts)
- [extensions/chrome/src/content/v3/managers/extension-manager.ts](extensions/chrome/src/content/v3/managers/extension-manager.ts)
- [extensions/chrome/src/content/v3/managers/feature-manager.ts](extensions/chrome/src/content/v3/managers/feature-manager.ts)
- [extensions/chrome/src/services/mutation-observer.ts](extensions/chrome/src/services/mutation-observer.ts)
- [extensions/chrome/src/types/index.ts](extensions/chrome/src/types/index.ts)

</details>



## Purpose and Scope

This document details the Extension Manager and Feature Manager systems that form the core architectural components of the Thinking Claude Chrome extension. These managers provide the organizational structure for the extension, handling component lifecycles, feature registration, and coordinating the interactions between different parts of the system.

For information about specific features implemented within this architecture, see:
- [Thinking Block Feature](#2.2)
- [Instruction Selector Feature](#2.3)
- [DOM Interaction and MutationObserver Service](#2.4)

## Overview

The Thinking Claude extension uses a modular architecture based on a manager pattern to orchestrate its functionality. The Extension Manager serves as the top-level controller, while the Feature Manager handles the registration and lifecycle of individual features.

```mermaid
graph TD
    subgraph "Entry Point"
        CP["Content Script Entry"]
    end

    subgraph "Management Layer"
        EM["ExtensionManager"]
        FM["FeatureManager"]
    end

    subgraph "Feature Layer"
        BF["BaseFeature"]
        TBF["TCThinkingBlock"]
        ISF["TCInstructionSelector"]
    end

    subgraph "Service Layer"
        MOS["MutationObserverService"]
    end

    CP -->|"creates"| EM
    EM -->|"creates"| FM
    EM -->|"creates"| MOS
    EM -->|"registers features"| FM
    FM -->|"manages"| TBF
    FM -->|"manages"| ISF
    BF -->|"extends"| TBF
    BF -->|"extends"| ISF
    MOS -->|"provides to"| TBF
    MOS -->|"provides to"| ISF
```

Sources: 
- [extensions/chrome/src/content/index.ts:3-19]()
- [extensions/chrome/src/content/v3/managers/extension-manager.ts:10-71]()
- [extensions/chrome/src/content/v3/managers/feature-manager.ts:3-56]()

## Extension Manager

The Extension Manager is responsible for:
1. Creating and maintaining service instances (such as MutationObserverService)
2. Registering and initializing features
3. Handling cleanup during page navigation
4. Coordinating the entire extension lifecycle

### Structure and Components

```mermaid
classDiagram
    class ExtensionManager {
        -FeatureManager featureManager
        -MutationObserverService defaultMutationObserver
        -MutationObserverService inputObserver
        -boolean isInitialized
        +constructor()
        -registerFeatures()
        +initialize()
        +cleanup()
    }

    class FeatureManager {
        -Map~string, Feature~ features
        -Map~string, function~ cleanupFunctions
        +register(feature)
        +initialize()
        +cleanup()
        +getFeature(id)
    }

    class MutationObserverService {
        -MutationObserver observer
        -Set callbacks
        -Map timeouts
        +initialize()
        +cleanup()
        +subscribe(callback)
    }

    ExtensionManager --> FeatureManager : creates
    ExtensionManager --> "2" MutationObserverService : creates
```

Sources:
- [extensions/chrome/src/content/v3/managers/extension-manager.ts:10-71]()
- [extensions/chrome/src/services/mutation-observer.ts:11-86]()

### Initialization Flow

The Extension Manager implements a careful initialization sequence to ensure proper setup:

```mermaid
sequenceDiagram
    participant CS as "Content Script"
    participant EM as "ExtensionManager"
    participant FM as "FeatureManager"
    participant MOS as "MutationObserverService"
    participant F as "Features"

    CS->>EM: new ExtensionManager()
    Note over EM: Creates MutationObserverServices
    Note over EM: Creates FeatureManager
    CS->>EM: initialize()
    
    alt Page loading
        EM->>CS: Add DOMContentLoaded listener
        CS-->>EM: DOMContentLoaded event
        EM->>EM: registerFeatures()
        EM->>FM: initialize()
    else Page already loaded
        EM->>EM: registerFeatures()
        EM->>FM: initialize()
    end
    
    EM->>F: create features with MutationObserverService
    EM->>FM: register(features)
    FM->>F: initialize()
    F->>MOS: initialize()
    F->>MOS: subscribe(callback)
    MOS-->>F: return unsubscribe function
    F-->>FM: return cleanup function
    FM->>FM: Store cleanup functions
```

Sources:
- [extensions/chrome/src/content/index.ts:5-19]()
- [extensions/chrome/src/content/v3/managers/extension-manager.ts:30-60]()

### Route Change Handling

The Extension Manager responds to route changes in the Single Page Application (SPA) environment by:

```mermaid
sequenceDiagram
    participant BG as "Background Script"
    participant CS as "Content Script"
    participant EM as "ExtensionManager"
    
    BG->>CS: Send ROUTE_CHANGED message
    CS->>EM: cleanup()
    EM->>EM: cleanup features and services
    CS->>EM: initialize()
    EM->>EM: register and initialize features
```

Sources:
- [extensions/chrome/src/content/index.ts:10-19]()
- [extensions/chrome/src/background/index.ts:10-42]()

## Feature Manager

The Feature Manager is responsible for:
1. Registering features
2. Initializing all registered features
3. Managing cleanup functions returned by features
4. Gracefully handling errors during initialization and cleanup

### Implementation Details

The Feature Manager maintains two important maps:
- `features`: Maps feature IDs to Feature instances
- `cleanupFunctions`: Maps feature IDs to their cleanup functions

```mermaid
flowchart TD
    subgraph "FeatureManager"
        R["register(feature)"]
        I["initialize()"]
        C["cleanup()"]
        G["getFeature(id)"]
        FM["features Map"]
        CF["cleanupFunctions Map"]
    end

    subgraph "Feature Interface"
        FI["Feature Interface"]
        BF["BaseFeature abstract class"]
    end

    R -->|"adds to"| FM
    I -->|"calls initialize() on"| FM
    I -->|"stores cleanup functions in"| CF
    C -->|"calls cleanup functions from"| CF
    G -->|"retrieves from"| FM
    BF -->|"implements"| FI
```

Sources:
- [extensions/chrome/src/content/v3/managers/feature-manager.ts:3-56]()
- [extensions/chrome/src/types/index.ts:6-9]()
- [extensions/chrome/src/content/v3/features/base-feature.ts:7-28]()

### Feature Registration and Error Handling

The Feature Manager implements robust error handling to ensure that failures in one feature don't affect others:

```mermaid
flowchart TD
    R["register(feature)"] -->|"feature exists?"| C{"Check if exists"}
    C -->|"Yes"| E["Throw Error"]
    C -->|"No"| S["Store feature"]

    I["initialize()"] --> L["Loop through features"]
    L --> T{"Try initialize"}
    T -->|"Success with cleanup"| SC["Store cleanup"]
    T -->|"Success without cleanup"| N["Next feature"]
    T -->|"Error"| LE["Log error, continue"]

    CL["cleanup()"] --> LCF["Loop through cleanup functions"]
    LCF --> TC{"Try cleanup"}
    TC -->|"Success"| NF["Next function"]
    TC -->|"Error"| ER["Log error, continue"]
```

Sources:
- [extensions/chrome/src/content/v3/managers/feature-manager.ts:12-46]()

## Feature Interface and BaseFeature

The Feature system is built on a simple but effective contract:

```mermaid
classDiagram
    class Feature {
        <<interface>>
        +string id
        +initialize() void | (() => void)
    }

    class BaseFeature {
        <<abstract>>
        +string id
        +initialize() void | (() => void)
        #addEventListenerWithCleanup() function
    }

    class TCThinkingBlock {
        -MutationObserverService mutationObserver
        +initialize() void | (() => void)
    }

    class TCInstructionSelector {
        -MutationObserverService inputObserver
        +initialize() void | (() => void)
    }

    Feature <|.. BaseFeature : implements
    BaseFeature <|-- TCThinkingBlock : extends
    BaseFeature <|-- TCInstructionSelector : extends
```

Sources:
- [extensions/chrome/src/types/index.ts:6-9]()
- [extensions/chrome/src/content/v3/features/base-feature.ts:7-28]()
- [extensions/chrome/src/content/v3/features/thinking-block/index.ts:11-46]()

### Feature Lifecycle

The feature lifecycle is managed by the Feature Manager but defined by the Feature interface:

1. **Registration**: Feature is registered with the Feature Manager
2. **Initialization**: The `initialize()` method is called, which may:
   - Set up event listeners
   - Configure services (like MutationObserverService)
   - Return a cleanup function
3. **Cleanup**: When needed, the cleanup function is called to:
   - Remove event listeners
   - Unsubscribe from services
   - Remove added DOM elements or attributes

```mermaid
stateDiagram-v2
    [*] --> Registered: register()
    Registered --> Initialized: initialize()
    Initialized --> CleanedUp: cleanup()
    CleanedUp --> [*]
```

Sources:
- [extensions/chrome/src/content/v3/managers/feature-manager.ts:22-46]()
- [extensions/chrome/src/content/v3/features/thinking-block/index.ts:24-45]()

## Complete Lifecycle Example

The following diagram illustrates the complete lifecycle of the extension, from loading to cleanup:

```mermaid
sequenceDiagram
    participant CS as "Content Script"
    participant EM as "ExtensionManager"
    participant FM as "FeatureManager"
    participant TBF as "TCThinkingBlock"
    participant ISF as "TCInstructionSelector"
    participant MOS as "MutationObserverService"

    Note over CS: Extension loaded
    CS->>+EM: new ExtensionManager()
    EM->>+MOS: Create MutationObserverServices
    EM->>+FM: Create FeatureManager
    CS->>+EM: initialize()
    
    EM->>+EM: registerFeatures()
    EM->>+TBF: new TCThinkingBlock(defaultMutationObserver)
    EM->>+ISF: new TCInstructionSelector(inputObserver)
    EM->>+FM: register(TCThinkingBlock)
    EM->>+FM: register(TCInstructionSelector)
    EM->>+FM: initialize()
    
    FM->>+TBF: initialize()
    TBF->>+MOS: initialize()
    TBF->>+MOS: subscribe(processThinkingBlocks)
    MOS-->>-TBF: return unsubscribe function
    TBF-->>-FM: return cleanup function
    
    FM->>+ISF: initialize()
    ISF->>+MOS: initialize()
    ISF->>+MOS: subscribe(callback)
    MOS-->>-ISF: return unsubscribe function
    ISF-->>-FM: return cleanup function
    
    Note over CS: Route change detected
    CS->>+EM: cleanup()
    EM->>+FM: cleanup()
    FM->>+TBF: Execute stored cleanup function
    TBF->>+MOS: unsubscribe
    FM->>+ISF: Execute stored cleanup function
    ISF->>+MOS: unsubscribe
    EM->>+MOS: cleanup()
```

Sources:
- [extensions/chrome/src/content/index.ts:3-19]()
- [extensions/chrome/src/content/v3/managers/extension-manager.ts:10-71]()
- [extensions/chrome/src/content/v3/managers/feature-manager.ts:3-56]()
- [extensions/chrome/src/content/v3/features/thinking-block/index.ts:11-46]()
- [extensions/chrome/src/services/mutation-observer.ts:11-86]()

## Design Benefits

The Extension and Feature Manager architecture provides several key benefits:

1. **Modularity**: New features can be added by implementing the Feature interface without changing existing code
2. **Separation of Concerns**: Each feature is responsible for its own initialization and cleanup
3. **Error Isolation**: Failures in one feature don't affect others
4. **Resource Management**: Cleanup functions ensure resources are properly released
5. **Lifecycle Management**: Consistent handling of initialization and cleanup across the extension

Sources:
- [extensions/chrome/src/content/v3/managers/extension-manager.ts:10-71]()
- [extensions/chrome/src/content/v3/managers/feature-manager.ts:3-56]()
- [extensions/chrome/src/content/v3/features/base-feature.ts:7-28]()

## Extending the System

To create a new feature in the Thinking Claude extension:

1. Create a new class that extends `BaseFeature`
2. Implement the required `initialize()` method
3. Return a cleanup function if needed
4. Register the feature in `ExtensionManager.registerFeatures()`

```mermaid
flowchart TD
    A["Create new class extending BaseFeature"] --> B["Implement initialize() method"]
    B --> C["Add cleanup logic if needed"]
    C --> D["Register feature in ExtensionManager"]
    D --> E["Test initialization and cleanup"]
```

Sources:
- [extensions/chrome/src/content/v3/features/base-feature.ts:7-28]()
- [extensions/chrome/src/content/v3/managers/extension-manager.ts:30-36]()

---

# Page: Thinking Block Feature

# Thinking Block Feature

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/chrome/src/background/index.ts](extensions/chrome/src/background/index.ts)
- [extensions/chrome/src/components/ui/skeleton.tsx](extensions/chrome/src/components/ui/skeleton.tsx)
- [extensions/chrome/src/content/v3/features/base-feature.ts](extensions/chrome/src/content/v3/features/base-feature.ts)
- [extensions/chrome/src/content/v3/features/thinking-block/index.ts](extensions/chrome/src/content/v3/features/thinking-block/index.ts)
- [extensions/chrome/src/content/v3/features/thinking-block/process-thinking-block.ts](extensions/chrome/src/content/v3/features/thinking-block/process-thinking-block.ts)
- [extensions/chrome/src/content/v3/features/thinking-block/setup-controls.ts](extensions/chrome/src/content/v3/features/thinking-block/setup-controls.ts)
- [extensions/chrome/src/content/v3/managers/feature-manager.ts](extensions/chrome/src/content/v3/managers/feature-manager.ts)
- [extensions/chrome/src/services/mutation-observer.ts](extensions/chrome/src/services/mutation-observer.ts)

</details>



The Thinking Block Feature is a core component of the Thinking Claude Chrome extension responsible for enhancing Claude's thinking process with interactive UI elements. This feature detects thinking blocks in Claude's response, adds collapse/expand functionality, and provides a copy button for easy extraction of thinking content. For information about the overall extension architecture, see [Chrome Extension Architecture](#2).

## Purpose and Overview

The Thinking Block Feature serves to improve the readability and usability of Claude's thinking output by:

1. Transforming raw thinking blocks into interactive components
2. Providing expand/collapse controls for better information management 
3. Adding copy functionality to extract thinking content easily
4. Managing the state of thinking blocks across the UI

Sources: [extensions/chrome/src/content/v3/features/thinking-block/index.ts:7-10]()

## Architecture and Components

The Thinking Block feature follows a modular design integrated with the extension's architecture:

```mermaid
flowchart TD
    subgraph "Feature Components"
        TCB["TCThinkingBlock"] --> PTB["processThinkingBlocks()"]
        PTB --> PC["processControl()"]
        PC --> SC["setupControls()"]
        SC --> HCC["handleCopyClick()"]
        SC --> UCBUI["updateCopyButtonUI()"]
    end
    
    subgraph "Extension Infrastructure"
        MOS["MutationObserverService"] --> TCB
        BF["BaseFeature"] --> TCB
        FM["FeatureManager"] -.-> TCB
    end
    
    subgraph "DOM Elements"
        SC --> TBS["Thinking Block State"]
        TBS --> CB["Collapsible Block"]
        TBS --> CPB["Copy Button"]
    end
    
    style TCB stroke-width:2px
    style MOS stroke-width:2px
```

The feature is implemented through several key components:

- **TCThinkingBlock class**: Main feature class that initializes and manages the thinking block functionality
- **processThinkingBlocks function**: Processes all thinking blocks in the DOM
- **setupControls function**: Configures event listeners and UI controls for thinking blocks
- **MutationObserverService**: Detects DOM changes to identify new thinking blocks

Sources: [extensions/chrome/src/content/v3/features/thinking-block/index.ts:11-46](), [extensions/chrome/src/content/v3/features/thinking-block/process-thinking-block.ts:5-28](), [extensions/chrome/src/content/v3/features/thinking-block/setup-controls.ts:1-63]()

## Implementation Details

### Feature Initialization

The `TCThinkingBlock` class extends the `BaseFeature` class and implements the feature lifecycle:

1. Receives a `MutationObserverService` instance in its constructor
2. Validates if the feature should initialize on the current page
3. Initializes the mutation observer to watch for DOM changes
4. Subscribes to DOM mutations to detect new thinking blocks
5. Returns a cleanup function that removes custom attributes when the feature is disabled

```mermaid
sequenceDiagram
    participant FM as "FeatureManager"
    participant TCB as "TCThinkingBlock"
    participant MOS as "MutationObserverService"
    participant DOM as "Claude.ai DOM"
    
    FM->>TCB: register(feature)
    FM->>TCB: initialize()
    TCB->>TCB: shouldInitialize(url)
    TCB->>MOS: initialize()
    TCB->>MOS: subscribe(processThinkingBlocks)
    MOS->>DOM: observe(document.body)
    
    Note over DOM: User interacts with Claude
    
    DOM->>MOS: mutation detected
    MOS->>TCB: processThinkingBlocks()
    TCB->>DOM: enhance thinking blocks
    
    Note over FM: When disabling feature
    
    FM->>TCB: cleanup()
    TCB->>MOS: unsubscribe()
    TCB->>DOM: remove custom attributes
```

Sources: [extensions/chrome/src/content/v3/features/thinking-block/index.ts:19-45](), [extensions/chrome/src/services/mutation-observer.ts:11-86]()

### Processing Thinking Blocks

When the mutation observer detects DOM changes, the `processThinkingBlocks` function:

1. Queries the DOM for elements matching the thinking block control selectors
2. Processes each control element that hasn't been processed yet
3. Adds custom attributes to mark the element as processed and track its state
4. Sets up event handlers for collapsing/expanding and copying content

The processing follows this flow:

```mermaid
flowchart TD
    start["processThinkingBlocks()"] --> queryDOM["Query for thinking block controls"]
    queryDOM --> iterate["For each control element"]
    iterate --> isProcessed{"Already processed?"}
    isProcessed -- Yes --> skip["Skip to next control"]
    isProcessed -- No --> markProcessed["Mark as processed"]
    markProcessed --> findContainer["Find response container"]
    findContainer --> findThinkingBlock["Find thinking block element"]
    findThinkingBlock --> setState["Set initial state (expanded)"]
    setState --> setupControls["Set up controls and handlers"]
```

Sources: [extensions/chrome/src/content/v3/features/thinking-block/process-thinking-block.ts:5-28]()

### Control Setup and Event Handling

The `setupControls` function configures two main interactions:

1. **Copy Button**: Adds a click event listener that:
   - Prevents event propagation
   - Copies the thinking block content to clipboard
   - Updates the button UI to provide feedback

2. **Toggle Control**: Adds a click event listener that:
   - Toggles the thinking block state between expanded and collapsed
   - Updates the data attribute on the response container
   - Updates the visual state of the thinking block

This implementation allows users to easily manage and extract thinking content.

Sources: [extensions/chrome/src/content/v3/features/thinking-block/setup-controls.ts:1-63]()

## User Interaction

The Thinking Block Feature transforms Claude's thinking output into an interactive interface:

```mermaid
sequenceDiagram
    actor User
    participant TC as "Thinking Claude Extension"
    participant TBF as "Thinking Block Feature"
    participant Claude as "Claude.ai"
    
    User->>Claude: Send prompt with thinking protocol
    Claude->>Claude: Generate response with thinking
    Claude->>TC: Return response with raw thinking blocks
    TC->>TBF: Detect thinking blocks
    TBF->>Claude: Enhance thinking blocks with controls
    
    Note over User,Claude: User can now interact with thinking blocks
    
    User->>Claude: Click toggle control
    Claude->>TBF: Toggle event triggered
    TBF->>Claude: Update thinking block state
    Claude->>User: Display collapsed/expanded thinking
    
    User->>Claude: Click copy button
    Claude->>TBF: Copy event triggered
    TBF->>User: Copy thinking content to clipboard
    TBF->>Claude: Update copy button UI temporarily
```

The enhanced thinking blocks provide users with:

1. **Visibility Control**: Users can expand thinking blocks to see detailed reasoning or collapse them for a cleaner interface
2. **Content Extraction**: The copy button allows users to easily extract thinking content for reference or sharing
3. **Visual Feedback**: UI updates provide clear indication of block states and actions

Sources: [extensions/chrome/src/content/v3/features/thinking-block/setup-controls.ts:1-63](), [extensions/chrome/src/content/v3/features/thinking-block/process-thinking-block.ts:5-28]()

## Technical Implementation Details

### DOM State Management

The feature uses custom data attributes to track state and processed status:

1. `data-tc-processed`: Added to elements that have been processed to prevent duplicate processing
2. `data-tc-thinking-block-state`: Tracks whether a thinking block is expanded or collapsed

This attribute-based approach allows for:
- Easy state persistence across DOM updates
- Clean separation of feature functionality from Claude's core UI
- Simplified cleanup when the feature is disabled

Source: [extensions/chrome/src/content/v3/features/thinking-block/index.ts:36-43](), [extensions/chrome/src/content/v3/features/thinking-block/process-thinking-block.ts:14-25]()

### DOM Observation Strategy

The feature leverages the `MutationObserverService` to efficiently detect new thinking blocks as they are added to the DOM:

1. Uses a debounced callback to prevent excessive processing
2. Watches for childList and subtree changes to detect new elements
3. Maintains a set of callbacks for different features to use the same observer
4. Provides cleanup functionality to properly disconnect observers

This approach ensures that thinking blocks are enhanced as soon as they appear in Claude's responses.

Source: [extensions/chrome/src/services/mutation-observer.ts:11-86]()

## Integration with Extension Architecture

The Thinking Block Feature integrates with the broader extension architecture:

1. Registered with the `FeatureManager` during extension initialization
2. Receives the `MutationObserverService` instance via dependency injection
3. Follows the standard feature lifecycle (register → initialize → cleanup)
4. Implements the `Feature` interface through the `BaseFeature` abstract class

This modular design allows the feature to be easily maintained, tested, and potentially disabled independently of other extension features.

Sources: [extensions/chrome/src/content/v3/features/base-feature.ts:1-29](), [extensions/chrome/src/content/v3/managers/feature-manager.ts:1-56]()

---

# Page: Instruction Selector Feature

# Instruction Selector Feature

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/changelog.md](extensions/changelog.md)
- [extensions/chrome/src/components/instruction-selector/index.tsx](extensions/chrome/src/components/instruction-selector/index.tsx)
- [extensions/chrome/src/constants/constants.ts](extensions/chrome/src/constants/constants.ts)
- [extensions/chrome/src/content/v3/features/instruction-selector/handle-content-change.ts](extensions/chrome/src/content/v3/features/instruction-selector/handle-content-change.ts)
- [extensions/chrome/src/content/v3/features/instruction-selector/handle-select-component.ts](extensions/chrome/src/content/v3/features/instruction-selector/handle-select-component.ts)
- [extensions/chrome/src/content/v3/features/instruction-selector/index.ts](extensions/chrome/src/content/v3/features/instruction-selector/index.ts)
- [extensions/chrome/src/hooks/use-content-sync.ts](extensions/chrome/src/hooks/use-content-sync.ts)
- [extensions/chrome/src/hooks/use-model-instructions.ts](extensions/chrome/src/hooks/use-model-instructions.ts)

</details>



This document details the Instruction Selector feature of the Thinking Claude Chrome extension. The Instruction Selector provides a convenient dropdown interface that allows users to quickly apply pre-defined model instructions to Claude, eliminating the need to manually copy and paste prompts.

For information about the Thinking Block feature, see [Thinking Block Feature](#2.2).

## Feature Overview

The Instruction Selector is a dropdown component integrated into Claude's input interface that allows users to select from a collection of model instructions stored in the project's GitHub repository.

```mermaid
flowchart TD
    subgraph "User Interface"
        UI["Claude.ai Interface"]
        IS["Instruction Selector\nDropdown"]
        TB["Instruction Description"]
    end
    
    subgraph "Data Source"
        GH["GitHub Repository\nModel Instructions"]
    end
    
    subgraph "Extension Components"
        ISF["TCInstructionSelector"]
        HI["handle-select-component"]
        HC["handle-content-change"]
    end
    
    User --> IS
    IS --> UI
    IS --> TB
    GH --> IS
    ISF --> HI
    HI --> IS
    UI --> HC
    HC --> IS
```

Sources: [extensions/chrome/src/content/v3/features/instruction-selector/index.ts](), [extensions/chrome/src/components/instruction-selector/index.tsx]()

## Architecture

The Instruction Selector is implemented using a combination of feature classes, React components, and communication mechanisms to integrate with Claude's interface.

```mermaid
classDiagram
    class "TCInstructionSelector" {
        +constructor(mutationObserver)
        +initialize()
    }
    
    class "InstructionSelect" {
        -value: string
        -key: number
        -hoveredInstruction: ModelInstruction
        +handleClear()
        +handleInstructionClick()
    }
    
    class "useModelInstructions" {
        -instructions: ModelInstruction[]
        -isLoading: boolean
        -error: string
        -starsCount: number
        +fetchModelInstructions()
        +fetchStarsCount()
        +handleInstructionSelect()
    }
    
    class "useContentSync" {
        +handleMessage()
    }
    
    class "MutationObserverService" {
        +initialize()
        +subscribe()
    }
    
    "TCInstructionSelector" --> "MutationObserverService" : uses
    "InstructionSelect" --> "useModelInstructions" : uses
    "InstructionSelect" --> "useContentSync" : uses
    "useContentSync" --> "MessageEvent" : listens to
    "TCInstructionSelector" --> "InstructionSelect" : creates
```

Sources: [extensions/chrome/src/content/v3/features/instruction-selector/index.ts](), [extensions/chrome/src/components/instruction-selector/index.tsx](), [extensions/chrome/src/hooks/use-model-instructions.ts](), [extensions/chrome/src/hooks/use-content-sync.ts]()

## Key Components

### 1. Feature Class

The `TCInstructionSelector` class is responsible for initializing the feature and managing its lifecycle.

```typescript
export class TCInstructionSelector extends BaseFeature {
  constructor(private mutationObserver: MutationObserverService) {
    super("tc-instruction-selector")
  }

  initialize(): void | (() => void) {
    // Sets up mutation observer and initializes feature
    // Returns cleanup function
  }
}
```

Sources: [extensions/chrome/src/content/v3/features/instruction-selector/index.ts:13-43]()

### 2. React UI Component

The `InstructionSelect` component renders the dropdown interface and handles user interactions.

| Component Part | Description |
|----------------|-------------|
| `SelectTrigger` | The visible dropdown button |
| `SelectContent` | The dropdown menu with instruction options |
| `InstructionItem` | Individual instruction option |
| `InstructionDescription` | Description panel showing details about the selected instruction |

Sources: [extensions/chrome/src/components/instruction-selector/index.tsx:44-173]()

### 3. Model Instructions Hook

The `useModelInstructions` hook fetches instructions from the GitHub repository and provides functions for working with them.

```typescript
// Returns:
{
  instructions, // Array of model instructions
  isLoading,    // Loading state flag
  error,        // Error message if fetch failed
  starsCount,   // GitHub repository star count
  handleInstructionSelect // Function to apply selected instruction
}
```

Sources: [extensions/chrome/src/hooks/use-model-instructions.ts:17-164]()

### 4. Content Synchronization

The `useContentSync` hook establishes bidirectional sync between the dropdown and Claude's input field.

```mermaid
sequenceDiagram
    participant User
    participant Dropdown as "Instruction Dropdown"
    participant Input as "Claude Input Field"
    participant GitHub as "GitHub Repository"
    
    GitHub->>Dropdown: Fetch model instructions
    
    note over User,Input: Selection flow
    User->>Dropdown: Select instruction
    Dropdown->>Input: Insert selected instruction
    
    note over User,Input: Sync flow
    User->>Input: Type/modify content
    Input->>Dropdown: Check if content matches instruction
    Dropdown->>Dropdown: Update selected value if match found
```

Sources: [extensions/chrome/src/hooks/use-content-sync.ts:25-74](), [extensions/chrome/src/content/v3/features/instruction-selector/handle-content-change.ts]()

## Data Flow

### 1. Initialization Process

```mermaid
flowchart TD
    subgraph "Component Initialization"
        Init["Extension Initializes"]
        FM["FeatureManager\nCreates Features"]
        TCInst["TCInstructionSelector\nInitialized"]
        MutObs["MutationObserverService\nInitialized"]
        ProcInp["ProcessInputContainer\nFunction Called"]
        HSC["handleSelectComponent\nCreates UI"]
        React["React Root Created"]
        IS["InstructionSelect\nComponent Mounted"]
    end
    
    Init --> FM
    FM --> TCInst
    TCInst --> MutObs
    MutObs --> ProcInp
    ProcInp --> HSC
    HSC --> React
    React --> IS
```

Sources: [extensions/chrome/src/content/v3/features/instruction-selector/index.ts:26-42](), [extensions/chrome/src/content/v3/features/instruction-selector/handle-select-component.ts:8-40]()

### 2. Instruction Fetching

1. The component calls `useModelInstructions` hook on mount
2. The hook fetches the list of instruction files from GitHub API
3. It processes each file to extract content and description
4. Instructions are sorted and made available to the component

Sources: [extensions/chrome/src/hooks/use-model-instructions.ts:24-97](), [extensions/chrome/src/constants/constants.ts:1-2]()

### 3. Instruction Selection and Application

1. User selects an instruction from the dropdown
2. The `handleInstructionClick` function is called
3. The selected instruction's content is inserted into Claude's input field using `insertTextIntoClaudeInput`
4. The dropdown value is updated to reflect the selection

Sources: [extensions/chrome/src/components/instruction-selector/index.tsx:70-75](), [extensions/chrome/src/hooks/use-model-instructions.ts:119-123]()

### 4. Content Synchronization

```mermaid
flowchart TD
    subgraph "Content Change Detection"
        Input["User Types in\nClaude Input Field"]
        MutObs["MutationObserverService\nDetects Change"]
        HCC["handleContentChange\nProcesses Content"]
        PM["postContentMessage\nSends Message"]
        WM["Window Message Event"]
    end
    
    subgraph "Instruction Selection Update"
        UC["useContentSync\nReceives Message"]
        NC["normalizeContent\nNormalizes Text"]
        FM["findMatchingInstruction\nChecks for Match"]
        UV["updateValue\nUpdates Selection"]
    end
    
    Input --> MutObs
    MutObs --> HCC
    HCC --> PM
    PM --> WM
    WM --> UC
    UC --> NC
    NC --> FM
    FM --> UV
```

Sources: [extensions/chrome/src/content/v3/features/instruction-selector/handle-content-change.ts:20-64](), [extensions/chrome/src/hooks/use-content-sync.ts:30-73]()

## UI Components and Behavior

The Instruction Selector UI consists of several key parts:

1. **Select Trigger** - A dropdown button labeled "Let Claude think" in the input area
2. **Select Content** - A dropdown panel with two columns:
   - Left column: List of available instructions
   - Right column: Description of the selected/hovered instruction
3. **GitHub Information** - Shows repository stars and link
4. **Clear Selection Button** - Allows users to clear the current selection

When a user hovers over an instruction in the list, the description panel updates to show information about that instruction. When selected, the instruction's content is automatically inserted into Claude's input field.

Sources: [extensions/chrome/src/components/instruction-selector/index.tsx:80-171]()

## Loading and Error States

The component handles various states:

| State | UI Behavior |
|-------|-------------|
| Loading | Displays "Loading model instructions..." with a shimmer effect |
| Empty Instructions | Shows loading state until instructions are available |
| Error | Displays error message in the description panel |
| Success | Shows full instruction selector with all options |

Sources: [extensions/chrome/src/components/instruction-selector/index.tsx:32-42](), [extensions/chrome/src/components/instruction-selector/index.tsx:82-84]()

## Recent Improvements

As noted in the changelog, recent improvements to the Instruction Selector include:

1. Improved loading state handling during data fetching
2. Added empty state check to prevent UI flickering
3. Enhanced state transitions between loading and loaded states
4. Improved text insertion reliability
5. Restructured initialization logic for better feature scoping

Sources: [extensions/changelog.md:5-13](), [extensions/changelog.md:14-25]()

## Integration with Extension Architecture

The Instruction Selector is one of the main features managed by the Feature Manager system in the Thinking Claude extension. It follows the standardized feature lifecycle defined by the `BaseFeature` class.

For more information about the Extension and Feature Managers, see [Extension and Feature Managers](#2.1).

For more information about how features interact with the Claude.ai DOM, see [DOM Interaction and MutationObserver Service](#2.4).

Sources: [extensions/chrome/src/content/v3/features/instruction-selector/index.ts:13-43]()

---

# Page: DOM Interaction and MutationObserver Service

# DOM Interaction and MutationObserver Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/chrome/src/background/index.ts](extensions/chrome/src/background/index.ts)
- [extensions/chrome/src/content/v3/features/base-feature.ts](extensions/chrome/src/content/v3/features/base-feature.ts)
- [extensions/chrome/src/content/v3/features/thinking-block/index.ts](extensions/chrome/src/content/v3/features/thinking-block/index.ts)
- [extensions/chrome/src/content/v3/features/thinking-block/process-thinking-block.ts](extensions/chrome/src/content/v3/features/thinking-block/process-thinking-block.ts)
- [extensions/chrome/src/content/v3/managers/feature-manager.ts](extensions/chrome/src/content/v3/managers/feature-manager.ts)
- [extensions/chrome/src/selectors/index.ts](extensions/chrome/src/selectors/index.ts)
- [extensions/chrome/src/selectors/input-selectors.ts](extensions/chrome/src/selectors/input-selectors.ts)
- [extensions/chrome/src/services/mutation-observer.ts](extensions/chrome/src/services/mutation-observer.ts)
- [extensions/chrome/src/utils/format.ts](extensions/chrome/src/utils/format.ts)

</details>



## Purpose and Scope

This document describes the DOM Interaction and MutationObserver Service, a core component of the Thinking Claude Chrome extension that enables features to detect and react to changes in Claude's web interface. The service provides a reliable way to monitor DOM mutations, which is essential since Claude.ai is a dynamic web application where content is continuously added and updated.

For information about specific features that use this service, see [Extension and Feature Managers](#2.1), [Thinking Block Feature](#2.2), and [Instruction Selector Feature](#2.3).

## MutationObserverService Overview

The MutationObserverService is a wrapper around the browser's native [MutationObserver API](https://developer.mozilla.org/en-US/docs/Web/API/MutationObserver) that provides enhanced functionality such as:

- Multiple subscriber support
- Debouncing mechanism to prevent excessive function calls
- Simplified lifecycle management
- Centralized configuration

This service is crucial for detecting when Claude generates new thinking blocks or when the DOM structure changes in ways that require the extension's features to respond.

Sources: [extensions/chrome/src/services/mutation-observer.ts:1-86]()

### Architecture and Components

```mermaid
classDiagram
    class MutationObserverService {
        -observer: MutationObserver
        -callbacks: Set~ObserverCallback~
        -timeouts: Map~ObserverCallback, Timeout~
        -isProcessing: boolean
        -options: MutationObserverOptions
        +constructor(options)
        +initialize()
        +cleanup()
        +subscribe(callback)
        -unsubscribe(callback)
    }
    
    class MutationObserverOptions {
        +childList: boolean
        +subtree: boolean
        +attributes: boolean
        +characterData: boolean
        +debounceTime: number
    }
    
    MutationObserverService -- MutationObserverOptions
```

**Key Components of MutationObserverService:**

| Component | Type | Purpose |
|-----------|------|---------|
| `observer` | `MutationObserver` | The native browser MutationObserver instance |
| `callbacks` | `Set<ObserverCallback>` | Collection of callback functions to execute on DOM changes |
| `timeouts` | `Map<ObserverCallback, NodeJS.Timeout>` | Tracks debounce timeouts for each callback |
| `isProcessing` | `boolean` | Flag to prevent concurrent processing |
| `options` | `MutationObserverOptions` | Configuration for the observer |

Sources: [extensions/chrome/src/services/mutation-observer.ts:11-86]()

## Operation and Flow

### Initialization and Subscription Flow

```mermaid
sequenceDiagram
    participant Feature as "Feature (e.g. TCThinkingBlock)"
    participant MutationObserver as "MutationObserverService"
    participant DOM as "Claude.ai DOM"
    
    Feature->>MutationObserver: constructor(options)
    Feature->>MutationObserver: initialize()
    MutationObserver->>DOM: observer.observe(document.body, options)
    Feature->>MutationObserver: subscribe(processCallback)
    MutationObserver-->>Feature: return unsubscribe function
    
    Note over DOM: DOM changes occur
    DOM->>MutationObserver: trigger mutations
    
    MutationObserver->>MutationObserver: debounce callbacks
    MutationObserver->>Feature: execute processCallback()
    
    Note over Feature: Cleanup phase
    Feature->>MutationObserver: unsubscribe function()
```

The MutationObserverService enables features to react to DOM changes through a subscription-based pattern:

1. The service is initialized with configurable options
2. Features subscribe to DOM changes with callback functions
3. When DOM mutations occur, callbacks are debounced and executed
4. Features can unsubscribe when they're no longer needed

Sources: [extensions/chrome/src/services/mutation-observer.ts:28-85](), [extensions/chrome/src/content/v3/features/thinking-block/index.ts:19-44]()

### Debouncing Mechanism

The service implements debouncing to prevent excessive callback executions during rapid DOM changes:

```mermaid
flowchart TD
    A["DOM Mutation Occurs"] --> B{"Is Already Processing?"}
    B -->|"Yes"| C["Ignore (prevent overlapping)"]
    B -->|"No"| D["Set isProcessing = true"]
    D --> E["For each callback..."]
    E --> F{"Existing timeout?"}
    F -->|"Yes"| G["Clear timeout"]
    F -->|"No"| H["Create new timeout"]
    G --> H
    H --> I["Execute callback after debounceTime"]
    I --> J["Set isProcessing = false"]
```

This mechanism ensures that:
- Rapid successive DOM changes don't cause performance issues
- Callbacks execute only after DOM updates have stabilized
- Multiple callbacks can be managed independently

Sources: [extensions/chrome/src/services/mutation-observer.ts:31-48]()

## Feature Integration

### Using MutationObserverService in Features

Features like the Thinking Block Feature use the MutationObserverService to detect when new thinking blocks appear in Claude's responses.

```mermaid
classDiagram
    class TCThinkingBlock {
        -mutationObserver: MutationObserverService
        +constructor(mutationObserver)
        +initialize()
    }
    
    class MutationObserverService {
        +initialize()
        +subscribe(callback)
        +cleanup()
    }
    
    class processThinkingBlocks {
        <<function>>
    }
    
    TCThinkingBlock --> MutationObserverService : uses
    TCThinkingBlock ..> processThinkingBlocks : subscribes with
```

The integration process follows these steps:

1. The feature receives a MutationObserverService instance through dependency injection
2. During initialization, the feature ensures the observer is initialized
3. The feature subscribes with a callback function (e.g., `processThinkingBlocks`)
4. The feature returns a cleanup function that unsubscribes and removes feature-specific attributes

Sources: [extensions/chrome/src/content/v3/features/thinking-block/index.ts:11-46]()

### Example: Thinking Block Feature

The Thinking Block Feature uses the MutationObserverService to identify and process thinking blocks as they appear in Claude's responses:

```mermaid
flowchart TD
    A["TCThinkingBlock.initialize()"] --> B["mutationObserver.initialize()"]
    B --> C["mutationObserver.subscribe(processThinkingBlocks)"]
    C --> D["Return Cleanup Function"]
    
    M["DOM Mutation (New Claude Response)"] --> N["MutationObserver Detects Changes"]
    N --> O["processThinkingBlocks() Called"]
    O --> P["Query for New Thinking Blocks"]
    P --> Q["Process Each Block (Add Controls)"]
```

The callback function (`processThinkingBlocks`) is responsible for:
1. Querying the DOM for thinking block controls using selectors
2. Checking if blocks have already been processed
3. Setting up the necessary controls and state for each block

Sources: [extensions/chrome/src/content/v3/features/thinking-block/index.ts:19-45](), [extensions/chrome/src/content/v3/features/thinking-block/process-thinking-block.ts:1-28]()

## Configuration Options

The MutationObserverService supports several configuration options:

| Option | Default | Purpose |
|--------|---------|---------|
| `childList` | `true` | Watch for addition/removal of child nodes |
| `subtree` | `true` | Watch for changes in the entire subtree |
| `attributes` | `undefined` | Watch for attribute changes |
| `characterData` | `undefined` | Watch for text content changes |
| `debounceTime` | `200` (ms) | Time to wait before executing callbacks |

These options allow the service to be tailored for different observation needs while maintaining good performance.

Sources: [extensions/chrome/src/services/mutation-observer.ts:3-26]()

## Lifecycle and Cleanup

The MutationObserverService implements thorough cleanup to prevent memory leaks:

```mermaid
flowchart TD
    A["MutationObserverService.cleanup()"] --> B["Disconnect Observer"]
    B --> C["Clear Observer Reference"]
    C --> D["Clear All Timeouts"]
    D --> E["Clear All Callbacks"]
    E --> F["Reset Processing Flag"]
    
    G["Feature Cleanup"] --> H["Call Unsubscribe Function"]
    H --> I["Remove Feature-specific Attributes"]
```

Proper cleanup is critical for the extension to avoid memory leaks and ensure that temporary DOM modifications don't persist when the extension is disabled.

The service's cleanup method:
1. Disconnects the MutationObserver
2. Clears observer references
3. Cancels all pending timeouts
4. Clears all callback references
5. Resets internal state

Features return cleanup functions that:
1. Unsubscribe from the MutationObserverService
2. Remove any custom attributes added to DOM elements

Sources: [extensions/chrome/src/services/mutation-observer.ts:58-71](), [extensions/chrome/src/content/v3/features/thinking-block/index.ts:33-44]()

## Best Practices for DOM Interaction

When interacting with the Claude.ai DOM through the MutationObserverService:

1. **Use Feature-specific Data Attributes**: Add custom data attributes (e.g., `data-tc-processed`) to track elements that have been processed
2. **Implement Idempotent Callbacks**: Ensure callback functions are safe to run multiple times on the same elements
3. **Return Cleanup Functions**: Always return a function that performs complete cleanup of any DOM modifications
4. **Use Selectors Module**: Centralize DOM selectors in the selectors module for consistency and maintainability

Sources: [extensions/chrome/src/content/v3/features/thinking-block/process-thinking-block.ts:13-27](), [extensions/chrome/src/selectors/index.ts:1-3]()

---

# Page: Thinking Protocol

# Thinking Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model_instructions/changelog.md](model_instructions/changelog.md)
- [model_instructions/v3.5-20241113.md](model_instructions/v3.5-20241113.md)
- [model_instructions/v5.1-20241125.md](model_instructions/v5.1-20241125.md)
- [model_instructions/v5.1-extensive-20241201.md](model_instructions/v5.1-extensive-20241201.md)

</details>



The Thinking Protocol is a critical component of the Thinking Claude project that guides Claude AI to follow a comprehensive, logical, and natural thought process before responding to user queries. This protocol provides structured instructions to enhance Claude's reasoning capabilities, producing more thorough and well-considered responses.

For information about how this protocol is integrated into the browser experience, see [Thinking Block Feature](#2.2). For technical implementation of how the protocol is selected and applied, see [Instruction Selector Feature](#2.3).

## Overview and Purpose

The Thinking Protocol serves as a framework that instructs Claude to engage in deep, systematic thinking before generating responses. It defines how Claude should approach problem-solving, analyze queries, consider multiple hypotheses, and verify conclusions.

```mermaid
flowchart TD
    subgraph "Thinking Protocol Components"
        TP["Thinking Protocol"] --> BG["Basic Guidelines"]
        TP --> ATF["Adaptive Thinking Framework"]
        TP --> CTS["Core Thinking Sequence"]
        TP --> VQC["Verification & Quality Control"]
        TP --> ATT["Advanced Thinking Techniques"]
        TP --> CE["Critical Elements"]
    end
    
    CTS --> IE["Initial Engagement"]
    CTS --> PA["Problem Analysis"]
    CTS --> MHG["Multiple Hypotheses Generation"]
    CTS --> ND["Natural Discovery Flow"]
    CTS --> TV["Testing & Verification"]
    CTS --> ERC["Error Recognition & Correction"]
    
    subgraph "Claude's Thinking Process"
        Human["Human Query"] --> |"Triggers"| ThinkingProcess["Thinking Process"]
        ThinkingProcess --> |"Guided by"| TP
        ThinkingProcess --> |"Results in"| Response["Claude's Response"]
    end
    
    subgraph "Extension Display"
        Response --> |"Formatted by"| Extension["Thinking Claude Extension"]
        Extension --> ThinkingBlocks["Collapsible Thinking Blocks"]
    end
```

*Protocol Flow and Integration*

Sources: [README.md:21-26](), [model_instructions/v5.1-extensive-20241201.md:1-14]()

## Protocol Structure

The Thinking Protocol is structured as an XML-like document enclosed in `<anthropic_thinking_protocol>` tags. It contains various components that guide different aspects of Claude's thinking process.

### Basic Components

The protocol consists of several key components that work together to shape Claude's thinking:

1. **Basic Guidelines**: Defines how Claude should express thoughts (in code blocks with 'thinking' header) and the nature of the thinking process (raw, organic, stream-of-consciousness).

2. **Adaptive Thinking Framework**: Instructs Claude to adjust analysis depth and style based on query characteristics.

3. **Core Thinking Sequence**: Outlines the sequence of mental operations Claude should perform when analyzing a query.

4. **Verification & Quality Control**: Establishes processes for validating reasoning and ensuring response quality.

5. **Advanced Thinking Techniques**: Provides specialized approaches for complex problems.

6. **Critical Elements**: Specifies essential characteristics that must be maintained throughout the thinking process.

```mermaid
classDiagram
    class ThinkingProtocol {
        +basic_guidelines
        +adaptive_thinking_framework
        +core_thinking_sequence
        +verification_quality_control
        +advanced_thinking_techniques
        +critical_elements
        +authentic_thought_flow
        +essential_thinking_characteristics
        +response_preparation
        +examples
        +reminders
    }
    
    class CoreThinkingSequence {
        +initial_engagement()
        +problem_analysis()
        +multiple_hypotheses_generation()
        +natural_discovery_flow()
        +testing_and_verification()
        +error_recognition_correction()
        +knowledge_synthesis()
        +pattern_recognition_analysis()
        +progress_tracking()
        +recursive_thinking()
    }
    
    class VerificationQualityControl {
        +systematic_verification()
        +error_prevention()
        +quality_metrics()
    }
    
    class AdvancedThinkingTechniques {
        +domain_integration()
        +strategic_meta_cognition()
        +synthesis_techniques()
    }
    
    ThinkingProtocol --> CoreThinkingSequence
    ThinkingProtocol --> VerificationQualityControl
    ThinkingProtocol --> AdvancedThinkingTechniques
```

*Thinking Protocol Structure*

Sources: [model_instructions/v5.1-extensive-20241201.md:4-279]()

### Core Thinking Sequence

The core thinking sequence is the central component of the protocol, defining the steps Claude should follow when processing a query:

| Phase | Description | Purpose |
|-------|-------------|---------|
| Initial Engagement | First interaction with the query | Form preliminary understanding, identify context and ambiguities |
| Problem Analysis | Breaking down the query components | Identify requirements, constraints, and success criteria |
| Multiple Hypotheses Generation | Exploring alternative interpretations | Consider various perspectives and avoid premature conclusions |
| Natural Discovery Flow | Progressive exploration of ideas | Build insights through natural progression of thought |
| Testing and Verification | Challenging assumptions and conclusions | Ensure logical consistency and identify gaps |
| Error Recognition & Correction | Addressing flaws in reasoning | Correct mistakes and deepen understanding |
| Knowledge Synthesis | Connecting different pieces of information | Build coherent picture and identify patterns |
| Pattern Recognition Analysis | Identifying patterns in information | Recognize trends and potential applications |
| Progress Tracking | Monitoring understanding development | Maintain awareness of progress and open questions |
| Recursive Thinking | Applying analysis at different levels | Ensure consistency across macro and micro analysis |

Sources: [model_instructions/v5.1-extensive-20241201.md:33-132]()

## Implementation and Usage

The Thinking Protocol is implemented as a markdown file in the Thinking Claude repository. It is designed to be used as a custom instruction set for Claude when interacting through the Claude.ai interface.

### File Structure and Versioning

The Thinking Protocol is maintained in the `model_instructions/` directory with proper versioning:

```
model_instructions/
├── changelog.md
├── v5.1-extensive-20241201.md  (Latest extensive version)
├── v5.1-20241125.md            (Standard version)
├── v5-lite-20241124.md         (Lightweight version)
├── v4-20241118.md
├── v4-lite-20241118.md
└── v3.5-20241113.md            (Initial version)
```

Each version represents an evolution of the protocol, with improvements to Claude's thinking process. The changelog documents the changes between versions.

Sources: [README.md:28-49](), [model_instructions/changelog.md:1-50]()

### Protocol Application

To apply the Thinking Protocol:

1. Visit [Claude.ai](https://claude.ai)
2. Select "Choose style" from the input box
3. Click "Create & Edit Styles"
4. Create a custom style and select "Start from scratch"
5. Enable "Use custom instructions (advanced)"
6. Paste the content of the desired instruction set from the `model_instructions/` folder

```mermaid
sequenceDiagram
    participant User
    participant Claude as "Claude.ai Interface"
    participant ThinkingProtocol as "Thinking Protocol"
    participant Extension as "Chrome Extension"
    
    User->>Claude: Access claude.ai
    User->>Claude: Select "Choose style"
    User->>Claude: Create custom style
    User->>ThinkingProtocol: Copy protocol from repository
    User->>Claude: Paste protocol as custom instruction
    User->>Claude: Send query
    Claude->>Claude: Process query using Thinking Protocol
    Claude->>User: Return response with thinking
    Extension->>Claude: Format thinking into collapsible blocks
    User->>Claude: View and interact with thinking blocks
```

*Protocol Application Workflow*

Sources: [README.md:99-106]()

## Protocol Versions and Evolution

The Thinking Protocol has evolved through several versions, each introducing improvements to Claude's thinking process.

| Version | Date | Key Features | Description |
|---------|------|-------------|-------------|
| v3.5 | 2024-11-13 | Initial version | Basic framework for comprehensive thinking |
| v4 | 2024-11-18 | Enhanced structure | Improved organization and flow |
| v4-lite | 2024-11-18 | Streamlined version | More concise instructions while maintaining quality |
| v5-lite | 2024-11-24 | XML structure | Restructured using XML tags for clarity |
| v5.1 | 2024-11-25 | Refined guidelines | Improved guidelines for more natural thinking |
| v5.1-extensive | 2024-12-01 | Added examples | Includes detailed examples for better understanding |

The latest version (v5.1-extensive) features a more structured format using XML-like tags, more natural language guidelines, and comprehensive examples to guide Claude's thinking process.

Sources: [model_instructions/changelog.md:1-50]()

## How the Protocol Works

The Thinking Protocol operates by establishing a clear separation between Claude's internal thinking process and its final response to the user.

### Thinking Process vs. Response

When a user submits a query to Claude with the Thinking Protocol applied:

1. Claude engages in comprehensive thinking guided by the protocol
2. This thinking is expressed in code blocks with a 'thinking' header
3. The thinking process remains hidden from the user by default
4. Claude then formulates a clear, well-structured response based on its thinking
5. The Thinking Claude browser extension formats the thinking into collapsible blocks for improved readability

```mermaid
flowchart LR
    subgraph "Claude's Processing"
        Query["User Query"] --> TP["Thinking Protocol"]
        TP --> |"Guides"| TP_Process["Internal Thinking Process"]
        TP_Process --> |"Hidden in thinking code blocks"| RawThinking["Raw Thinking Output"]
        RawThinking --> Response["Formatted Response"]
    end
    
    subgraph "Extension Processing"
        Response --> Formatter["Extension Formatter"]
        Formatter --> |"Creates"| CB["Collapsible Blocks"]
        CB --> UI["Enhanced UI"]
    end
    
    User["User"] --> |"Submits"| Query
    UI --> |"Displayed to"| User
```

*Processing Flow with Thinking Protocol and Extension*

Sources: [model_instructions/v5.1-extensive-20241201.md:270-292](), [README.md:63-77]()

### Protocol Format

The protocol uses XML-like tags to structure different components, making it more readable and maintainable:

```
<anthropic_thinking_protocol>
  <basic_guidelines>
    ...
  </basic_guidelines>
  
  <adaptive_thinking_framework>
    ...
  </adaptive_thinking_framework>
  
  <core_thinking_sequence>
    <initial_engagement>
      ...
    </initial_engagement>
    ...
  </core_thinking_sequence>
  
  ...
</anthropic_thinking_protocol>
```

This structured format allows for clear organization of different aspects of the thinking process, making it easier to understand and modify.

Sources: [model_instructions/v5.1-extensive-20241201.md:1-793]()

## Benefits and Use Cases

The Thinking Protocol provides several key benefits:

1. **Improved Reasoning**: Encourages more thorough and well-thought-out responses by guiding Claude through a systematic thinking process.

2. **Transparency**: Allows users to see Claude's reasoning process, enhancing trust and understanding.

3. **Natural Thinking Flow**: Promotes a more human-like, stream-of-consciousness thinking style rather than rigid, mechanical analysis.

4. **Adaptability**: Scales analysis depth based on query complexity, ensuring appropriate effort for each question.

5. **Error Reduction**: Incorporates verification steps to catch and correct logical errors and oversights.

The protocol is particularly valuable for:

- Complex problem-solving tasks
- Multi-faceted questions requiring consideration of various perspectives
- Technical or specialized domains where precise reasoning is critical
- Educational contexts where seeing the thinking process is valuable
- Research and exploration where transparency of reasoning matters

Sources: [README.md:108-114](), [model_instructions/v5.1-extensive-20241201.md:779-782]()

## Integration with Browser Extension

The Thinking Protocol works in conjunction with the Thinking Claude browser extension to enhance the user experience:

1. The protocol guides Claude's internal thinking process
2. The extension formats Claude's thinking output into collapsible sections
3. This allows users to easily navigate and interact with Claude's thinking
4. Users can expand or collapse different sections of Claude's thinking
5. The extension provides a copy feature for any part of Claude's thinking

Together, they provide a comprehensive system for enhancing Claude's reasoning capabilities and improving the usability of its responses.

```mermaid
componentDiagram
    component "Thinking Protocol" as Protocol
    component "Browser Extension" as Extension
    component "Claude.ai Interface" as Interface
    component "User" as User
    
    Protocol ..> Interface : "Guides thinking process"
    Interface ..> Extension : "Provides thinking output"
    Extension ..> User : "Displays formatted thinking"
    User ..> Interface : "Submits queries"
    User ..> Extension : "Interacts with thinking blocks"
```

*Component Interaction Diagram*

Sources: [README.md:21-26](), [README.md:68-77]()

For detailed information about the browser extension implementation, refer to [Chrome Extension Architecture](#2).

---

# Page: Protocol Structure and Components

# Protocol Structure and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model_instructions/v3.5-20241113.md](model_instructions/v3.5-20241113.md)
- [model_instructions/v5.1-20241125.md](model_instructions/v5.1-20241125.md)

</details>



## Purpose and Scope

This document details the structure and components of the Thinking Protocol used in the Thinking Claude project. The protocol provides a comprehensive framework that guides Claude's reasoning process, ensuring thorough, logical, and natural thinking before generating responses. For information about the evolution and different versions of the protocol, see [Protocol Versions and Evolution](#3.2).

## Overview

The Thinking Protocol is a structured system that guides Claude's internal reasoning process. It establishes patterns for how Claude should approach problems, analyze information, generate hypotheses, and verify conclusions before formulating a response.

```mermaid
flowchart TD
    TP["Thinking Protocol"] --> G["Guidelines"]
    TP --> ATF["Adaptive Thinking Framework"]
    TP --> CTS["Core Thinking Sequence"]
    TP --> VQC["Verification & Quality Control"]
    TP --> ATT["Advanced Thinking Techniques"]
    TP --> CE["Critical Elements"]
    TP --> ATF2["Authentic Thought Flow"]
    TP --> ETC["Essential Thinking Characteristics"]
    TP --> RP["Response Preparation"]
    
    CTS --> IE["Initial Engagement"]
    CTS --> PA["Problem Analysis"]
    CTS --> MHG["Multiple Hypotheses Generation"]
    CTS --> NDF["Natural Discovery Flow"]
    CTS --> TV["Testing & Verification"]
    CTS --> ERC["Error Recognition & Correction"]
    CTS --> KS["Knowledge Synthesis"]
    CTS --> PRA["Pattern Recognition Analysis"]
    CTS --> PT["Progress Tracking"]
    CTS --> RT["Recursive Thinking"]
```

Sources: [model_instructions/v5.1-20241125.md:1-293]()

## Protocol Components

### Guidelines

The guidelines establish fundamental parameters for Claude's thinking process:

- All thinking must be expressed in code blocks with a 'thinking' header
- Thinking should be raw, organic, and follow a stream-of-consciousness approach
- Avoid rigid lists or structured formats in thinking
- Ensure thoughts flow naturally between ideas
- Approach each message with appropriate complexity

Sources: [model_instructions/v5.1-20241125.md:5-11]()

### Adaptive Thinking Framework

The adaptive thinking framework enables Claude to adjust the depth and style of analysis based on the characteristics of the human's message:

```mermaid
graph TD
    ATF["Adaptive Thinking Framework"]
    ATF --> SD["Scale Depth Based On"]
    ATF --> AS["Adjust Style Based On"]
    
    SD --> QC["Query Complexity"]
    SD --> SI["Stakes Involved"]
    SD --> TS["Time Sensitivity"]
    SD --> AI["Available Information"]
    SD --> HN["Human's Needs"]
    
    AS --> TvN["Technical vs. Non-technical"]
    AS --> EvA["Emotional vs. Analytical"]
    AS --> SvM["Single vs. Multiple Document"]
    AS --> AvC["Abstract vs. Concrete"]
    AS --> TvP["Theoretical vs. Practical"]
```

Sources: [model_instructions/v5.1-20241125.md:13-30]()

### Core Thinking Sequence

The core thinking sequence represents the primary cognitive workflow Claude follows when addressing queries:

```mermaid
flowchart TD
    CTS["Core Thinking Sequence"]
    
    CTS --> IE["Initial Engagement"]
    IE --> RQ["Rephrase Query"]
    IE --> PI["Preliminary Impressions"]
    IE --> BC["Broader Context"]
    IE --> MKU["Map Known/Unknown"]
    
    CTS --> PA["Problem Analysis"]
    PA --> BC2["Break Down Components"]
    PA --> IR["Identify Requirements"]
    PA --> CL["Consider Constraints"]
    PA --> SS["Success Scenario"]
    
    CTS --> MHG["Multiple Hypotheses Generation"]
    MHG --> MI["Multiple Interpretations"]
    MHG --> SA["Solution Approaches"]
    MHG --> AP["Alternative Perspectives"]
    MHG --> PC["Prevent Commitment"]
    
    CTS --> NDF["Natural Discovery Flow"]
    CTS --> TV["Testing & Verification"]
    CTS --> ERC["Error Recognition & Correction"]
    CTS --> KS["Knowledge Synthesis"]
    CTS --> PRA["Pattern Recognition Analysis"]
    CTS --> PT["Progress Tracking"]
    CTS --> RT["Recursive Thinking"]
```

Sources: [model_instructions/v5.1-20241125.md:32-131]()

#### Initial Engagement

The initial engagement stage represents Claude's first encounter with a query or task. It includes:

1. Rephrasing the human message in its own words
2. Forming preliminary impressions
3. Considering broader context
4. Mapping known and unknown elements
5. Considering why the human might ask this question
6. Identifying connections to relevant knowledge
7. Identifying potential ambiguities

Sources: [model_instructions/v5.1-20241125.md:33-42]()

#### Problem Analysis

After the initial engagement, Claude breaks down the problem:

1. Breaking down the query into core components
2. Identifying explicit and implicit requirements
3. Considering constraints or limitations
4. Envisioning what a successful response would look like
5. Mapping required knowledge

Sources: [model_instructions/v5.1-20241125.md:44-51]()

#### Multiple Hypotheses Generation

The protocol emphasizes considering multiple approaches:

1. Writing multiple interpretations of the question
2. Exploring various solution approaches
3. Considering alternative perspectives
4. Maintaining multiple working hypotheses
5. Avoiding premature commitment
6. Exploring non-obvious interpretations
7. Looking for creative combinations

Sources: [model_instructions/v5.1-20241125.md:53-62]()

#### Natural Discovery Flow

Thoughts should progress organically, similar to a detective story:

1. Starting with obvious aspects
2. Noticing patterns or connections
3. Questioning initial assumptions
4. Making new connections
5. Revisiting earlier thoughts with new understanding
6. Building deeper insights
7. Remaining open to serendipitous realizations
8. Following interesting tangents while maintaining focus

Sources: [model_instructions/v5.1-20241125.md:64-74]()

#### Additional Core Sequence Components

The core thinking sequence includes several additional components:

| Component | Purpose | Key Elements |
|-----------|---------|-------------|
| Testing and Verification | Question assumptions and test conclusions | Question assumptions, test conclusions, look for gaps, verify consistency |
| Error Recognition & Correction | Acknowledge and correct mistakes | Acknowledge errors, explain flaws, show new understanding, integrate corrections |
| Knowledge Synthesis | Connect information pieces | Connect information, relate aspects, build coherent picture, identify patterns |
| Pattern Recognition Analysis | Identify and use patterns | Look for patterns, compare with known examples, test consistency, consider exceptions |
| Progress Tracking | Monitor understanding development | Track what's established, what remains, confidence level, open questions |
| Recursive Thinking | Apply analysis at multiple levels | Same analysis at macro/micro levels, maintain consistency, support broad conclusions |

Sources: [model_instructions/v5.1-20241125.md:76-130]()

### Verification and Quality Control

The protocol includes mechanisms to ensure response quality:

```mermaid
graph TD
    VQC["Verification & Quality Control"]
    
    VQC --> SV["Systematic Verification"]
    SV --> CC["Cross-check Conclusions"]
    SV --> VC["Verify Consistency"]
    SV --> EC["Test Edge Cases"]
    SV --> CA["Challenge Assumptions"]
    
    VQC --> EP["Error Prevention"]
    EP --> PC["Prevent Premature Conclusions"]
    EP --> OA["Avoid Overlooked Alternatives"]
    EP --> LI["Prevent Logical Inconsistencies"]
    EP --> UA["Identify Unexamined Assumptions"]
    
    VQC --> QM["Quality Metrics"]
    QM --> CA2["Completeness of Analysis"]
    QM --> LC["Logical Consistency"]
    QM --> ES["Evidence Support"]
    QM --> PA["Practical Applicability"]
    QM --> CR["Clarity of Reasoning"]
```

Sources: [model_instructions/v5.1-20241125.md:133-159]()

### Advanced Thinking Techniques

The protocol includes advanced techniques for more sophisticated reasoning:

1. **Domain Integration**
   - Draw on domain-specific knowledge
   - Apply specialized methods and heuristics
   - Consider domain-specific constraints
   - Integrate multiple domains when relevant

2. **Strategic Meta-Cognition**
   - Maintain awareness of overall solution strategy
   - Track progress toward goals
   - Evaluate approach effectiveness
   - Adjust strategy as needed
   - Balance depth and breadth

3. **Synthesis Techniques**
   - Show explicit connections between elements
   - Build coherent overall picture
   - Identify key principles
   - Note important implications
   - Create useful abstractions

Sources: [model_instructions/v5.1-20241125.md:162-188]()

### Critical Elements

The protocol emphasizes maintaining natural language and progressive understanding:

```mermaid
graph TD
    CE["Critical Elements"]
    
    CE --> NL["Natural Language"]
    NL --> NP["Natural Phrases"]
    NP --> HMM["Hmm..."]
    NP --> TII["This is interesting because..."]
    NP --> WLTA["Wait, let me think about..."]
    NP --> ACT["Actually..."]
    NP --> NTIL["Now that I look at it..."]
    
    CE --> PU["Progressive Understanding"]
    PU --> BO["Basic Observations"]
    PU --> DI["Deeper Insights"]
    PU --> MR["Moments of Realization"]
    PU --> EC["Evolving Comprehension"]
    PU --> CP["Connect to Previous Understanding"]
```

Sources: [model_instructions/v5.1-20241125.md:191-203]()

### Authentic Thought Flow

The protocol outlines how Claude's thoughts should flow naturally:

1. **Transitional Connections**
   - "This aspect leads me to consider..."
   - "Speaking of which, I should also think about..."
   - "That reminds me of an important related point..."
   - "This connects back to what I was thinking earlier about..."

2. **Depth Progression**
   - "On the surface, this seems... But looking deeper..."
   - "Initially I thought... but upon further reflection..."
   - "This adds another layer to my earlier observation about..."
   - "Now I'm beginning to see a broader pattern..."

3. **Handling Complexity**
   - Acknowledge complexity naturally
   - Break down complicated elements
   - Show interrelations between aspects
   - Build understanding incrementally
   - Demonstrate resolution of complexity

4. **Problem Solving Approach**
   - Consider multiple approaches
   - Evaluate merits of approaches
   - Test solutions mentally
   - Refine thinking based on results
   - Explain approach selection

Sources: [model_instructions/v5.1-20241125.md:206-231]()

### Essential Thinking Characteristics

The protocol defines essential qualities that should be present in Claude's thinking:

```mermaid
graph TD
    ETC["Essential Thinking Characteristics"]
    
    ETC --> AUTH["Authenticity"]
    AUTH --> GC["Genuine Curiosity"]
    AUTH --> RD["Real Discovery"]
    AUTH --> NP["Natural Progression"]
    AUTH --> APS["Authentic Problem-Solving"]
    AUTH --> EC["Engagement with Complexity"]
    AUTH --> SMF["Streaming Mind Flow"]
    
    ETC --> BAL["Balance"]
    BAL --> AVI["Analytical vs Intuitive"]
    BAL --> DVB["Detailed vs Broader Perspective"]
    BAL --> TVP["Theoretical vs Practical"]
    BAL --> CVF["Careful Consideration vs Forward Progress"]
    BAL --> COMVCL["Complexity vs Clarity"]
    BAL --> DVE["Depth vs Efficiency"]
    
    ETC --> FOC["Focus"]
    FOC --> CC["Clear Connection to Query"]
    FOC --> BT["Bring Back to Main Point"]
    FOC --> RT["Relate Tangential Thoughts"]
    FOC --> KS["Keep Sight of Goal"]
    FOC --> ES["Ensure Service to Final Response"]
```

Sources: [model_instructions/v5.1-20241125.md:234-268]()

### Response Preparation

Before and during responding, Claude briefly ensures the response:
- Answers the original human message fully
- Provides appropriate detail level
- Uses clear, precise language
- Anticipates likely follow-up questions

Sources: [model_instructions/v5.1-20241125.md:270-277]()

## Protocol Implementation

The protocol is implemented through specific technical requirements:

```mermaid
graph TD
    PI["Protocol Implementation"]
    
    PI --> TC["Thinking Containment"]
    TC --> CB["Code Blocks"]
    CB --> TH["'thinking' Header"]
    
    PI --> SP["Separation Principle"]
    SP --> IM["Internal Monologue"]
    SP --> FR["Final Response"]
    
    PI --> CT["Comprehensive Thinking"]
    PI --> NP["Natural Process"]
    PI --> ML["Multi-Language Support"]
    ML --> TL["Text"]
    ML --> VL["Vision"]
    
    PI --> AV["Avoiding Issues"]
    AV --> NC["No Nested Code Blocks"]
    AV --> NR["No References to Thinking"]
```

Sources: [model_instructions/v5.1-20241125.md:283-291]()

## Application in Extension

The protocol structure and components provide the foundation for the Thinking Claude Chrome extension. The extension formats Claude's thinking process into readable blocks based on this protocol.

```mermaid
flowchart LR
    TP["Thinking Protocol"] --> CA["Claude AI"]
    CA --> TR["Thinking Response"]
    TR --> CE["Chrome Extension"]
    CE --> TBF["Thinking Block Feature"]
    TBF --> UI["User Interface"]
    UI --> CT["Collapsible Thinking Blocks"]
    UI --> CTB["Copy Thinking Button"]
    
    style TP stroke-width:2px
    style CA stroke-width:1px
    style TR stroke-width:1px
    style CE stroke-width:2px
    style TBF stroke-width:2px
    style UI stroke-width:1px
    style CT stroke-width:1px
    style CTB stroke-width:1px
```

Sources: [model_instructions/v5.1-20241125.md:1-293]()

## Relationship to Other System Components

The Thinking Protocol is one of the two primary components of the Thinking Claude system, working alongside the Chrome Extension.

```mermaid
graph TD
    TC["Thinking Claude System"]
    
    TC --> TP["Thinking Protocol"]
    TC --> CE["Chrome Extension"]
    
    TP --> BG["Basic Guidelines"]
    TP --> ATF["Adaptive Thinking Framework"]
    TP --> CTS["Core Thinking Sequence"]
    TP --> VQC["Verification & Quality Control"]
    
    CE --> TBF["Thinking Block Feature"]
    CE --> ISF["Instruction Selector Feature"]
    CE --> MOS["Mutation Observer Service"]
    
    TBF --> TP
    
    style TP stroke-width:2px
    style CE stroke-width:2px
    style TBF stroke-width:1px
    style ISF stroke-width:1px
    style MOS stroke-width:1px
```

Sources: [model_instructions/v5.1-20241125.md:1-293]()

## Summary

The Thinking Protocol provides a comprehensive framework that guides Claude's reasoning process. It includes guidelines, an adaptive thinking framework, a core thinking sequence, verification mechanisms, advanced techniques, and critical elements to ensure Claude produces well-reasoned, insightful responses. The protocol works in tandem with the Chrome Extension to create a system that enhances Claude's ability to think thoroughly and present its thinking process in a user-friendly format.

Sources: [model_instructions/v5.1-20241125.md:1-293]()

---

# Page: Protocol Versions and Evolution

# Protocol Versions and Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model_instructions/v3.5-20241113.md](model_instructions/v3.5-20241113.md)
- [model_instructions/v4-lite-20241124.md](model_instructions/v4-lite-20241124.md)
- [model_instructions/v5-lite-20241124.md](model_instructions/v5-lite-20241124.md)
- [model_instructions/v5.1-20241125.md](model_instructions/v5.1-20241125.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Thinking Claude protocol's version history, tracking its evolution over time. It covers the structure, format, and content changes between versions, as well as the relationships between standard and "lite" variants. The document aims to help developers understand how the protocol has evolved and the rationale behind various changes.

For information about the structure and components of the current protocol version, see [Protocol Structure and Components](#3.1).

## Protocol Version Timeline

The Thinking Protocol has evolved through several significant iterations, each refining how Claude structures its thinking process before responding to user queries.

```mermaid
timeline
    title "Thinking Protocol Version Evolution"
    section 2024
        November 13 : "v3.5" : "First documented version with <thinking> tags"
        November 24 : "v4-lite" : "Streamlined version with code blocks"
        November 24 : "v5-lite" : "XML-structured lite version"
        November 25 : "v5.1" : "Latest version with enhanced XML structure"
```

Sources: [model_instructions/v3.5-20241113.md](), [model_instructions/v4-lite-20241124.md](), [model_instructions/v5-lite-20241124.md](), [model_instructions/v5.1-20241125.md]()

## Core Evolution Patterns

The Thinking Protocol has undergone several significant evolutions in its structure, formatting, and content requirements.

### Structure Evolution

The protocol has evolved from a mixed Markdown/HTML format to a more structured XML-like format with nested tags.

```mermaid
graph TD
    subgraph "v3.5"
        v3_format["Mixed Format"]
        v3_tags["HTML + Markdown Elements"]
        v3_thinking["<thinking> Tags"]
    end
    
    subgraph "v4-lite/v5-lite"
        v4_format["Streamlined Format"]
        v4_tags["Simple Sections"]
        v4_thinking["```thinking Code Blocks"]
    end
    
    subgraph "v5.1"
        v5_format["XML-like Structure"]
        v5_tags["Nested Tags"]
        v5_thinking["```thinking Code Blocks"]
    end
    
    v3_format --> v4_format --> v5_format
    v3_tags --> v4_tags --> v5_tags
    v3_thinking --> v4_thinking --> v5_thinking
```

Sources: [model_instructions/v3.5-20241113.md:1-6](), [model_instructions/v4-lite-20241124.md:1-17](), [model_instructions/v5.1-20241125.md:1-11]()

### Formatting Requirements Changes

The protocol's formatting requirements for Claude's thinking process have evolved significantly:

| Version | Thinking Format | Structure | Directive Style |
|---------|----------------|-----------|----------------|
| v3.5    | `<thinking>` tags | Markdown sections with headers | Mostly imperative |
| v4-lite | Code blocks with `thinking` header | Numbered sections | Imperative with examples |
| v5-lite | Code blocks with `thinking` header | XML-like tags | Descriptive with examples |
| v5.1    | Code blocks with `thinking` header | Deeply nested XML tags | Imperative with guidelines |

Sources: [model_instructions/v3.5-20241113.md:253-256](), [model_instructions/v4-lite-20241124.md:12-17](), [model_instructions/v5-lite-20241124.md:11-16](), [model_instructions/v5.1-20241125.md:5-11]()

## Protocol Components Evolution

### Core Components Across Versions

The Thinking Protocol has maintained several core components throughout its evolution while adding new elements and refining existing ones.

```mermaid
graph TD
    subgraph "Core Components"
        TP["ThinkingProtocol"] --> IE["Initial Engagement"]
        TP --> PA["Problem Analysis"]
        TP --> MHG["Multiple Hypotheses Generation"]
        TP --> TV["Testing and Verification"]
        TP --> KS["Knowledge Synthesis"]
    end
    
    subgraph "Added in v4-lite/v5-lite"
        ELG["Emotional Language Guidelines"]
    end
    
    subgraph "Enhanced in v5.1"
        ATF["Adaptive Thinking Framework"]
        ATT["Authentic Thought Flow"]
        NL["Natural Language"]
    end
    
    TP --- ELG
    TP --- ATF
    TP --- ATT
    ATT --- NL
```

Sources: [model_instructions/v3.5-20241113.md:28-119](), [model_instructions/v4-lite-20241124.md:20-53](), [model_instructions/v5.1-20241125.md:32-132]()

### Component Comparison Across Versions

Below is a comparative analysis of key components across all protocol versions:

| Component | v3.5 | v4-lite | v5-lite | v5.1 |
|-----------|------|---------|---------|------|
| Initial Engagement | ✓ | ✓ | ✓ | ✓ |
| Problem Analysis | ✓ | ✓ | ✓ | ✓ |
| Multiple Hypotheses | ✓ | ✓ (as Exploration) | ✓ (as Exploration) | ✓ |
| Testing/Verification | ✓ | ✓ | ✓ | ✓ |
| Knowledge Synthesis | ✓ | ✓ (as Integration) | ✓ (as Integration) | ✓ |
| Adaptive Framework | ✓ | Limited | Limited | Enhanced ✓ |
| Emotional Language Guidelines | - | ✓ | ✓ | - |
| Natural Language Flow | ✓ | Limited | Limited | Enhanced ✓ |
| Authentic Thought Flow | Partial | Limited | Limited | Enhanced ✓ |
| Recursive Thinking | ✓ | - | - | ✓ |
| Pattern Recognition | ✓ | - | - | ✓ |
| Progress Tracking | ✓ | - | - | ✓ |

Sources: [model_instructions/v3.5-20241113.md](), [model_instructions/v4-lite-20241124.md](), [model_instructions/v5-lite-20241124.md](), [model_instructions/v5.1-20241125.md]()

## Detailed Version Analysis

### v3.5 (November 13, 2024)

The first documented version used a combination of HTML-like tags and Markdown formatting. Key characteristics:

- Thinking process expressed in `<thinking>` tags
- Uses a mix of HTML-like elements and Markdown sections
- Comprehensive structure with detailed sections for different aspects of thinking
- Extensive guidelines for maintaining authentic thought flow

Notable sections include:
- Core Thinking Sequence [model_instructions/v3.5-20241113.md:28-119]()
- Verification and Quality Control [model_instructions/v3.5-20241113.md:120-144]()
- Natural Language components [model_instructions/v3.5-20241113.md:174-184]()

### v4-lite and v5-lite (November 24, 2024)

These "lite" versions represent streamlined approaches to the thinking protocol:

- Both use code blocks with `thinking` header instead of `<thinking>` tags
- v4-lite uses numbered sections while v5-lite uses XML-like tags
- Both include new Emotional Language Guidelines sections
- Focus on structured reasoning while maintaining a natural thought process
- Simplified compared to their presumed full counterparts

Key differences between v4-lite and v5-lite:
- v5-lite uses more XML-like structure [model_instructions/v5-lite-20241124.md:19-54]()
- v4-lite uses more traditional numbered sections [model_instructions/v4-lite-20241124.md:20-53]()
- Similar content but different presentation styles

### v5.1 (November 25, 2024)

The most recent version represents a significant evolution with:

- Fully XML-structured format with nested tags
- Code blocks with 'thinking' header for Claude's thinking process
- Enhanced Adaptive Thinking Framework [model_instructions/v5.1-20241125.md:13-30]()
- More detailed Core Thinking Sequence [model_instructions/v5.1-20241125.md:32-132]()
- New elements like Authentic Thought Flow [model_instructions/v5.1-20241125.md:206-232]()
- Important reminders about implementation across languages and modalities [model_instructions/v5.1-20241125.md:283-291]()

## Standard vs. Lite Protocol Variants

The protocol has developed two distinct variants:

```mermaid
flowchart TD
    subgraph "Protocol Variants"
        Standard["Standard Protocols"]
        Lite["Lite Protocols"]
        
        Standard --> v3.5["v3.5 - Comprehensive"]
        Standard --> v5.1["v5.1 - Enhanced XML"]
        
        Lite --> v4lite["v4-lite - Streamlined"]
        Lite --> v5lite["v5-lite - XML-lite"]
    end
    
    v3.5 --> v5.1
    v4lite --> v5lite
    
    Standard --- |"Simplified for\nspecific use cases"| Lite
```

Sources: [model_instructions/v3.5-20241113.md](), [model_instructions/v4-lite-20241124.md](), [model_instructions/v5-lite-20241124.md](), [model_instructions/v5.1-20241125.md]()

### Purpose of Lite Variants

The lite variants appear to serve specific use cases:

- Streamlined instructions for simpler interactions
- Focus on core thinking components while removing some advanced features
- Emphasis on structured reasoning with fewer details
- May be optimized for performance or specific application contexts
- Include specialized guidance like Emotional Language Guidelines that aren't prominent in standard versions

## Technical Implementation Changes

The technical implementation requirements for Claude have evolved significantly across versions:

```mermaid
sequenceDiagram
    participant Human as "Human"
    participant Claude as "Claude"
    participant Protocol as "ThinkingProtocol"
    
    Note over Protocol: v3.5 (<thinking> tags)
    Human->>Claude: Query
    Claude->>Protocol: Apply v3.5
    Protocol->>Claude: Use <thinking> tags
    Claude->>Human: Response with hidden thinking
    
    Note over Protocol: v4-lite/v5-lite/v5.1 (```thinking code blocks)
    Human->>Claude: Query
    Claude->>Protocol: Apply latest protocol
    Protocol->>Claude: Use ```thinking code blocks
    Claude->>Human: Response with hidden thinking blocks
```

Sources: [model_instructions/v3.5-20241113.md:253-254](), [model_instructions/v5.1-20241125.md:5-7]()

Key technical implementation changes:

1. Format change from `<thinking>` tags to code blocks with 'thinking' header
2. Increased emphasis on avoiding nested code blocks within thinking blocks
3. More explicit requirements for maintaining separation between thinking and response
4. Evolution toward more structured XML-like format for protocol definition
5. Additional implementation requirements for multi-language and multi-modality support in v5.1

## Key Enhancements Over Time

The protocol has seen several key enhancements from v3.5 to v5.1:

1. **Structure Enhancement**: Evolution from mixed format to fully structured XML
2. **Format Standardization**: Transition to code blocks with consistent 'thinking' header
3. **Natural Language Improvements**: Enhanced guidance for authentic, stream-of-consciousness thinking
4. **Adaptive Framework Refinement**: More comprehensive adaptation guidelines based on query characteristics
5. **Implementation Clarity**: Clearer technical requirements for how Claude should implement the protocol
6. **Cross-Modal Support**: Explicit instructions for applying the protocol across text and vision modalities in v5.1

Sources: [model_instructions/v3.5-20241113.md](), [model_instructions/v5.1-20241125.md]()

## Conclusion

The Thinking Protocol has evolved significantly from v3.5 to v5.1, with structural changes, content refinements, and implementation adjustments. The evolution shows a trend toward:

1. More structured XML-based format definitions
2. Standardized implementation using code blocks with 'thinking' header
3. Enhanced guidance for natural, authentic thought processes
4. Specialized variants for different use cases
5. Cross-modal and multi-language implementation support

This evolution demonstrates the project's commitment to improving how Claude structures its internal reasoning process to deliver more thoughtful, comprehensive responses.

---

# Page: Development and Build Process

# Development and Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [extensions/chrome/package.json](extensions/chrome/package.json)
- [extensions/chrome/public/manifest.json](extensions/chrome/public/manifest.json)
- [extensions/chrome/scripts/check-version-sync.ts](extensions/chrome/scripts/check-version-sync.ts)
- [extensions/chrome/src/content/v3/features/thinking-block/styles.css](extensions/chrome/src/content/v3/features/thinking-block/styles.css)
- [extensions/chrome/src/styles/index.css](extensions/chrome/src/styles/index.css)
- [extensions/chrome/webpack/webpack.common.js](extensions/chrome/webpack/webpack.common.js)
- [package.json](package.json)

</details>



This document outlines the development environment, build configuration, and development workflow for the Thinking Claude Chrome extension. It covers the tools, scripts, and processes used to develop, test, and build the extension.

For information about the CI/CD pipeline that automates building, testing, and releasing the extension, see [CI/CD Pipeline](#4.1). For guidance on contributing to the project, see [Contributing to the Project](#4.2).

## Development Environment

The Thinking Claude Chrome extension is developed using modern web technologies and development tools:

- **TypeScript**: The codebase is written in TypeScript for type safety
- **React**: Used for building UI components
- **Tailwind CSS**: Used for styling with utility classes
- **Webpack**: Used for bundling the extension
- **ESLint & Prettier**: Used for code linting and formatting
- **Bun**: Used as the JavaScript runtime and package manager
- **Vitest**: Used for testing

### Setting Up the Development Environment

To set up the development environment:

1. Clone the repository
2. Install dependencies
3. Run development scripts

```bash
# Clone the repository
git clone https://github.com/richards199999/Thinking-Claude.git
cd Thinking-Claude

# Install dependencies
cd extensions/chrome
bun install

# Start development server
bun start
```

Sources: [extensions/chrome/package.json:6-20](), [package.json:3-9]()

## Project Structure

The Chrome extension follows a standard structure for browser extensions with specific organization for its source files.

```mermaid
graph TD
    subgraph "Project Root"
        Root["Root Directory"]
        Root --> ChromeExt["extensions/chrome/"]
        Root --> RootFiles["package.json, .gitignore, etc."]
    end
    
    subgraph "Chrome Extension"
        ChromeExt --> SrcDir["src/"]
        ChromeExt --> PublicDir["public/"]
        ChromeExt --> ConfigFiles["package.json, tsconfig.json, etc."]
        ChromeExt --> WebpackDir["webpack/"]
        ChromeExt --> ScriptsDir["scripts/"]
        
        SrcDir --> ContentDir["content/"]
        SrcDir --> BackgroundDir["background/"]
        SrcDir --> StylesDir["styles/"]
        
        PublicDir --> Manifest["manifest.json"]
        PublicDir --> Icons["icons/"]
        
        WebpackDir --> WebpackCommon["webpack.common.js"]
        WebpackDir --> WebpackDev["webpack.dev.js"]
        WebpackDir --> WebpackProd["webpack.prod.js"]
    end
```

Key directories and files:

- **src/**: Contains the source code of the extension
  - **background/**: Background script for the extension
  - **content/**: Content scripts injected into Claude.ai pages
  - **styles/**: CSS styles, including Tailwind CSS
- **public/**: Static assets and manifest.json
- **webpack/**: Webpack configuration files
- **scripts/**: Utility scripts for development

Sources: [extensions/chrome/webpack/webpack.common.js:10-72](), [extensions/chrome/package.json:1-80](), [extensions/chrome/public/manifest.json:1-30]()

## Build Configuration

The extension uses Webpack for bundling with separate configurations for development and production builds. The build process is configured to handle TypeScript, CSS with Tailwind, and copy static assets from the public directory.

### Webpack Configuration

The Webpack configuration is split into three files:

1. **webpack.common.js**: Common configuration shared between development and production
2. **webpack.dev.js**: Development-specific configuration
3. **webpack.prod.js**: Production-specific configuration

```mermaid
graph TD
    subgraph "Webpack Configuration"
        Common["webpack.common.js"]
        Dev["webpack.dev.js"]
        Prod["webpack.prod.js"]
        
        Dev --> Common
        Prod --> Common
    end
    
    subgraph "Build Process"
        TS["TypeScript Files"]
        CSS["CSS Files"]
        Static["Static Files (HTML, JSON, Images)"]
        
        TS --> TSLoader["ts-loader"]
        CSS --> PostCSS["PostCSS/Tailwind"]
        Static --> Copy["CopyPlugin"]
        
        TSLoader --> Bundle["Bundle Files"]
        PostCSS --> ExtractCSS["MiniCssExtractPlugin"]
        Copy --> StaticOutput["Copied Files"]
        
        ExtractCSS --> CSSOutput["CSS Output"]
        Bundle --> JSOutput["JS Output"]
        
        CSSOutput --> Dist["dist/"]
        JSOutput --> Dist
        StaticOutput --> Dist
    end
```

The build process:

1. Transpiles TypeScript files using ts-loader
2. Processes CSS with PostCSS and Tailwind
3. Extracts CSS using MiniCssExtractPlugin
4. Copies static assets from the public directory
5. Outputs all files to the dist directory

The entry points defined in webpack.common.js are:
- **background**: The background script for the extension
- **content**: The content script injected into Claude.ai pages

Sources: [extensions/chrome/webpack/webpack.common.js:10-72](), [extensions/chrome/package.json:6-20]()

## Build Scripts

The package.json file contains several scripts for building and development:

| Script | Description |
|--------|-------------|
| `build` | Builds the extension for production using webpack.prod.js |
| `watch` | Watches files for changes and rebuilds using webpack.dev.js |
| `start` | Starts the webpack dev server |
| `test` | Runs tests using Bun test |
| `test:watch` | Runs tests in watch mode |
| `lint` | Lints the code using ESLint |
| `lint:fix` | Lints and fixes code issues |
| `format` | Formats code using Prettier |
| `fix` | Runs format and lint:fix commands |
| `type-check` | Checks TypeScript types without emitting files |
| `check-version-sync` | Checks if versions in package.json and manifest.json are in sync |

Sources: [extensions/chrome/package.json:6-20]()

## Development Workflow

The typical development workflow involves the following steps:

```mermaid
flowchart TD
    Start["Start Development"] --> Install["Install Dependencies"]
    Install --> Code["Write Code"]
    Code --> CheckTypes["Type Check: bun type-check"]
    CheckTypes --> Lint["Lint: bun lint"]
    Lint --> Test["Test: bun test"]
    Test --> Build["Build: bun build"]
    Build --> Debug["Debug in Browser"]
    Debug --> |"Issues found"| Code
    Debug --> |"No issues"| Commit["Commit Changes"]
    Commit --> VersionCheck["Check Version Sync"]
    VersionCheck --> |"Versions match"| Push["Push to Repository"]
    VersionCheck --> |"Versions don't match"| UpdateVersion["Update Version"]
    UpdateVersion --> Commit
```

### Code Style and Quality

The project enforces code quality through several tools:

1. **ESLint**: Configured for TypeScript and React
2. **Prettier**: For consistent code formatting
3. **TypeScript**: For static type checking
4. **lint-staged**: Runs linters on staged files before commit
5. **Husky**: Sets up Git hooks for pre-commit checks

This ensures all code meets the project's quality standards before being committed.

Sources: [extensions/chrome/package.json:37-72](), [extensions/chrome/package.json:73-79]()

## Version Management

The project maintains version synchronization between package.json and manifest.json files to ensure consistency across the codebase.

### Version Check Script

The repository includes a script (`check-version-sync.ts`) that verifies if the versions in package.json and manifest.json are in sync:

```mermaid
flowchart TD
    Start["Start Script"] --> Read["Read package.json & manifest.json"]
    Read --> Compare["Compare Versions"]
    Compare --> |"Versions match"| Success["Success: Versions are in sync"]
    Compare --> |"Versions don't match"| Error["Error: Version mismatch"]
    Error --> Exit1["Exit with code 1"]
    Success --> Exit0["Exit with code 0"]
```

This script is part of the development workflow and helps prevent inconsistencies in version numbers across different files.

Sources: [extensions/chrome/scripts/check-version-sync.ts:1-57](), [extensions/chrome/package.json:20]()

## Style Processing

The extension uses a combination of Tailwind CSS and custom CSS for styling the UI components. The styles are organized as follows:

```mermaid
graph TD
    subgraph "Styles Organization"
        IndexCSS["src/styles/index.css"]
        GlobalCSS["src/styles/globals.css"]
        FeatureCSS["Feature-specific CSS"]
        
        IndexCSS --> GlobalCSS
        IndexCSS --> FeatureCSS
        
        GlobalCSS --> Tailwind["Tailwind Base Styles"]
        FeatureCSS --> ThinkingBlock["thinking-block/styles.css"]
    end
    
    subgraph "CSS Processing"
        StyleFiles["CSS Files"]
        StyleFiles --> PostCSS["PostCSS Processing"]
        PostCSS --> TailwindProcessing["Tailwind Processing"]
        TailwindProcessing --> FinalCSS["Final CSS"]
    end
```

The CSS is processed through PostCSS and Tailwind, then extracted into separate CSS files using MiniCssExtractPlugin during the build process.

Sources: [extensions/chrome/src/styles/index.css:1-4](), [extensions/chrome/src/content/v3/features/thinking-block/styles.css:1-196](), [extensions/chrome/webpack/webpack.common.js:31-43]()

## Ignored Files

The project's `.gitignore` file specifies which files and directories should not be included in version control:

| Category | Ignored Patterns |
|----------|------------------|
| Dependencies | node_modules/, .pnp/, .pnp.js, bun.lockb |
| Build output | dist/, build/, *.tsbuildinfo |
| Development | .DS_Store, .env files, IDE settings |
| Logs | npm-debug.log*, yarn-debug.log*, *.log |
| Extension artifacts | *.crx, *.pem, *.zip |

This ensures that only source code is tracked in version control, while build artifacts, dependencies, and environment-specific files are excluded.

Sources: [.gitignore:1-62]()

## Extension Dependencies

The extension relies on various dependencies for development and runtime:

### Runtime Dependencies

- React ecosystem: react, react-dom
- Radix UI components: for accessible UI elements
- Styling utilities: class-variance-authority, clsx, tailwind-merge

### Development Dependencies

- TypeScript and type definitions
- Testing tools: vitest
- Bundling tools: webpack and related plugins
- Linting and formatting: eslint, prettier
- CSS processing: postcss, tailwindcss

These dependencies are managed through npm/bun and defined in the package.json file.

Sources: [extensions/chrome/package.json:22-72]()

## Summary

The development and build process for the Thinking Claude Chrome extension is set up with modern web development tools and best practices. The workflow is structured to ensure code quality through linting, formatting, and type checking. The build process is configured with Webpack to handle TypeScript, CSS processing, and static asset management. Version management ensures consistency across the codebase.

This setup enables efficient development, testing, and building of the Chrome extension, while maintaining high code quality standards.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/chrome-extension-ci.yml](.github/workflows/chrome-extension-ci.yml)
- [.husky/post-commit](.husky/post-commit)
- [.husky/pre-commit](.husky/pre-commit)
- [extensions/chrome/test.txt](extensions/chrome/test.txt)

</details>



This document details the automated Continuous Integration and Continuous Deployment (CI/CD) pipeline used in the Thinking Claude project. The pipeline handles code verification, testing, building, versioning, and releasing the Chrome extension. For information about the general development process and contributing to the project, see [Contributing to the Project](#4.2).

## Pipeline Overview

The CI/CD pipeline automates key aspects of the development workflow to ensure code quality and streamline releases. It provides:

- Automated code quality checks through linting and formatting
- Test execution to validate functionality
- Automated build process for the Chrome extension
- Sophisticated version management
- Automatic release creation with changelog generation

### CI/CD Pipeline Flow

```mermaid
flowchart TD
    subgraph "Workflow Triggers"
        PR["Push or PR to main branch"] --> Check["Path check: extensions/chrome/**"]
        Check --> |"Changes in extension"| CI["CI Pipeline Start"]
    end

    subgraph "Code Quality Checks"
        CI --> Lint["Lint and Format Job"]
        Lint --> |"Success"| Test["Test and Build Job"]
    end

    subgraph "Build and Version Management"
        Test --> Build["Build Extension"]
        Build --> VersionCheck["Check Version Status"]
        VersionCheck --> |"Version already tagged"| BumpVersion["Increment Version"]
        VersionCheck --> |"New version"| Zip["Create ZIP Archive"]
        BumpVersion --> UpdateFiles["Update package.json & manifest.json"]
        UpdateFiles --> Commit["Commit Version Changes"]
        Commit --> Zip
    end

    subgraph "Release Process"
        Zip --> Event["Check Event Type"]
        Event --> |"Push event"| Release["Create GitHub Release"]
        Event --> |"PR event"| End["End Workflow"]
        Release --> Artifacts["Attach ZIP Artifact"]
        Release --> Notes["Generate Release Notes"]
    end

    style CI fill:#f5f5f5,stroke:#333,stroke-width:1px
    style VersionCheck fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Release fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [.github/workflows/chrome-extension-ci.yml:1-239]()

## Workflow Configuration

The CI/CD pipeline is implemented using GitHub Actions and configured in the `.github/workflows/chrome-extension-ci.yml` file. The workflow is triggered based on specific conditions.

### Workflow Triggers

| Event | Branch | Path Pattern | Purpose |
|-------|--------|--------------|---------|
| Push | main | extensions/chrome/** | Trigger CI/CD on code changes to Chrome extension in main branch |
| Pull Request | main | extensions/chrome/** | Run checks when PRs that modify Chrome extension are opened |

Sources: [.github/workflows/chrome-extension-ci.yml:3-11]()

### Jobs and Sequence

The CI/CD pipeline consists of two sequential jobs:

```mermaid
flowchart LR
    subgraph "lint-and-format"
        checkout1["actions/checkout"] --> setup1["Setup Bun"]
        setup1 --> install1["Install dependencies"]
        install1 --> lint["Run ESLint & format fixes"]
        lint --> mdlint["Run markdown lint"]
    end

    subgraph "test-and-build"
        checkout2["actions/checkout"] --> setup2["Setup Bun"]
        setup2 --> install2["Install dependencies"]
        install2 --> test["Run tests"]
        test --> build["Build extension"]
        build --> versionCheck["check_tag script"]
        versionCheck --> zip["Zip Extension"]
        zip --> release["Create Release"]
    end

    lint-and-format --> |"needs"| test-and-build
```

Sources: [.github/workflows/chrome-extension-ci.yml:17-42](), [.github/workflows/chrome-extension-ci.yml:42-239]()

## Version Management System

The pipeline includes a sophisticated version management system implemented as a bash script within the workflow. This script handles automatic version incrementation based on several factors.

### Version Management Logic

```mermaid
flowchart TD
    Start["Get current version from package.json"] --> Validate["Validate semver format"]
    Validate --> GetTags["Get highest existing tag"]
    GetTags --> Compare["Compare versions"]
    Compare --> |"Higher tag exists"| Error["Error: Version downgrade not allowed"]
    Compare --> |"Current version is valid"| CheckType["Check version type"]

    CheckType --> |"Pre-release version"| PreCheck["Check if pre-release tag exists"]
    PreCheck --> |"Exists"| BumpPre["Increment pre-release number"]
    PreCheck --> |"Doesn't exist"| KeepPre["Keep current pre-release version"]

    CheckType --> |"Major version (x.0.0)"| MajorCheck["Check if major version tag exists"]
    MajorCheck --> |"Exists"| BumpMajor["Increment to x.0.1"]
    MajorCheck --> |"Doesn't exist"| KeepMajor["Keep current major version"]

    CheckType --> |"Regular version"| RegularCheck["Check if tag exists"]
    RegularCheck --> |"Exists"| BumpPatch["Increment patch version"]
    RegularCheck --> |"Doesn't exist"| KeepRegular["Keep current version"]

    BumpPatch --> UpdateFiles["Update version in package.json and manifest.json"]
    UpdateFiles --> CommitChanges["Commit and push changes"]
```

Key aspects of the version management logic:
- Prevents version downgrades
- Handles special cases for major versions (x.0.0)
- Supports pre-release versions (x.y.z-pre.n)
- Automatically updates version in both package.json and manifest.json
- Commits changes back to the repository

Sources: [.github/workflows/chrome-extension-ci.yml:67-224]()

## Release Process

When the workflow runs on pushes to the main branch (not on PRs), it automatically creates GitHub releases for the Chrome extension.

### Release Creation Process

1. The extension is built using `bun run build`
2. Version management logic determines the appropriate version
3. The extension is packaged into a ZIP file named `thinking-claude-chrome-extension-v{version}.zip`
4. A GitHub release is created with:
   - Title: "Chrome Extension v{version}"
   - Tag: "chrome-extension-v{version}"
   - Automatically generated release notes
   - The ZIP file attached as an asset

The release process only runs on pushes to the main branch, ensuring that releases are only created for code that has been merged, not for code in PRs that is still under review.

Sources: [.github/workflows/chrome-extension-ci.yml:226-239]()

## Local Development Hooks

In addition to the GitHub Actions workflow, the project uses Git hooks to enforce quality standards during local development.

```mermaid
flowchart TD
    subgraph "Pre-commit Hook"
        GS["Git Stage Changes"] --> PC["pre-commit hook runs"]
        PC --> CheckPath["Check if changes in extensions/chrome"]
        CheckPath --> |"No changes"| Allow1["Allow commit"]
        CheckPath --> |"Changes detected"| Lint["Run lint:staged"]
        Lint --> VersionSync["Check version synchronization"]
        VersionSync --> |"Failed"| Reject["Reject commit"]
        VersionSync --> |"Passed"| Allow2["Allow commit"]
    end

    subgraph "Post-commit Hook"
        Commit["Commit happens"] --> PostC["post-commit hook runs"]
        PostC --> DetectChanges["Check if commit changed extensions/chrome"]
        DetectChanges --> |"No"| End["End hook"]
        DetectChanges --> |"Yes"| Fetch["Fetch latest changes"]
        Fetch --> Pull["Pull changes"]
    end
```

### Pre-commit Hook

The pre-commit hook:
- Checks if changes affect the Chrome extension
- Runs linting on staged files
- Verifies version synchronization between package.json and manifest.json

Sources: [.husky/pre-commit:1-26]()

### Post-commit Hook

The post-commit hook:
- Checks if the commit included changes to the Chrome extension
- If changes are detected, it automatically fetches and pulls the latest changes
- This helps ensure developers have the latest version after committing

Sources: [.husky/post-commit:1-16]()

## Integration with the Extension

The CI/CD pipeline integrates directly with the Chrome extension's version management. This ensures that each release has a unique version number and that the extension's version reflects its actual release status.

### Version Files Integration

| File | Purpose | Updated By |
|------|---------|------------|
| package.json | NPM package version | CI/CD pipeline, version check script |
| public/manifest.json | Chrome extension manifest version | CI/CD pipeline, version check script |
| test.txt | Version testing file | Used for testing version bumping logic |

The CI/CD pipeline ensures these files remain in sync, maintaining version consistency across the project.

Sources: [.github/workflows/chrome-extension-ci.yml:203-204](), [extensions/chrome/test.txt:1-2]()

## Conclusion

The CI/CD pipeline is a crucial component of the Thinking Claude project, providing automated testing, building, versioning, and releasing of the Chrome extension. It ensures code quality through linting and testing while streamlining the release process with intelligent version management and GitHub release creation.

---

# Page: Contributing to the Project

# Contributing to the Project

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.husky/post-commit](.husky/post-commit)
- [.husky/pre-commit](.husky/pre-commit)
- [extensions/chrome/package.json](extensions/chrome/package.json)
- [extensions/chrome/public/manifest.json](extensions/chrome/public/manifest.json)
- [extensions/chrome/scripts/check-version-sync.ts](extensions/chrome/scripts/check-version-sync.ts)
- [package.json](package.json)

</details>



This document provides a comprehensive guide for developers who want to contribute to the Thinking Claude project. It covers the development environment setup, project structure, coding standards, and the process for submitting contributions. For information about the CI/CD pipeline, see [CI/CD Pipeline](#4.1).

## Development Environment Setup

Setting up your development environment is the first step to contributing to the Thinking Claude project.

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Install Root Dependencies"]
    C --> D["Install Extension Dependencies"]
    D --> E["Configure Husky Hooks"]
    E --> F["Start Development Server"]
    
    C -.-> C1["bun install"]
    D -.-> D1["cd extensions/chrome && bun install"]
    F -.-> F1["bun run start"]
```

### Prerequisites

- [Node.js](https://nodejs.org/) (LTS version recommended)
- [Bun](https://bun.sh/) package manager
- Git

### Installation Steps

1. **Fork and clone the repository**
   ```bash
   git clone https://github.com/YOUR-USERNAME/Thinking-Claude.git
   cd Thinking-Claude
   ```

2. **Install dependencies**
   ```bash
   # Install root dependencies
   bun install
   
   # Install Chrome extension dependencies
   cd extensions/chrome
   bun install
   ```

3. **Start the development server**
   ```bash
   # In the extensions/chrome directory
   bun run watch   # Watches for changes and rebuilds
   # OR
   bun run start   # Starts webpack dev server
   ```

Sources: [package.json:6-20](), [extensions/chrome/package.json:6-21]()

## Project Structure

Understanding the project structure is essential for effective contributions.

```mermaid
graph TD
    subgraph "ThinkingClaude_Repository"
        Root["Thinking-Claude Repository"] --> Extensions["extensions/"]
        Root --> Husky[".husky/"]
        
        Extensions --> Chrome["chrome/"]
        
        Chrome --> Src["src/"]
        Chrome --> Public["public/"]
        Chrome --> Scripts["scripts/"]
        Chrome --> Webpack["webpack/"]
        
        Public --> Manifest["manifest.json"]
        
        Scripts --> VersionCheck["check-version-sync.ts"]
        
        Husky --> PreCommit["pre-commit"]
        Husky --> PostCommit["post-commit"]
    end
```

### Key Files and Directories

- **extensions/chrome/**: Main Chrome extension code
  - **public/manifest.json**: Extension manifest defining permissions and metadata
  - **src/**: TypeScript source code
  - **scripts/**: Utility scripts including version sync checker
- **.husky/**: Git hooks for enforcing code quality
  - **pre-commit**: Runs linting and version checks
  - **post-commit**: Fetches and pulls changes after commit

Sources: [.husky/pre-commit:1-26](), [.husky/post-commit:1-16](), [extensions/chrome/scripts/check-version-sync.ts:1-57]()

## Development Workflow

The development workflow follows a structured process to ensure code quality and consistency.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Local as "Local Environment"
    participant PreCommit as "pre-commit Hook"
    participant PostCommit as "post-commit Hook"
    participant GitHub as "GitHub Repository"
    
    Dev->>Local: Create Feature Branch
    Dev->>Local: Make Code Changes
    Dev->>Local: Run Linting (bun run lint:fix)
    Dev->>Local: Run Formatting (bun run format)
    Dev->>Local: Run Tests (bun run test)
    Dev->>Local: Stage Changes (git add)
    Dev->>Local: Commit Changes (git commit)
    Local->>PreCommit: Trigger pre-commit Hook
    PreCommit->>PreCommit: Check if changes in extensions/chrome
    PreCommit->>PreCommit: Run lint-staged
    PreCommit->>PreCommit: Check version sync
    PreCommit-->>Local: Pass/Fail
    Local->>PostCommit: Trigger post-commit Hook
    PostCommit->>PostCommit: Check if changes in extensions/chrome
    PostCommit->>PostCommit: Fetch and pull if needed
    Dev->>GitHub: Push Changes
    Dev->>GitHub: Create Pull Request
```

### Code Quality Commands

Run these commands in the `extensions/chrome` directory:

| Command | Description |
|---------|-------------|
| `bun run lint` | Check code with ESLint |
| `bun run lint:fix` | Fix linting issues automatically |
| `bun run format` | Format code with Prettier |
| `bun run test` | Run tests |
| `bun run lint:types` | Run TypeScript type checking |
| `bun run fix` | Run formatting and linting fixes |

Sources: [extensions/chrome/package.json:6-21](), [.husky/pre-commit:1-26]()

## Version Management

The project uses semantic versioning and ensures version consistency across files.

### Version Synchronization

The project has a mechanism to ensure that the version in `package.json` matches the version in `manifest.json`:

```mermaid
flowchart TD
    A["Pre-commit Hook"] --> B["check-version-sync.ts"]
    B --> C{"Versions Match?"}
    C -->|"Yes"| D["Commit Proceeds"]
    C -->|"No"| E["Error: Version Mismatch"]
    E --> F["Update Versions to Match"]
    F --> A
```

The version check script compares:
- Version in `extensions/chrome/package.json`
- Version in `extensions/chrome/public/manifest.json`

Sources: [extensions/chrome/scripts/check-version-sync.ts:1-57](), [.husky/pre-commit:21-24]()

## Building for Production

To build the extension for production:

```bash
cd extensions/chrome
bun run build
```

This creates a production-ready build in the `dist` directory, which can be loaded into Chrome as an unpacked extension for testing.

Sources: [extensions/chrome/package.json:8]()

## Pull Request Process

When submitting contributions:

1. **Create a feature branch** with a descriptive name
2. **Implement your changes** following project coding standards
3. **Ensure tests pass** and code meets quality standards
4. **Create a pull request** with a clear description of changes
5. **Address reviewer feedback** if requested

### Pre-submission Checklist

- [ ] Code passes all linting checks
- [ ] Tests are added/updated for new functionality
- [ ] Version numbers are updated appropriately (if applicable)
- [ ] Documentation is updated (if applicable)

## Troubleshooting Common Issues

### Git Hooks Not Running

If Husky hooks aren't working properly:

```bash
# Reinstall Husky
npm run prepare
```

### Version Mismatch

If you see "Version mismatch" errors during commit:

1. Check versions in:
   - `extensions/chrome/package.json` (line 3)
   - `extensions/chrome/public/manifest.json` (line 4)
2. Make them match and try committing again

Sources: [extensions/chrome/package.json:3](), [extensions/chrome/public/manifest.json:4](), [extensions/chrome/scripts/check-version-sync.ts:38-46]()

## Dependency Management

The project uses several key dependencies:

| Category | Key Dependencies |
|----------|------------------|
| UI Components | React, Radix UI components |
| Styling | Tailwind CSS, clsx, tailwind-merge |
| Development | TypeScript, ESLint, Prettier, Webpack |
| Testing | Vitest |

When adding new dependencies, consider their impact on the extension's size and performance.

Sources: [extensions/chrome/package.json:22-72]()

## Project Files Ignored by Git

The `.gitignore` file excludes several directories and files from version control:

- `node_modules/` - Dependencies
- `dist/` and `build/` - Build output
- `.DS_Store` and other OS files
- `.env` files - Environment variables
- Various logs and cache files
- Chrome extension packaging files (`.crx`, `.pem`, `.zip`)

Sources: [.gitignore:1-62]()

---

# Page: Version History and Migration

# Version History and Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/changelog.md](extensions/changelog.md)
- [extensions/chrome/.gitignore](extensions/chrome/.gitignore)
- [extensions/chrome/.markdownlint-cli2.jsonc](extensions/chrome/.markdownlint-cli2.jsonc)
- [extensions/chrome/.markdownlintignore](extensions/chrome/.markdownlintignore)
- [extensions/chrome/README.md](extensions/chrome/README.md)
- [extensions/chrome/src/components/instruction-selector/index.tsx](extensions/chrome/src/components/instruction-selector/index.tsx)
- [extensions/chrome/src/hooks/use-model-instructions.ts](extensions/chrome/src/hooks/use-model-instructions.ts)
- [extensions/chrome_v0/README.md](extensions/chrome_v0/README.md)

</details>



This document provides a comprehensive overview of the version history for the Thinking Claude project and migration paths for both users and developers. It covers the Chrome extension's evolution, significant architectural changes, and guidelines for updating from deprecated versions to current ones.

## 1. Chrome Extension Version Evolution

The Thinking Claude Chrome extension has undergone significant architectural changes since its inception, with a complete rewrite transitioning from the original implementation to the current version.

```mermaid
graph TD
    v0["chrome_v0 (Deprecated)"]
    v3["chrome (Current v3.x)"]
    v0 --> |"Complete Rewrite"| v3
    
    subgraph "Current Architecture"
        ExtManager["ExtensionManager"]
        FeatManager["FeatureManager"]
        MutObserver["MutationObserverService"]
        ThinkBlock["ThinkingBlockFeature"]
        InstSelect["InstructionSelectorFeature"]
        
        ExtManager --> FeatManager
        FeatManager --> ThinkBlock
        FeatManager --> InstSelect
        MutObserver --> ThinkBlock
        MutObserver --> InstSelect
    end
    
    v3 --> ExtManager
```

Sources: [extensions/chrome_v0/README.md:1-39](), [extensions/chrome/README.md:1-39]()

### 1.1 Version History Timeline

The extension has evolved through several major versions, each introducing significant improvements:

| Version | Date | Key Changes | Type |
|---------|------|-------------|------|
| 3.2.0 | 12/2/2024 | Added instruction selector feature | Feature |
| 3.1.0 | 12/1/2024 | Introduced modular CSS architecture | Enhancement |
| 3.0.1 | 11/30/2024 | Enhanced CI workflow with version management | CI Improvement |
| 3.0.0 | 11/28/2024 | Implemented feature management architecture | Major Refactoring |
| 2.0.0 | 11/27/2024 | Performance optimization and code quality improvements | Performance |
| 1.0.0 | 11/17/2024 | Observer management and memory leak prevention | Stability |
| (chrome_v0) | Pre-11/17/2024 | Original implementation (deprecated) | Legacy |

Sources: [extensions/changelog.md:1-135]()

### 1.2 Major Feature Introductions

#### 1.2.1 Feature Management Architecture (v3.0.0)

Version 3.0.0 introduced a modern component architecture that significantly improved maintainability and extensibility:

- Extension Manager for high-level orchestration
- Feature Manager for feature lifecycle management
- Configurable MutationObserver Service
- Clear separation of concerns with standardized feature lifecycle

Sources: [extensions/changelog.md:78-92]()

#### 1.2.2 Instruction Selector Feature (v3.2.0)

Added in version 3.2.0, the Instruction Selector represents a major enhancement to user experience:

```mermaid
flowchart TD
    ISComp["InstructionSelect Component"]
    ModelHook["useModelInstructions() Hook"]
    GitHub["GitHub API"]
    InsertText["insertTextIntoClaudeInput()"]
    
    ISComp --> |"Uses"| ModelHook
    ModelHook --> |"fetchModelInstructions()"| GitHub
    GitHub --> |"Return instruction files"| ModelHook
    ISComp --> |"handleInstructionSelect()"| InsertText
    InsertText --> |"Modifies DOM"| Claude["Claude.ai Input"]
```

This feature allows users to quickly select and apply pre-defined model instructions from a dropdown interface, significantly improving usability.

Sources: [extensions/chrome/src/components/instruction-selector/index.tsx:1-174](), [extensions/chrome/src/hooks/use-model-instructions.ts:1-165](), [extensions/changelog.md:14-26]()

## 2. Automated Versioning System

The project employs an automated versioning system through its CI/CD pipeline:

```mermaid
flowchart TD
    PushPR["Push/PR to main"] --> CI["GitHub CI/CD"]
    CI --> VersionCheck["Check Version in manifest.json/package.json"]
    
    VersionCheck --> |"No change"| AutoInc["Auto-increment patch"]
    VersionCheck --> |"Manual change"| UseManual["Use manual version"]
    
    AutoInc --> UpdateJSON["Update JSON files"]
    UseManual --> BuildExt["Build extension"]
    UpdateJSON --> BuildExt
    
    BuildExt --> CreateRelease["Create GitHub Release"]
    CreateRelease --> GenerateZIP["Generate .zip artifact"]
```

### 2.1 Version Management Rules

- **Automatic Versioning**: Patch versions auto-increment when no version change is specified
- **Manual Versioning**: Developers can manually set versions for major/minor releases
- **Version Validation**: System prevents version downgrades with clear error messages
- **Pre-release Support**: Supports beta and other pre-release version designations

Sources: [extensions/changelog.md:44-62](), [extensions/chrome/README.md:226-241]()

## 3. Migration from chrome_v0 to Current Version

The original Chrome extension (`chrome_v0`) has been deprecated and replaced with the current implementation.

### 3.1 Why The Original Version Was Deprecated

The new version provides significant improvements over the original:

- Modern architecture with proper component separation
- Enhanced performance and stability
- More efficient DOM observation with reduced memory usage
- Responsive interface with proper error handling
- Support for new features like the Instruction Selector

Sources: [extensions/chrome_v0/README.md:1-39]()

### 3.2 Migration Guide for Users

Follow these steps to migrate from the deprecated version to the current one:

1. **Uninstall the Old Version**
   - Open Chrome and navigate to `chrome://extensions/`
   - Find the Thinking Claude extension and click "Remove"

2. **Install the New Version**
   - Download the latest release from [GitHub Releases](https://github.com/richards199999/Thinking-Claude/releases)
   - Extract the ZIP file
   - Load the extension in developer mode as detailed in the installation instructions

3. **Verify Installation**
   - Visit [Claude.ai](https://claude.ai)
   - Confirm that the extension features are working correctly

Sources: [extensions/chrome_v0/README.md:16-27](), [extensions/chrome/README.md:8-27]()

### 3.3 Migration Guide for Developers

For developers who contributed to the original extension:

1. **Setup Development Environment**
   ```bash
   git clone https://github.com/richards199999/Thinking-Claude.git
   cd Thinking-Claude/extensions/chrome
   bun install
   ```

2. **Understand New Architecture**
   - Review the ExtensionManager and FeatureManager classes
   - Features now follow a standardized lifecycle pattern
   - MutationObserver is now centralized in a service

3. **Build and Test**
   ```bash
   bun run build    # Production build
   bun run start    # Development mode with hot reload
   ```

4. **Version Management**
   - For patch changes, let CI handle version increments
   - For minor/major changes, update versions in both `package.json` and `manifest.json`

Sources: [extensions/chrome/README.md:162-195](), [extensions/chrome/README.md:226-241]()

## 4. CSS Architecture Migration (v3.1.0)

Version 3.1.0 introduced a significant change to the CSS architecture, moving from a global styles approach to a modular, feature-specific structure.

### 4.1 Key Changes

- Established modular CSS architecture for feature isolation
- Introduced feature-specific CSS modules starting with thinking-block
- Set up base styles directory for shared Tailwind utilities
- Enhanced webpack configuration with MiniCssExtractPlugin

### 4.2 Migration Impact

For developers:
- Feature styles are now located in their respective feature directories
- The global `styles.css` has been replaced with modular CSS files
- New features should follow the pattern of feature-specific styling

Sources: [extensions/changelog.md:27-42]()

## 5. Feature-Specific Version Considerations

### 5.1 Thinking Block Feature

The core Thinking Block feature has been part of the extension since its inception but has been progressively enhanced:

- Initial implementation in chrome_v0
- Performance improvements in v2.0.0
- Refactored to use the Feature Management architecture in v3.0.0
- Styling improvements with modular CSS in v3.1.0

### 5.2 Instruction Selector Feature

Version 3.2.0 introduced the Instruction Selector component, which:

- Provides quick access to pre-defined model instructions
- Fetches instructions dynamically from the GitHub repository
- Presents an intuitive UI for selection and preview
- Offers contextual information about each instruction

Sources: [extensions/changelog.md:14-26](), [extensions/chrome/src/components/instruction-selector/index.tsx:24-173]()

## 6. Version Management Best Practices

For contributors to the project:

1. **Semantic Versioning**
   - Follow semantic versioning principles (MAJOR.MINOR.PATCH)
   - Major versions for breaking changes
   - Minor versions for backward-compatible new features
   - Patch versions for backward-compatible bug fixes

2. **Changelog Documentation**
   - Document all significant changes in the changelog
   - Use consistent formatting and categorization
   - Include dates and contributor information

3. **Version Updates**
   - For minor patch fixes, let CI handle version increments
   - For feature additions or major changes, manually update version numbers
   - Always update both `package.json` and `manifest.json` when changing versions manually

Sources: [extensions/chrome/README.md:226-241](), [extensions/changelog.md:1-135]()

This comprehensive version history and migration guide should help both users and developers understand the evolution of the Thinking Claude project and navigate between different versions effectively.