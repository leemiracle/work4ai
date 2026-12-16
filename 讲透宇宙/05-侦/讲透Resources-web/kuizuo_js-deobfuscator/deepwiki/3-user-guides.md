<!-- source: DeepWiki mcp.deepwiki.com · repo kuizuo/js-deobfuscator · page 3 User Guides · fetched 2026-11-16 -->

# User Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/config-typescript/package.json](packages/config-typescript/package.json)
- [packages/deob/package.json](packages/deob/package.json)
- [packages/deob/src/cli.ts](packages/deob/src/cli.ts)
- [packages/deob/src/transforms/find-decoder-by-array.ts](packages/deob/src/transforms/find-decoder-by-array.ts)
- [tmp/input.js](tmp/input.js)
- [tmp/output.js](tmp/output.js)
- [website/components/OuputOptions.vue](website/components/OuputOptions.vue)
- [website/composables/state.ts](website/composables/state.ts)

</details>



This document provides comprehensive guidance for end users on how to use the js-deobfuscator tools to reverse obfuscated JavaScript code. The tool offers two primary interfaces: a command-line interface (CLI) for programmatic use and a web-based interface for interactive deobfuscation.

For detailed technical implementation of these interfaces, see [Architecture](#2). For development setup and contributing, see [Development Setup](#6).

## User Interface Overview

The js-deobfuscator provides two distinct user interfaces, each suited for different use cases and workflows.

### Interface Selection Workflow

```mermaid
flowchart TD
    Start["User needs to deobfuscate JavaScript"] --> Question{"Preferred interface?"}
    
    Question -->|"Batch processing, automation"| CLI["Command Line Interface"]
    Question -->|"Interactive, experimentation"| Web["Web Interface"]
    
    CLI --> DeobClass["Deob class instantiation"]
    Web --> VueApp["Vue.js web application"]
    
    DeobClass --> Transform["Transform pipeline execution"]
    VueApp --> WebWorker["Background processing"]
    WebWorker --> Transform
    
    Transform --> Output["Deobfuscated JavaScript output"]
    
    CLI --> CLIOutput["File output or stdout"]
    VueApp --> UIDisplay["Monaco editor display"]
    
    CLIOutput --> Output
    UIDisplay --> Output
```

Sources: [packages/deob/src/cli.ts:1-49](), [website/components/OuputOptions.vue:1-149](), [website/composables/state.ts:1-98]()

## Command Line Interface

The CLI provides direct access to the core `Deob` class functionality through a commander.js-based interface.

### CLI Command Structure

```mermaid
graph LR
    CLI["deob CLI"] --> Input{"Input source"}
    Input -->|"File path"| File["readFile(input)"]
    Input -->|"No argument"| Stdin["readStdin()"]
    
    File --> DeobInstance["new Deob(code)"]
    Stdin --> DeobInstance
    
    DeobInstance --> Run["deob.run()"]
    Run --> Result["DeobResult object"]
    
    Result --> OutputChoice{"Output destination"}
    OutputChoice -->|"--output flag"| Save["result.save(output)"]
    OutputChoice -->|"No flag"| Console["console.log(result.code)"]
```

Sources: [packages/deob/src/cli.ts:29-48]()

### Basic CLI Usage

The CLI accepts input from either a file path or stdin and outputs deobfuscated code:

```bash
# Process a file and output to stdout
deob input.js

# Process a file and save to directory
deob input.js --output ./output

# Process from stdin
cat obfuscated.js | deob
```

The CLI implementation uses the following key components:
- `program` from commander.js for argument parsing
- `readFile` and `readStdin` functions for input handling
- `Deob` class instantiation with the input code
- `result.save()` method for file output

Sources: [packages/deob/src/cli.ts:18-48]()

## Web Interface

The web interface provides an interactive environment built with Vue.js, featuring split-pane editing and real-time configuration.

### Web Interface Component Architecture

```mermaid
graph TB
    App["app.vue"] --> LeftPane["Source code input pane"]
    App --> RightPane["Output display pane"]
    
    LeftPane --> SourceEditor["SourceCodeEditor component"]
    LeftPane --> Options["OuputOptions.vue dialog"]
    
    RightPane --> DeobOutput["DeObfuscatorOutput component"]
    RightPane --> AstOutput["AstOutput visualization"]
    
    Options --> OptionsState["options reactive ref"]
    SourceEditor --> CodeState["code reactive ref"]
    
    OptionsState --> LocalStorage["Browser localStorage"]
    CodeState --> LocalStorage
    
    DeobOutput --> Worker["DeobfuscatorWorker"]
    Worker --> DeobEngine["Deob class execution"]
    
    OptionsState -.->|"Configuration"| Worker
    CodeState -.->|"Source code"| Worker
```

Sources: [website/components/OuputOptions.vue:1-149](), [website/composables/state.ts:29-43]()

### Configuration Options Interface

The `OuputOptions.vue` component provides a comprehensive configuration dialog with the following key sections:

| Configuration Category | Key Options | Code Reference |
|------------------------|-------------|----------------|
| Decoder Detection | `decoderLocationMethod`, `decoderCallCount`, `stringArraylength` | [website/components/OuputOptions.vue:52-78]() |
| Processing Depth | `inlineWrappersDepth`, `execCount` | [website/components/OuputOptions.vue:97-111]() |
| Output Control | `isMinifiedEnable`, `mangle`, `isMarkEnable` | [website/components/OuputOptions.vue:124-136]() |
| Advanced Options | `isRemoveDecoder`, `isStrongRemove` | [website/components/OuputOptions.vue:113-119]() |

The configuration state is managed through reactive references and persisted to browser localStorage:

```javascript
export const options = useLocalStorage<Options>(`${PREFIX}options`, defaultOptions)
```

Sources: [website/composables/state.ts:35](), [website/components/OuputOptions.vue:44-144]()

## Configuration Options Deep Dive

The deobfuscation process is controlled by the `Options` interface, which provides fine-grained control over the transform pipeline.

### Decoder Location Methods

```mermaid
graph TD
    DecoderMethod["decoderLocationMethod"] --> StringArray["stringArray"]
    DecoderMethod --> CallCount["callCount"] 
    DecoderMethod --> EvalCode["evalCode"]
    
    StringArray --> ArrayLength["stringArraylength parameter"]
    CallCount --> CallCountParam["decoderCallCount parameter"]
    EvalCode --> SetupCode["setupCode injection"]
    EvalCode --> DecoderName["designDecoderName specification"]
    
    ArrayLength --> FindDecoder["findDecoderByArray transform"]
    CallCountParam --> FindDecoder
    SetupCode --> FindDecoder
    DecoderName --> FindDecoder
```

Sources: [website/composables/state.ts:6-25](), [website/components/OuputOptions.vue:52-87]()

### Default Configuration Values

The system provides sensible defaults defined in `defaultOptions`:

```typescript
export const defaultOptions: Required<Options> = {
  isStrongRemove: false,
  inlineWrappersDepth: 2,
  decoderLocationMethod: 'stringArray',
  decoderCallCount: 150,
  stringArraylength: 150,
  setupCode: '',
  designDecoderName: '',
  isRemoveDecoder: true,
  execCount: 2,
  isMarkEnable: true,
  keywords: ['debugger'],
  isDebug: false,
  mangle: false,
  isMinifiedEnable: false,
}
```

Sources: [website/composables/state.ts:6-25]()

## Workflow Integration

Both interfaces ultimately utilize the same core `Deob` class and transform pipeline, ensuring consistent deobfuscation results regardless of the chosen interface.

### State Management and Persistence

```mermaid
sequenceDiagram
    participant User
    participant UI as "UI Component"
    participant State as "Reactive State"
    participant Storage as "localStorage"
    participant Worker as "Web Worker"
    participant Deob as "Deob Engine"
    
    User->>UI: "Configure options"
    UI->>State: "Update options ref"
    State->>Storage: "Persist to localStorage"
    
    User->>UI: "Input code"
    UI->>State: "Update code ref"
    State->>Storage: "Persist state"
    
    User->>UI: "Execute deobfuscation"
    UI->>Worker: "postMessage(code, options)"
    Worker->>Deob: "new Deob(code, options)"
    Deob->>Worker: "result"
    Worker->>UI: "postMessage(result)"
    UI->>State: "Update output"
```

The web interface maintains state persistence through the `useLocalStorage` composable, ensuring user preferences and current work are preserved across sessions.

Sources: [website/composables/state.ts:35-60](), [website/components/OuputOptions.vue:16-26]()

---

