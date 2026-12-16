<!-- source: DeepWiki mcp.deepwiki.com · repo pawitp/protobuf-decoder · page 2 Application Architecture · fetched 2026-11-16 -->

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/App.css](src/App.css)
- [src/App.jsx](src/App.jsx)
- [src/index.jsx](src/index.jsx)

</details>



This page provides a high-level overview of the Protobuf Decoder's system architecture. The application is a Single Page Application (SPA) built with React that performs all decoding logic client-side. It transforms raw input (Hex, Base64, or binary files) into a structured, human-readable representation of Protobuf messages without requiring the original `.proto` definitions.

## System Overview

The application follows a unidirectional data flow. User input is captured in the `App` component, processed through utility modules for normalization, passed to the decoding engine to generate a structured object tree, and finally rendered via a recursive component hierarchy.

### Data Flow Diagram

The following diagram illustrates the lifecycle of a decoding request from the "Natural Language Space" (User Action) to the "Code Entity Space" (Functions and Components).

**Figure 1: Data Processing Pipeline**
```mermaid
graph TD
    subgraph "User Input Layer"
        A["User Input (Hex/Base64/File)"] --> B["App.jsx [onSubmit]"]
    end

    subgraph "Normalization Layer"
        B --> C["hexUtils.js [parseInput]"]
        C --> D["Uint8Array (hexBuffer)"]
    end

    subgraph "Decoding Engine"
        D --> E["protobufDecoder.js [decodeProto]"]
        E --> F["Decoded Object Tree"]
    end

    subgraph "Presentation Layer"
        F --> G["ProtobufDisplay.jsx"]
        G --> H["ProtobufPart.jsx"]
        H --> I["UI Table Output"]
    end
```
**Sources:**
* `App.jsx`: [src/App.jsx:25-33](), [src/App.jsx:43-48]()
* `hexUtils.js`: [src/hexUtils.js:1-11]() (referenced via import)
* `protobufDecoder.js`: [src/protobufDecoder.js:14-14]() (referenced via import)

---

## Component Architecture

The UI is structured to handle the recursive nature of Protobuf messages, where fields can themselves contain nested messages.

| Component | Responsibility |
| :--- | :--- |
| `App` | Manages global state including the raw input string, the processed `hexBuffer`, and configuration flags like `parseDelimited`. |
| `ProtobufDisplay` | Acts as the container for the decoded results, responsible for the high-level table structure. |
| `ProtobufPart` | Renders individual Protobuf fields. It handles the logic for displaying different types and recursively invokes itself for nested messages. |

For a detailed breakdown of the React component tree and state management, see [UI Components](#2.1).

**Sources:**
* `App` definition: [src/App.jsx:16-103]()
* Component nesting: [src/App.jsx:46-46]()

---

## Module Relationships

The application logic is decoupled into specialized modules. The `App` component serves as the orchestrator, connecting the UI to the decoding and utility logic.

**Figure 2: Module Dependency Graph**
```mermaid
graph TD
    subgraph "UI Layer"
        index["index.jsx"] --> App["App.jsx"]
        App --> ProtobufDisplay["ProtobufDisplay.jsx"]
    end

    subgraph "Logic Layer"
        App --> hexUtils["hexUtils.js"]
        App --> protobufDecoder["protobufDecoder.js"]
        ProtobufDisplay --> protobufPartDecoder["protobufPartDecoder.jsx"]
    end

    subgraph "Utility Layer"
        protobufDecoder --> varintUtils["varintUtils.js"]
        protobufPartDecoder --> intUtils["intUtils.js"]
    end
```

### Core Responsibilities
1.  **Input Normalization**: `hexUtils.js` converts various string formats (Hex/Base64) into `Uint8Array` buffers that the decoder can process [src/App.jsx:26-26]().
2.  **Wire-Format Parsing**: `protobufDecoder.js` iterates through the buffer, identifying tags and wire types to produce a raw list of parts [src/App.jsx:46-46]().
3.  **Type Interpretation**: Because Protobuf is not self-describing regarding specific scalar types (e.g., `int32` vs `sint32`), `protobufPartDecoder.jsx` provides multiple interpretations for the UI to display.

For details on the parsing logic and type heuristics, see [Decoding Engine](#3).

**Sources:**
* Entry point: [src/index.jsx:1-6]()
* Main component: [src/App.jsx:11-14]()
* Styles: [src/App.css:1-7]()

---

## Testing Strategy

The architecture is verified through a combination of component tests and logic tests. Component tests ensure that user interactions (like clicking the "Decode" button) correctly trigger the decoding flow and update the DOM.

For details on the test environment and specific test cases, see [Component Tests](#2.2).

---

