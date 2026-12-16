<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/FastUI · page 2 Core Concepts · fetched 2026-11-25 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/npm-fastui/src/models.d.ts](src/npm-fastui/src/models.d.ts)
- [src/python-fastui/fastui/components/__init__.py](src/python-fastui/fastui/components/__init__.py)

</details>



FastUI is a framework that allows Python developers to build web application user interfaces using declarative Python code. This page provides an overview of the fundamental concepts that form the foundation of the FastUI system. As a parent page, it introduces core architectural pillars at a high level. For detailed technical specifications, refer to the child sections below.

## 2.1. Python Components

FastUI user interfaces are constructed from declarative Python components that inherit from Pydantic's `BaseModel`. Each component defines a strict schema with a literal `type` field that acts as a discriminator for serialization and deserialization. The collection of all supported components is unified under the `AnyComponent` type using Pydantic's discriminated union feature.

For details, see [Python Components](#2.1).

Sources: [src/python-fastui/fastui/components/__init__.py:29-80](), [src/python-fastui/fastui/components/__init__.py:600-635]()

## 2.2. TypeScript Interfaces

To maintain end-to-end type safety between the Python backend and the React frontend, FastUI converts its Pydantic component definitions into TypeScript interfaces. This synchronization is driven by code generation scripts that parse the Python models and output TypeScript definitions into `models.d.ts`.

For details, see [TypeScript Interfaces](#2.2).

```mermaid
classDiagram
    class PythonModels {
        "BaseModel"
        "AnyComponent"
        "src/python-fastui/fastui/components/__init__.py"
    }
    class GeneratorScript {
        "generate_typescript.py"
    }
    class TypeScriptDefinitions {
        "FastProps"
        "AnyEvent"
        "src/npm-fastui/src/models.d.ts"
    }
    PythonModels --> GeneratorScript : "schema source"
    GeneratorScript --> TypeScriptDefinitions : "outputs"
```
Sources: [src/npm-fastui/src/models.d.ts:1-60](), [src/python-fastui/fastui/components/__init__.py:73-80]()

## 2.3. Component Rendering

Frontend rendering is executed in React via packages such as `@pydantic/fastui` and `@pydantic/fastui-bootstrap`. The React application utilizes a component dispatch registry and custom rendering hooks to map incoming JSON component descriptions to concrete DOM elements, handling class name customization and fallback behaviors for `Custom` components.

For details, see [Component Rendering](#2.3).

Sources: [src/npm-fastui-bootstrap/src/index.tsx:11-167]()

## 2.4. Event System

Interactivity and navigation in FastUI are driven by a unified event system. User actions on components like buttons and links trigger events (`PageEvent`, `GoToEvent`, `BackEvent`, `AuthEvent`) which are intercepted and processed by frontend event handling contexts and navigation hooks.

For details, see [Event System](#2.4).

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Event Interaction Domain"]
        UserClick["User Click Action"]
        NavTrigger["Navigation Trigger"]
    end

    subgraph CodeEntitySpace["Event Entities & Handlers"]
        AnyEvent["AnyEvent union in src/npm-fastui/src/models.d.ts"]
        PageEvt["PageEvent in src/python-fastui/fastui/events.py"]
        GoToEvt["GoToEvent in src/python-fastui/fastui/events.py"]
        BackEvt["BackEvent in src/python-fastui/fastui/events.py"]
        AuthEvt["AuthEvent in src/python-fastui/fastui/events.py"]
    end

    UserClick --> NavTrigger
    NavTrigger --> AnyEvent
    AnyEvent --> PageEvt
    AnyEvent --> GoToEvt
    AnyEvent --> BackEvt
    AnyEvent --> AuthEvt
```
Sources: [src/npm-fastui/src/models.d.ts:59-242](), [src/python-fastui/fastui/components/__init__.py:223-242]()

---

