<!-- source: DeepWiki mcp.deepwiki.com · repo pawitp/protobuf-decoder · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.html](index.html)
- [package.json](package.json)

</details>



Protobuf Decoder is a React-based web application designed to decode and visualize Protocol Buffers (Protobuf) binary data without requiring the original `.proto` definition files. It transforms raw hex or base64 input into a structured, human-readable table format, supporting nested messages and various wire-format types [README.md:7-9]().

The project is hosted live at [https://protobuf-decoder.netlify.app/](https://protobuf-decoder.netlify.app/) [README.md:9]().

## System Purpose

The application addresses the challenge of inspecting opaque Protobuf payloads by:
1.  **Parsing Wire Formats**: Deconstructing the binary stream into field tags and wire types (Varint, Fixed64, Length-delimited, etc.).
2.  **Heuristic Interpretation**: Providing multiple candidate interpretations for data (e.g., treating a length-delimited field as a UTF-8 string, a nested message, or raw bytes).
3.  **Visualizing Structure**: Rendering the decoded hierarchy in a recursive table layout for easy inspection.

### High-Level Data Flow

The following diagram illustrates how user input moves from the React UI through the decoding engine.

**Data Flow: Input to Visualization**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw Hex/Base64 String"]
        Output["Prettified Table"]
    end

    subgraph "Code Entity Space"
        UI["App.jsx (User Input)"]
        HexUtil["hexUtils.js (parseInput)"]
        Decoder["protobufDecoder.js (decodeProto)"]
        PartDecoder["protobufPartDecoder.jsx (decodeProtobufPart)"]
        Display["ProtobufDisplay.jsx"]

        UI -->|"String"| HexUtil
        HexUtil -->|"Buffer"| Decoder
        Decoder -->|"Parsed Parts"| PartDecoder
        PartDecoder -->|"Interpretation Candidates"| Display
        Display --> Output
    end
```
Sources: [src/components/App.jsx:1-135](), [src/utils/hexUtils.js:1-60](), [src/protobufDecoder.js:1-105](), [src/protobufPartDecoder.jsx:1-110]()

## Project Organization

The codebase is organized into React components for the UI and utility modules for the low-level decoding logic.

| Category | Key Entities | Description |
| :--- | :--- | :--- |
| **Core Logic** | `protobufDecoder.js` | Implements the `BufferReader` and core `decodeProto` logic [src/protobufDecoder.js:1-105](). |
| **UI Components** | `App.jsx`, `ProtobufDisplay.jsx` | Manages global state, file uploads, and the recursive rendering of decoded fields [src/components/App.jsx:1-135](). |
| **Utilities** | `varintUtils.js`, `intUtils.js` | Handles LEB128 decoding and integer conversions (ZigZag, Two's Complement) using `JSBI` [src/utils/varintUtils.js:1-35](), [src/utils/intUtils.js:1-30](). |
| **Decoding** | `protobufPartDecoder.jsx` | Maps wire types to UI-friendly interpretation objects [src/protobufPartDecoder.jsx:1-110](). |

### Component Hierarchy

The UI structure mirrors the recursive nature of Protobuf messages.

**Component Architecture**
```mermaid
graph TD
    subgraph "UI Layer"
        App["App.jsx (State & Input)"]
        Display["ProtobufDisplay.jsx (Table Container)"]
        Part["ProtobufPart.jsx (Field Row)"]
        
        App --> Display
        Display --> Part
        Part -- "Recursion if Nested" --> Display
    end

    subgraph "Logic Layer"
        Decoder["protobufDecoder.js"]
        PartDecoder["protobufPartDecoder.jsx"]
        HexUtils["hexUtils.js"]

        App -.-> HexUtils
        App -.-> Decoder
        Part -.-> PartDecoder
    end
```
Sources: [src/components/App.jsx:1-135](), [src/components/ProtobufDisplay.jsx:1-30](), [src/components/ProtobufPart.jsx:1-150]()

## Setup and Development

The project uses `vite` for development and `vitest` for testing [package.json:6-10]().

*   **Installation**: Dependencies are managed via `npm install` [README.md:16]().
*   **Execution**: The development server is started via `npm start` [package.json:6]().
*   **Testing**: Tests are executed using `npm test`, covering both logic and React components [package.json:8]().

For detailed instructions on local environment setup and available scripts, see **[Getting Started](#1.1)**.

## Continuous Integration

The project employs a robust CI/CD pipeline via CircleCI [README.md:3]().
*   **Validation**: Every commit triggers automated tests and linting.
*   **Coverage**: Code coverage reports are generated and sent to Codecov [README.md:4]().
*   **Deployment**: The application is configured for live deployment on Netlify.

For details on the pipeline configuration and environment, see **[CI/CD Pipeline](#1.2)**.

Sources: [package.json:1-61](), [README.md:1-35]()

---

