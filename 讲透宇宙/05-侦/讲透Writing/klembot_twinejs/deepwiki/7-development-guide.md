<!-- source: DeepWiki mcp.deepwiki.com · repo klembot/twinejs · page 7 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/config.yml
- .github/ISSUE_TEMPLATE/feature-request.yml
- .github/pull_request_template.md
- CODE_OF_CONDUCT.md
- CONTRIBUTING.md
- DESIGN_GOALS.md
- src/routes/story-test/__tests__/story-test-route.test.tsx

</details>



This guide provides high-level information for developers who want to contribute to or modify the Twine codebase. Twine is a web-native application built with React, TypeScript, and Electron [DESIGN_GOALS.md:78-96](). All code contributions are guided by specific design goals focusing on accessibility, simplicity, and being web-native [DESIGN_GOALS.md:1-119](), as well as strict contribution conventions [CONTRIBUTING.md:1-116](). 

For detailed, granular information, please explore the child pages:
- [Setting Up Development Environment](#7.1) — Instructions for environment setup, prerequisites, and contribution conventions.
- [Testing](#7.2) — Comprehensive guide to Jest unit tests, accessibility checks, and Playwright e2e smoke tests.
- [Extending Twine](#7.3) — Documentation on story format editor extensions, CodeMirror integrations, and custom styles.

```mermaid
graph TD
    DevGuide["Development Guide"] --> Setup["Setting Up Development Environment (#7.1)"]
    DevGuide --> Testing["Testing (#7.2)"]
    DevGuide --> Extending["Extending Twine (#7.3)"]
    
    Setup --> Prereqs["Node.js and npm Requirements"]
    Setup --> Conventions["Code Practices and Workflow"]
    
    Testing --> Unit["Jest Unit Tests & jest-axe"]
    Testing --> E2E["Playwright Smoke Tests"]
    
    Extending --> Formats["Story Format Extensions"]
    Extending --> CodeMirror["CodeMirror Modes & Toolbars"]
```
Sources: [CONTRIBUTING.md:1-116](), [DESIGN_GOALS.md:1-119]()

---

## 7.1. Setting Up Development Environment

Setting up a local development environment for Twine involves cloning the repository, installing dependencies via `npm install`, and running development servers for either the web or desktop (Electron) targets. Developers must familiarize themselves with Twine's core design goals, which prioritize beginners, accessibility, and web-native parity [DESIGN_GOALS.md:1-119]().

Code contributions must adhere to strict guidelines: all data modifications should route through stores under `src/store`, components under `src/components` should be controlled and receive values via props rather than direct store lookups, and code style must pass ESLint and Prettier checks [CONTRIBUTING.md:64-93](). 

For full instructions, environment configurations, and contribution workflows, see [Setting Up Development Environment](#7.1).

```mermaid
graph TD
    subgraph "Code Entity Space"
        StoreDir["src/store/"]
        ComponentDir["src/components/"]
        UtilDir["src/util/"]
        ElectronDir["src/electron/"]
    end
    
    subgraph "Natural Language Space"
        StateManagement["Data State & Actions"] --> StoreDir
        UIComponents["Controlled UI Components"] --> ComponentDir
        BusinessLogic["Business Logic & Parsers"] --> UtilDir
        DesktopShell["Desktop Main & Renderer"] --> ElectronDir
    end
```
Sources: [CONTRIBUTING.md:1-116](), [DESIGN_GOALS.md:1-119]()

---

## 7.2. Testing

Twine relies on a robust testing pyramid to ensure code quality, regression prevention, and basic accessibility compliance. Unit tests are implemented using Jest and React Testing Library, incorporating `jest-axe` for baseline accessibility checks on UI components [CONTRIBUTING.md:48-55](). Specialized test utilities like `<FakeStateProvider>` and mock stores located in `src/__mocks__` allow developers to inspect state transitions without manual wiring [CONTRIBUTING.md:56-58]().

End-to-end (E2E) testing is handled via Playwright, simulating complete user journeys and smoke tests across web and desktop workflows. Test coverage reports can be generated locally to verify that features are thoroughly tested [CONTRIBUTING.md:48-51]().

For detailed test execution commands, mock structures, and accessibility standards, see [Testing](#7.2).

```mermaid
graph LR
    TestRunner["Test Runner"] --> Jest["Jest Unit Tests"]
    TestRunner --> Playwright["Playwright E2E Tests"]
    
    Jest --> Axe["jest-axe Accessibility"]
    Jest --> ComponentTests["Component & Store Tests"]
    
    Playwright --> SmokeTests["Smoke & Integration Flows"]
```
Sources: [CONTRIBUTING.md:48-58](), [src/routes/story-test/__tests__/story-test-route.test.tsx:1-70]()

---

## 7.3. Extending Twine

Twine supports extensibility through custom story formats, editor integrations, and user-defined stylesheets. Story format editor extensions allow third-party formats to integrate deeply into Twine's UI ecosystem. CodeMirror integration provides custom modes, syntax highlighting, and toolbar extensions for passage editing.

Developers can also configure reference parsers and apply user CSS to customize the authoring environment. These extension mechanisms are documented extensively to help developers build compatible additions.

For complete documentation on extending story formats, CodeMirror modes, and toolbars, see [Extending Twine](#7.3).

```mermaid
graph TD
    subgraph "Extension Architecture"
        TwineCore["Twine Core Application"] --> StoryFormats["Story Formats Store"]
        TwineCore --> CodeMirrorEditor["CodeMirror Passage Editor"]
        TwineCore --> UserStyles["User CSS & Themes"]
        
        StoryFormats --> FormatExtensions["Format Editor Extensions"]
        CodeMirrorEditor --> CustomModes["Custom Syntaxes & Toolbars"]
    end
```
Sources: [CONTRIBUTING.md:1-116](), [DESIGN_GOALS.md:1-119]()

---

