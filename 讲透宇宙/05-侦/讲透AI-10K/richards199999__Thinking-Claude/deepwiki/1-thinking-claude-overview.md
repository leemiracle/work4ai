<!-- source: DeepWiki mcp.deepwiki.com · repo richards199999/Thinking-Claude · page 1 Thinking Claude Overview · fetched 2026-11-19 -->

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

