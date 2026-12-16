<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/FastUI · page 3 Component Reference · fetched 2026-11-25 -->

# Component Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/components_list.py](demo/components_list.py)
- [src/python-fastui/fastui/components/__init__.py](src/python-fastui/fastui/components/__init__.py)

</details>



This page provides an overview of the component categories available in FastUI. Components are the building blocks of FastUI applications, defined as Pydantic models in Python (`AnyComponent`) and rendered as React components in the browser. 

For information about how components are defined in Python, see [Python Components](#2.1). For details on how components are rendered in the frontend, see [Component Rendering](#2.3).

## Component System Architecture

The component system bridges the Python backend and React frontend. Python models inherit from `BaseModel` and form the `AnyComponent` discriminated union [src/python-fastui/fastui/components/__init__.py:60-70](). These are serialized to JSON, transferred over HTTP, mapped by type in the React application, and rendered with Bootstrap styling [src/npm-fastui/src/components/index.tsx:94-182](), [src/npm-fastui-bootstrap/src/index.tsx:27-167]().

```mermaid
graph TD
    subgraph PythonBackend["Python Backend"]
        PyDef["c.Button(text='Click')"]
        Serialization["Pydantic JSON Serialization"]
    end
    
    subgraph ReactFrontend["React Frontend"]
        Deserialization["JSON Deserialization"]
        ComponentMapping["Component Type Registry"]
        ReactRender["React Render"]
        BootstrapStyling["Bootstrap Styling"]
    end
    
    PyDef --> Serialization
    Serialization --> Deserialization
    Deserialization --> ComponentMapping
    ComponentMapping --> ReactRender
    ReactRender --> BootstrapStyling
```

Sources: [src/python-fastui/fastui/components/__init__.py:60-70](), [src/npm-fastui/src/components/index.tsx:94-182](), [src/npm-fastui-bootstrap/src/index.tsx:27-167]()

## Component Categories Overview

FastUI organizes components into logical categories spanning text, layout, navigation, forms, displays, and utility behaviors.

```mermaid
classDiagram
    BaseModel <|-- AnyComponent
    AnyComponent <|-- TextComponents
    AnyComponent <|-- LayoutNavigationComponents
    AnyComponent <|-- FormComponents
    AnyComponent <|-- DisplayTableComponents
    AnyComponent <|-- ServerLoadComponent
    
    class AnyComponent {
        +type: str
    }
    
    class TextComponents {
        "Text"
        "Paragraph"
        "Heading"
        "Markdown"
        "Code"
        "Json"
    }
    
    class LayoutNavigationComponents {
        "Page"
        "Div"
        "Modal"
        "Button"
        "Link"
        "Navbar"
        "Footer"
    }
    
    class FormComponents {
        "Form"
        "ModelForm"
        "FormFieldInput"
        "FormFieldBoolean"
    }
    
    class DisplayTableComponents {
        "Table"
        "Display"
        "Details"
        "Pagination"
    }

    class ServerLoadComponent {
        "ServerLoad"
    }
```

Sources: [src/python-fastui/fastui/components/__init__.py:30-71](), [src/npm-fastui/src/models.d.ts:7-43]()

## Natural Language Space to Code Entity Mapping

The following diagram bridges conceptual component names with their concrete Python and TypeScript code entities.

```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
        NC1["Form Component"]
        NC2["Table Component"]
        NC3["Server Load"]
    end
    
    subgraph CodeEntity["Code Entity Space"]
        CE1["fastui.components.forms.Form / ModelForm"]
        CE2["fastui.components.tables.Table"]
        CE3["fastui.components.ServerLoad"]
    end
    
    NC1 --> CE1
    NC2 --> CE2
    NC3 --> CE3
```

Sources: [src/python-fastui/fastui/components/__init__.py:16-27](), [src/python-fastui/fastui/components/forms.py:1-50](), [src/python-fastui/fastui/components/tables.py:1-40]()

---

## 3.1 Form Components

Form components handle user input collection, validation, and submission. They include base container components like `Form` and `ModelForm`, alongside specific input variants such as `FormFieldInput`, `FormFieldBoolean`, `FormFieldSelect`, and `FormFieldFile`.

For detailed information on form fields, validation behavior, and model-driven generation, see [Form Components](#3.1).

Sources: [src/python-fastui/fastui/components/__init__.py:17-27](), [src/npm-fastui/src/models.d.ts:396-561]()

---

## 3.2 Display Components

Display components format and present data structures, rich text, code snippets, JSON payloads, and media assets. This category includes `Display`, `Details`, `Markdown`, `Code`, `Json`, `Image`, `Iframe`, `Video`, and `Toast`.

For comprehensive details on rendering structured data and media, see [Display Components](#3.2).

Sources: [src/python-fastui/fastui/components/__init__.py:16-16](), [src/npm-fastui/src/models.d.ts:342-395]()

---

## 3.3 Table Components

Tabular data presentation is handled via the `Table` and `Pagination` components, allowing dynamic rendering of rows, columns, and data lookups.

For details on tabular data binding, column definitions, and pagination state, see [Table Components](#3.3).

Sources: [src/python-fastui/fastui/components/__init__.py:28-28](), [src/npm-fastui/src/models.d.ts:342-370]()

---

## 3.4 Layout & Navigation Components

Layout and navigation components structure page architecture and enable user routing. Key components include `Page`, `Div`, `Navbar`, `Footer`, `Modal`, `Link`, `LinkList`, `Button`, `PageTitle`, `Heading`, and `Spinner`.

For guidance on structuring application shells and navigation paths, see [Layout & Navigation Components](#3.4).

Sources: [src/python-fastui/fastui/components/__init__.py:32-52]()

---

## 3.5 Server Load Component

The `ServerLoad` component enables dynamic, asynchronous content fetching from the server, supporting triggers, Server-Sent Events (SSE) streaming, and event firing (`FireEvent`).

For deep dives into asynchronous data loading and event streaming, see [Server Load Component](#3.5).

Sources: [src/python-fastui/fastui/components/__init__.py:46-49]()

---

