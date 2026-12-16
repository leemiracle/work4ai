<!-- source: DeepWiki mcp.deepwiki.com · repo richards199999/Thinking-Claude · page 2 Chrome Extension Architecture · fetched 2026-11-19 -->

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

