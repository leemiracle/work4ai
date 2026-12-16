# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/protobufPartDecoder.jsx](src/protobufPartDecoder.jsx)
- [vite.config.js](vite.config.js)

</details>



The Protobuf Decoder is a React-based single-page application (SPA) designed to decode and visualize Protobuf binary data. This page provides technical instructions for setting up the development environment, executing the test suite, and building the application for production.

## Prerequisites and Installation

The project uses `npm` for dependency management. The core runtime dependencies include `react`, `semantic-ui-react` for the interface, and `jsbi` for handling 64-bit integer precision which standard JavaScript Numbers cannot support.

To install the environment:
1. Clone the repository.
2. Run `npm install` to fetch dependencies defined in `package.json`.

### Key Dependencies
| Package | Purpose |
| :--- | :--- |
| `jsbi` | Provides arbitrary-precision integers for 64-bit Protobuf types [package.json:56](). |
| `buffer` | Polyfill for Node.js Buffer in the browser [package.json:55](). |
| `vite` | Frontend build tool and development server [package.json:40](). |
| `vitest` | Vite-native testing framework [package.json:41](). |

**Sources:** [package.json:54-60](), [README.md:11-18]()

---

## Development Workflow

The development environment is powered by **Vite**, utilizing the `@vitejs/plugin-react-swc` for fast Hot Module Replacement (HMR).

### Running the Development Server
Execute the following command to start the local server:
```bash
npm start
```
This triggers the `vite` command [package.json:6](). By default, the application is accessible at `http://localhost:3000` [README.md:20]().

### Development Tools Configuration
The project includes a `vite.config.js` that configures the build and test environments:
- **Sourcemaps**: Enabled for production builds to assist in debugging [vite.config.js:6]().
- **React Plugin**: Uses SWC for faster compilation [vite.config.js:8]().
- **Test Environment**: Configured to use `jsdom` to simulate a browser environment for React component tests [vite.config.js:10]().

**Sources:** [package.json:5-11](), [vite.config.js:1-13](), [README.md:13-21]()

---

## Testing and Quality Assurance

The project employs `vitest` for unit and component testing, and `husky` with `lint-staged` for pre-commit quality gates.

### Test Execution
There are three primary test scripts:
1. **Standard Run**: `npm test` runs all tests once and exits [package.json:8]().
2. **Coverage Report**: `npm run test:coverage` uses `@vitest/coverage-v8` to generate a code coverage report [package.json:9]().
3. **Watch Mode/UI**: `npm run test:watch` opens the Vitest UI for interactive testing [package.json:10]().

### Pre-commit Hooks
A pre-commit hook is managed via `husky` [package.json:43-47](). Before every commit, `lint-staged` runs `prettier --write` on all `.js`, `.css`, `.json`, and `.md` files to ensure consistent code formatting [package.json:48-53]().

### Test Architecture
The following diagram illustrates the relationship between the testing tools and the source code.

**Test Interaction Diagram**
```mermaid
graph TD
    subgraph "Testing Tools"
        ["vitest"] -- "executes" --> ["Component Tests"]
        ["jsdom"] -- "simulates" --> ["Browser Environment"]
        ["@testing-library/react"] -- "renders" --> ["React Components"]
    end

    subgraph "Source Code Entities"
        ["Component Tests"] -- "targets" --> ["App.jsx"]
        ["Component Tests"] -- "targets" --> ["ProtobufDisplay.jsx"]
        ["vitest"] -- "imports" --> ["vite.config.js"]
    end

    ["vite.config.js"] -- "defines" --> ["jsdom Environment"]
```
**Sources:** [package.json:30-42](), [vite.config.js:9-11](), [package.json:48-53]()

---

## Production Build and Deployment

### Building for Production
To generate a production-ready bundle:
```bash
npm run build
```
This script runs `vite build --outDir build` [package.json:7](). The resulting assets are optimized, minified, and placed in the `build/` directory.

### Deployment
- **Live Version**: The application is automatically deployed to Netlify [README.md:9]().
- **Continuous Integration**: CircleCI is used to automate tests and coverage reporting [README.md:3-4]().
- **Code Coverage**: Reports are uploaded to Codecov [README.md:4]().

### Data Flow Overview
The following diagram maps the user interaction in the production environment to the internal code modules responsible for processing.

**Data Processing Pipeline**
```mermaid
graph LR
    ["User Input (Hex String)"] -- "submits to" --> ["App Component"]
    ["App Component"] -- "calls" --> ["parseInput (hexUtils.js)"]
    ["parseInput (hexUtils.js)"] -- "returns Buffer" --> ["decodeProto (protobufDecoder.js)"]
    ["decodeProto (protobufDecoder.js)"] -- "segments into" --> ["ProtobufPart (protobufPartDecoder.jsx)"]
    ["ProtobufPart (protobufPartDecoder.jsx)"] -- "uses" --> ["JSBI (external)"]
    ["ProtobufPart (protobufPartDecoder.jsx)"] -- "renders" --> ["ProtobufDisplay Component"]
```
**Sources:** [README.md:7-9](), [src/protobufPartDecoder.jsx:1-3](), [package.json:54-60]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [package.json](package.json)

</details>



This page details the Continuous Integration and Continuous Deployment (CI/CD) infrastructure for the Protobuf Decoder project. The pipeline is designed to ensure code quality through automated testing and coverage reporting on every commit via CircleCI.

## Pipeline Overview

The CI/CD process is triggered by any push to the repository. It utilizes a Dockerized Node.js environment to install dependencies, execute the test suite, and export code coverage metrics.

### Pipeline Flowchart

The following diagram illustrates the sequence of operations within the CircleCI `build` job.

**CI/CD Workflow Execution**
```mermaid
graph TD
    "Start" --> "Checkout"["Checkout Code"]
    "Checkout" --> "Restore"["restore_cache: node_modules"]
    "Restore" --> "Install"["npm ci"]
    "Install" --> "Save"["save_cache: node_modules"]
    "Save" --> "Test"["npm run test:coverage"]
    "Test" --> "Upload"["Codecov Upload"]
    "Upload" --> "End"

    subgraph "CircleCI Job: build"
        "Restore"
        "Install"
        "Save"
        "Test"
        "Upload"
    end
```
**Sources:**
- [.circleci/config.yml:7-34]()

---

## Environment and Dependency Management

The pipeline runs in a controlled Docker environment to ensure consistency across builds.

### Docker Image
The job uses the `cimg/node:20.11` image [.circleci/config.yml:9](). This provides a stable Node.js 20 environment compatible with the project's development dependencies such as `vite` [.package.json:40]() and `vitest` [.package.json:41]().

### Caching Strategy
To optimize build times, the pipeline implements a caching strategy for the `node_modules` directory:
1.  **Restoration**: It attempts to restore a cache keyed by the checksum of `package.json` [.circleci/config.yml:17-19]().
2.  **Installation**: It executes `npm ci` [.circleci/config.yml:23](). This command is preferred over `npm install` in CI environments as it ensures a clean, reproducible install based on the lockfile.
3.  **Persistence**: After installation, the new `node_modules` state is saved to the cache using the `v1-dependencies-{{ checksum "package.json" }}` key [.circleci/config.yml:25-28]().

**Sources:**
- [.circleci/config.yml:8-28]()
- [package.json:40-41]()

---

## Test Execution and Coverage

The primary goal of the CI pipeline is to validate the integrity of the decoding engine and UI components.

### Test Execution
The pipeline invokes the test suite using the `test:coverage` script [.circleci/config.yml:31](). This script maps to:
`vitest --run --globals --reporter verbose --coverage` [.package.json:9]().

*   `--run`: Ensures Vitest runs once and exits rather than entering watch mode.
*   `--globals`: Enables Vitest's global API (e.g., `describe`, `it`) which is required by the component and utility tests.
*   `--coverage`: Activates the `@vitest/coverage-v8` provider [.package.json:33]() to generate a report of code execution during testing.

### Coverage Reporting
Once the tests complete, the pipeline uploads the resulting coverage data to **Codecov** [.circleci/config.yml:34](). This allows for tracking coverage trends over time and ensuring that new features or bug fixes in modules like `protobufDecoder.js` or `varintUtils.js` are adequately tested.

**Mapping Pipeline Actions to Code Scripts**
```mermaid
graph LR
    subgraph "CircleCI Step"
        "step_test"["run: npm run test:coverage"]
    end

    subgraph "package.json Scripts"
        "script_test"["test:coverage"]
        "vitest_cmd"["vitest --run --coverage"]
    end

    subgraph "Testing Tools"
        "vitest_pkg"["vitest"]
        "v8_pkg"["@vitest/coverage-v8"]
    end

    "step_test" -- "invokes" --> "script_test"
    "script_test" -- "executes" --> "vitest_cmd"
    "vitest_cmd" -- "uses" --> "vitest_pkg"
    "vitest_cmd" -- "uses" --> "v8_pkg"
```

**Sources:**
- [.circleci/config.yml:31-34]()
- [package.json:8-10]()
- [package.json:33-41]()

---

# Page: Application Architecture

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

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/App.css](src/App.css)
- [src/App.jsx](src/App.jsx)
- [src/ProtobufDisplay.jsx](src/ProtobufDisplay.jsx)
- [src/ProtobufPart.jsx](src/ProtobufPart.jsx)

</details>



The Protobuf Decoder UI is built using React and Semantic UI React. It follows a hierarchical structure where the top-level `App` component manages state and input, while `ProtobufDisplay` and `ProtobufPart` handle the recursive visualization of decoded protobuf messages.

## Component Hierarchy and Data Flow

The application flow starts with raw input (hex, base64, or binary file) at the root, which is then processed into a structured object and passed down the tree for rendering.

### UI Component Tree Diagram
This diagram maps the logical UI sections to their corresponding React components.

```mermaid
graph TD
    subgraph "Natural Language Space"
        InputSection["Input Form"]
        ResultTable["Result Tables"]
        FieldRow["Field Rows"]
        NestedMsg["Nested Message"]
    end

    subgraph "Code Entity Space"
        App["App.jsx"]
        ProtobufDisplay["ProtobufDisplay.jsx"]
        ProtobufPart["ProtobufPart.jsx"]
    end

    InputSection --> App
    ResultTable --> ProtobufDisplay
    FieldRow --> ProtobufPart
    NestedMsg --> ProtobufDisplay

    App -- "passes decoded 'value' object" --> ProtobufDisplay
    ProtobufDisplay -- "maps parts to" --> ProtobufPart
    ProtobufPart -- "recursively calls" --> ProtobufDisplay
```
**Sources:** [src/App.jsx:43-48](), [src/ProtobufDisplay.jsx:31-35](), [src/ProtobufPart.jsx:59-61]()

---

## App Component

`App` serves as the controller for the application. It manages the lifecycle of the input data and coordinates between the raw input and the decoding engine.

### State Management
- `hex`: The string representation of the input (hex or base64) displayed in the `TextArea` [src/App.jsx:17]().
- `parseDelimited`: A boolean toggle for gRPC-style length-delimited streaming mode [src/App.jsx:18]().
- `hexBuffer`: The actual `Uint8Array` or `Buffer` used for decoding [src/App.jsx:19]().

### Key Functions
| Function | Purpose |
| :--- | :--- |
| `onHexChanged` | Updates the `hex` state as the user types [src/App.jsx:21-23](). |
| `onSubmit` | Invokes `parseInput` to convert string to buffer, updates the UI with "pretty" hex via `bufferToPrettyHex`, and sets the `hexBuffer` to trigger re-render [src/App.jsx:25-33](). |
| `fileChange` | Handles binary file uploads, converting the `File` object to a `Uint8Array` and updating the input display [src/App.jsx:35-41](). |

**Sources:** [src/App.jsx:16-101]()

---

## ProtobufDisplay Component

`ProtobufDisplay` is responsible for the layout of decoded messages. It receives a `value` object containing an array of `parts` (fields) and any `leftOver` bytes that could not be parsed [src/ProtobufDisplay.jsx:28]().

### Message Segmentation
In streaming or length-delimited modes, a single buffer may contain multiple top-level messages. The utility function `splitDelimitedPartsInMessages` iterates through the decoded parts and segments them into separate arrays whenever a `MSG_LEN_DELIMITER` is encountered [src/ProtobufDisplay.jsx:7-25]().

### Table Layout
The component renders a Semantic UI `Table` for every segmented message. Each table contains headers for:
1. **Byte Range**: The offset within the buffer.
2. **Field Number**: The protobuf tag index.
3. **Type**: The detected wire type.
4. **Content**: The interpreted value.

**Sources:** [src/ProtobufDisplay.jsx:45-63]()

---

## ProtobufPart Component

`ProtobufPart` renders a single row within the message table. It is responsible for the heuristic-based interpretation of field data.

### Recursive Decoding Logic
The core logic resides in `getProtobufPart(part)`, which determines how to display a field based on its wire type [src/ProtobufPart.jsx:53]().

```mermaid
graph TD
    Part["ProtobufPart"] --> GetPart["getProtobufPart(part)"]
    
    GetPart -- "TYPES.VARINT" --> Varint["ProtobufVarintPart"]
    GetPart -- "TYPES.LENDELIM" --> CheckNested{"Is Nested Message?"}
    GetPart -- "TYPES.FIXED64" --> F64["ProtobufFixed64Part"]
    GetPart -- "TYPES.FIXED32" --> F32["ProtobufFixed32Part"]
    
    CheckNested -- "Yes (No leftover bytes)" --> Recurse["ProtobufDisplay (Recursive)"]
    CheckNested -- "No" --> StrBytes["ProtobufStringOrBytesPart"]
```

### Interpretation Sub-Components
Because protobuf is not self-describing, a single field may be interpreted in multiple ways. `ProtobufPart` utilizes several sub-components to show these candidates:

*   **ProtobufVarintPart**: Uses `decodeVarintParts` to show the value as int, bool, or zigzag [src/ProtobufPart.jsx:12-22]().
*   **ProtobufFixed64Part / ProtobufFixed32Part**: Uses `decodeFixed64` or `decodeFixed32` to show values as integers, hex, or floating-point numbers [src/ProtobufPart.jsx:29-51]().
*   **ProtobufStringOrBytesPart**: Displays length-delimited data that was not identified as a nested message [src/ProtobufPart.jsx:24-27]().

### Nested Message Detection
For `LENDELIM` types, the component attempts to call `decodeProto` on the field's value [src/ProtobufPart.jsx:59](). If the decoding succeeds without leaving "leftover" bytes, it assumes the field is a nested message and recursively renders a new `ProtobufDisplay` inside the table cell [src/ProtobufPart.jsx:60-61]().

**Sources:** [src/ProtobufPart.jsx:1-91]()

---

# Page: Component Tests

# Component Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/App.test.jsx](src/App.test.jsx)
- [src/ProtobufDisplay.test.jsx](src/ProtobufDisplay.test.jsx)

</details>



The component test suite ensures the reliability of the React user interface by verifying state transitions, user interactions, and the correct rendering of decoded protobuf structures. These tests utilize `vitest` and `@testing-library/react` within a `jsdom` environment to simulate browser behavior.

## Overview of Test Suites

The codebase maintains two primary component test files:
1.  **`App.test.jsx`**: Focuses on integration-level testing of the main application entry point, including user input handling and the orchestration of the decoding flow.
2.  **`ProtobufDisplay.test.jsx`**: Focuses on the structural integrity of the output tables, ensuring that the decoded segments are mapped correctly to UI elements.

### Test Environment Flow

The following diagram illustrates how the testing utilities interact with the React components and the DOM.

**Component Testing Data Flow**
```mermaid
graph TD
    subgraph "Testing Environment (jsdom)"
        TEST_RUNNER["Vitest Runner"]
        RTL["@testing-library/react"]
        DOM["Virtual DOM (jsdom)"]
    end

    subgraph "React Code Space"
        APP_COMP["App Component (src/App.jsx)"]
        DISP_COMP["ProtobufDisplay (src/ProtobufDisplay.jsx)"]
    end

    TEST_RUNNER -->|Executes| RTL
    RTL -->|render()| APP_COMP
    RTL -->|fireEvent| APP_COMP
    APP_COMP -->|Updates State| DISP_COMP
    DISP_COMP -->|Renders| DOM
    RTL -->|screen.getBy*| DOM
```
**Sources:** [src/App.test.jsx:1-6](), [src/ProtobufDisplay.test.jsx:1-11]()

---

## App Component Tests

The `App` component tests verify the end-to-end flow from raw hex input to the appearance of results.

### Key Verified Behaviors
*   **Initial Render**: Confirms the component mounts without errors [src/App.test.jsx:5-7]().
*   **Hex Decoding Flow**: Simulates a user entering a hex string (e.g., `0x0801`) into the `input-hex` test ID and clicking the `decode-button`. It verifies that the "Result" text eventually appears in the document [src/App.test.jsx:9-16]().
*   **Delimited Mode Toggle**: Verifies the interaction with the `parse-delimited-checkbox`. This test ensures that when the checkbox is checked and a delimited payload (e.g., `0x020801`) is provided, the application processes it correctly [src/App.test.jsx:18-32]().

**App Interaction Logic**
```mermaid
sequenceDiagram
    participant User as Test Script
    participant App as App Component
    participant Input as screen.getByTestId('input-hex')
    participant Btn as screen.getByTestId('decode-button')

    User->>Input: fireEvent.change('0x0801')
    User->>Btn: fireEvent.click()
    App->>App: State Update (hex value)
    App->>App: decodeProto() call
    App->>User: screen.getByText('Result')
```
**Sources:** [src/App.test.jsx:11-15](), [src/App.test.jsx:20-31]()

---

## ProtobufDisplay Component Tests

The `ProtobufDisplay` tests are more granular, injecting mock data structures to verify that the table-based layout correctly represents the underlying protobuf parts.

### Data Mapping Verification
The tests provide a `mockValue` object containing a list of `parts`. These parts simulate the output of the `protobufDecoder`.

*   **Non-Delimited Rendering**: Validates that a simple `VARINT` field results in a table with a header and one data row. It checks specific cell contents for "Byte Range", "Field Number", and "Type" [src/ProtobufDisplay.test.jsx:14-36]().
*   **Length-Delimited Segments**: Verifies that when a `TYPES.MSG_LEN_DELIMITER` is present, the component renders the "Message length: X bytes" description and the correct field index [src/ProtobufDisplay.test.jsx:38-72]().
*   **Multi-Message Support**: Tests the scenario where multiple length-delimited messages are provided. It ensures that multiple `<table>` elements are rendered to separate the distinct messages [src/ProtobufDisplay.test.jsx:74-146]().

### Mock Data Structure
The tests use the `TYPES` constant from the decoder to ensure alignment with the engine's output.

| Mock Part Property | Verification Point |
| :--- | :--- |
| `byteRange` | Verified in `dataRow.cells[0]` as a string (e.g., "0-2") [src/ProtobufDisplay.test.jsx:33]() |
| `index` | Verified in `dataRow.cells[1]` as the Field Number [src/ProtobufDisplay.test.jsx:34]() |
| `type` | Verified in `dataRow.cells[2]` as a human-readable string (e.g., "varint") [src/ProtobufDisplay.test.jsx:35]() |

**Sources:** [src/ProtobufDisplay.test.jsx:3-36](), [src/ProtobufDisplay.test.jsx:39-55](), [src/ProtobufDisplay.test.jsx:75-103]()

---

## Technical Implementation Details

### Testing Library Usage
The tests rely on several key methods from `@testing-library/react`:
*   `render`: Mounts the component into the `jsdom` document [src/App.test.jsx:6]().
*   `fireEvent`: Dispatches DOM events like `change` for inputs and `click` for buttons [src/App.test.jsx:12-14]().
*   `screen.getByTestId`: Targets specific UI elements via the `data-testid` attribute, which decouples tests from CSS classes or HTML structure [src/App.test.jsx:11]().
*   `findByRole`: Used to query for `table` elements asynchronously [src/ProtobufDisplay.test.jsx:28]().

### Use of `jsdom`
Because the components use standard DOM APIs (like `table.rows` and `cells`), `jsdom` provides a sufficient environment to inspect the resulting table structure without a full browser [src/ProtobufDisplay.test.jsx:31-35]().

**Sources:** [src/App.test.jsx:1](), [src/ProtobufDisplay.test.jsx:1](), [src/ProtobufDisplay.test.jsx:31-35]()

---

# Page: Decoding Engine

# Decoding Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/protobufDecoder.js](src/protobufDecoder.js)
- [src/protobufDecoder.test.js](src/protobufDecoder.test.js)

</details>



The Decoding Engine is a multi-stage pipeline responsible for transforming raw binary data (buffers) into structured, human-readable Protobuf fields. It operates by first parsing the binary stream according to the Protocol Buffers wire format and then applying heuristic-based interpretation to determine the most likely scalar types for the resulting data.

## Pipeline Overview

The engine follows a linear progression from raw input to interpreted parts:

1.  **Input Normalization**: Raw strings (Hex or Base64) are converted into `Buffer` objects.
2.  **Wire-Format Parsing**: The `decodeProto` function uses a `BufferReader` to segment the buffer into parts based on tag and wire type.
3.  **Field Interpretation**: Each part is passed through `protobufPartDecoder` to generate multiple candidate interpretations (e.g., a Varint might be a signed integer, a boolean, or a ZigZag encoded value).

### Architecture Diagram: Decoding Flow

The following diagram maps the logical decoding stages to the specific code entities that implement them.

```mermaid
graph TD
    subgraph "Input Handling"
        A["Raw Input (Hex/Base64)"] --> B["hexUtils.parseInput()"]
    end

    subgraph "Wire-Format Parsing (protobufDecoder.js)"
        B --> C["decodeProto()"]
        C --> D["BufferReader Class"]
        D --> E["decodeVarint() (varintUtils.js)"]
    end

    subgraph "Type Interpretation (protobufPartDecoder.jsx)"
        C --> F["decodeFixed32()"]
        C --> G["decodeFixed64()"]
        C --> H["decodeVarintPart()"]
        C --> I["decodeLendelim()"]
    end

    subgraph "Utility Layer"
        H --> J["interpretAsSignedType() (intUtils.js)"]
        H --> K["interpretAsTwosComplement() (intUtils.js)"]
        I --> L["decodeProto() (Recursive)"]
    end

    F & G & H & I --> M["ProtobufPart Component"]
```
**Sources:** [src/protobufDecoder.js:73-135](), [src/protobufPartDecoder.jsx:11-133](), [src/hexUtils.js:1-12]()

---

## 3.1 Wire-Format Parser (protobufDecoder)

The primary entry point for the decoding logic is `decodeProto` in `src/protobufDecoder.js`. It utilizes the `BufferReader` class to maintain state while traversing the byte stream. This layer handles the low-level mechanics of the Protobuf format, including:

*   **Tag and Type Extraction**: Splitting the `indexType` varint into a field index and a wire type using bitwise operations (`indexType & 0b111`).
*   **gRPC Support**: Detecting and skipping gRPC-specific headers (5-byte prefixes) via `trySkipGrpcHeader`.
*   **Streaming/Delimited Mode**: Optionally parsing length-delimited streams where messages are prefixed by their own size.
*   **Error Recovery**: Using a `checkpoint()` and `resetToCheckpoint()` mechanism to handle partial or corrupted data by moving failed segments into a `leftOver` buffer.

For details, see [Wire-Format Parser (protobufDecoder)](#3.1).

**Sources:** [src/protobufDecoder.js:3-63](), [src/protobufDecoder.js:73-135]()

---

## 3.2 Field-Type Decoder (protobufPartDecoder)

Once the wire-format parser identifies a field and its raw value, the `protobufPartDecoder` determines how to display that value. Because the Protobuf wire format is ambiguous (e.g., a `VARINT` could be an `int32`, `uint64`, or `bool`), this module generates a list of potential interpretations.

*   **Heuristics**: It intelligently suppresses redundant information, such as hiding unsigned integer results if they are identical to the signed interpretation.
*   **Length-Delimited Logic**: For `LENDELIM` fields, it attempts to recursively call `decodeProto` to find nested messages, falling back to UTF-8 strings or raw hex bytes.

For details, see [Field-Type Decoder (protobufPartDecoder)](#3.2).

**Sources:** [src/protobufPartDecoder.jsx:11-133]()

---

## 3.3 Varint Utilities (varintUtils)

Varints are the foundation of Protobuf encoding. The `varintUtils.js` module implements the LEB128 (Little Endian Base 128) decoding algorithm.

*   **Precision**: It uses the `JSBI` library to handle 64-bit integers that exceed JavaScript's `Number.MAX_SAFE_INTEGER`.
*   **Contract**: The `decodeVarint` function returns both the decoded `value` and the `length` (number of bytes consumed), allowing the `BufferReader` to advance its offset accurately.

For details, see [Varint Utilities (varintUtils)](#3.3).

**Sources:** [src/varintUtils.js:1-32](), [src/protobufDecoder.js:9-14]()

---

## 3.4 Integer & Hex Utilities (intUtils & hexUtils)

The engine relies on specialized utility modules to transform raw buffers into human-readable formats.

*   **intUtils**: Provides logic for ZigZag decoding (`interpretAsSignedType`) and Two's Complement interpretation (`interpretAsTwosComplement`) using `JSBI`.
*   **hexUtils**: Handles the initial ingestion of data, featuring auto-detection for Hex and Base64 strings, as well as formatting tools like `bufferToPrettyHex` for the UI.

For details, see [Integer Interpretation Utilities (intUtils & hexUtils)](#3.4).

**Sources:** [src/intUtils.js:1-25](), [src/hexUtils.js:1-55]()

---

## Decoding Logic Mapping

| Code Entity | Responsibility | Relevant Wire Types |
| :--- | :--- | :--- |
| `BufferReader` | Offset management and gRPC header skipping | All |
| `decodeVarint` | LEB128 decoding to `JSBI` objects | `VARINT`, Tags |
| `decodeProto` | Main loop; tag/type splitting | All |
| `interpretAsSignedType` | ZigZag decoding (sint32/sint64) | `VARINT` |
| `bufferLeToBeHex` | Endianness conversion for display | `FIXED32`, `FIXED64` |

**Sources:** [src/protobufDecoder.js:101-114](), [src/varintUtils.js:5-8](), [src/intUtils.js:5-10]()

---

# Page: Wire-Format Parser (protobufDecoder)

# Wire-Format Parser (protobufDecoder)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/protobufDecoder.js](src/protobufDecoder.js)
- [src/protobufDecoder.test.js](src/protobufDecoder.test.js)

</details>



The `protobufDecoder` module is the core engine responsible for parsing raw binary buffers into structured Protobuf segments. It operates at the wire-format level, identifying field tags, wire types, and extracting the underlying data for further interpretation.

## The BufferReader Class

The `BufferReader` class encapsulates a binary buffer and maintains a stateful `offset` to track the current parsing position. It provides high-level methods to consume data while performing safety checks.

### Key Methods and State
*   **`offset`**: An integer tracking the current byte position in the buffer [[src/protobufDecoder.js:6-6]]().
*   **`readVarInt()`**: Utilizes `decodeVarint` to read a LEB128 encoded integer and advances the offset by the number of bytes consumed [[src/protobufDecoder.js:9-14]]().
*   **`readBuffer(length)`**: Extracts a slice of the buffer. It calls `checkByte(length)` first to ensure sufficient data exists [[src/protobufDecoder.js:16-22]]().
*   **`checkpoint()` / `resetToCheckpoint()`**: Used for error recovery. `checkpoint` saves the current `offset`, and `resetToCheckpoint` restores it if a parsing error occurs (e.g., incomplete message) [[src/protobufDecoder.js:56-62]]().

**Sources:**
* [src/protobufDecoder.js:3-63]()

---

## The decodeProto Function

The `decodeProto` function is the entry point for parsing a buffer. It returns an object containing an array of `parts` (decoded segments) and any `leftOver` bytes that could not be parsed [[src/protobufDecoder.js:73-135]]().

### Data Flow and Parsing Loop

The function follows a strict sequence to handle various Protobuf delivery formats:

1.  **gRPC Header Detection**: Calls `trySkipGrpcHeader()` to check if the buffer starts with a gRPC frame (1-byte compression flag + 4-byte message length). If the length header is valid, it skips these 5 bytes [[src/protobufDecoder.js:25-38]]().
2.  **Streaming Mode (parseDelimited)**: If `parseDelimited` is true, the function expects a Varint indicating the length of the subsequent message before parsing the fields [[src/protobufDecoder.js:86-97]]().
3.  **Tag Parsing**: For every field, it reads a Varint (`indexType`). It uses bitwise operations to extract the metadata:
    *   **Wire Type**: `indexType & 0b111` (lower 3 bits) [[src/protobufDecoder.js:101-101]]().
    *   **Field Index**: `indexType >> 3` (remaining bits) [[src/protobufDecoder.js:102-102]]().

### Implementation Diagram: decodeProto Logic

This diagram maps the logical flow of the `decodeProto` function to the internal `BufferReader` operations.

```mermaid
graph TD
    subgraph "decodeProto(buffer, parseDelimited)"
        A["Start"] --> B["reader.trySkipGrpcHeader()"]
        B --> C{"reader.leftBytes() > 0?"}
        C -- "Yes" --> D["reader.checkpoint()"]
        D --> E{"parseDelimited && msgEnd?"}
        E -- "Yes" --> F["Read MSG_LEN_DELIMITER"]
        F --> G["Read Tag (indexType)"]
        E -- "No" --> G
        G --> H["Extract Type & Index"]
        H --> I{ "Switch on Wire Type" }
        I -- "TYPES.VARINT" --> J["reader.readVarInt()"]
        I -- "TYPES.LENDELIM" --> K["Read Length + reader.readBuffer(L)"]
        I -- "TYPES.FIXED32/64" --> L["reader.readBuffer(4/8)"]
        J --> M["Push to parts[]"]
        K --> M
        L --> M
        M --> C
        C -- "No / Error" --> N["reader.resetToCheckpoint()"]
        N --> O["Return {parts, leftOver}"]
    end
```

**Sources:**
* [src/protobufDecoder.js:73-135]()
* [src/protobufDecoder.js:25-38]()

---

## Wire Type Enumeration (TYPES)

The decoder recognizes the standard Protobuf wire types, plus a custom internal type for length delimiters used in streaming or gRPC.

| Constant | Value | Description |
| :--- | :--- | :--- |
| `VARINT` | `0` | Variable-length integer (int32, int64, bool, enum, etc.) [[src/protobufDecoder.js:67-67]]() |
| `FIXED64` | `1` | 8-byte fixed data (double, fixed64, sfixed64) [[src/protobufDecoder.js:68-68]]() |
| `LENDELIM` | `2` | Length-delimited (string, bytes, embedded messages, packed repeated fields) [[src/protobufDecoder.js:69-69]]() |
| `FIXED32` | `5` | 4-byte fixed data (float, fixed32, sfixed32) [[src/protobufDecoder.js:70-70]]() |
| `MSG_LEN_DELIMITER` | `-1` | Internal type for the length prefix in delimited streams [[src/protobufDecoder.js:66-66]]() |

**Sources:**
* [src/protobufDecoder.js:65-71]()
* [src/protobufDecoder.test.js:124-134]()

---

## Error Recovery and Leftovers

The parser is designed to be resilient against malformed or truncated data.

1.  **Checkpoints**: At the start of every field iteration, `reader.checkpoint()` is called [[src/protobufDecoder.js:84-84]]().
2.  **Try-Catch Block**: If `readBuffer` throws an "Not enough bytes left" error [[src/protobufDecoder.js:47-53]()] or an unknown wire type is encountered [[src/protobufDecoder.js:115-115]](), the execution jumps to the `catch` block.
3.  **State Reset**: The `reader.resetToCheckpoint()` call restores the offset to the last successfully parsed field boundary [[src/protobufDecoder.js:128-128]]().
4.  **Leftover Capture**: Any remaining bytes from the checkpoint to the end of the buffer are returned in the `leftOver` property [[src/protobufDecoder.js:133-133]]().

### Entity Mapping: Parser Components

The following diagram bridges the conceptual "Wire Format" components to the specific code entities in `protobufDecoder.js`.

```mermaid
graph LR
    subgraph "Wire Format Concepts"
        Tag["Field Tag"]
        Payload["Field Payload"]
        Prefix["gRPC/Delimited Prefix"]
    end

    subgraph "Code Entities (src/protobufDecoder.js)"
        direction TB
        BR["BufferReader Class"]
        DP["decodeProto Function"]
        VAR["TYPES.VARINT"]
        LEN["TYPES.LENDELIM"]
    end

    Tag -->|Parsed by| DP
    Payload -->|Consumed by| BR
    Prefix -->|Detected by| DP
    VAR -.->|Wire Type 0| DP
    LEN -.->|Wire Type 2| DP
    DP -->|Uses| BR
```

**Sources:**
* [src/protobufDecoder.js:3-135]()
* [src/protobufDecoder.test.js:116-121]()

---

# Page: Field-Type Decoder (protobufPartDecoder)

# Field-Type Decoder (protobufPartDecoder)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/protobufPartDecoder.jsx](src/protobufPartDecoder.jsx)
- [src/protobufPartDecoder.test.js](src/protobufPartDecoder.test.js)
- [vite.config.js](vite.config.js)

</details>



The `protobufPartDecoder.jsx` module is responsible for the second stage of the decoding pipeline. After the wire-format parser identifies a field's wire type and raw buffer, this module interprets that data into multiple potential scalar types. Because Protobuf is not self-describing regarding specific scalar types (e.g., distinguishing an `int32` from a `float`), this decoder generates a list of "candidates" for the user to evaluate.

## Interpretation Logic by Wire Type

The decoder provides specific functions for each Protobuf wire type to transform raw bytes into human-readable formats.

### FIXED32 (4 Bytes)
The `decodeFixed32` function interprets a 4-byte buffer as an integer, an unsigned integer, and a single-precision float [src/protobufPartDecoder.jsx:5-21]().

*   **int**: Read using `readInt32LE` [src/protobufPartDecoder.jsx:7]().
*   **uint**: Read using `readUInt32LE` [src/protobufPartDecoder.jsx:8](). It is only included in the results if it differs from the signed integer value [src/protobufPartDecoder.jsx:14-16]().
*   **float**: Read using `readFloatLE` [src/protobufPartDecoder.jsx:6]().

### FIXED64 (8 Bytes)
The `decodeFixed64` function handles 8-byte buffers, supporting 64-bit precision through the `JSBI` library [src/protobufPartDecoder.jsx:23-39]().

*   **double**: Read using `readDoubleLE` [src/protobufPartDecoder.jsx:24]().
*   **uint**: The buffer is converted from Little-Endian to Big-Endian hex, then parsed into a `JSBI` BigInt [src/protobufPartDecoder.jsx:25]().
*   **int**: Derived by interpreting the `uint` value as a Two's Complement 64-bit signed integer [src/protobufPartDecoder.jsx:26]().

### VARINT (Variable Length)
The `decodeVarintParts` function takes a varint value (already decoded from LEB128) and attempts to find common interpretations [src/protobufPartDecoder.jsx:41-59]().

*   **uint**: The raw magnitude of the varint [src/protobufPartDecoder.jsx:44]().
*   **int8/16/32/64**: The decoder iterates through standard bit widths (8, 16, 32, 64) and applies Two's Complement interpretation [src/protobufPartDecoder.jsx:46-51]().
*   **sint**: Interprets the value using ZigZag decoding via `interpretAsSignedType` [src/protobufPartDecoder.jsx:53-56]().

### LENDELIM (Length-Delimited)
The `decodeStringOrBytes` function attempts to resolve length-delimited fields into readable strings [src/protobufPartDecoder.jsx:61-71]().

*   **UTF-8 String**: It uses the browser's `TextDecoder` with `{ fatal: true }`. If the bytes are valid UTF-8, it returns a "string" type [src/protobufPartDecoder.jsx:65-67]().
*   **Bytes**: If `TextDecoder` throws an error (invalid UTF-8), it falls back to a "bytes" type, formatting the output as a space-separated hex string via `bufferToPrettyHex` [src/protobufPartDecoder.jsx:69]().

**Sources:** [src/protobufPartDecoder.jsx:1-71](), [src/protobufPartDecoder.test.js:9-107]()

## Candidate Generation and Heuristics

The decoder employs heuristics to reduce UI clutter by suppressing redundant information.

### Redundancy Suppression
For integer types, the decoder compares the signed and unsigned interpretations. If the values are identical (which occurs when the most significant bit is not set), the `uint` candidate is omitted to avoid showing the same number twice [src/protobufPartDecoder.jsx:14-16](), [src/protobufPartDecoder.jsx:32-34]().

### Data Flow Diagram: Byte Interpretation
This diagram illustrates how a raw buffer is routed through the `protobufPartDecoder.jsx` functions to produce candidate types.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw Field Bytes"]
        Out["UI Candidate List"]
    end

    subgraph "Code Entity Space (protobufPartDecoder.jsx)"
        F32["decodeFixed32(value)"]
        F64["decodeFixed64(value)"]
        VAR["decodeVarintParts(value)"]
        STR["decodeStringOrBytes(value)"]
        
        JSBI_INT["interpretAsTwosComplement"]
        JSBI_SINT["interpretAsSignedType"]
    end

    Input --> F32
    Input --> F64
    Input --> VAR
    Input --> STR

    VAR --> JSBI_INT
    VAR --> JSBI_SINT
    F64 --> JSBI_INT

    F32 --> Out
    F64 --> Out
    VAR --> Out
    STR --> Out
```
**Sources:** [src/protobufPartDecoder.jsx:5](), [src/protobufPartDecoder.jsx:23](), [src/protobufPartDecoder.jsx:41](), [src/protobufPartDecoder.jsx:61]()

## Implementation Details

### Dependency Usage
The decoder relies on `JSBI` for arbitrary-precision arithmetic, which is critical for handling 64-bit integers that exceed JavaScript's `Number.MAX_SAFE_INTEGER` [src/protobufPartDecoder.jsx:1]().

### Comparison Table: Decoder Outputs

| Function | Input Source | Primary Types | Secondary/Conditional Types |
| :--- | :--- | :--- | :--- |
| `decodeFixed32` | 4-byte Buffer | `int`, `float` | `uint` (if MSB set) |
| `decodeFixed64` | 8-byte Buffer | `int`, `double` | `uint` (if MSB set) |
| `decodeVarintParts` | String (BigInt) | `uint` | `int8/16/32/64`, `sint` |
| `decodeStringOrBytes` | Buffer | `string` | `bytes` (if UTF-8 fails) |

**Sources:** [src/protobufPartDecoder.jsx:10-20](), [src/protobufPartDecoder.jsx:28-38](), [src/protobufPartDecoder.jsx:42-58](), [src/protobufPartDecoder.jsx:62-70]()

### Logic Flow for String vs. Bytes
The fallback mechanism for length-delimited fields ensures that binary data is still visible even if it cannot be rendered as text.

```mermaid
flowchart TD
    Start["decodeStringOrBytes(value)"] --> IsEmpty{"value.length == 0?"}
    IsEmpty -- "Yes" --> RetEmpty["Type: 'string|bytes', Value: ''"]
    IsEmpty -- "No" --> TryUTF8["TextDecoder('utf-8', {fatal: true})"]
    TryUTF8 -- "Success" --> RetString["Type: 'string', Value: decodedText"]
    TryUTF8 -- "Error (Invalid UTF-8)" --> RetBytes["Type: 'bytes', Value: bufferToPrettyHex(value)"]
```
**Sources:** [src/protobufPartDecoder.jsx:61-71](), [src/protobufPartDecoder.test.js:79-107]()

---

# Page: Varint Utilities (varintUtils)

# Varint Utilities (varintUtils)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/varintUtils.js](src/varintUtils.js)
- [src/varintUtils.test.js](src/varintUtils.test.js)

</details>



The `varintUtils` module provides the core implementation for decoding Base 128 Varints (Variable-length Integers), which are the fundamental encoding format for integers in Protocol Buffers. This utility ensures that integers of arbitrary size (up to 64-bit) are handled with full precision by leveraging the `JSBI` library.

## LEB128 Decoding Algorithm

The module implements the Little-Endian Base 128 (LEB128) algorithm. In this format, each byte in the varint, except the last byte, has the most significant bit (MSB) set to `1` to indicate that further bytes follow. The lower 7 bits of each byte are used to store the two's complement representation of the number in groups of 7 bits, least significant group first [src/varintUtils.js:8-19]().

### Precision with JSBI
Since JavaScript's native `Number` type cannot safely represent integers above $2^{53} - 1$, this project uses the `JSBI` (JavaScript BigInt) library to maintain 64-bit precision [src/varintUtils.js:1](). Every arithmetic operation during the decoding process is performed using `JSBI` methods to avoid precision loss [src/varintUtils.js:15-18]().

### The Continuation-Bit Loop
The decoding process occurs within a `do...while` loop that inspects the MSB of each byte:

1.  **Bitmasking**: The code extracts the 7 data bits using a bitwise AND with `0x7f` [src/varintUtils.js:16]().
2.  **Shifting**: Instead of bitwise shifts (which in JS are limited to 32-bit signed integers), the code calculates a `multiplier` by raising 2 to the power of the current `shift` value using `JSBI.exponentiate` [src/varintUtils.js:15]().
3.  **Accumulation**: The result is accumulated into the `res` variable using `JSBI.add` [src/varintUtils.js:18]().
4.  **Termination**: The loop continues as long as the current byte is greater than or equal to `0x80` (meaning the MSB is set) [src/varintUtils.js:19]().

### Bounds Checking
To prevent infinite loops or memory access errors on malformed input, the function performs a bounds check against the `buffer.length` at the start of every iteration [src/varintUtils.js:9-11](). If the `offset` exceeds the buffer before the continuation bit is cleared, a `RangeError` is thrown [src/varintUtils.js:10]().

**Sources:**
- [src/varintUtils.js:1-26]()
- [src/varintUtils.test.js:23-27]()

---

## Data Flow and Logic

The following diagram illustrates the transformation from a raw byte buffer to a structured `JSBI` result.

### Varint Decoding Process
```mermaid
graph TD
    subgraph "Input Space"
        BUF["buffer (Uint8Array)"]
        OFF["offset (Integer)"]
    end

    subgraph "decodeVarint Logic"
        START["Start Loop"] --> CHECK{"offset < buffer.length?"}
        CHECK -- "No" --> ERR["throw RangeError"]
        CHECK -- "Yes" --> READ["byte = buffer[offset++]"]
        READ --> CALC["Value = (byte & 0x7f) * (2^shift)"]
        CALC --> ACC["res = JSBI.add(res, Value)"]
        ACC --> SHIFT["shift += 7"]
        SHIFT --> CONT{"byte >= 0x80?"}
        CONT -- "Yes" --> CHECK
        CONT -- "No" --> RETURN["Return { value, length }"]
    end

    subgraph "Output Space"
        VAL["value: JSBI BigInt"]
        LEN["length: shift / 7"]
    end

    BUF & OFF --> START
    RETURN --> VAL & LEN
```
**Sources:**
- [src/varintUtils.js:3-25]()

---

## The decodeVarint Contract

The function `decodeVarint(buffer, offset)` follows a specific return contract to allow the caller (typically `BufferReader` in `protobufDecoder.js`) to advance its internal pointer correctly.

| Property | Type | Description |
| :--- | :--- | :--- |
| `value` | `JSBI` object | The decoded integer value as a BigInt. |
| `length` | `number` | The number of bytes consumed from the buffer (calculated as `shift / 7`). |

### Code Entity Mapping
This diagram maps the natural language requirements of Varint decoding to the specific code entities in `varintUtils.js`.

```mermaid
graph LR
    subgraph "Requirement"
        PREC["64-bit Precision"]
        STREAM["Stream Consumption"]
        ALGO["LEB128 Logic"]
    end

    subgraph "Code Entity"
        JSBI_LIB["JSBI (Library)"]
        DV_FUNC["decodeVarint (Function)"]
        RET_OBJ["Return Object {value, length}"]
    end

    PREC --- JSBI_LIB
    STREAM --- RET_OBJ
    ALGO --- DV_FUNC

    DV_FUNC --> JSBI_LIB
    DV_FUNC -. "returns" .-> RET_OBJ
```

### Usage Examples
The utility is tested against standard Protobuf scenarios, including multi-byte integers and offset-based decoding.

*   **Multi-byte**: Decoding `AC 02` starting at index 0 results in `300` (length 2) [src/varintUtils.test.js:7-12]().
*   **Offset**: Decoding `AC 02` starting at index 1 results in `2` (length 1) because the continuation bit logic restarts [src/varintUtils.test.js:16-20]().

**Sources:**
- [src/varintUtils.js:21-25]()
- [src/varintUtils.test.js:5-28]()

---

# Page: Integer Interpretation Utilities (intUtils & hexUtils)

# Integer Interpretation Utilities (intUtils & hexUtils)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hexUtils.js](src/hexUtils.js)
- [src/hexUtils.test.js](src/hexUtils.test.js)
- [src/intUtils.js](src/intUtils.js)
- [src/intUtils.test.js](src/intUtils.test.js)

</details>



This section documents the utility modules responsible for low-level data transformation. These utilities bridge the gap between raw binary input (hex/base64) and human-readable numeric representations, specifically handling Protobuf-specific encoding schemes like ZigZag and Two's Complement.

## hexUtils.js: Input Normalization and Formatting

`hexUtils.js` provides the entry point for raw data into the application. It handles the detection of input formats (Hexadecimal vs. Base64) and provides formatting helpers for the UI.

### Input Parsing Logic
The `parseInput` function serves as the primary gateway for user data. It performs several normalization steps before converting the string into a `Buffer`:
1.  **Whitespace Removal**: All spaces, newlines, and tabs are stripped [src/hexUtils.js:4-4]().
2.  **Prefix Stripping**: It removes `0x` prefixes commonly found in hex dumps [src/hexUtils.js:5-5]().
3.  **Format Detection**: It uses `isHex` to check if the string contains only valid hex characters (`0-9`, `a-f`). If valid, it parses as hex; otherwise, it falls back to Base64 [src/hexUtils.js:6-10]().

### Endianness and Display
*   **`bufferLeToBeHex(buffer)`**: Converts a Little-Endian buffer into a Big-Endian hexadecimal string. This is particularly useful for displaying `FIXED32` and `FIXED64` values where the wire format is Little-Endian [src/hexUtils.js:23-34]().
*   **`bufferToPrettyHex(b)`**: Formats a buffer into space-separated, two-character hex segments (e.g., `00 01 02 aa`) for use in the UI [src/hexUtils.js:36-36]().

### Data Flow: Raw Input to Buffer
The following diagram illustrates how `parseInput` transforms various string formats into a standardized `Buffer` object.

**Input Parsing Flow**
```mermaid
graph TD
    subgraph "Natural Language / UI Space"
        UserString["User Input String"]
    end

    subgraph "Code Entity Space (hexUtils.js)"
        parseInput["parseInput(input)"]
        isHex["isHex(normalizedHexInput)"]
        BufferHex["Buffer.from(input, 'hex')"]
        BufferB64["Buffer.from(input, 'base64')"]
    end

    UserString --> parseInput
    parseInput -->|"replace whitespace & 0x"| isHex
    isHex -->|true| BufferHex
    isHex -->|false| BufferB64
```
**Sources:** [src/hexUtils.js:3-21](), [src/hexUtils.test.js:3-42]()

---

## intUtils.js: Integer Interpretation

`intUtils.js` handles the mathematical conversion of unsigned integers (retrieved from Varints) into signed formats. Because Protobuf supports 64-bit integers, all operations use the `JSBI` library to maintain precision beyond JavaScript's safe integer limit [src/intUtils.js:1-1]().

### ZigZag Encoding (`interpretAsSignedType`)
ZigZag encoding maps signed integers to unsigned integers so that numbers with small absolute values (like -1) have small varint encoded lengths. `interpretAsSignedType` implements the inverse of this mapping [src/intUtils.js:3-15]().

The implementation uses a simplified formula:
*   **Even inputs**: Positive values, calculated as `n / 2` [src/intUtils.js:7-8]().
*   **Odd inputs**: Negative values, calculated as `-1 * (n + 1) / 2` [src/intUtils.js:9-13]().

### Two's Complement (`interpretAsTwosComplement`)
This utility converts a standard unsigned bit representation into a signed integer based on a specified bit width (e.g., 32 or 64 bits).

1.  **Sign Detection**: It checks the most significant bit by performing a `signedRightShift` by `bits - 1` [src/intUtils.js:18-21]().
2.  **Conversion**: If the sign bit is set, it subtracts $2^{bits}$ from the value to calculate the negative equivalent [src/intUtils.js:23-23]().

### Mathematical Interpretation Logic
The following diagram maps the mathematical concepts to the specific `JSBI` operations used in the codebase.

**Integer Interpretation Logic**
```mermaid
graph LR
    subgraph "Mathematical Concept"
        ZigZag["ZigZag (sint32/sint64)"]
        TwosComp["Two's Complement"]
    end

    subgraph "Code Entity Space (intUtils.js)"
        interpretAsSignedType["interpretAsSignedType(n)"]
        interpretAsTwosComplement["interpretAsTwosComplement(n, bits)"]
        JSBI_And["JSBI.bitwiseAnd"]
        JSBI_Shift["JSBI.signedRightShift"]
    end

    ZigZag --> interpretAsSignedType
    TwosComp --> interpretAsTwosComplement
    interpretAsSignedType -->|Checks LSB| JSBI_And
    interpretAsTwosComplement -->|Checks MSB| JSBI_Shift
```
**Sources:** [src/intUtils.js:3-27](), [src/intUtils.test.js:4-44]()

---

## Summary of Key Functions

| Function | File | Purpose |
| :--- | :--- | :--- |
| `parseInput` | `hexUtils.js` | Normalizes input and auto-detects Hex vs Base64 [src/hexUtils.js:3-11](). |
| `bufferLeToBeHex` | `hexUtils.js` | Reverses endianness for hex string display [src/hexUtils.js:23-34](). |
| `interpretAsSignedType` | `intUtils.js` | Decodes ZigZag encoded values into signed `JSBI` integers [src/intUtils.js:3-15](). |
| `interpretAsTwosComplement` | `intUtils.js` | Converts unsigned values to signed via Two's Complement logic [src/intUtils.js:17-27](). |

**Sources:** [src/hexUtils.js:1-37](), [src/intUtils.js:1-27]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [src/hexUtils.js](src/hexUtils.js)
- [src/hexUtils.test.js](src/hexUtils.test.js)
- [src/intUtils.js](src/intUtils.js)
- [src/protobufDecoder.js](src/protobufDecoder.js)
- [src/protobufPartDecoder.jsx](src/protobufPartDecoder.jsx)
- [src/protobufPartDecoder.test.js](src/protobufPartDecoder.test.js)
- [src/varintUtils.js](src/varintUtils.js)
- [vite.config.js](vite.config.js)

</details>



This glossary defines technical terms, Protobuf wire-format concepts, and codebase-specific entities used within the `protobuf-decoder` project.

## Codebase Entities & Logic

This section maps internal software components to their specific roles in the decoding pipeline.

### System Mapping: Data Flow to Code Entities

The following diagram illustrates how raw input transitions through the codebase to become a structured UI display.

**Input Processing and Decoding Flow**
```mermaid
graph TD
  subgraph "Natural Language Space"
    Input["Raw Hex/Base64 String"]
    Wire["Wire-Format Structure"]
    Interpret["Type Interpretation"]
    Display["UI Table"]
  end

  subgraph "Code Entity Space"
    parseInput["hexUtils.js: parseInput()"]
    decodeProto["protobufDecoder.js: decodeProto()"]
    BufferReader["protobufDecoder.js: BufferReader"]
    decodePart["protobufPartDecoder.jsx: decodeVarintParts / decodeFixed32"]
    ProtobufDisplay["ProtobufDisplay.jsx"]
  end

  Input --> parseInput
  parseInput -->|"Returns Buffer"| decodeProto
  decodeProto -->|"Uses"| BufferReader
  decodeProto -->|"Produces Parts"| decodePart
  decodePart -->|"Heuristics"| ProtobufDisplay
```
**Sources:** [src/hexUtils.js:3-11](), [src/protobufDecoder.js:73-135](), [src/protobufPartDecoder.jsx:5-59]()

### Core Definitions

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **BufferReader** | A stateful wrapper around a `Buffer` that maintains an `offset` and provides methods for sequential reading. | [src/protobufDecoder.js:3-63]() |
| **Checkpoint** | A mechanism in `BufferReader` to save the current `offset`, allowing the parser to roll back if a decoding branch fails. | [src/protobufDecoder.js:56-62]() |
| **JSBI** | A JavaScript BigInt library used to handle 64-bit integers with precision, as standard JS Numbers lose precision above $2^{53}-1$. | [package-lock.json:12-12](), [src/varintUtils.js:1-25]() |
| **Two's Complement** | A mathematical operation on binary numbers used to represent signed integers. Implemented to interpret unsigned wire values as potential signed ints. | [src/intUtils.js:17-27]() |
| **ZigZag Encoding** | (Referred to as `sint` in code) A method of mapping signed integers to unsigned integers so that small negative numbers have small varint encodings. | [src/intUtils.js:3-15]() |

**Sources:** [src/protobufDecoder.js:3-63](), [src/varintUtils.js:1-25](), [src/intUtils.js:3-27]()

---

## Protobuf Wire-Format Concepts

These terms refer to the underlying Google Protocol Buffers specification as implemented in this decoder.

### Wire Types (TYPES)
The decoder identifies the "Wire Type" from the lower 3 bits of the tag.

| Type Constant | Value | Description |
|:---|:---|:---|
| `VARINT` | 0 | Variable-length integer (1-10 bytes). |
| `FIXED64` | 1 | 8-byte fixed length (double, int64, fixed64). |
| `LENDELIM` | 2 | Length-delimited (strings, bytes, embedded messages). |
| `FIXED32` | 5 | 4-byte fixed length (float, int32, fixed32). |
| `MSG_LEN_DELIMITER` | -1 | Internal type for gRPC or length-prefixed stream delimiters. |

**Sources:** [src/protobufDecoder.js:65-71]()

### Tag Decoding Logic
Every field in a protobuf message starts with a key, which is a varint representing `(field_number << 3) | wire_type`.

**Tag Parsing Diagram**
```mermaid
graph LR
  subgraph "Bitwise Operations"
    Tag["Varint Tag"]
    Type["indexType & 0b111"]
    Index["indexType >> 3"]
  end

  subgraph "Code Implementation"
    readVarInt["BufferReader.readVarInt()"]
    decodeProtoLogic["decodeProto() logic"]
  end

  Tag --> readVarInt
  readVarInt --> decodeProtoLogic
  decodeProtoLogic --> Type
  decodeProtoLogic --> Index
```
**Sources:** [src/protobufDecoder.js:99-102]()

---

## Technical Abbreviations & Utilities

### Decoding Utilities

*   **LEB128**: Little-Endian Base 128, the algorithm used for `varint` encoding. The decoder loops until a byte with the high bit (0x80) unset is found.
    *   *Implementation:* [src/varintUtils.js:3-25]()
*   **gRPC Header**: A 5-byte prefix (1 byte compression flag + 4 bytes length) sometimes found in gRPC frames. The decoder attempts to skip this automatically.
    *   *Implementation:* [src/protobufDecoder.js:25-38]()
*   **LENDELIM Heuristics**: Length-delimited fields are first attempted to be decoded as UTF-8 strings. If the `TextDecoder` fails (invalid sequences), the system falls back to a hex "bytes" display.
    *   *Implementation:* [src/protobufPartDecoder.jsx:61-71]()

### Endianness Handling
Protobuf uses **Little-Endian** for fixed32 and fixed64 types. The utility `bufferLeToBeHex` is used to reverse these bytes for a more human-readable "Big-Endian" hex string when displaying large integers.

**Sources:** [src/hexUtils.js:23-34](), [src/protobufPartDecoder.jsx:5-39]()