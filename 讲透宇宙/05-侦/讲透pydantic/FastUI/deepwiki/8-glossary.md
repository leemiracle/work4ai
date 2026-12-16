<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/FastUI · page 8 Glossary · fetched 2026-11-25 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/npm-fastui/src/models.d.ts](src/npm-fastui/src/models.d.ts)
- [src/python-fastui/fastui/components/__init__.py](src/python-fastui/fastui/components/__init__.py)
- [src/python-fastui/fastui/events.py](src/python-fastui/fastui/events.py)

</details>



## Purpose and Scope

This section defines codebase-specific terms, domain jargon, architectural abbreviations, and key identifiers used across the FastUI Python backend and TypeScript/React frontend. It serves as a reference manual for developers navigating the repository's data structures, component hierarchies, event dispatchers, and build toolchains.

---

## 1. Core Component and Type Definitions

### AnyComponent
`AnyComponent` is a Pydantic discriminated union defined in Python that aggregates every available UI component model in FastUI (such as `Text`, `Div`, `Table`, `ModelForm`, etc.) [src/python-fastui/fastui/components/__init__.py:30-71](). It uses the component's `type` field as the discriminator so that Python objects serialize into polymorphic JSON payloads that the React frontend can reliably parse and dispatch.

### FastProps
`FastProps` is the TypeScript type definition equivalent to Python's `AnyComponent` [src/npm-fastui/src/models.d.ts:7-43](). Generated automatically via JSON schema conversion, `FastProps` defines the union of all valid component interface types accepted by the React rendering engine.

### ClassName / ClassNameField
`ClassName` (TypeScript) and `ClassNameField` (Python) represent flexible CSS class specifications. They accept either a raw `string`, an array of strings/objects (`ClassName[]`), or a dictionary mapping class names to boolean inclusion flags (`{[k: string]: boolean}`) [src/npm-fastui/src/models.d.ts:44-49](). This allows conditional class generation from both backend Python models and frontend React components.

```mermaid
graph TD
    subgraph "Python Entity Space"
        AC["AnyComponent"]
        CN["ClassNameField"]
    end

    subgraph "Serialization & Schema Space"
        JS["json_schema.py"]
    end

    subgraph "TypeScript Entity Space"
        FP["FastProps"]
        CName["ClassName"]
    end

    AC -->| "serialized via" | JS
    CN -->| "mapped to" | CName
    JS -->| "generates" | FP

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: Mapping Python component types to TypeScript interfaces.*

Sources:
- `src/python-fastui/fastui/components/__init__.py:30-71`()
- `src/npm-fastui/src/models.d.ts:7-49`()

---

## 2. Event System and Data Loading

### AnyEvent
`AnyEvent` is a discriminated union of all client-side and server-side event types that can be triggered by user interactions (such as button clicks or link selections) [src/python-fastui/fastui/events.py:39](). It comprises:
- `PageEvent`: Triggers component tree updates or path changes within the application state.
- `GoToEvent`: Navigates to a specific URL or external target [src/python-fastui/fastui/events.py:20-25]().
- `BackEvent`: Triggers a browser history rollback [src/python-fastui/fastui/events.py:28-29]().
- `AuthEvent`: Modifies authentication state by updating or clearing tokens [src/python-fastui/fastui/events.py:32-36]().

```mermaid
graph TD
    subgraph "Event Dispatch Space"
        AE["AnyEvent"]
        PE["PageEvent"]
        GTE["GoToEvent"]
        BE["BackEvent"]
        AUE["AuthEvent"]
    end

    AE -->| "discriminator: type='page'" | PE
    AE -->| "discriminator: type='go-to'" | GTE
    AE -->| "discriminator: type='back'" | BE
    AE -->| "discriminator: type='auth'" | AUE

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: Event hierarchy and discrimination in `AnyEvent`.*

### ServerLoad
`ServerLoad` is a specialized component and architectural pattern used to load dynamic content asynchronously. It establishes a Server-Sent Events (SSE) connection or background fetch to stream component updates from the backend into the active UI tree dynamically.

Sources:
- `src/python-fastui/fastui/events.py:1-42`()
- `src/npm-fastui/src/models.d.ts:59-242`()

---

## 3. Data Display and Forms

### DisplayMode
`DisplayMode` defines formatting rules for how primitive and complex values are rendered in data display components. Supported modes include `'auto'`, `'plain'`, `'datetime'`, `'date'`, `'duration'`, `'as_title'`, `'markdown'`, `'json'`, `'inline_code'`, and `'currency'` [src/npm-fastui/src/models.d.ts:63-73]().

### DisplayLookup
`DisplayLookup` is a utility mechanism used to inspect Python model fields or dictionaries and automatically select appropriate rendering components and `DisplayMode` configurations based on field types.

### ModelForm
`ModelForm` is an automated form generation component that takes a Pydantic model class as input, automatically constructs corresponding form fields (inputs, selects, textareas, booleans), handles server-side validation, and renders the form on the frontend [src/python-fastui/fastui/components/__init__.py:26]().

Sources:
- `src/python-fastui/fastui/components/__init__.py:16-27`()
- `src/npm-fastui/src/models.d.ts:63-87`()

---

## 4. Build Toolchain and Distribution

### json2ts / JSON Schema Generation
The codebase uses Pydantic's JSON schema generation capabilities paired with `json-schema-to-typescript` (`json2ts`) to maintain type parity between Python models and TypeScript interfaces. Generated files (such as `models.d.ts`) must be updated by running FastUI generation commands rather than edited manually [src/npm-fastui/src/models.d.ts:1-5]().

### prebuilt_html
`prebuilt_html` refers to the pre-compiled, bundled production artifact of the React frontend app (`@pydantic/fastui-prebuilt`). It packages all JavaScript, CSS (`main.scss`), and assets into a format that can be embedded directly or served via CDN for Python-only deployments without requiring a separate Node.js build step during normal usage.

Sources:
- `src/npm-fastui/src/models.d.ts:1-5`()