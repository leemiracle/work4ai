<!-- source: DeepWiki mcp.deepwiki.com · repo richards199999/Thinking-Claude · page 5 Version History and Migration · fetched 2026-11-19 -->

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