# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/main.py](demo/main.py)
- [docs/index.md](docs/index.md)
- [src/npm-fastui-bootstrap/README.md](src/npm-fastui-bootstrap/README.md)
- [src/npm-fastui-prebuilt/README.md](src/npm-fastui-prebuilt/README.md)
- [src/npm-fastui/README.md](src/npm-fastui/README.md)
- [src/python-fastui/README.md](src/python-fastui/README.md)

</details>



FastUI is a framework that allows Python developers to build web application user interfaces using declarative Python code. It enables developers to create responsive web applications in React without writing JavaScript or interacting with `npm`, while letting frontend developers focus on building truly reusable components.

This document provides a high-level introduction to the FastUI framework, summarizing its core purpose, high-level architecture, package layout, and basic usage. For comprehensive technical details, refer to the child pages:
- **Architecture**: For details on the relationship between the Python backend and React frontend, see [Architecture](#1.1).
- **Packages**: For details on the ecosystem packages (`fastui`, `@pydantic/fastui`, `@pydantic/fastui-bootstrap`, `@pydantic/fastui-prebuilt`), see [Packages](#1.2).

Sources: [README.md:15-37](), [src/python-fastui/fastui/__init__.py:1-24]()

## Core Architecture

FastUI's core architecture bridges Python component definitions with a React runtime through structured Pydantic models and TypeScript interfaces. The Python backend (`src/python-fastui/fastui`) defines user interfaces using classes inheriting from `AnyComponent`, which are serialized to JSON and served via endpoints (such as `users_table` defined in `demo/main.py`).

```mermaid
graph TB
    subgraph "Python Backend Space"
        PyModels["AnyComponent Models<br>src/python-fastui/fastui"]
        FastAPIEndpoint["FastAPI Route Handler<br>users_table"]
    end
    
    subgraph "JavaScript Frontend Space"
        TSInterfaces["TypeScript Interfaces<br>src/npm-fastui"]
        BootstrapImpl["Bootstrap Components<br>src/npm-fastui-bootstrap"]
        PrebuiltBundle["Prebuilt Assets<br>src/npm-fastui-prebuilt"]
    end
    
    PyModels -- "serialized by" --> FastAPIEndpoint
    PyModels -- "generates" --> TSInterfaces
    TSInterfaces -- "typed as" --> BootstrapImpl
    BootstrapImpl -- "bundled into" --> PrebuiltBundle
    FastAPIEndpoint -- "serves JSON to" --> BootstrapImpl
```

For a thorough exploration of how requests flow and how state is managed across the Python backend and React frontend, see [Architecture](#1.1).

Sources: [README.md:40-117](), [src/python-fastui/fastui/__init__.py:10-24]()

## Package Organization

The FastUI ecosystem is divided into separate Python and JavaScript packages, each responsible for a distinct layer of the framework stack. 

```mermaid
graph LR
    subgraph "Python Package"
        FastUIPy["fastui<br>src/python-fastui/fastui"]
    end
    
    subgraph "Node Ecosystem"
        FastUINpm["@pydantic/fastui<br>src/npm-fastui"]
        FastUIBootstrap["@pydantic/fastui-bootstrap<br>src/npm-fastui-bootstrap"]
        FastUIPrebuilt["@pydantic/fastui-prebuilt<br>src/npm-fastui-prebuilt"]
    end
    
    FastUIPy -- "defines schema for" --> FastUINpm
    FastUINpm -- "extended by" --> FastUIBootstrap
    FastUIBootstrap -- "compiled into" --> FastUIPrebuilt
```

For complete details on each package's internal dependencies, build scripts, and distribution channels, see [Packages](#1.2).

Sources: [README.md:31-36](), [src/python-fastui/fastui/__init__.py:11-23]()

## The RESTful Principle & Data Flow

FastUI implements a RESTful UI pattern where the backend acts as the controller ("the hand within the puppet") telling the frontend which components to render. The frontend remains agnostic of application business logic, relying entirely on the component definitions received from the server.

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant React as "React Frontend (@pydantic/fastui)"
    participant API as "FastAPI Backend (fastui)"
    
    User->>Browser: "Visit /"
    Browser->>API: "GET / (html_landing)"
    API->>Browser: "Return prebuilt_html()"
    Browser->>React: "Load React Application"
    React->>API: "GET /api/ (users_table)"
    API->>React: "Return list[AnyComponent] JSON"
    React->>Browser: "Render UI components via Bootstrap"
```

Sources: [README.md:40-138](), [src/python-fastui/fastui/__init__.py:1-74]()

## Basic Usage Example

Below is a complete FastAPI application demonstrating how FastUI defines models and returns them as a `FastUI` response:

```python
from datetime import date
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastui import FastUI, AnyComponent, prebuilt_html, components as c
from fastui.components.display import DisplayMode, DisplayLookup
from fastui.events import GoToEvent, BackEvent
from pydantic import BaseModel, Field

app = FastAPI()

class User(BaseModel):
    id: int
    name: str
    dob: date = Field(title='Date of Birth')

users = [
    User(id=1, name='John', dob=date(1990, 1, 1)),
]

@app.get("/api/", response_model=FastUI, response_model_exclude_none=True)
def users_table() -> list[AnyComponent]:
    return [
        c.Page(
            components=[
                c.Heading(text='Users', level=2),
                c.Table(
                    data=users,
                    columns=[
                        DisplayLookup(field='name', on_click=GoToEvent(url='/user/{id}/')),
                        DisplayLookup(field='dob', mode=DisplayMode.date),
                    ],
                ),
            ]
        ),
    ]

@app.get('/{path:path}')
async def html_landing() -> HTMLResponse:
    return HTMLResponse(prebuilt_html(title='FastUI Demo'))
```

In this example, `FastUI` (defined in [src/python-fastui/fastui/__init__.py:11-23]()) validates the list of components, and `prebuilt_html()` (defined in [src/python-fastui/fastui/__init__.py:30-74]()) serves the prebuilt React bundle.

Sources: [README.md:40-117](), [src/python-fastui/fastui/__init__.py:10-74]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/main.py](demo/main.py)
- [src/npm-fastui-prebuilt/src/App.tsx](src/npm-fastui-prebuilt/src/App.tsx)
- [src/npm-fastui/src/Defaults.tsx](src/npm-fastui/src/Defaults.tsx)
- [src/npm-fastui/src/components/spinner.tsx](src/npm-fastui/src/components/spinner.tsx)
- [src/npm-fastui/src/controller.tsx](src/npm-fastui/src/controller.tsx)
- [src/npm-fastui/src/index.tsx](src/npm-fastui/src/index.tsx)
- [src/python-fastui/fastui/__init__.py](src/python-fastui/fastui/__init__.py)

</details>



This page describes the high-level architecture of FastUI, detailing the key system components and how they interact to enable declarative UI development in Python. This document focuses on the technical architecture of the framework rather than its usage. For information about packages within the FastUI ecosystem, see [Packages](#1.2).

## Overview

FastUI is an architecture that allows Python developers to define web user interfaces using declarative Python code. The system bridges the gap between Python backends and React frontends by using standardized component definitions that can be serialized and exchanged between the two environments.

```mermaid
flowchart TB
    subgraph "Core Architecture"
        BE["Python Backend"] <-->|"JSON Component Definitions"| FE["JavaScript Frontend"]
        
        BE --- PyComp["Python Components\n(Pydantic Models)"]
        BE --- Events["Event System"]
        BE --- Forms["Form Generation"]
        
        FE --- TSComp["TypeScript Interfaces"]
        FE --- Render["React Rendering"]
        FE --- Bootstrap["Bootstrap Implementation"]
    end
```

Sources: [README.md:15-28](), [src/python-fastui/fastui/__init__.py:1-24]()

## Key Components

FastUI consists of four main components:

1. **Python Package (`fastui`)**: Contains Pydantic models that define UI components and utilities
2. **TypeScript Core Package (`@pydantic/fastui`)**: Provides React TypeScript interfaces and functionality
3. **Bootstrap Implementation (`@pydantic/fastui-bootstrap`)**: Implements the UI components using Bootstrap
4. **Prebuilt Package (`@pydantic/fastui-prebuilt`)**: Pre-built frontend application distributed via CDN

```mermaid
graph TD
    subgraph "Python Backend"
        PyModels["Component Models\n(Pydantic)"]
        FastUI["FastUI Class"]
        JsonSerialization["JSON Serialization"]
    end
    
    subgraph "Frontend"
        TsModels["TypeScript Interfaces"]
        Renderer["Component Renderer"]
        BootstrapImpl["Bootstrap Implementation"]
        PrebuiltDist["Prebuilt Distribution"]
    end
    
    PyModels --> FastUI
    FastUI --> JsonSerialization
    JsonSerialization --> TsModels
    TsModels --> Renderer
    Renderer --> BootstrapImpl
    BootstrapImpl --> PrebuiltDist
```

Sources: [README.md:31-37](), [src/npm-fastui/package.json:1-35](), [src/npm-fastui-bootstrap/package.json:1-34](), [src/npm-fastui-prebuilt/package.json:1-28]()

## Data Flow Architecture

The core data flow in FastUI follows these steps:

1. The user accesses a FastUI application in their browser
2. The browser makes a request to the Python backend
3. The backend responds with prebuilt HTML that loads the React application
4. The React app makes API requests to the backend to get UI components
5. The backend creates Pydantic component models and serializes them to JSON
6. The frontend receives and renders these components
7. User interactions trigger events, which cause the frontend to request updated components

```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant Frontend as React Frontend
    participant Backend as Python Backend
    participant Models as Pydantic Models
    
    User->>Browser: Access application
    Browser->>Backend: Request page
    Backend->>Browser: Return prebuilt HTML
    Browser->>Frontend: Load React app
    
    Frontend->>Backend: Request UI data
    Backend->>Models: Create component models
    Models-->>Backend: Return serializable objects
    Backend->>Frontend: Send JSON UI definition
    Frontend->>Browser: Render UI components
    
    User->>Browser: Interact with component
    Browser->>Frontend: Trigger event
    Frontend->>Backend: Request updated data
    Backend->>Models: Create new component models
    Backend->>Frontend: Send updated UI definition
    Frontend->>Browser: Update UI
```

Sources: [src/python-fastui/fastui/__init__.py:26-74](), [README.md:38-116]()

## Component System

The component system is the foundation of FastUI. It consists of a hierarchical structure of Pydantic models in Python that are mapped to TypeScript interfaces for the frontend.

### Component Model Hierarchy

```mermaid
classDiagram
    BaseModel <|-- AnyComponent
    AnyComponent <|-- TextComponents
    AnyComponent <|-- FormComponents
    AnyComponent <|-- NavigationComponents
    AnyComponent <|-- DisplayComponents
    AnyComponent <|-- LayoutComponents
    
    class AnyComponent {
        +type: str
    }
    
    class TextComponents {
        Text
        Paragraph
        Heading
        Markdown
        Code
    }
    
    class FormComponents {
        Form
        ModelForm
        FormFieldInput
        FormFieldBoolean
        FormFieldSelect
    }
    
    class NavigationComponents {
        Link
        LinkList
        Button
    }
    
    class DisplayComponents {
        Table
        Display
        Details
    }
    
    class LayoutComponents {
        Page
        Modal
        ServerLoad
        Div
    }
```

Sources: [src/python-fastui/fastui/components/__init__.py:1-639](), [src/npm-fastui/src/models.d.ts:1-582]()

### Component Definition Example

All components in FastUI have a Python Pydantic model definition and a corresponding TypeScript interface. Each component has a `type` field that serves as a discriminator for serialization and deserialization.

For example, the `Text` component is defined in Python as:

```python
class Text(BaseModel, extra='forbid'):
    """Text component that displays a string."""
    text: str
    type: Literal['Text'] = 'Text'
```

And mapped to TypeScript as:

```typescript
export interface Text {
  text: string
  type: 'Text'
}
```

The `AnyComponent` union type includes all possible components:

```python
AnyComponent = Annotated[
    Union[
        Text,
        Paragraph,
        # ... other components
        Form,
        ModelForm,
        Toast,
    ],
    Field(discriminator='type'),
]
```

Sources: [src/python-fastui/fastui/components/__init__.py:73-80](), [src/npm-fastui/src/models.d.ts:80-83](), [src/python-fastui/fastui/components/__init__.py:600-635]()

## Event System

The event system enables interactivity in FastUI applications by defining events that can be triggered by user interactions.

### Event Types

```mermaid
flowchart TD
    subgraph "Event Types"
        PageEvent["PageEvent\nNavigate to internal page"]
        GoToEvent["GoToEvent\nNavigate to URL"]
        BackEvent["BackEvent\nNavigate back"]
        AuthEvent["AuthEvent\nHandle authentication"]
    end
    
    subgraph "Components with Events"
        Button["Button\n(on_click)"]
        Link["Link\n(on_click)"]
        Form["Form\n(submitTrigger)"]
        Modal["Modal\n(open_trigger)"]
        ServerLoad["ServerLoad\n(load_trigger)"]
    end
    
    PageEvent --- Button
    GoToEvent --- Link
    PageEvent --- Form
    PageEvent --- Modal
    PageEvent --- ServerLoad
    
    subgraph "Event Flow"
        UserAction["User Action"]
        TriggerEvent["Trigger Event"]
        FrontendHandling["Frontend Event Handler"]
        BackendRequest["Backend Request"]
        UIUpdate["UI Update"]
    end
    
    UserAction --> TriggerEvent
    TriggerEvent --> FrontendHandling
    FrontendHandling --> BackendRequest
    BackendRequest --> UIUpdate
```

Sources: [src/npm-fastui/src/models.d.ts:59-189](), [src/npm-fastui-bootstrap/src/index.tsx:1-167]()

### Event Definition

Events in FastUI are defined as Pydantic models that specify what should happen when the event is triggered. The most common event is the `PageEvent`, which is used to navigate to another page or to trigger backend actions:

```python
class PageEvent(BaseModel):
    """Event to trigger a page change."""
    name: str
    push_path: Optional[str] = None
    context: Optional[Dict[str, Union[str, int]]] = None
    clear: Optional[bool] = None
    next_event: Optional[AnyEvent] = None
    type: Literal['page'] = 'page'
```

Components can include these events in their definitions:

```python
class Button(BaseModel):
    """Button component."""
    text: str
    on_click: Optional[AnyEvent] = None
    # other fields...
    type: Literal['Button'] = 'Button'
```

Sources: [src/npm-fastui/src/models.d.ts:163-170](), [src/npm-fastui/src/models.d.ts:155-161]()

## Form Generation System

FastUI includes a sophisticated form generation system that can automatically create forms from Pydantic models.

```mermaid
flowchart TB
    subgraph "Python Backend"
        PydanticModel["Pydantic Model"]
        JsonSchema["JSON Schema"]
        FormFields["Form Fields"]
        FastUIForm["FastUI Form Component"]
    end
    
    subgraph "Frontend"
        ModelForm["ModelForm Component"]
        FormComponent["Form Component"]
        FormFields["Form Field Components"]
        ReactElements["React Form Elements"]
    end
    
    PydanticModel -->|"model_json_schema()"| JsonSchema
    JsonSchema -->|"extract fields"| FormFields
    FormFields --> FastUIForm
    
    FastUIForm -->|"JSON"| ModelForm
    ModelForm --> FormComponent
    FormComponent --> FormFields
    FormFields --> ReactElements
    
    subgraph "Form Submission"
        Submit["Form Submit"]
        ValidationBackend["Backend Validation"]
        Response["API Response"]
    end
    
    ReactElements --> Submit
    Submit --> ValidationBackend
    ValidationBackend --> Response
    Response --> ModelForm
```

Sources: [src/npm-fastui/src/models.d.ts:395-561](), [src/python-fastui/fastui/components/__init__.py:17-26]()

## Package Organization and Dependencies

The FastUI codebase is organized into multiple packages with specific responsibilities:

| Package | Location | Purpose | Dependencies |
|---------|----------|---------|-------------|
| `fastui` (Python) | src/python-fastui/fastui | UI component definitions, utilities | Pydantic |
| `@pydantic/fastui` (npm) | src/npm-fastui | TypeScript interfaces, React components | React, react-markdown, react-syntax-highlighter |
| `@pydantic/fastui-bootstrap` (npm) | src/npm-fastui-bootstrap | Bootstrap implementation of components | bootstrap, react-bootstrap, @pydantic/fastui |
| `@pydantic/fastui-prebuilt` (npm) | src/npm-fastui-prebuilt | Pre-built frontend application | Vite, @vitejs/plugin-react-swc |

The packages have version dependencies, which are managed through the `bump_npm.py` script that ensures consistent versioning across all packages.

Sources: [.github/workflows/ci.yml:118-131](), [src/npm-fastui/package.json:1-35](), [src/npm-fastui-bootstrap/package.json:1-34](), [src/npm-fastui-prebuilt/package.json:1-28](), [bump_npm.py:1-58]()

## Rendering System

The rendering system in FastUI translates the component definitions from the backend into actual UI elements on the frontend.

```mermaid
flowchart LR
    subgraph "Backend"
        PyComponents["Python Component\nDefinitions"]
        JsonOutput["JSON Output"]
    end
    
    subgraph "Frontend"
        Parser["Component Parser"]
        ComponentMap["Component Map"]
        ReactRenderer["React Renderer"]
        ClassNameGen["Class Name Generator"]
        CustomRender["Custom Renderer"]
    end
    
    PyComponents --> JsonOutput
    JsonOutput --> Parser
    Parser --> ComponentMap
    ComponentMap --> ReactRenderer
    ClassNameGen --> ReactRenderer
    CustomRender --> ReactRenderer
    ReactRenderer --> DOM["DOM Elements"]
```

The Bootstrap implementation provides custom renderers for specific components like `Navbar`, `Modal`, and `Pagination`. It also includes a class name generator that applies Bootstrap CSS classes to components based on their type and properties.

Sources: [src/npm-fastui-bootstrap/src/index.tsx:1-167]()

## Integration with Web Frameworks

FastUI is designed to work with any Python web framework, but it has specific integrations for FastAPI. The integration involves:

1. Creating component models in Python
2. Serializing them to JSON using Pydantic
3. Defining API endpoints that return `FastUI` instances
4. Serving the prebuilt frontend HTML

```mermaid
flowchart TD
    subgraph "FastAPI Integration"
        APIRoute["API Route"]
        ComponentCreation["Component Creation"]
        Serialization["Pydantic Serialization"]
        PrebuiltHTML["Prebuilt HTML Endpoint"]
    end
    
    Entry["User Request"] --> APIRoute
    APIRoute --> ComponentCreation
    ComponentCreation --> Serialization
    Serialization --> Response["JSON Response"]
    
    EntryHTML["HTML Request"] --> PrebuiltHTML
    PrebuiltHTML --> HTMLResponse["Prebuilt HTML"]
    
    HTMLResponse -->"Load Frontend"
    "Load Frontend" --> FrontendRequest["Frontend Request"]
    FrontendRequest --> APIRoute
    Response --> RenderUI["Render UI"]
```

The `prebuilt_html` function in the Python package provides a simple HTML page that loads the React frontend from a CDN.

Sources: [src/python-fastui/fastui/__init__.py:26-74](), [demo/main.py:1-54]()

## Conclusion

FastUI's architecture enables a clean separation between frontend and backend while allowing Python developers to define complete user interfaces without writing JavaScript. The system uses Pydantic models and TypeScript interfaces to ensure type safety across the stack, with a component system that can be easily extended and customized.

The key benefits of this architecture include:
1. A single source of truth for UI definitions (Python)
2. Type-safe serialization and deserialization
3. Reusable components with standardized interfaces
4. Automatic form generation from Pydantic models
5. Prebuilt frontend distribution for easy integration

For information about specific components and their usage, see the [Component Reference](#3) section of the documentation.

---

# Page: Packages

# Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/npm-fastui-bootstrap/package.json](src/npm-fastui-bootstrap/package.json)
- [src/npm-fastui-prebuilt/package.json](src/npm-fastui-prebuilt/package.json)
- [src/npm-fastui/package.json](src/npm-fastui/package.json)
- [src/python-fastui/fastui/generate_typescript.py](src/python-fastui/fastui/generate_typescript.py)

</details>



This page details the different packages within the FastUI ecosystem (`python-fastui`, `@pydantic/fastui`, `@pydantic/fastui-bootstrap`, and `@pydantic/fastui-prebuilt`), their responsibilities, dependency relationships, versioning schemes, and monorepo workspace configurations.

## Package Architecture Overview

FastUI is structured as a monorepo combining a Python backend package (`python-fastui`) with multiple TypeScript/React NPM packages (`@pydantic/fastui`, `@pydantic/fastui-bootstrap`, and `@pydantic/fastui-prebuilt`). The Python backend defines UI elements as Pydantic models, which are mapped to TypeScript interfaces, rendered by React via the core and bootstrap packages, and bundled into prebuilt assets.

```mermaid
graph TB
    subgraph "FastUI Package Ecosystem"
        PythonFastUI["python-fastui<br>(src/python-fastui)"]
        NpmFastUI["@pydantic/fastui<br>(src/npm-fastui)"]
        NpmFastUIBootstrap["@pydantic/fastui-bootstrap<br>(src/npm-fastui-bootstrap)"]
        NpmFastUIPrebuilt["@pydantic/fastui-prebuilt<br>(src/npm-fastui-prebuilt)"]
    end
    
    PythonFastUI -->|"generates schema for"| NpmFastUI
    NpmFastUI -->|"provides core React implementation for"| NpmFastUIBootstrap
    NpmFastUIBootstrap -->|"bundled via Vite into"| NpmFastUIPrebuilt
    NpmFastUIPrebuilt -->|"referenced via CDN in"| PythonFastUI
```
Sources: [package.json:5-7](), [src/npm-fastui/package.json:1-9](), [src/npm-fastui-bootstrap/package.json:1-9](), [src/npm-fastui-prebuilt/package.json:1-9]()

## Python Package (`python-fastui`)

The `python-fastui` package defines the server-side component models, serialization logic, and utilities like type generation scripts [src/python-fastui/fastui/generate_typescript.py:13-139]().

### Key Responsibilities
- Defining UI components as Pydantic models.
- Serializing component graphs to JSON for the frontend client.
- Providing `generate_typescript.py` via `main()` and `generate_json_schema()` to translate Python Pydantic schemas into TypeScript definitions using `json-schema-to-typescript` [src/python-fastui/fastui/generate_typescript.py:13-48]().

Sources: [src/python-fastui/fastui/generate_typescript.py:13-139]()

## NPM Packages

FastUI includes three NPM packages managing frontend logic and styling.

### Core Package (`@pydantic/fastui`)

Located in `src/npm-fastui/package.json`, this package implements the foundational React components, hooks, context providers, and TypeScript definitions (`dist/index.d.ts`).

**Dependencies:**
- `@microsoft/fetch-event-source` [src/npm-fastui/package.json:24]()
- `react`, `react-dom` [src/npm-fastui/package.json:25-26]()
- `react-markdown`, `remark-gfm` [src/npm-fastui/package.json:27, 30]()
- `react-select` [src/npm-fastui/package.json:28]()
- `react-syntax-highlighter` [src/npm-fastui/package.json:29]()

Sources: [src/npm-fastui/package.json:1-35]()

### Bootstrap Implementation (`@pydantic/fastui-bootstrap`)

Located in `src/npm-fastui-bootstrap/package.json`, this package provides Bootstrap 5 bindings and React-Bootstrap wrappers for all core FastUI components.

**Dependencies:**
- `bootstrap` (v5.3.2) [src/npm-fastui-bootstrap/package.json:25]()
- `react-bootstrap` (v2.9.1) [src/npm-fastui-bootstrap/package.json:27]()
- Peer dependency: `@pydantic/fastui` (`0.0.26`) [src/npm-fastui-bootstrap/package.json:31-33]()

Sources: [src/npm-fastui-bootstrap/package.json:1-34]()

### Prebuilt Assets (`@pydantic/fastui-prebuilt`)

Located in `src/npm-fastui-prebuilt/package.json`, this package bundles the core package and bootstrap renderer using Vite [src/npm-fastui-prebuilt/package.json:19]() into static assets distributed via CDN or embedded via `prebuilt_html`.

**Scripts:**
- `dev`: `vite` [src/npm-fastui-prebuilt/package.json:19]()
- `prepublishOnly`: `rm -rf dist && tsc --noEmit && vite build` [src/npm-fastui-prebuilt/package.json:20]()

Sources: [src/npm-fastui-prebuilt/package.json:1-28]()

## Package Dependencies and Relationships

```mermaid
graph TD
    subgraph "Code Entity Space"
        PrebuiltPackage["@pydantic/fastui-prebuilt<br>(src/npm-fastui-prebuilt/package.json)"]
        BootstrapPackage["@pydantic/fastui-bootstrap<br>(src/npm-fastui-bootstrap/package.json)"]
        CorePackage["@pydantic/fastui<br>(src/npm-fastui/package.json)"]
        PythonFastUIMod["python-fastui<br>(src/python-fastui/fastui)"]
    end

    PrebuiltPackage -->|"depends on / bundles"| CorePackage
    PrebuiltPackage -->|"depends on / bundles"| BootstrapPackage
    BootstrapPackage -->|"peerDependency"| CorePackage
    PythonFastUIMod -->|"references CDN version"| PrebuiltPackage
```
Sources: [src/npm-fastui/package.json:3](), [src/npm-fastui-bootstrap/package.json:3,31-33](), [src/npm-fastui-prebuilt/package.json:3]()

## Workspace Configuration & Build System

The repository uses NPM workspaces defined in the root `package.json` to manage packages located under `src/*` [package.json:5-6]().

| Command | Target / Script | Source File |
| :--- | :--- | :--- |
| `npm run dev` | `@pydantic/fastui-prebuilt` dev server | [package.json:9]() |
| `npm run build` | Builds all workspaces via `prepublishOnly` | [package.json:10]() |
| `npm run typecheck` | Runs TypeScript type checking across all packages | [package.json:11]() |
| `npm run lint` | Runs ESLint across `src` | [package.json:12]() |

Sources: [package.json:1-46](), [src/npm-fastui/package.json:1-35](), [src/npm-fastui-bootstrap/package.json:1-34](), [src/npm-fastui-prebuilt/package.json:1-28]()

---

# Page: Core Concepts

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

# Page: Python Components

# Python Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/npm-fastui-bootstrap/src/pagination.tsx](src/npm-fastui-bootstrap/src/pagination.tsx)
- [src/python-fastui/fastui/base.py](src/python-fastui/fastui/base.py)
- [src/python-fastui/fastui/class_name.py](src/python-fastui/fastui/class_name.py)
- [src/python-fastui/fastui/components/__init__.py](src/python-fastui/fastui/components/__init__.py)
- [src/python-fastui/fastui/components/tables.py](src/python-fastui/fastui/components/tables.py)
- [src/python-fastui/pyproject.toml](src/python-fastui/pyproject.toml)

</details>



## Purpose and Scope

This page covers the technical implementation of UI components in the Python backend of FastUI. It details how Pydantic models define UI structures, how the `AnyComponent` discriminated union handles serialization/deserialization dispatch, and how `class_name` attributes are specified using FastUI's custom type aliases. For information on how these components translate to TypeScript and React, see [TypeScript Interfaces](#2.2) and [Component Rendering](#2.3).

Sources: [src/python-fastui/fastui/components/__init__.py:1-72](), [src/python-fastui/fastui/base.py:1-7]()

---

## Component Architecture & Base Models

FastUI components are defined as Pydantic models inheriting from `fastui.base.BaseModel`. This base class configures automatic camelCase field alias generation for seamless JSON serialization to the frontend.

```mermaid
graph TB
    BaseModel["BaseModel<br>(src/python-fastui/fastui/base.py)"] --> Text["Text<br>(src/python-fastui/fastui/components/__init__.py)"]
    BaseModel --> Paragraph["Paragraph<br>(src/python-fastui/fastui/components/__init__.py)"]
    BaseModel --> Table["Table<br>(src/python-fastui/fastui/components/tables.py)"]
    BaseModel --> Div["Div<br>(src/python-fastui/fastui/components/__init__.py)"]
```
Sources: [src/python-fastui/fastui/base.py:1-7](), [src/python-fastui/fastui/components/__init__.py:74-118](), [src/python-fastui/fastui/components/tables.py:20-40]()

Each component model enforces strict validation by setting `extra='forbid'`, ensuring unexpected attributes are rejected at runtime. Every component includes a literal `type` field that mirrors its class name, serving as the discriminator for the frontend rendering dispatcher.

Sources: [src/python-fastui/fastui/components/__init__.py:74-82]()

---

## The `AnyComponent` Discriminated Union

To allow heterogeneous lists of components (e.g., inside a `Page.components` or `Div.components` list), FastUI defines the `AnyComponent` union type. This union annotates all valid component classes using Pydantic's `discriminator='type'` mechanism.

```mermaid
graph TD
    AnyComponent["AnyComponent Union<br>(src/python-fastui/fastui/components/__init__.py)"] --> Text["Text"]
    AnyComponent --> Paragraph["Paragraph"]
    AnyComponent --> Div["Div"]
    AnyComponent --> Table["Table"]
    AnyComponent --> ModelForm["ModelForm"]
    
    Text --> Discriminator["Discriminator: type == 'Text'"]
    Paragraph --> Discriminator2["Discriminator: type == 'Paragraph'"]
    Div --> Discriminator3["Discriminator: type == 'Div'"]
    Table --> Discriminator4["Discriminator: type == 'Table'"]
    ModelForm --> Discriminator5["Discriminator: type == 'ModelForm'"]
```
Sources: [src/python-fastui/fastui/components/__init__.py:30-71]()

When Pydantic serializes or validates an `AnyComponent` field, it inspects the `type` literal on the incoming payload to route instantiation to the correct Python component model class.

Sources: [src/python-fastui/fastui/components/__init__.py:63-71]()

---

## `class_name` and Styling Handling

Many layout and display components support custom CSS styling via the `class_name` property. FastUI handles this using a flexible `ClassName` type alias defined in `fastui.class_name`.

```mermaid
graph LR
    ClassNameField["ClassNameField<br>(fastui.class_name.py)"] --> ClassNameAlias["ClassName<br>str | list[ClassName] | dict[str, bool | None] | None"]
    ClassNameAlias --> Serialization["Serialization Alias: 'className'"]
```
Sources: [src/python-fastui/fastui/class_name.py:1-11]()

The `ClassName` type alias permits:
- A single CSS class string (e.g., `'container pt-3'`)
- A list of conditional classes
- A dictionary mapping class names to boolean flags (mirroring patterns like `classnames` or `clsx` in JavaScript)

The `ClassNameField` annotation automatically maps Python's snake_case `class_name` attribute to the camelCase `className` property expected by TypeScript and React components during serialization.

Sources: [src/python-fastui/fastui/class_name.py:1-11](), [src/python-fastui/fastui/base.py:6-7]()

---

## Component Categories and Reference

FastUI components are organized into logical modules and categories under `fastui.components`:

| Category | Key Code Classes | Description |
|----------|------------------|-------------|
| **Text & Content** | `Text`, `Paragraph`, `Heading`, `Markdown`, `Code`, `Json` | Display textual data, headings, or syntax-highlighted blocks. |
| **Layout** | `Page`, `Div`, `Navbar`, `Footer`, `Modal` | Structure page hierarchy and containers. |
| **Forms** | `Form`, `ModelForm`, `FormField`, `FormFieldInput`, `FormFieldBoolean`, `FormFieldSelect` | Generate and process forms and input fields. |
| **Tables & Display** | `Table`, `Pagination`, `Display`, `Details` | Render structured tabular data and model attributes. |
| **Navigation** | `Link`, `LinkList`, `Button` | Trigger user navigation or actions. |
| **Utility & Media** | `ServerLoad`, `FireEvent`, `Image`, `Iframe`, `Spinner`, `Toast` | Handle asynchronous loading, events, media, and feedback. |

Sources: [src/python-fastui/fastui/components/__init__.py:30-71](), [src/python-fastui/fastui/components/tables.py:20-98]()

---

# Page: TypeScript Interfaces

# TypeScript Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/npm-fastui/src/models.d.ts](src/npm-fastui/src/models.d.ts)
- [src/python-fastui/fastui/generate_typescript.py](src/python-fastui/fastui/generate_typescript.py)
- [src/python-fastui/fastui/json_schema.py](src/python-fastui/fastui/json_schema.py)

</details>



This page explains how Python component definitions in FastUI are mapped to TypeScript interfaces. These interfaces form the critical bridge between the Python backend and JavaScript frontend, creating a type-safe contract for component data. For information about the Python component definitions themselves, see [Python Components](#2.1).

## Interface Generation Overview

FastUI uses a specialized type generation system (`src/python-fastui/fastui/generate_typescript.py`) to automatically create TypeScript interfaces (`src/npm-fastui/src/models.d.ts`) from Python Pydantic models. This ensures that the frontend React components receive properly typed data structures that match exactly what the Python backend produces.

```mermaid
flowchart TB
    subgraph "Python Backend"
        PydanticModels["BaseModel Component Models"]
        GenScript["generate_typescript.py"]
        JsonSchema["fastui-json-schema.json"]
    end
    
    subgraph "TypeScript Frontend"
        TsInterfaces["models.d.ts"]
        ReactComponents["React Components"]
    end
    
    PydanticModels -- "TypeAdapter.json_schema()" --> GenScript
    GenScript -- "json-schema-to-typescript via json2ts" --> TsInterfaces
    TsInterfaces -- "provides types for" --> ReactComponents
    
    style PydanticModels stroke-width:2px
    style TsInterfaces stroke-width:2px
```

Sources: [src/python-fastui/fastui/generate_typescript.py:13-22](), [src/npm-fastui/src/models.d.ts:1-5]()

## The Generation Script and Process

The TypeScript interfaces are generated via `src/python-fastui/fastui/generate_typescript.py`, which coordinates schema generation and TypeScript conversion.

```mermaid
flowchart LR
    Start["fastui generate"] --> LoadModel["TypeAdapter(ImportString)"]
    LoadModel --> GenSchema["generate_json_schema()"]
    GenSchema --> PostProcess["Post-processing & AnyComponent fixup"]
    PostProcess --> WriteJson["Write fastui-json-schema.json"]
    WriteJson --> RunJson2Ts["json2ts() via npx"]
    RunJson2Ts --> FinalOutput["models.d.ts"]
```

Key functions within `src/python-fastui/fastui/generate_typescript.py`:
- `main(python_object_str: str, typescript_output_file: Path)`: Entry point that parses the import string, generates the JSON schema, writes out the temporary schema file, and invokes `json2ts` [src/python-fastui/fastui/generate_typescript.py:13-22]().
- `generate_json_schema(root_model: Any)`: Configures Pydantic's JSON schema generation using `CustomGenerateJsonSchema`, handling `$defs` restructuring for `FastProps` (AnyComponent) [src/python-fastui/fastui/generate_typescript.py:24-48]().
- `CustomGenerateJsonSchema`: Inherits from `GenerateJsonSchema` to customize field titles, required states, nullability, and tagged unions (such as `AnyEvent`) [src/python-fastui/fastui/generate_typescript.py:51-91]().
- `json2ts(input_file: Path, output_file: Path)`: Invokes the `json-schema-to-typescript` npm package via `npx` with specific configuration flags (`--additionalProperties false`, `--no-style.semi`, `--style.singleQuote`, `--no-unknownAny`) and cleans up unwanted root list types [src/python-fastui/fastui/generate_typescript.py:110-139]().

Sources: [src/python-fastui/fastui/generate_typescript.py:13-139]()

## Core Interface Structures

The generated `models.d.ts` file defines global union and primitive types that structure the entire FastUI component tree.

### FastProps and Union Types

- `FastProps`: A comprehensive union type representing all renderable UI components [src/npm-fastui/src/models.d.ts:7-43]().
- `ClassName`: Supports string identifiers, arrays of class names, or dictionary mapping class names to booleans [src/npm-fastui/src/models.d.ts:44-49]().
- `JsonData`: Recursive type representing valid JSON payloads [src/npm-fastui/src/models.d.ts:50-58]().
- `AnyEvent`: Discriminated union of client-side and server interaction events (`PageEvent`, `GoToEvent`, `BackEvent`, `AuthEvent`) [src/npm-fastui/src/models.d.ts:59]().

```mermaid
classDiagram
    class FastProps {
        <<union>>
    }
    
    FastProps <|-- Text
    FastProps <|-- Div
    FastProps <|-- Page
    FastProps <|-- Button
    FastProps <|-- Link
    FastProps <|-- Table
    FastProps <|-- ModelForm
    FastProps <|-- Toast
```

Sources: [src/npm-fastui/src/models.d.ts:7-59]()

### Component Type Discrimination

Every component interface includes a literal `type` property acting as a discriminator field for runtime rendering and TypeScript narrowing.

```mermaid
flowchart LR
    Component["Component Object"] --> TypeField["type: 'Button'"]
    TypeField --> Discriminator["TypeScript Discriminated Union (FastProps)"]
    Discriminator --> CorrectInterface["Button Interface"]
    CorrectInterface --> Render["React Component Dispatcher"]
```

Sources: [src/npm-fastui/src/models.d.ts:203-215]()

## Python to TypeScript Mapping Reference

| Python Type | TypeScript Type | Example |
|-------------|-----------------|---------|
| `str` | `string` | Component text content |
| `int` | `number` | Heading level (`1 \| 2 \| 3 \| 4 \| 5 \| 6`) |
| `float` | `number` | Numeric configurations |
| `bool` | `boolean` | Toggle states |
| `List[T]` | `T[]` | Component children lists |
| `Dict[str, Any]` | `{ [k: string]: JsonData }` | Context data |
| `Literal[...]` | Union of literals | Button htmlType (`'button' \| 'reset' \| 'submit'`) |
| `AnyComponent` | `FastProps` | Nested component trees inside `Div`, `Page`, etc. |

Sources: [src/npm-fastui/src/models.d.ts:7-58](), [src/python-fastui/fastui/generate_typescript.py:24-91]()

## Event System Interfaces

The event system provides robust typing for interactions across pages and navigation.

```mermaid
classDiagram
    class AnyEvent {
        <<union>>
    }
    AnyEvent <|-- PageEvent
    AnyEvent <|-- GoToEvent
    AnyEvent <|-- BackEvent
    AnyEvent <|-- AuthEvent
    
    class PageEvent {
        name: string
        pushPath?: string
        context?: ContextType
        clear?: boolean
        nextEvent?: AnyEvent
        type: 'page'
    }
    
    class GoToEvent {
        url?: string
        query?: object
        target?: '_blank'
        type: 'go-to'
    }
```

Sources: [src/npm-fastui/src/models.d.ts:59-242]()

## Summary of Generated Interfaces

The generated `models.d.ts` file is structured into:
1. Primitive and utility helper types (`FastProps`, `ClassName`, `JsonData`, `AnyEvent`, `DisplayMode`) [src/npm-fastui/src/models.d.ts:7-88]()
2. Atomic display and layout component interfaces (`Text`, `Paragraph`, `Heading`, `Markdown`, `Code`, `Json`, `Div`, `Page`) [src/npm-fastui/src/models.d.ts:93-199]()
3. Interactive and navigation components (`Button`, `Link`, `LinkList`, `Navbar`, `Footer`, `Modal`, `ServerLoad`) [src/npm-fastui/src/models.d.ts:203-320]()
4. Table, display lookup, and form components (`Table`, `Pagination`, `Display`, `Details`, `Form`, `ModelForm`, and `FormField*` variants) [src/npm-fastui/src/models.d.ts:321-800]()

Sources: [src/npm-fastui/src/models.d.ts:1-800]()

---

# Page: Component Rendering

# Component Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/npm-fastui-bootstrap/src/index.tsx](src/npm-fastui-bootstrap/src/index.tsx)
- [src/npm-fastui-prebuilt/vite.config.ts](src/npm-fastui-prebuilt/vite.config.ts)
- [src/npm-fastui/src/components/Custom.tsx](src/npm-fastui/src/components/Custom.tsx)
- [src/npm-fastui/src/components/error.tsx](src/npm-fastui/src/components/error.tsx)
- [src/npm-fastui/src/components/index.tsx](src/npm-fastui/src/components/index.tsx)
- [src/npm-fastui/src/hooks/className.ts](src/npm-fastui/src/hooks/className.ts)
- [src/npm-fastui/src/hooks/config.ts](src/npm-fastui/src/hooks/config.ts)
- [src/npm-fastui/src/hooks/error.tsx](src/npm-fastui/src/hooks/error.tsx)
- [src/python-fastui/tests/test_prebuilt_html.py](src/python-fastui/tests/test_prebuilt_html.py)

</details>



This page documents how FastUI components defined in Python are rendered in the React frontend. It details the runtime execution flow, component dispatch registry, hooks, class name customization, and `Custom` components. For defining Python components, see [Python Components](#2.1). For understanding the TypeScript interface mapping, see [TypeScript Interfaces](#2.2).

## Component Rendering Pipeline

The FastUI rendering pipeline maps serialized component descriptions received from the Python backend into concrete React element trees in the browser. 

```mermaid
flowchart TD
    subgraph Python Backend ["Python Backend"]
        PyModels["FastUI Pydantic Models\n(fastui.components)"]
        JsonSer["JSON Serialization\n(model_dump_json)"]
    end

    subgraph React Frontend ["React Frontend"]
        JsonParse["JSON Payload"]
        AnyComp["AnyComp\n(src/npm-fastui/src/components/index.tsx)"]
        CustomCheck["useCustomRender\n(src/npm-fastui/src/hooks/config.ts)"]
        Dispatch["Switch Statement / Dispatch Registry\n(src/npm-fastui/src/components/index.tsx)"]
        ReactEl["Target React Component\n(e.g., HeadingComp, DivComp)"]
    end

    PyModels --> JsonSer
    JsonSer -->|"HTTP Response"| JsonParse
    JsonParse --> AnyComp
    AnyComp --> CustomCheck
    CustomCheck -->|"Custom Renderer Found"| ReactEl
    CustomCheck -->|"No Custom Renderer"| Dispatch
    Dispatch --> ReactEl
```

Sources: [src/npm-fastui/src/components/index.tsx:94-182](), [src/npm-fastui/src/hooks/config.ts:10-16]()

## AnyComp and the Component Dispatch Registry

The central dispatch mechanism is implemented by `AnyComp` in [src/npm-fastui/src/components/index.tsx:94-182](). It inspects the `type` property of incoming component props (`FastProps`) and routes execution to the corresponding React component.

```mermaid
flowchart TD
    subgraph "src/npm-fastui/src/components/index.tsx"
        AnyComp["AnyComp(props: FastProps)"]
        useCustomRender["useCustomRender(props)"]
        Switch["switch (type)"]
        TextMatch["case 'Text' -> TextComp"]
        DivMatch["case 'Div' -> DivComp"]
        FormMatch["case 'Form' -> FormComp"]
        DefaultMatch["default -> unreachable() / DisplayError"]
    end

    AnyComp --> useCustomRender
    useCustomRender -->|"override"| ReturnCustom["Return Custom Render"]
    useCustomRender -->|"none"| Switch
    Switch --> TextMatch
    Switch --> DivMatch
    Switch --> FormMatch
    Switch --> DefaultMatch
```

If a custom render hook (`useCustomRender`) provides an override for the component, that renderer takes precedence. Otherwise, the component type is matched via a `switch` statement. If an unknown component type or runtime error occurs, `AnyComp` catches the exception and renders a `DisplayError` component [src/npm-fastui/src/components/index.tsx:177-181]().

Sources: [src/npm-fastui/src/components/index.tsx:94-182](), [src/npm-fastui/src/hooks/config.ts:10-16]()

## Class Name Customization (`classNameGenerator`)

FastUI allows dynamic customization of CSS classes through the `ClassNameContext` and the `useClassName` hook [src/npm-fastui/src/hooks/className.ts:30-56](). 

When components render, `useClassName` evaluates whether a `ClassNameGenerator` function (supplied by theme packages like `fastui-bootstrap`) is active. It combines default class names, generated class names, and any explicit `className` props passed from the backend using rules that support prefix operators like `+`.

```mermaid
flowchart TD
    subgraph "src/npm-fastui/src/hooks/className.ts"
        useClassName["useClassName(props, extra)"]
        Context["useContext(ClassNameContext)"]
        CheckEl["Is subElement (el) specified?"]
        GenFn["classNameGenerator(genArgs)"]
        Combine["combineClassNameProp() & combine()"]
        Render["renderClassName()"]
    end

    useClassName --> Context
    Context --> CheckEl
    CheckEl -->|"Yes"| GenFn
    CheckEl -->|"No"| Combine
    GenFn --> Render
    Combine --> Render
```

For instance, in `fastui-bootstrap` (`src/npm-fastui-bootstrap/src/index.tsx`), `classNameGenerator` maps component types and sub-elements to Bootstrap CSS classes:

```typescript
export const classNameGenerator: ClassNameGenerator = ({
  props,
  fullPath,
  subElement,
}): models.ClassName | undefined => {
  const { type } = props
  switch (type) {
    case 'Page':
      return 'container mt-80 mb-3 page'
    case 'Button':
      return {
        btn: true,
        'btn-primary': !props.namedStyle || props.namedStyle === 'primary',
        ...
```

Sources: [src/npm-fastui-bootstrap/src/index.tsx:27-167](), [src/npm-fastui/src/hooks/className.ts:30-111]()

## Custom Components (`CustomComp`)

When the backend defines a component with `type: 'Custom'`, FastUI dispatches it to `CustomComp` [src/npm-fastui/src/components/Custom.tsx:9-24](). If no library-specific implementation is registered via `customRender`, `CustomComp` renders a fallback error view detailing the custom component's `subType`, `library`, and raw JSON data payload.

```mermaid
flowchart TD
    subgraph "src/npm-fastui/src/components/Custom.tsx"
        CustomComp["CustomComp(props: Custom)"]
        Props["Extract subType, library, data"]
        CheckLib["Is library specified?"]
        RenderError["DisplayError: Custom component without implementation"]
        JsonComp["JsonComp renders raw data"]
    end

    CustomComp --> Props
    Props --> CheckLib
    CheckLib --> RenderError
    RenderError --> JsonComp
```

Sources: [src/npm-fastui/src/components/Custom.tsx:1-24](), [src/npm-fastui/src/components/index.tsx:169-170]()

## Error Handling & Contexts

Error states during rendering are managed by `ErrorContextProvider` and `DisplayError` [src/npm-fastui/src/hooks/error.tsx:24-76]() which wraps component subtrees with `ErrorContext`. When rendering failures happen inside `AnyComp`, the error is caught and converted into an `Error` component.

```mermaid
flowchart TD
    subgraph "src/npm-fastui/src/hooks/error.tsx"
        AnyComp["AnyComp catch block"]
        DisplayError["DisplayError(props)"]
        ErrorContextProvider["ErrorContextProvider"]
        ErrorContext["ErrorContext"]
        ErrorComp["ErrorComp(props)"]
    end

    AnyComp -->|"catch (e)"| DisplayError
    DisplayError --> ErrorComp
    ErrorContextProvider --> ErrorContext
```

Sources: [src/npm-fastui/src/hooks/error.tsx:1-76](), [src/npm-fastui/src/components/index.tsx:177-181]()

---

# Page: Event System

# Event Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/npm-fastui/src/events.ts](src/npm-fastui/src/events.ts)
- [src/npm-fastui/src/hooks/eventContext.tsx](src/npm-fastui/src/hooks/eventContext.tsx)
- [src/npm-fastui/src/hooks/locationContext.tsx](src/npm-fastui/src/hooks/locationContext.tsx)
- [src/python-fastui/fastui/events.py](src/python-fastui/fastui/events.py)

</details>



The FastUI Event System provides the foundation for creating interactive web applications by connecting user interactions in the frontend with Python backend logic. This system enables components to respond to user actions (like clicks and form submissions) and trigger appropriate responses, such as page navigation, data loading, or custom behaviors.

## Overview

The Event System in FastUI consists of two main parts:

1. **Python Event Definitions**: Pydantic models that define different types of events and their properties
2. **JavaScript Event Handlers**: React hooks and functions that process these events in the browser

This architecture allows Python developers to define interactive behaviors declaratively, while the JavaScript frontend handles the actual DOM interactions and browser navigation.

```mermaid
graph TD
    subgraph "Python Backend [src/python-fastui/fastui/events.py]"
        PyEvents["Event Definitions<br>PageEvent, GoToEvent, etc."]
    end
    
    subgraph "JavaScript Frontend [src/npm-fastui/src/events.ts]"
        JsHandlers["Event Handlers<br>useFireEvent, usePageEventListen"]
        CustomEvents["DOM Custom Events"]
    end
    
    subgraph "Components"
        UiComponents["UI Components<br>Button, Link, Form, etc."]
    end
    
    PyEvents --> JsHandlers
    JsHandlers --> CustomEvents
    UiComponents --"on_click, submitTrigger"--> PyEvents
    CustomEvents --"event listeners"--> UiComponents
```

Sources: [src/python-fastui/fastui/events.py:1-39](), [src/npm-fastui/src/events.ts:1-128]()

## Event Types

FastUI provides four primary event types, each designed for specific interaction patterns:

| Event Type | Purpose | Key Properties | File Reference |
|------------|---------|----------------|---------------|
| `PageEvent` | Navigate to internal pages, trigger other components | `name`, `push_path`, `context`, `clear`, `next_event` | [src/python-fastui/fastui/events.py:11-17]() |
| `GoToEvent` | Navigate to URLs (internal or external) | `url`, `query`, `target` | [src/python-fastui/fastui/events.py:20-25]() |
| `BackEvent` | Navigate back in browser history | _none_ | [src/python-fastui/fastui/events.py:28-29]() |
| `AuthEvent` | Handle authentication (login/logout) | `token`, `url` | [src/python-fastui/fastui/events.py:32-36]() |

All these types are unified under the `AnyEvent` discriminated union type, which allows components to accept any event type where appropriate.

```mermaid
classDiagram
    class AnyEvent {
        <<union>>
    }
    
    class PageEvent {
        +str name
        +str? push_path
        +Dict? context
        +bool? clear
        +AnyEvent? next_event
        +str type = "page"
    }
    
    class GoToEvent {
        +str? url
        +Dict? query
        +str? target
        +str type = "go-to"
    }
    
    class BackEvent {
        +str type = "back"
    }
    
    class AuthEvent {
        +str|False token
        +str? url
        +str type = "auth"
    }
    
    AnyEvent <|-- PageEvent
    AnyEvent <|-- GoToEvent
    AnyEvent <|-- BackEvent
    AnyEvent <|-- AuthEvent
```

Sources: [src/python-fastui/fastui/events.py:11-39]()

## Event Firing Mechanism

Events are fired in the React frontend using the `useFireEvent` hook [src/npm-fastui/src/events.ts:18-72](), which processes events based on their `type` property:

```mermaid
flowchart TD
    subgraph "Event Firing Process [src/npm-fastui/src/events.ts]"
        fireEvent["useFireEvent()"]
        eventImpl["fireEventImpl()"] 
        
        fireEvent --> eventImpl
        
        subgraph "Event Processing"
            checkType{"Check event.type"}
            
            pageEvent["PageEvent Processing<br>1. Update URL if push_path<br>2. Dispatch custom event<br>3. Fire next_event if exists"]
            gotoEvent["GoToEvent Processing<br>1. Navigate to URL<br>2. Update query params"]
            authEvent["AuthEvent Processing<br>1. Set/clear localStorage token<br>2. Navigate to URL if provided"]
            backEvent["BackEvent Processing<br>Navigate back in history"]
            
            checkType -->|"type='page'"| pageEvent
            checkType -->|"type='go-to'"| gotoEvent
            checkType -->|"type='auth'"| authEvent
            checkType -->|"type='back'"| backEvent
        end
        
        eventImpl --> checkType
    end
```

Key implementation details:

1. `PageEvent` dispatches a custom DOM event with the format `fastui:{event.name}` and includes context data [src/npm-fastui/src/events.ts:28-37]()
2. `GoToEvent` uses the browser's navigation API or query parameters via `LocationContext` [src/npm-fastui/src/events.ts:39-50]()
3. `AuthEvent` manages authentication tokens in `localStorage` and handles redirects [src/npm-fastui/src/events.ts:51-60]()
4. `BackEvent` navigates back in the browser history [src/npm-fastui/src/events.ts:61-63]()

Sources: [src/npm-fastui/src/events.ts:18-72]()

## Event Listening Mechanism

Components can listen for events using the `usePageEventListen` hook [src/npm-fastui/src/events.ts:91-128](), which:

1. Creates event listeners for specific event types
2. Provides context data from events to components via `EventContextProvider` [src/npm-fastui/src/hooks/eventContext.tsx:13-18]()
3. Manages the lifecycle of event listeners (mounting/unmounting) [src/npm-fastui/src/events.ts:97-118]()

```mermaid
sequenceDiagram
    actor Component
    participant usePageEventListen as usePageEventListen()
    participant DOM as Document
    participant Event as Custom Event
    
    Component->>usePageEventListen: Call with PageEvent
    usePageEventListen->>DOM: Add event listener for "fastui:eventName"
    
    Note over DOM,Event: When event fires
    
    DOM-->>usePageEventListen: Event fired with detail data
    usePageEventListen-->>Component: Update with eventContext, fireId
    
    Note over Component: Component re-renders with new context
    
    Component->>usePageEventListen: clear()
    usePageEventListen-->>Component: Reset context and fireId
```

Sources: [src/npm-fastui/src/events.ts:91-128]()

## Integration with Components

Many FastUI components integrate with the event system to provide interactivity:

| Component | Event Property | Event Type | Purpose |
|-----------|---------------|------------|---------|
| Button | `on_click` | AnyEvent | Trigger when button is clicked |
| Link | `on_click` | AnyEvent | Trigger when link is clicked |
| Form | `submitTrigger` | PageEvent | Trigger form submission programmatically |
| ServerLoad | `load_trigger` | PageEvent | Trigger content loading |

Sources: [src/npm-fastui/src/events.ts:1-128]()

## Load Events

In addition to the four main event types, FastUI also has a special event called `loadEvent` (`fastui:load`) that is used specifically for the `ServerLoad` component to refresh its content [src/npm-fastui/src/events.ts:74-83](). This event includes details about the path to load and a reload value to force refreshes.

Sources: [src/npm-fastui/src/events.ts:74-83]()

## Authentication Events

The `AuthEvent` type provides a specialized mechanism for handling user authentication:

1. It can set a JWT token (for login) or clear it (for logout) [src/python-fastui/fastui/events.py:32-37]()
2. It can redirect the user to a specific URL after the authentication action [src/npm-fastui/src/events.ts:51-60]()

```mermaid
flowchart TD
    subgraph "Authentication Event Flow"
        login["Login Form Submit"]
        server["Server Processes Login"]
        createUser["Create User Object"]
        generateToken["Generate JWT Token"]
        fireEvent["FireEvent with AuthEvent"]
        processEvent["events.ts AuthEvent handler"]
        setStorage["localStorage.setItem(AUTH_TOKEN_KEY, token)"]
        redirect["Navigate to profile page"]
        
        login --> server
        server --> createUser
        createUser --> generateToken
        generateToken --> fireEvent
        fireEvent --> processEvent
        processEvent --> setStorage
        processEvent --> redirect
    end
```

Sources: [src/python-fastui/fastui/events.py:32-37](), [src/npm-fastui/src/events.ts:51-60]()

## Best Practices

When working with the FastUI Event System:

1. Use the appropriate event type for the intended action:
   - `PageEvent` for internal navigation and component communication
   - `GoToEvent` for URL-based navigation
   - `BackEvent` for simple back navigation
   - `AuthEvent` exclusively for authentication flows
2. When using `PageEvent`, the `name` property should be descriptive of the action (e.g., `"submit-form"`, `"tab"`, `"load"`) [src/python-fastui/fastui/events.py:11-17]()
3. The `context` property in `PageEvent` allows passing data to listening components via `ContextType`, enabling complex interactions [src/python-fastui/fastui/events.py:8-14](), [src/npm-fastui/src/hooks/eventContext.tsx:1-33]()
4. Chain events using the `next_event` property when you need to trigger multiple actions in sequence [src/python-fastui/fastui/events.py:16](), [src/npm-fastui/src/events.ts:34-36]()

Sources: [src/python-fastui/fastui/events.py:1-41](), [src/npm-fastui/src/events.ts:1-128]()

---

# Page: Component Reference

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

# Page: Form Components

# Form Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/forms.py](demo/forms.py)
- [src/npm-fastui/src/components/FormField.tsx](src/npm-fastui/src/components/FormField.tsx)
- [src/npm-fastui/src/components/form.tsx](src/npm-fastui/src/components/form.tsx)
- [src/python-fastui/fastui/components/forms.py](src/python-fastui/fastui/components/forms.py)

</details>



This page details the form components (`FormField*` variants, `Form`, `ModelForm`) and their Python and React implementations within FastUI. Form components allow users to collect structured input and submit it securely back to the backend handler with automatic type validation.

For broader context on how forms are automatically synthesized and validated, see [Form System](#4).

## 1. Form Base Components

FastUI provides a set of core form abstractions defined in Python. `BaseForm` serves as the abstract base class for form structures, while `Form` and `ModelForm` represent manual and auto-generated variants respectively [src/python-fastui/fastui/components/forms.py:167-222]().

```mermaid
classDiagram
    class BaseModel {
        <<pydantic>>
    }
    BaseModel <|-- BaseForm
    BaseForm <|-- Form
    BaseForm <|-- ModelForm

    class BaseForm {
        +str submit_url
        +dict initial
        +Literal method
        +Literal display_mode
        +bool submit_on_change
        +PageEvent submit_trigger
        +list loading
        +list footer
        +ClassNameField class_name
    }

    class Form {
        +list[FormField] form_fields
        +Literal type = "Form"
    }

    class ModelForm {
        +Type[BaseModel] model
        +Literal type = "ModelForm"
    }
```
Sources: [src/python-fastui/fastui/components/forms.py:167-230]()

### `Form` vs `ModelForm`
- **`Form`**: Requires explicit definition of `form_fields` using `FormField` union types (e.g., `FormFieldInput`, `FormFieldSelect`) [src/python-fastui/fastui/components/forms.py:204-211]().
- **`ModelForm`**: Accepts a Pydantic `model` class and automatically translates it into form fields during schema generation [src/python-fastui/fastui/components/forms.py:221-230](), [src/python-fastui/fastui/json_schema.py:27-30]().

Both components accept properties such as `submit_url`, `method` (`'POST'`, `'GET'`, or `'GOTO'`), `initial` values, and `footer` components [src/python-fastui/fastui/components/forms.py:170-193]().

Sources: [src/python-fastui/fastui/components/forms.py:167-230]()

---

## 2. Form Field Components

Individual form fields are modeled in Python as subclasses of `BaseFormField` [src/python-fastui/fastui/components/forms.py:18-44](). They specify field metadata like `name`, `title`, `required`, `locked`, and `error` [src/python-fastui/fastui/components/forms.py:21-34]().

```mermaid
flowchart TD
    subgraph "Python Code Entity Space"
        BaseFormField["BaseFormField<br>src/python-fastui/fastui/components/forms.py"]
        FormFieldInput["FormFieldInput"]
        FormFieldTextarea["FormFieldTextarea"]
        FormFieldBoolean["FormFieldBoolean"]
        FormFieldFile["FormFieldFile"]
        FormFieldSelect["FormFieldSelect"]
        FormFieldSelectSearch["FormFieldSelectSearch"]
    end

    BaseFormField --> FormFieldInput
    BaseFormField --> FormFieldTextarea
    BaseFormField --> FormFieldBoolean
    BaseFormField --> FormFieldFile
    BaseFormField --> FormFieldSelect
    BaseFormField --> FormFieldSelectSearch

    subgraph "TypeScript / React Entity Space"
        FormComp["FormComp<br>src/npm-fastui/src/components/form.tsx"]
        FormFieldInputComp["FormFieldInputComp<br>src/npm-fastui/src/components/FormField.tsx"]
        FormFieldTextareaComp["FormFieldTextareaComp"]
        FormFieldBooleanComp["FormFieldBooleanComp"]
        FormFieldFileComp["FormFieldFileComp"]
        FormFieldSelectComp["FormFieldSelectComp"]
        FormFieldSelectReactComp["FormFieldSelectReactComp"]
    end

    FormFieldInput --> FormFieldInputComp
    FormFieldTextarea --> FormFieldTextareaComp
    FormFieldBoolean --> FormFieldBooleanComp
    FormFieldFile --> FormFieldFileComp
    FormFieldSelect --> FormFieldSelectComp
    FormFieldSelect --> FormFieldSelectReactComp
    FormFieldSelectComp --> FormComp
```
Sources: [src/python-fastui/fastui/components/forms.py:18-162](), [src/npm-fastui/src/components/FormField.tsx:26-310](), [src/npm-fastui/src/components/form.tsx:15-142]()

### Available Field Types
- **`FormFieldInput`**: Standard text, number, date, email, or password inputs driven by `InputHtmlType` [src/python-fastui/fastui/components/forms.py:46-63]().
- **`FormFieldTextarea`**: Multi-line text inputs supporting explicit `rows` and `cols` [src/python-fastui/fastui/components/forms.py:65-85]().
- **`FormFieldBoolean`**: Checkboxes or toggle switches via the `mode` attribute (`'checkbox'` or `'switch'`) [src/python-fastui/fastui/components/forms.py:87-98]().
- **`FormFieldFile`**: File input elements supporting multi-file selections and `accept` filters [src/python-fastui/fastui/components/forms.py:100-111]().
- **`FormFieldSelect`**: Static dropdown selectors supporting single/multiple values and vanilla HTML or rich React-Select elements [src/python-fastui/fastui/components/forms.py:113-136]().
- **`FormFieldSelectSearch`**: Dynamic searchable selects that query an external `search_url` endpoint with debounce logic [src/python-fastui/fastui/components/forms.py:138-158]().

Sources: [src/python-fastui/fastui/components/forms.py:18-162]()

---

## 3. Frontend Implementation & Rendering

On the React frontend, `FormComp` (located in `src/npm-fastui/src/components/form.tsx`) manages form state, submission lifecycle, and validation errors [src/npm-fastui/src/components/form.tsx:15-142]().

```mermaid
sequenceDiagram
    participant User
    participant FormComp as "FormComp<br>src/npm-fastui/src/components/form.tsx"
    participant Request as "useRequest()<br>src/npm-fastui/src/tools.ts"
    participant Backend as "FastAPI Backend"

    User->>FormComp: Submits form (onSubmit)
    FormComp->>FormComp: Set locked = true, clear fieldErrors
    FormComp->>Request: request({ url: submitUrl, formData })
    Request->>Backend: HTTP POST / GET / GOTO
    
    alt Status 200 (Success)
        Backend-->>Request: Returns new FastProps[] response
        Request-->>FormComp: setResponseComponentProps(data)
        FormComp-->>User: Renders AnyCompList with response
    else Status 422 (Validation Error)
        Backend-->>Request: Returns ErrorResponse (detail.form)
        Request-->>FormComp: setFieldErrors(...) via locToName()
        FormComp-->>User: Renders inline field error descriptions
    end
```
Sources: [src/npm-fastui/src/components/form.tsx:43-94](), [src/npm-fastui/src/components/form.tsx:159-174]()

### State Management in `FormComp`
- **`locked`**: Disables inputs and shows loading components when a submission is underway [src/npm-fastui/src/components/form.tsx:30](), [src/npm-fastui/src/components/form.tsx:134]().
- **`fieldErrors`**: Maps incoming Pydantic validation error locations (parsed via `locToName`) to specific form field components [src/npm-fastui/src/components/form.tsx:31](), [src/npm-fastui/src/components/form.tsx:77-79](), [src/npm-fastui/src/components/form.tsx:166-174]().
- **`responseComponentProps`**: Replaces the form view with response components upon successful execution (HTTP 200) [src/npm-fastui/src/components/form.tsx:33](), [src/npm-fastui/src/components/form.tsx:72-73](), [src/npm-fastui/src/components/form.tsx:124-129]().

Sources: [src/npm-fastui/src/components/form.tsx:15-142]()

---

## 4. Submissions and Validation Handling

When handling submissions in Python, endpoints use the `fastui_form` dependency wrapper to parse, unflatten nested attributes, and validate payloads against the declared Pydantic model [src/python-fastui/fastui/forms.py:36-49]().

```python
@router.post('/login', response_model=FastUI, response_model_exclude_none=True)
async def login_form_post(form: Annotated[LoginForm, fastui_form(LoginForm)]):
    print(form)
    return [c.FireEvent(event=GoToEvent(url='/'))]
```
Sources: [demo/forms.py:111-115]()

If validation fails, FastAPI returns an HTTP 422 containing structured field errors which `FormComp` intercepts and displays next to the corresponding `FormField*Comp` elements [src/npm-fastui/src/components/form.tsx:75-84]().

Sources: [demo/forms.py:106-115](), [src/npm-fastui/src/components/form.tsx:70-84]()

---

# Page: Display Components

# Display Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/tables.py](demo/tables.py)
- [src/npm-fastui-bootstrap/src/toast.tsx](src/npm-fastui-bootstrap/src/toast.tsx)
- [src/npm-fastui/src/components/Code.tsx](src/npm-fastui/src/components/Code.tsx)
- [src/npm-fastui/src/components/Iframe.tsx](src/npm-fastui/src/components/Iframe.tsx)
- [src/npm-fastui/src/components/Json.tsx](src/npm-fastui/src/components/Json.tsx)
- [src/npm-fastui/src/components/Markdown.tsx](src/npm-fastui/src/components/Markdown.tsx)
- [src/npm-fastui/src/components/display.tsx](src/npm-fastui/src/components/display.tsx)
- [src/npm-fastui/src/components/heading.tsx](src/npm-fastui/src/components/heading.tsx)
- [src/npm-fastui/src/components/image.tsx](src/npm-fastui/src/components/image.tsx)
- [src/npm-fastui/src/components/pagination.tsx](src/npm-fastui/src/components/pagination.tsx)
- [src/npm-fastui/src/components/toast.tsx](src/npm-fastui/src/components/toast.tsx)
- [src/npm-fastui/src/components/video.tsx](src/npm-fastui/src/components/video.tsx)
- [src/python-fastui/fastui/components/display.py](src/python-fastui/fastui/components/display.py)

</details>



The Display Components in FastUI provide a comprehensive set of tools for rendering scalar data, structured models, rich text, code blocks, JSON, media elements (images, videos, iframes), and notifications (toasts). These components bridge Python backend data structures and React frontend presentation layers with extensive support for formatting modes and interactive click events.

For details on rendering tabular data specifically, refer to [Table Components](#3.3).

---

## Core Display Architecture

The core data display system centers around python Pydantic models defined in `fastui.components.display` and their corresponding React components in `src/npm-fastui/src/components/display.tsx`.

```mermaid
classDiagram
    class DisplayBase {
        +mode: DisplayMode?
        +title: str?
        +on_click: AnyEvent?
    }
    
    class DisplayMode {
        <<enumeration>>
        +auto
        +plain
        +datetime
        +date
        +duration
        +as_title
        +markdown
        +json
        +inline_code
        +currency
    }
    
    class Display {
        +value: JsonData
        +type: "Display"
    }
    
    class DisplayLookup {
        +field: str
        +table_width_percent: int?
    }
    
    class Details {
        +data: DataModel
        +fields: List[DisplayLookup|Display]?
        +class_name: str?
        +type: "Details"
    }
    
    DisplayBase <|-- Display
    DisplayBase <|-- DisplayLookup
    Details o-- "0..*" DisplayLookup
    Details o-- "0..*" Display
    DisplayBase -- DisplayMode
```
Sources: 
- [src/python-fastui/fastui/components/display.py:1-105]()
- [src/npm-fastui/src/components/display.tsx:1-282]()

### Display Modes

The `DisplayMode` enum controls formatting strategies for primitive values. The available display modes are defined in python and handled on the frontend via `DisplayPrimitive`:

| Mode | Python Definition | Frontend Handling |
|------|-------------------|-------------------|
| `auto` | `DisplayMode.auto` [src/python-fastui/fastui/components/display.py:21-21]() | `DisplayAuto` [src/npm-fastui/src/components/display.tsx:121-122]() |
| `plain` | `DisplayMode.plain` [src/python-fastui/fastui/components/display.py:22-22]() | `DisplayPlain` [src/npm-fastui/src/components/display.tsx:123-124]() |
| `datetime` | `DisplayMode.datetime` [src/python-fastui/fastui/components/display.py:23-23]() | `DisplayDateTime` [src/npm-fastui/src/components/display.tsx:125-126]() |
| `date` | `DisplayMode.date` [src/python-fastui/fastui/components/display.py:24-24]() | `DisplayDate` [src/npm-fastui/src/components/display.tsx:127-128]() |
| `duration` | `DisplayMode.duration` [src/python-fastui/fastui/components/display.py:25-25]() | `DisplayDuration` [src/npm-fastui/src/components/display.tsx:129-130]() |
| `as_title` | `DisplayMode.as_title` [src/python-fastui/fastui/components/display.py:26-26]() | `DisplayAsTitle` [src/npm-fastui/src/components/display.tsx:131-132]() |
| `markdown` | `DisplayMode.markdown` [src/python-fastui/fastui/components/display.py:27-27]() | `DisplayMarkdown` [src/npm-fastui/src/components/display.tsx:133-134]() |
| `json` | `DisplayMode.json` [src/python-fastui/fastui/components/display.py:28-28]() | `JsonComp` [src/npm-fastui/src/components/display.tsx:135-135]() |
| `inline_code` | `DisplayMode.inline_code` [src/python-fastui/fastui/components/display.py:29-29]() | `DisplayInlineCode` [src/npm-fastui/src/components/display.tsx:136-137]() |
| `currency` | `DisplayMode.currency` [src/python-fastui/fastui/components/display.py:30-30]() | `DisplayCurrency` [src/npm-fastui/src/components/display.tsx:138-139]() |

Sources:
- [src/python-fastui/fastui/components/display.py:18-31]()
- [src/npm-fastui/src/components/display.tsx:117-143]()

---

## Component Implementations

### Display, DisplayLookup, and Details

- **`Display`**: Renders an explicit scalar or nested `JsonData` value [src/python-fastui/fastui/components/display.py:56-63]().
- **`DisplayLookup`**: Extracts a named field from a row or data model context [src/python-fastui/fastui/components/display.py:46-53](). It includes `table_width_percent` for percentage-based column sizing in table views [src/python-fastui/fastui/components/display.py:52-53]().
- **`Details`**: Renders a complete data model (`DataModel`) using a definition list structure. If `fields` are omitted, a model validator (`_fill_fields`) automatically inspects `data.model_fields` and `model_computed_fields` to populate `DisplayLookup` instances [src/python-fastui/fastui/components/display.py:66-96]().

```mermaid
flowchart TD
    subgraph PythonSpace["Python Component Space"]
        DetailsModel["Details\n(fastui.components.display.Details)"]
        LookupModel["DisplayLookup\n(fastui.components.display.DisplayLookup)"]
        DisplayModel["Display\n(fastui.components.display.Display)"]
    end

    subgraph ReactSpace["React Component Space"]
        DetailsComp["DetailsComp\n(src/npm-fastui/src/components/details.tsx)"]
        DisplayComp["DisplayComp\n(src/npm-fastui/src/components/display.tsx)"]
        DisplayRender["DisplayRender\n(src/npm-fastui/src/components/display.tsx)"]
    end

    DetailsModel -->|"Serializes fields"| DetailsComp
    LookupModel -->|"Resolved field name"| DisplayComp
    DisplayModel -->|"Direct value"| DisplayComp
    DisplayComp --> DisplayRender
```
Sources:
- [src/python-fastui/fastui/components/display.py:46-105]()
- [src/npm-fastui/src/components/display.tsx:14-30]()

### Markdown, Code, and Json Components

- **`Markdown`**: Renders markdown strings via `MarkdownComp` / `MarkdownLazy` [src/npm-fastui/src/components/display.tsx:12]().
- **`Code`**: Lazy-loads syntax-highlighted code blocks via `CodeComp` (`src/npm-fastui/src/components/Code.tsx`) [src/npm-fastui/src/components/Code.tsx:1-3]().
- **`Json`**: Parses or stringifies JSON payloads into formatted code blocks via `JsonComp` (`src/npm-fastui/src/components/Json.tsx`) [src/npm-fastui/src/components/Json.tsx:1-18]().

Sources:
- [src/npm-fastui/src/components/Code.tsx:1-3]()
- [src/npm-fastui/src/components/Json.tsx:1-18]()
- [src/npm-fastui/src/components/display.tsx:12-12]()

### Media Components: Image, Iframe, and Video

- **`Image`**: Renders `<img>` elements with source, alt text, dimensions, and click trigger support (`ImageComp`) [src/npm-fastui/src/components/image.tsx:8-25]().
- **`Iframe`**: Renders embedded frames with sandbox, source document, and dimensions (`IframeComp`) [src/npm-fastui/src/components/Iframe.tsx:5-8]().
- **`Video`**: Renders HTML5 `<video>` elements supporting multiple sources, autoplay, controls, loop, and poster images (`VideoComp`) [src/npm-fastui/src/components/video.tsx:5-22]().

```mermaid
flowchart TD
    subgraph PythonMedia["Python Models"]
        ImageModel["c.Image"]
        IframeModel["c.Iframe"]
        VideoModel["c.Video"]
    end

    subgraph ReactMedia["React Renderers"]
        ImageComp["ImageComp\n(src/npm-fastui/src/components/image.tsx)"]
        IframeComp["IframeComp\n(src/npm-fastui/src/components/Iframe.tsx)"]
        VideoComp["VideoComp\n(src/npm-fastui/src/components/video.tsx)"]
    end

    ImageModel --> ImageComp
    IframeModel --> IframeComp
    VideoModel --> VideoComp
```
Sources:
- [src/npm-fastui/src/components/image.tsx:8-25]()
- [src/npm-fastui/src/components/Iframe.tsx:5-8]()
- [src/npm-fastui/src/components/video.tsx:5-22]()

### Toast Component

The `Toast` component handles trigger-based notification popups. 
- In the core package, `ToastComp` listens to page events and triggers alerts/clear lifecycle handlers (`src/npm-fastui/src/components/toast.tsx`) [src/npm-fastui/src/components/toast.tsx:7-22]().
- In the bootstrap package, `Toast` integrates with `react-bootstrap` to display styled toast containers (`src/npm-fastui-bootstrap/src/toast.tsx`) [src/npm-fastui-bootstrap/src/toast.tsx:6-25]().

Sources:
- [src/npm-fastui/src/components/toast.tsx:7-22]()
- [src/npm-fastui-bootstrap/src/toast.tsx:6-25]()

---

## Frontend Rendering and Data Flow

The `DisplayComp` component evaluates whether a custom renderer is registered [src/npm-fastui/src/components/display.tsx:15-18](), wraps itself in a `LinkRender` if an `onClick` event is present [src/npm-fastui/src/components/display.tsx:21-26](), and delegates to `DisplayRender` [src/npm-fastui/src/components/display.tsx:28]().

```mermaid
flowchart TD
    Start["DisplayComp"] --> CheckCustom{"useCustomRender?"}
    CheckCustom -->|Yes| Custom["CustomRenderComp"]
    CheckCustom -->|No| CheckClick{"has onClick?"}
    CheckClick -->|Yes| Wrapped["LinkRender + DisplayRender"]
    CheckClick -->|No| Direct["DisplayRender"]
    
    Direct --> ModeCheck{"mode == 'json'?"}
    ModeCheck -->|Yes| RenderJson["JsonComp"]
    ModeCheck -->|No| ArrayCheck{"Array.isArray(value)?"}
    ArrayCheck -->|Yes| RenderArray["DisplayArray"]
    ArrayCheck -->|No| ObjCheck{"typeof value == 'object'?"}
    ObjCheck -->|Yes| ComponentCheck{"nestableSubcomponents.includes(value.type)?"}
    ComponentCheck -->|Yes| AnyComp["AnyComp"]
    ComponentCheck -->|No| RenderObj["DisplayObject"]
    ObjCheck -->|No| Primitive["DisplayPrimitive"]
```
Sources:
- [src/npm-fastui/src/components/display.tsx:14-69]()

---

# Page: Table Components

# Table Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/tests.py](demo/tests.py)
- [src/npm-fastui-bootstrap/src/pagination.tsx](src/npm-fastui-bootstrap/src/pagination.tsx)
- [src/npm-fastui/src/components/details.tsx](src/npm-fastui/src/components/details.tsx)
- [src/npm-fastui/src/components/table.tsx](src/npm-fastui/src/components/table.tsx)
- [src/python-fastui/fastui/class_name.py](src/python-fastui/fastui/class_name.py)
- [src/python-fastui/fastui/components/tables.py](src/python-fastui/fastui/components/tables.py)
- [src/python-fastui/pyproject.toml](src/python-fastui/pyproject.toml)
- [src/python-fastui/tests/test_tables_display.py](src/python-fastui/tests/test_tables_display.py)

</details>



Table Components in FastUI provide a robust mechanism for displaying tabular data with automatic column inference, pagination support, custom column formatting, and interactive row/cell events. This document details the Python and TypeScript implementations of the table system.

## Overview

The table system comprises two primary Python component models defined in `fastui.components.tables`:
1. `Table` (`src/python-fastui/fastui/components/tables.py:20-74`): Manages data sequences, column definitions, and model inference.
2. `Pagination` (`src/python-fastui/fastui/components/tables.py:75-99`): Handles paging metadata, total counts, and query parameters.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TableSystem["Table System"]
        TableComp["Table Component"]
        PaginationComp["Pagination Component"]
    end

    subgraph "CodeEntitySpace"
        PyTable["Table (fastui/components/tables.py)"]
        PyPagination["Pagination (fastui/components/tables.py)"]
        DisplayLookup["DisplayLookup (fastui/components/display.py)"]
        ReactTable["TableComp (src/components/table.tsx)"]
        ReactPagination["Pagination (src/pagination.tsx)"]
    end

    TableSystem --> TableComp
    TableSystem --> PaginationComp
    TableComp --> PyTable
    PaginationComp --> PyPagination
    PyTable --> DisplayLookup
    PyTable --> ReactTable
    PyPagination --> ReactPagination
```

Sources: [src/python-fastui/fastui/components/tables.py:20-98](), [src/npm-fastui/src/components/table.tsx:10-37](), [src/npm-fastui-bootstrap/src/pagination.tsx:13-77]()

## Table Component

The `Table` class (`[src/python-fastui/fastui/components/tables.py:20-74]()`) serializes row data and column configurations for the frontend.

### Component Structure & Validation

```mermaid
classDiagram
    class Table {
        +Sequence data_model_data data
        +list DisplayLookup columns
        +type data_model
        +str no_data_message
        +ClassNameField class_name
        +Literal type
        +_fill_columns() Self
        +__get_pydantic_json_schema__()
    }
    class DisplayLookup {
        +string field
        +string title
        +DisplayMode mode
        +AnyEvent onClick
        +int tableWidthPercent
    }
    Table --> "0..*" DisplayLookup : "columns"
```

Sources: [src/python-fastui/fastui/components/tables.py:20-74]()

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `data` | `Sequence[DataModel]` | Sequence of data items to display in rows (`[src/python-fastui/fastui/components/tables.py:23-24]()`). |
| `columns` | `list[DisplayLookup] \| None` | Column definitions. Inferred automatically if omitted (`[src/python-fastui/fastui/components/tables.py:26-27]()`). |
| `data_model` | `type[BaseModel] \| None` | Explicit data model type for inference (`[src/python-fastui/fastui/components/tables.py:29-30]()`). |
| `no_data_message` | `str \| None` | Message displayed when `data` is empty (`[src/python-fastui/fastui/components/tables.py:32-33]()`). |
| `class_name` | `ClassNameField` | Optional CSS classes (`[src/python-fastui/fastui/components/tables.py:35-36]()`). |
| `type` | `Literal['Table']` | Component discriminator set to `'Table'` (`[src/python-fastui/fastui/components/tables.py:38-39]()`). |

Sources: [src/python-fastui/fastui/components/tables.py:20-39]()

### Automatic Column Inference

When `columns` is `None`, the `_fill_columns` model validator (`[src/python-fastui/fastui/components/tables.py:41-62]`) inspects the model fields and computed fields of either `data_model` or the first element in `data`:

```python
@pydantic.model_validator(mode='after')
def _fill_columns(self) -> _te.Self:
    if self.data_model:
        data_model_type = self.data_model
    else:
        try:
            data_model_type = type(self.data[0])
        except IndexError:
            raise ValueError('Cannot infer model from empty data, please set `Table(..., model=MyModel)`')
    ...
```

Sources: [src/python-fastui/fastui/components/tables.py:41-63]()

## Pagination Component

The `Pagination` model (`[src/python-fastui/fastui/components/tables.py:75-99]`) provides metadata for rendering pagination controls.

### Key Properties & Computed Fields

| Property | Type | Description |
|----------|------|-------------|
| `page` | `int` | Current page number (`[src/python-fastui/fastui/components/tables.py:78-79]`). |
| `page_size` | `int` | Number of items per page (`[src/python-fastui/fastui/components/tables.py:81-82]`). |
| `total` | `int` | Total number of items (`[src/python-fastui/fastui/components/tables.py:84-85]`). |
| `page_query_param` | `str` | Query parameter name for page navigation, default `'page'` (`[src/python-fastui/fastui/components/tables.py:87-88]`). |
| `page_count` | `int` | Computed field calculated as `(total - 1) // page_size + 1` (`[src/python-fastui/fastui/components/tables.py:96-98]`). |

Sources: [src/python-fastui/fastui/components/tables.py:75-98]()

## Frontend Implementation

On the React side, tables and pagination are implemented in `@pydantic/fastui` and styled packages like `-bootstrap`.

### Table Component Rendering (`TableComp`)

`TableComp` (`[src/npm-fastui/src/components/table.tsx:10-37]()`) iterates over `columns` to create table headers (`<th>`) and maps over `data` rows and columns to render individual `Cell` components (`[src/npm-fastui/src/components/table.tsx:41-50]()`).

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        TableComp["TableComp (src/components/table.tsx)"]
        Cell["Cell (src/components/table.tsx)"]
        DisplayComp["DisplayComp (src/components/display.tsx)"]
        Pagination["Pagination (src/pagination.tsx)"]
        PaginationLink["PaginationLink (src/pagination.tsx)"]
    end

    TableComp --> Cell
    Cell --> DisplayComp
    Pagination --> PaginationLink
```

Sources: [src/npm-fastui/src/components/table.tsx:10-50](), [src/npm-fastui-bootstrap/src/pagination.tsx:13-101]()

### Pagination Rendering (`Pagination`)

The bootstrap pagination component (`[src/npm-fastui-bootstrap/src/pagination.tsx:13-77]()`) builds range links, handles ellipses for large page counts, and renders `PaginationLink` items (`[src/npm-fastui-bootstrap/src/pagination.tsx:79-101]()`) with `go-to` events bound to query parameters.

Sources: [src/npm-fastui-bootstrap/src/pagination.tsx:13-101]()

---

# Page: Layout & Navigation Components

# Layout & Navigation Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bump_npm.py](bump_npm.py)
- [demo/shared.py](demo/shared.py)
- [src/npm-fastui-bootstrap/src/footer.tsx](src/npm-fastui-bootstrap/src/footer.tsx)
- [src/npm-fastui-bootstrap/src/modal.tsx](src/npm-fastui-bootstrap/src/modal.tsx)
- [src/npm-fastui-bootstrap/src/navbar.tsx](src/npm-fastui-bootstrap/src/navbar.tsx)
- [src/npm-fastui/src/components/LinkList.tsx](src/npm-fastui/src/components/LinkList.tsx)
- [src/npm-fastui/src/components/button.tsx](src/npm-fastui/src/components/button.tsx)
- [src/npm-fastui/src/components/div.tsx](src/npm-fastui/src/components/div.tsx)
- [src/npm-fastui/src/components/footer.tsx](src/npm-fastui/src/components/footer.tsx)
- [src/npm-fastui/src/components/link.tsx](src/npm-fastui/src/components/link.tsx)
- [src/npm-fastui/src/components/modal.tsx](src/npm-fastui/src/components/modal.tsx)
- [src/npm-fastui/src/components/navbar.tsx](src/npm-fastui/src/components/navbar.tsx)

</details>



This page details the implementation, data flow, and rendering mechanisms for FastUI's layout and navigation components, including `Page`, `Div`, `Navbar`, `Footer`, `Modal`, `Link`, `LinkList`, `Button`, `PageTitle`, `Heading`, and `Spinner`. These components form the structural framework and routing interfaces of a FastUI application across both the core `@pydantic/fastui` package and the bootstrap-specific extension package.

---

## 1. Structure & Container Components

Structural components organize the visual hierarchy of the user interface. The `Page` and `Div` components act as wrappers that render lists of sub-components using `AnyCompList` [src/npm-fastui/src/components/div.tsx:8-12](). 

In Python applications, container layout patterns are typically initialized within shared layout wrappers, such as the `demo_page` helper which bundles `PageTitle`, `Navbar`, `Page`, and `Footer` components [demo/shared.py:8-53]().

- `Page`: Renders a top-level container div with full page styling semantics.
- `Div`: Renders a generic container block for grouping child elements.
- `Heading` & `PageTitle`: Manage document metadata and section headers.

```mermaid
graph TD
    A["demo_page"] --> B["PageTitle"]
    A --> C["Navbar"]
    A --> D["Page"]
    A --> E["Footer"]
    D --> F["Heading"]
    D --> G["AnyCompList"]
```
*Sources: [demo/shared.py:8-53](), [src/npm-fastui/src/components/div.tsx:8-12]()*

---

## 2. Navigation & Link Components

Navigation components (`Navbar`, `Footer`, `Link`, and `LinkList`) handle intra-application routing and external link rendering. 

### Navbar and Footer
The core implementations of `Navbar` and `Footer` construct navigation items by assigning default modes (`navbar` or `footer`) and mapping over link arrays [src/npm-fastui/src/components/navbar.tsx:7-29](), [src/npm-fastui/src/components/footer.tsx:7-21](). In the bootstrap package, these are extended with responsive collapse toggles and styled lists [src/npm-fastui-bootstrap/src/navbar.tsx:5-38](), [src/npm-fastui-bootstrap/src/footer.tsx:4-22]().

### Link and LinkList
Links support client-side routing events via `GoToEvent` and query parameter calculations through `LocationContext` [src/npm-fastui/src/components/link.tsx:25-52](). `LinkList` iterates over multiple links, wrapping each in a designated layout class [src/npm-fastui/src/components/LinkList.tsx:7-18]().

```mermaid
graph TD
    sub-heading["Link Navigation Flow"]
    A["LinkComp"] --> B["LinkRender"]
    B --> C["LocationContext"]
    B --> D["useFireEvent"]
    D --> E["GoToEvent"]
```
*Sources: [src/npm-fastui/src/components/navbar.tsx:7-29](), [src/npm-fastui/src/components/footer.tsx:7-21](), [src/npm-fastui/src/components/link.tsx:25-52](), [src/npm-fastui/src/components/LinkList.tsx:7-18]()*

---

## 3. Interactive & Action Components

Interactive components like `Button`, `Modal`, and `Spinner` manage user-triggered actions and asynchronous overlays.

### Button
The `Button` component renders standard HTML button elements bound to event execution handlers via `useFireEvent` [src/npm-fastui/src/components/button.tsx:8-18]().

### Modal
Modals listen for page events to control visibility state. The bootstrap implementation uses `usePageEventListen` to manage open triggers, contexts, and modal dialog rendering [src/npm-fastui-bootstrap/src/modal.tsx:5-27](), whereas the core package provides a fallback warning hook [src/npm-fastui/src/components/modal.tsx:7-22]().

```mermaid
graph TD
    sub-heading["Modal Event Binding"]
    A["Modal"] --> B["usePageEventListen"]
    B --> C["EventContextProvider"]
    C --> D["BootstrapModal"]
    D --> E["AnyCompList"]
```
*Sources: [src/npm-fastui/src/components/button.tsx:8-18](), [src/npm-fastui-bootstrap/src/modal.tsx:5-27](), [src/npm-fastui/src/components/modal.tsx:7-22]()*

---

## 4. Architecture & Component Dispatch Mapping

The following diagrams bridge the conceptual layout system with the underlying TypeScript and React code entities, mapping natural language responsibilities to concrete functions and modules.

```mermaid
graph TD
    sub-heading["Layout Architecture Mapping"]
    LayoutConcept["Container Layout"] --> DivModule["DivComp (div.tsx)"]
    NavigationConcept["Navbar Links"] --> NavbarModule["NavbarComp (navbar.tsx)"]
    BootstrapNav["Bootstrap Navbar"] --> BootstrapNavbarModule["Navbar (src/npm-fastui-bootstrap/src/navbar.tsx)"]
    ActionConcept["Button Actions"] --> ButtonModule["ButtonComp (button.tsx)"]
    OverlayConcept["Modal Dialogs"] --> ModalModule["Modal (src/npm-fastui-bootstrap/src/modal.tsx)"]
```
*Sources: [src/npm-fastui/src/components/div.tsx:8-12](), [src/npm-fastui/src/components/navbar.tsx:7-29](), [src/npm-fastui-bootstrap/src/navbar.tsx:5-38](), [src/npm-fastui/src/components/button.tsx:8-18](), [src/npm-fastui-bootstrap/src/modal.tsx:5-27]()*

```mermaid
graph TD
    sub-heading["Event and Routing Entity Space"]
    RoutingConcept["URL Transition"] --> LinkRenderClass["LinkRender (link.tsx)"]
    LinkRenderClass --> LocationCtx["LocationContext (locationContext.ts)"]
    LinkRenderClass --> FireEventHook["useFireEvent (events.ts)"]
    EventListenConcept["Open Trigger Listener"] --> EventListenHook["usePageEventListen (events.ts)"]
    EventListenHook --> ModalComponent["Modal (src/npm-fastui-bootstrap/src/modal.tsx)"]
```
*Sources: [src/npm-fastui/src/components/link.tsx:25-52](), [src/npm-fastui-bootstrap/src/modal.tsx:5-27]() *

---

# Page: Server Load Component

# Server Load Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/__init__.py](demo/__init__.py)
- [demo/sse.py](demo/sse.py)
- [src/npm-fastui/src/components/FireEvent.tsx](src/npm-fastui/src/components/FireEvent.tsx)
- [src/npm-fastui/src/components/ServerLoad.tsx](src/npm-fastui/src/components/ServerLoad.tsx)
- [src/npm-fastui/src/tools.ts](src/npm-fastui/src/tools.ts)

</details>



## Purpose

The `ServerLoad` component provides a mechanism for dynamically loading UI components from server endpoints. It supports standard HTTP requests, deferred loading triggered by page events, and Server-Sent Events (SSE) for real-time streaming updates. 

Sources: [src/npm-fastui/src/components/ServerLoad.tsx:17-35]()

## Component Architecture

The component uses specialized subcomponents depending on whether initial components, deferred event triggers, or SSE streaming options are set.

### Architecture Mapping Diagram

```mermaid
graph TD
    SLC["ServerLoadComp"] -->|"components provided"| SLD["ServerLoadDefer"]
    SLC -->|"sse=true, no components"| SLSSE["ServerLoadSSE"]
    SLC -->|"default/fetch"| SLF["ServerLoadFetch"]
    
    SLD -->|"loadTrigger fired, sse=true"| SLSSE
    SLD -->|"loadTrigger fired, sse=false"| SLF
    SLD -->|"no loadTrigger fired"| ACL["AnyCompList"]
    
    SLF -->|"useRequest()"| API["HTTP API Request"]
    SLSSE -->|"useSSE()"| SSE["Server-Sent Events Stream"]
    
    API --> RND["Render"]
    SSE --> RND
    RND -->|"renders"| FP["FastProps[]"]
```
Sources: [src/npm-fastui/src/components/ServerLoad.tsx:17-35](), [src/npm-fastui/src/components/ServerLoad.tsx:46-62]()

## Component Properties

| Property | Type | Description |
|----------|------|-------------|
| `path` | `string` | The API endpoint path to load components from |
| `components` | `FastProps[]` | Optional initial components to render |
| `loadTrigger` | `PageEvent` | Optional event that triggers deferred loading from server |
| `sse` | `boolean` | Whether to use Server-Sent Events for real-time updates |
| `method` | `Method` | HTTP method to use (`GET`, `POST`, `PATCH`, `PUT`, `DELETE`) |
| `sseRetry` | `number` | Retry interval in milliseconds for SSE connections |

Sources: [src/npm-fastui/src/components/ServerLoad.tsx:18](), [src/npm-fastui/src/tools.ts:7]()

## Implementation Details

### ServerLoadComp

`ServerLoadComp` acts as the primary dispatch entry point, selecting between `ServerLoadDefer`, `ServerLoadSSE`, and `ServerLoadFetch` based on the supplied props [src/npm-fastui/src/components/ServerLoad.tsx:17-35]().

```mermaid
flowchart LR
    subgraph "ServerLoadComp Decision Flow"
        A["ServerloadProps"] --> B{"components provided?"}
        B -->|"Yes"| C["ServerLoadDefer"]
        B -->|"No"| D{"sse enabled?"}
        D -->|"Yes"| E["ServerLoadSSE"]
        D -->|"No"| F["ServerLoadFetch"]
    end
```
Sources: [src/npm-fastui/src/components/ServerLoad.tsx:17-35]()

### ServerLoadDefer

`ServerLoadDefer` handles scenarios where initial components are displayed immediately, but a subsequent server fetch or stream can be triggered via a `loadTrigger` page event [src/npm-fastui/src/components/ServerLoad.tsx:46-62](). It uses `usePageEventListen` to monitor for the specified event [src/npm-fastui/src/components/ServerLoad.tsx:47]().

Sources: [src/npm-fastui/src/components/ServerLoad.tsx:46-62]()

### ServerLoadFetch

`ServerLoadFetch` performs standard HTTP loading:
1. Calls the endpoint using the `useRequest` hook [src/npm-fastui/src/components/ServerLoad.tsx:76-77]().
2. Handles status codes `200`, `345` (treated as successful component definitions), and `404` (redirects to `NotFoundComp`) [src/npm-fastui/src/components/ServerLoad.tsx:82-99]().
3. Supports automatic fragment scrolling if a `#fragment` is present in the path [src/npm-fastui/src/components/ServerLoad.tsx:88-96]().

Sources: [src/npm-fastui/src/components/ServerLoad.tsx:70-114]()

### ServerLoadSSE

`ServerLoadSSE` handles live streaming data updates via SSE:
1. Establishes a connection using `useSSE` pointing to `useServerUrl(path)` [src/npm-fastui/src/components/ServerLoad.tsx:125-127]().
2. Parses incoming messages as component lists (`FastProps[]`) via `onMessage` [src/npm-fastui/src/components/ServerLoad.tsx:126]().

Sources: [src/npm-fastui/src/components/ServerLoad.tsx:122-130]()

## Data Flow

```mermaid
sequenceDiagram
    participant Client as "Browser"
    participant SLC as "ServerLoadComp"
    participant API as "Server API Endpoint"
    
    Client->>SLC: Mount component
    
    alt Initial components provided
        SLC->>Client: Render initial components (AnyCompList)
        alt loadTrigger event fired
            Client->>SLC: Fire event
            SLC->>API: Request components via useRequest() / useSSE()
            API->>SLC: Return components JSON
            SLC->>Client: Render updated components
        end
    else SSE enabled
        SLC->>API: Establish fetchEventSource connection
        API->>SLC: Stream chunks (data: {...})
        SLC->>Client: Re-render with updated component tree
    else Standard fetch
        SLC->>API: HTTP Request via useRequest()
        API->>SLC: Return FastUI components JSON
        SLC->>Client: Render components
    end
```
Sources: [src/npm-fastui/src/components/ServerLoad.tsx:70-130](), [src/npm-fastui/src/tools.ts:9-164]()

## Server Implementation

### Standard HTTP Endpoint

Server endpoints return a serialized `FastUI` model containing component lists:

```python
@router.get('/api/data')
async def get_data():
    return FastUI(root=[
        c.Text(text='Dynamically loaded content'),
        c.Button(text='Refresh', on_click=PageEvent(name='refresh'))
    ])
```
Sources: [demo/__init__.py:36-41]()

### Server-Sent Events Endpoint

For real-time streaming, endpoints yield SSE-formatted strings containing JSON-serialized `FastUI` models:

```python
async def canned_ai_response_generator() -> AsyncIterable[str]:
    output = ''
    for time, text in CANNED_RESPONSE:
        await asyncio.sleep(time)
        output += text
        m = FastUI(root=[c.Markdown(text=output)])
        yield f'data: {m.model_dump_json(by_alias=True, exclude_none=True)}\n\n'

@router.get('/sse')
async def sse_ai_response() -> StreamingResponse:
    return StreamingResponse(canned_ai_response_generator(), media_type='text/event-stream')
```
Sources: [demo/sse.py:13-25]()

## Network Request Handling

### HTTP Requests (`useRequest`)

The `useRequest` hook wraps `request()` to execute calls and manage global error states through `ErrorContext` [src/npm-fastui/src/tools.ts:9-28](). It serializes JSON payloads, manages custom authorization headers from `localStorage`, and validates expected response statuses [src/npm-fastui/src/tools.ts:41-99]().

Sources: [src/npm-fastui/src/tools.ts:9-99]()

### Server-Sent Events (`useSSE`)

The `useSSE` hook uses `@microsoft/fetch-event-source` to maintain resilient stream connections [src/npm-fastui/src/tools.ts:2](), supporting authorization headers, message deserialization, and retry strategies [src/npm-fastui/src/tools.ts:101-164]().

Sources: [src/npm-fastui/src/tools.ts:101-164]()

## URL Handling

The `useServerUrl` helper resolves the target API route:
1. Strips configured path prefixes using `APIPathStrip` [src/npm-fastui/src/components/ServerLoad.tsx:161-163]().
2. Applies any active event context variables [src/npm-fastui/src/components/ServerLoad.tsx:164-165]().
3. Formats as either a direct relative path or a query parameter based on `APIPathMode` [src/npm-fastui/src/components/ServerLoad.tsx:167-171]().

Sources: [src/npm-fastui/src/components/ServerLoad.tsx:159-172]()

## Integration With Event System

`ServerLoad` integrates with the broader FastUI event system through:
* `loadTrigger`: A `PageEvent` object that instructs `ServerLoadDefer` when to refetch [src/npm-fastui/src/components/ServerLoad.tsx:40]().
* `EventContextProvider`: Scopes event contexts downward to child components during deferred reloads [src/npm-fastui/src/components/ServerLoad.tsx:51]().

Sources: [src/npm-fastui/src/components/ServerLoad.tsx:47-57]()

## Common Use Cases

1. Lazy-loading content blocks that require expensive computation or asynchronous fetching.
2. Streaming real-time updates (e.g., AI token generation or live logs) via SSE [demo/sse.py:13-25]().
3. Event-driven re-fetching of panels when user interactions occur elsewhere on the page.

Sources: [src/npm-fastui/src/components/ServerLoad.tsx:17-35](), [demo/sse.py:13-25]()

---

# Page: Form System

# Form System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python-fastui/fastui/forms.py](src/python-fastui/fastui/forms.py)
- [src/python-fastui/tests/test_forms.py](src/python-fastui/tests/test_forms.py)

</details>



The Form System in FastUI enables automatic generation, rendering, and validation of web forms directly from Pydantic models. It bridges Python data structures with interactive React form components, handling input unflattening, server-side parsing, validation, and error reporting.

As a parent page, this section provides a high-level architectural overview. For detailed technical mechanics, refer to the child pages:
- [Form Generation](#4.1) — Details on converting Pydantic models to JSON schemas and form fields via `json_schema.py`.
- [Form Validation](#4.2) — Details on server-side parsing (`fastui.forms`), unflattening, and frontend error rendering.

Sources:
- [src/python-fastui/fastui/forms.py:36-49]()
- [src/python-fastui/fastui/components/forms.py:216-229]()

## Form System Architecture

The Form System connects Python data models to web forms through JSON Schema as an intermediary format. Forms are generated from Pydantic models, rendered as React components, processed on submission, and validated against the original model.

```mermaid
flowchart TD
    subgraph "Python Backend"
        PydanticModel["PydanticModel"]
        JsonSchema["JsonSchema"]
        FormFields["FormFields"]
        FastUIForm["FastUIFormComponents"]
    end
    
    subgraph "Frontend Rendering"
        ModelForm["ModelFormComponent"]
        Form["FormComponent"]
        FormFieldComponents["FormFieldComponents"]
        ReactFormElements["ReactFormElements"]
    end
    
    PydanticModel -->|"model_json_schema"| JsonSchema
    JsonSchema -->|"model_json_schema_to_fields"| FormFields
    FormFields --> FastUIForm
    
    FastUIForm -->|"JSON response"| ModelForm
    ModelForm --> Form
    Form --> FormFieldComponents
    FormFieldComponents --> ReactFormElements
    
    subgraph "Form Submission"
        Submit["FormSubmit"]
        FastUIFormDep["fastui_form_dependency"]
        Validation["ModelValidation"]
        Response["ApiResponse"]
    end
    
    ReactFormElements --> Submit
    Submit -->|"POST request"| FastUIFormDep
    FastUIFormDep --> Validation
    Validation --> Response
    Response --> ModelForm
```

Sources:
- [src/python-fastui/fastui/json_schema.py:27-30]()
- [src/python-fastui/fastui/components/forms.py:216-229]()
- [src/python-fastui/fastui/forms.py:36-49]()

## 4.1 Form Generation

FastUI automatically inspects Pydantic models to generate form schemas and fields. By introspecting type annotations, constraints, fields, and nested structures, the backend produces structured field definitions that tell the frontend what controls to render (inputs, textareas, file upload widgets, selects, etc.).

For complete details on schema conversion rules, handling of special annotations like `FormFile` or `Textarea`, and field mappings, see [Form Generation](#4.1).

Sources:
- [src/python-fastui/fastui/json_schema.py:27-30]()
- [src/python-fastui/fastui/forms.py:52-143]()

## 4.2 Form Validation

When a user submits a form, the payload is sent as multipart form data or URL-encoded form data. FastUI's server-side helpers parse and unflatten these inputs into nested dictionaries, matching the original Pydantic model structure. Validation is then executed via Pydantic, raising structured 422 errors if input constraints fail.

For complete details on request unflattening, the `fastui_form()` dependency injection utility, and error payload formatting, see [Form Validation](#4.2).

Sources:
- [src/python-fastui/fastui/forms.py:36-49]()
- [src/python-fastui/fastui/forms.py:176-192]()
- [src/python-fastui/tests/test_forms.py:92-114]()

## Form Containers and Components

FastUI provides container components to host form controls:

- `ModelForm`: Automatically generates fields from a provided Pydantic model and handles submission binding [src/python-fastui/fastui/components/forms.py:166-229]().
- `Form`: Allows manual specification of form fields for custom layouts [src/python-fastui/fastui/components/forms.py:18-162]().

Sources:
- [src/python-fastui/fastui/components/forms.py:18-229]()
- [src/python-fastui/tests/test_forms.py:33-90]()

---

# Page: Form Generation

# Form Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python-fastui/fastui/json_schema.py](src/python-fastui/fastui/json_schema.py)
- [src/python-fastui/tests/test_json_schema.py](src/python-fastui/tests/test_json_schema.py)

</details>



This document explains how FastUI automatically generates form interfaces from Pydantic models via `json_schema.py` conversion. It covers the process of converting Pydantic models to form components, the available form field types, and how schema elements are translated into form definitions. For information about form validation and submission handling, see [Form Validation](#4.2).

## Overview

FastUI's form generation system allows developers to define forms using Pydantic models and automatically render them as interactive HTML components in the frontend. This approach eliminates manual form field duplication between backend and frontend code by leveraging Pydantic's JSON schema generation (`model_json_schema()`) and translating it via `model_json_schema_to_fields` defined in `src/python-fastui/fastui/json_schema.py`.

```mermaid
flowchart TB
    subgraph "Python Backend"
        PydanticModel["BaseModel"]
        JsonSchema["model_json_schema()"]
        FormFields["model_json_schema_to_fields()"]
        ModelForm["ModelForm Component"]
    end
    
    subgraph "Frontend"
        ReactForm["React Form Component"]
        FormElements["Form Field Components"]
        UserInput["User Input"]
        FormSubmission["Form Submission"]
    end
    
    PydanticModel -->|"Generates"| JsonSchema
    JsonSchema -->|"json_schema_obj_to_fields()"| FormFields
    FormFields --> ModelForm
    ModelForm -->|"JSON payload"| ReactForm
    ReactForm --> FormElements
    FormElements --> UserInput
    UserInput --> FormSubmission
    FormSubmission -->|"fastui_form dependency"| PydanticModel
```

Sources: [src/python-fastui/fastui/json_schema.py:27-30]()

## Form Generation Process

The form generation process transforms a Pydantic model into a JSON schema dictionary, which is then recursively traversed to emit concrete `FormField` instances (`FormFieldBoolean`, `FormFieldInput`, `FormFieldTextarea`, `FormFieldFile`, etc.).

### From Pydantic Model to Form Fields

```mermaid
sequenceDiagram
    participant Developer
    participant ModelForm as "ModelForm"
    participant SchemaModule as "json_schema.py"
    participant Frontend as "React Frontend"

    Developer->>ModelForm: "Instantiate ModelForm(model=LoginForm)"
    ModelForm->>SchemaModule: "model_json_schema_to_fields(model)"
    SchemaModule->>SchemaModule: "model.model_json_schema()"
    SchemaModule->>SchemaModule: "json_schema_obj_to_fields(schema, ...)"
    SchemaModule->>SchemaModule: "json_schema_any_to_fields(value, ...)"
    SchemaModule-->>ModelForm: "List[FormField]"
    ModelForm-->>Frontend: "Serialize to AnyComponent JSON"
    Frontend->>Frontend: "Render form inputs"
```

Sources: [src/python-fastui/fastui/json_schema.py:27-30](), [src/python-fastui/fastui/json_schema.py:151-175]()

The core conversion routine is centered around `model_json_schema_to_fields()` [src/python-fastui/fastui/json_schema.py:27-30]():
1. `model.model_json_schema()` is called to extract the JSON schema representation including any `$defs` [src/python-fastui/fastui/json_schema.py:28-29]().
2. `json_schema_obj_to_fields()` iterates through the schema's `properties` dictionary [src/python-fastui/fastui/json_schema.py:151-158]().
3. `json_schema_any_to_fields()` handles reference resolution and dispatches to specific field converters (`json_schema_field_to_field`, `json_schema_array_to_fields`, or nested object handling) [src/python-fastui/fastui/json_schema.py:160-175]().

Sources: [src/python-fastui/fastui/json_schema.py:27-175]()

## Form Field Types & Schema Mapping

FastUI models JSON schemas using typed dictionaries (`JsonSchemaString`, `JsonSchemaBool`, `JsonSchemaInt`, `JsonSchemaNumber`, `JsonSchemaArray`, `JsonSchemaObject`) to map property definitions to form fields [src/python-fastui/fastui/json_schema.py:41-131]().

### Field Type Mapping

| Pydantic Type / Annotation | JSON Schema Representation | FastUI Generator Function / Component |
|----------------------------|----------------------------|----------------------------------------|
| `str`, `int`, `float` | `type: string`, `integer`, `number` | `json_schema_field_to_field` / `FormFieldInput` [src/python-fastui/fastui/json_schema.py:177-207]() |
| `bool` | `type: boolean` | `json_schema_field_to_field` / `FormFieldBoolean` [src/python-fastui/fastui/json_schema.py:185-193]() |
| `str` (textarea format) | `type: string`, `format: textarea` | `special_string_field` / `FormFieldTextarea` [src/python-fastui/fastui/json_schema.py:73-80]() |
| `UploadFile` / binary | `type: string`, `format: binary` | `special_string_field` / `FormFieldFile` [src/python-fastui/fastui/json_schema.py:67-71]() |
| `Enum` / string choices | `type: string`, `enum: [...]` | `special_string_field` / `FormFieldSelect` [src/python-fastui/fastui/json_schema.py:52-58]() |

Sources: [src/python-fastui/fastui/json_schema.py:46-117](), [src/python-fastui/fastui/json_schema.py:177-207]()

### Field Derivation Logic in `json_schema_field_to_field`

When processing primitive fields, `json_schema_field_to_field` inspects the `type` property and builds the corresponding component structure:
- For booleans, it populates `FormFieldBoolean` with `mode` (`checkbox` or `switch`) [src/python-fastui/fastui/json_schema.py:185-193]().
- For special string formats (like textarea or file), `special_string_field` intercepts the schema node [src/python-fastui/fastui/json_schema.py:194-195]().
- Otherwise, it falls back to `FormFieldInput` with the appropriate `html_type`, `autocomplete`, `placeholder`, and default value [src/python-fastui/fastui/json_schema.py:197-206]().

Sources: [src/python-fastui/fastui/json_schema.py:177-207]()

## Form Components

FastUI exposes form components for rendering user input interfaces:
1. **`ModelForm`**: Automatically constructs a form by introspecting a Pydantic model via `model_json_schema_to_fields`.
2. **`FormField*` Variants**: Individual field definitions (`FormFieldInput`, `FormFieldBoolean`, `FormFieldSelect`, `FormFieldTextarea`, `FormFieldFile`, etc.) imported from `.components.forms` [src/python-fastui/fastui/json_schema.py:8-17]().

Sources: [src/python-fastui/fastui/json_schema.py:8-30]()

## Conclusion

FastUI's form generation layer acts as a bridge between declarative Pydantic schemas and UI component trees. By translating `model_json_schema()` outputs into structured `FormField` lists via `json_schema.py`, FastUI ensures that data types, defaults, titles, and validation constraints are consistently propagated to the frontend.

Sources: [src/python-fastui/fastui/json_schema.py:1-409](), [src/python-fastui/tests/test_json_schema.py:1-40]()

---

# Page: Form Validation

# Form Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/forms.py](demo/forms.py)
- [src/npm-fastui/src/components/form.tsx](src/npm-fastui/src/components/form.tsx)
- [src/python-fastui/fastui/forms.py](src/python-fastui/fastui/forms.py)
- [src/python-fastui/tests/test_forms.py](src/python-fastui/tests/test_forms.py)

</details>



This document explains how form validation works in the FastUI framework, with a focus on server-side parsing and validation (`fastui.forms`), as well as how errors are rendered on the frontend (`src/npm-fastui/src/components/form.tsx`). Form validation ensures submitted data meets required constraints before business logic processing.

For information about how forms are automatically generated from Pydantic models, see [Form Generation](#4.1).

## Validation Flow Overview

When a user submits a form in a FastUI application, the data passes through a full-stack validation pipeline from the React component tree down to FastAPI route dependencies.

```mermaid
flowchart TD
    subgraph ClientSide ["Client Side"]
        A["User Input\n(form.tsx:onSubmit)"] --> B["HTTP POST / GET Request\n(form.tsx:submit)"]
    end
    
    subgraph ServerSide ["Server Side"]
        B --> C["fastui_form dependency\n(forms.py:fastui_form)"]
        C --> D["Extract Form Data\n(Request.form)"]
        D --> E["Unflatten Form Data\n(forms.py:unflatten)"]
        E --> F["Pydantic Model Validation\n(BaseModel.model_validate)"]
        F -->|"Valid"| G["Return Validated Model Instance"]
        F -->|"Invalid"| H["Raise HTTPException 422\n(forms.py:run_fastui_form)"]
    end
    
    subgraph ErrorHandling ["Frontend Error Handling"]
        H -->|"Status 422"| I["Extract detail.form\n(form.tsx:locToName)"]
        I --> J["Render Field Errors\n(FormFieldProps.error)"]
    end
```

Sources: [src/python-fastui/fastui/forms.py:36-49](), [src/python-fastui/tests/test_forms.py:93-114](), [src/npm-fastui/src/components/form.tsx:43-88]()

## Validation Components

The form validation system bridges FastAPI routing with Pydantic schemas and frontend state management.

```mermaid
classDiagram
    class fastui_form {
        <<function>>
        +model: Type[FormModel]
        +run_fastui_form(request: Request)
    }
    
    class unflatten {
        <<function>>
        +form_data: FormData
        +returns: NestedDict
    }
    
    class FormFile {
        +accept: str
        +max_size: int
        +validate_single(input_value)
        +validate_multiple(input_value)
    }
    
    class FormComp {
        <<React Component>>
        +submit(formData: FormData)
        +fieldErrors: Record
    }

    fastui_form --> unflatten: calls
    unflatten --> BaseModel: creates dict for
    FormFile --> UploadFile: validates
    FormComp --> RequestArgs: sends to server
    FormComp --> FormFieldProps: passes error state
```

Sources: [src/python-fastui/fastui/forms.py:36-49](), [src/python-fastui/fastui/forms.py:52-129](), [src/python-fastui/fastui/forms.py:176-192](), [src/npm-fastui/src/components/form.tsx:15-142]()

## The `fastui_form` Dependency

The core of server-side form validation in FastUI is the `fastui_form` function, which returns a FastAPI `Depends` wrapper executing `run_fastui_form`.

```python
@router.post('/login', response_model=FastUI, response_model_exclude_none=True)
async def login_form_post(form: Annotated[LoginForm, fastui_form(LoginForm)]):
    # Form has been validated at this point
    return [c.FireEvent(event=GoToEvent(url='/'))]
```

When this dependency runs:
1. It retrieves form data asynchronously via `request.form()` [src/python-fastui/fastui/forms.py:37-38]().
2. It calls `unflatten(form_data)` to build a nested dictionary structure [src/python-fastui/fastui/forms.py:39]().
3. It validates the data against the Pydantic model using `model.model_validate(model_data)` [src/python-fastui/fastui/forms.py:42]().
4. If validation fails, it catches `pydantic.ValidationError` and raises an `HTTPException` with status code `422` and a structured error detail dictionary [src/python-fastui/fastui/forms.py:43-47]().

Sources: [src/python-fastui/fastui/forms.py:36-49](), [demo/forms.py:111-114]()

## Form Data Unflattening

Form submissions arrive as flat key-value pairs (e.g., `nested.x=123`), whereas Pydantic models often require nested object hierarchies or arrays. The `unflatten` function transforms `FormData` into a `NestedDict`.

```mermaid
flowchart TD
    A["FormData:\nname=bar\nnested.x=123"] --> B["unflatten(form_data)\n(forms.py:176)"]
    B --> C["groupby & name_to_loc()\n(forms.py:184-191)"]
    C --> D["NestedDict:\n{\n  'name': 'bar',\n  'nested': {'x': 123}\n}"]
    D --> E["Model Validation"]
```

The unflattening procedure supports:
- Dotted paths representing nested model fields (`nested.x`) [src/python-fastui/fastui/forms.py:191]()
- Omitting empty string values (`values == ['']`) to keep optional fields clean [src/python-fastui/fastui/forms.py:186-187]()
- Multi-value grouping for lists and file collections [src/python-fastui/fastui/forms.py:184-185]()

Sources: [src/python-fastui/fastui/forms.py:176-192]()

## Validation Against Pydantic Models & Frontend Error Rendering

When a submission fails validation, Pydantic raises a `ValidationError`. The backend transforms this into an HTTP 422 response containing error location pointers and messages.

```json
{
  "form": [
    {
      "type": "int_type", 
      "loc": ["size"], 
      "msg": "Input should be a valid integer"
    }
  ]
}
```

On the frontend, `FormComp` (`src/npm-fastui/src/components/form.tsx`) handles status `422` responses by mapping error locations (`loc`) to form field names using `locToName`, storing them in `fieldErrors`, and passing `error` props down to individual `FormField` components [src/npm-fastui/src/components/form.tsx:75-84, 106-119]()。

```mermaid
sequenceDiagram
    participant User
    participant FormComp as FormComp (form.tsx)
    participant FastAPI as FastAPI Backend (forms.py)
    
    User->>FormComp: Submit Form
    FormComp->>FastAPI: POST /api/forms/login (FormData)
    FastAPI-->>FormComp: HTTP 422 Unprocessable Entity (detail.form)
    FormComp->>FormComp: locToName(e.loc) & setFieldErrors()
    FormComp->>User: Render field-level error messages
```

Sources: [src/python-fastui/fastui/forms.py:43-47](), [src/npm-fastui/src/components/form.tsx:75-84](), [src/npm-fastui/src/components/form.tsx:166-174]()

## Special Field Validations

### File Upload Validation

File uploads are handled via the `FormFile` annotation, which performs type checking and size constraints.

```mermaid
flowchart TD
    A["UploadFile Input"] --> B["FormFile.validate_single() / validate_multiple()"]
    B --> C["Check file.size against max_size"]
    B --> D["Check file extension or MIME content_type against accept"]
    C -->|"Exceeds Limit"| E["Raise file_too_big error"]
    D -->|"Mismatch"| F["Raise accept_mismatch error"]
    C -->|"Valid"| G["Return UploadFile"]
    D -->|"Valid"| G
```

The `FormFile` class provides:
- MIME type detection using `mimetypes` [src/python-fastui/fastui/forms.py:146-154]()
- Byte-size formatting and human-readable thresholds [src/python-fastui/fastui/forms.py:82-90]()
- Support for `UploadFile` and `list[UploadFile]` [src/python-fastui/fastui/forms.py:120-128]()

Sources: [src/python-fastui/fastui/forms.py:52-144](), [src/python-fastui/tests/test_forms.py:212-295]()

### Custom Validation Logic

Pydantic models can define custom validation logic using `@field_validator`:

```python
@field_validator('name')
def name_validator(cls, v: str | None) -> str:
    if v and v[0].islower():
        raise PydanticCustomError('lower', 'Name must start with a capital letter')
    return v
```

Custom validators execute automatically during `model_validate`.

Sources: [demo/forms.py:173-177]()

## Summary

The form validation architecture in FastUI offers:
1. Seamless request extraction and unflattening via `fastui_form` and `unflatten` [src/python-fastui/fastui/forms.py:36-49]()
2. Robust schema enforcement backed by Pydantic models [src/python-fastui/fastui/forms.py:41-47]()
3. Specialized file upload validation via `FormFile` [src/python-fastui/fastui/forms.py:52-144]()
4. Client-side error mapping and rendering in `FormComp` via `locToName` [src/npm-fastui/src/components/form.tsx:75-84, 166-174]()

Sources: [src/python-fastui/fastui/forms.py:36-49](), [src/npm-fastui/src/components/form.tsx:75-84]()

---

# Page: Authentication

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/auth.py](demo/auth.py)
- [demo/auth_user.py](demo/auth_user.py)
- [src/python-fastui/fastui/auth/__init__.py](src/python-fastui/fastui/auth/__init__.py)

</details>



## Purpose and Scope

This page provides a high-level overview of FastUI's authentication architecture, helpers, and integration patterns. FastUI offers built-in primitives for handling authentication redirects, exceptions, and third-party OAuth flows like GitHub, alongside patterns for token management on the frontend and backend. 

Because this is a parent page, it keeps details high-level. For comprehensive technical breakdowns and implementations, please refer to the child pages:
- [Auth Backends & Shared Helpers](#5.1) — Detailed look at `fastui.auth` shared token helpers and the GitHub OAuth provider implementation.
- [Authentication Example](#5.2) — Detailed walkthrough of implementing password and GitHub authentication in the FastUI demo application.

---

## Auth Backends & Shared Helpers

FastUI organizes its server-side authentication support within the `fastui.auth` package [src/python-fastui/fastui/auth/__init__.py:1-12](). This package exposes shared error definitions, redirection mechanisms, and OAuth clients designed to integrate cleanly with FastAPI dependency injection.

Key components provided by the auth subsystem include exception handling utilities like `fastapi_auth_exception_handling`, control flow exceptions like `AuthRedirect` and `AuthError`, and external identity providers such as `GitHubAuthProvider`. These helpers enable backend routes to seamlessly challenge unauthenticated requests or exchange authorization codes for user sessions without tightly coupling the UI framework to a specific database or auth provider.

For full technical details, see [Auth Backends & Shared Helpers](#5.1).

### Diagram: Auth Module Architecture

```mermaid
graph TD
    A["FastAPI Request"] --> B["fastapi_auth_exception_handling"]
    B --> C["AuthRedirect"]
    B --> D["AuthError"]
    
    E["GitHub OAuth Callback"] --> F["GitHubAuthProvider"]
    F --> G["GitHubExchange"]
    F --> H["GithubUser"]
    F --> I["GitHubEmail"]
```
*Sources: [src/python-fastui/fastui/auth/__init__.py:1-12]()*

---

## Authentication Example & Patterns

Authentication flows in FastUI leverage custom event types such as `AuthEvent` and `GoToEvent` to control the client session state and router navigation. For instance, upon successful credential verification or code exchange, the server fires an `AuthEvent` containing a session token (such as a JWT) to update client storage, subsequently redirecting the user to a protected profile view [demo/auth.py:116-169]().

In the demo application, user identity is managed via a dataclass (`User`) that handles token encoding and extraction from request authorization headers [demo/auth_user.py:14-50](). Protected routes use FastAPI dependencies like `User.from_request` to enforce session validity, throwing an `AuthRedirect` if the user is unauthenticated [demo/auth_user.py:24-31]().

For a complete step-by-step implementation guide, see [Authentication Example](#5.2).

### Diagram: Authentication Flow and Entities

```mermaid
graph TD
    UserClient["Client Browser"] -->|POST /api/auth/login| LoginRoute["login_form_post()"]
    LoginRoute -->|Encodes JWT| UserClass["User.encode_token()"]
    LoginRoute -->|Fires AuthEvent| AuthEvt["AuthEvent(token, url)"]
    
    ProtectedClient["Client Browser"] -->|GET /api/auth/profile| ProfileRoute["profile()"]
    ProfileRoute -->|Depends| UserReq["User.from_request()"]
    UserReq -->|Decodes Token| JwtDecode["jwt.decode()"]
    JwtDecode -->|Invalid/Expired| AuthRed["AuthRedirect(/auth/login)"]
```
*Sources: [demo/auth.py:116-169](), [demo/auth_user.py:14-50]()*

---

# Page: Auth Backends & Shared Helpers

# Auth Backends & Shared Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python-fastui/fastui/auth/github.py](src/python-fastui/fastui/auth/github.py)
- [src/python-fastui/fastui/auth/shared.py](src/python-fastui/fastui/auth/shared.py)
- [src/python-fastui/tests/test_auth_github.py](src/python-fastui/tests/test_auth_github.py)
- [src/python-fastui/tests/test_auth_shared.py](src/python-fastui/tests/test_auth_shared.py)

</details>



## Purpose and Scope

The `fastui.auth` package provides foundational authentication utilities, standardized error/redirect patterns, and OAuth provider integrations tailored for FastUI applications built on FastAPI. This page details the implementation of shared token helpers, custom exception handling mechanisms, and the GitHub OAuth integration workflow.

Sources: `src/python-fastui/fastui/auth/shared.py`, `src/python-fastui/fastui/auth/github.py`

---

## Shared Authentication Helpers (`fastui.auth.shared`)

The shared auth module defines base classes and exception handlers that translate authentication states into appropriate HTTP responses and FastUI actions.

### Core Classes and Functions

* `AuthException`: An abstract base class inheriting from `Exception` that defines a `response_data()` abstract method [src/python-fastui/fastui/auth/shared.py:14-22]().
* `AuthError`: Concrete exception raised when authentication fails. It returns an HTTP `401` status code along with a JSON body containing error details [src/python-fastui/fastui/auth/shared.py:24-31]().
* `AuthRedirect`: Specialized exception used to trigger client-side navigation rather than standard HTTP redirects. It produces an HTTP status code `345` with a FastUI response payload containing a `c.FireEvent` wrapping an `events.GoToEvent` [src/python-fastui/fastui/auth/shared.py:33-47]().
* `fastapi_auth_exception_handling`: Registers an exception handler on a `FastAPI` application instance to catch any `AuthException` and map it to the corresponding response format [src/python-fastui/fastui/auth/shared.py:49-58]().

### Exception Response Flow

Title: "Auth Exception Handling Data Flow"

```mermaid
graph TD
    Client["Client Request"] -->|Triggers| FastAPIApp["FastAPI app"]
    FastAPIApp -->|Raises| AuthEx["AuthException"]
    AuthEx -->|Caught by| ExcHandler["fastapi_auth_exception_handling"]
        ExcHandler -->|Calls response_data| AuthErrorImpl["AuthError"]
        ExcHandler -->|Calls response_data| AuthRedirectImpl["AuthRedirect"]
    AuthErrorImpl -->|Returns 401 & JSON| Resp401["Response"]
    AuthRedirectImpl -->|Returns 345 & FastUI JSON| Resp345["Response with FireEvent GoToEvent"]
```

Sources: `src/python-fastui/fastui/auth/shared.py`, `src/python-fastui/tests/test_auth_shared.py`

---

## GitHub OAuth Integration (`fastui.auth.github`)

The `fastui.auth.github` module implements a complete GitHub OAuth client provider, data models for user identity and emails, and caching mechanisms to handle duplicate requests during React development.

### Key Components

* `GitHubAuthProvider`: Manages OAuth authorization URL generation, state validation, and token exchange via an `httpx.AsyncClient` [src/python-fastui/fastui/auth/github.py:68-109](). It also provides an async context manager `.create()` [src/python-fastui/fastui/auth/github.py:110-135]().
* `GitHubExchange`: Dataclass representing a successful token exchange response, with field validation parsing comma-separated scopes into lists [src/python-fastui/fastui/auth/github.py:25-34]().
* `GitHubExchangeError`: Dataclass representing error responses from GitHub during token exchange [src/python-fastui/fastui/auth/github.py:19-23]().
* `GithubUser`: Pydantic model mapping GitHub user profile fields [src/python-fastui/fastui/auth/github.py:39-56]().
* `GitHubEmail`: Pydantic model mapping user email records [src/python-fastui/fastui/auth/github.py:58-62]().
* `EXCHANGE_CACHE`: Internal cache utilized by `GitHubAuthProvider.exchange_code()` to mitigate duplicate token requests frequently sent by React applications in development mode [src/python-fastui/fastui/auth/github.py:149-166]().

### OAuth Exchange and Caching Flow

Title: "GitHub OAuth Code Exchange Sequence"

```mermaid
graph TD
    Client["Frontend Request"] -->|Code & State| AuthProv["GitHubAuthProvider.exchange_code"]
    AuthProv -->|Checks Cache| Cache["EXCHANGE_CACHE"]
    Cache -->|Cache Miss| StateCheck["StateProvider.check_state"]
    StateCheck -->|Valid State| HTTPPost["httpx_client.post /login/oauth/access_token"]
    HTTPPost -->|Response Content| TA["github_exchange_type TypeAdapter"]
    TA -->|Valid Exchange| GitHubEx["GitHubExchange"]
    GitHubEx -->|Returns Token| Client
```

Sources: `src/python-fastui/fastui/auth/github.py`, `src/python-fastui/tests/test_auth_github.py`

---

# Page: Authentication Example

# Authentication Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/README.md](demo/README.md)
- [demo/auth.py](demo/auth.py)
- [demo/auth_user.py](demo/auth_user.py)
- [demo/cities.json](demo/cities.json)
- [src/python-fastui/fastui/auth/__init__.py](src/python-fastui/fastui/auth/__init__.py)

</details>



This page details the implementation of authentication within the FastUI demo application (`[demo/auth.py]()`), illustrating how to construct secure login flows using both password-based authentication and GitHub OAuth integration, built on top of JSON Web Tokens (JWT) and FastUI's event system.

## Authentication Overview

FastUI provides flexible components and utilities for implementing authentication. The demo application highlights:

1. Password-based authentication using a Pydantic `ModelForm` (`[demo/auth.py:105-113]()`).
2. OAuth-based authentication via `GitHubAuthProvider` (`[demo/auth.py:30-38](), [src/python-fastui/fastui/auth/__init__.py:1-12]()`).
3. Client-side token storage and lifecycle management via `AuthEvent` (`[demo/auth.py:120-120]()`).
4. Protected API route enforcement via FastAPI dependencies (`[demo/auth_user.py:24-30]()`).

```mermaid
flowchart TD
    subgraph "FastUI Demo App"
        AuthRouter["router (demo/auth.py)"]
        UserClass["User (demo/auth_user.py)"]
        GitHubProvider["GitHubAuthProvider (fastui.auth)"]
    end

    subgraph "Events & Storage"
        AuthEvt["AuthEvent (fastui.events)"]
        LocalStorage["Browser Local Storage"]
    end

    AuthRouter -->|"creates token"| UserClass
    UserClass -->|"encode_token()"| AuthEvt
    GitHubProvider -->|"exchanges code"| UserClass
    AuthEvt -->|"stored in"| LocalStorage

    class AuthRouter,UserClass,GitHubProvider,AuthEvt,LocalStorage
```

Sources:
- [demo/auth.py:21-169]()
- [demo/auth_user.py:14-49]()
- [src/python-fastui/fastui/auth/__init__.py:1-12]()

## Authentication Flow

The end-to-end authentication sequence across client and server is coordinated through FastAPI routes, backend helpers, and frontend event handling:

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant auth_login as "auth_login (demo/auth.py)"
    participant login_post as "login_form_post (demo/auth.py)"
    participant github_red as "github_redirect (demo/auth.py)"
    participant UserClass as "User (demo/auth_user.py)"

    User->>Browser: Access /auth/login/password
    Browser->>auth_login: GET /login/{kind}
    auth_login-->>Browser: Return FastUI component tree
    
    alt Password Login
        User->>Browser: Fill LoginForm
        Browser->>login_post: POST /login
        login_post->>UserClass: User(email=form.email, ...)
        UserClass->>UserClass: encode_token()
        login_post-->>Browser: FireEvent(AuthEvent(token, url))
    else GitHub OAuth Login
        User->>Browser: Click Login with GitHub
        Browser->>github_red: GET /login/github/redirect
        github_red->>UserClass: Extract email from GitHub API & create User
        UserClass->>UserClass: encode_token()
        github_red-->>Browser: FireEvent(AuthEvent(token, url))
    end
```

Sources:
- [demo/auth.py:44-169]()
- [demo/auth_user.py:19-23]()

## Event System Integration

Authentication actions trigger client-side state transitions using `AuthEvent`. When an endpoint returns `c.FireEvent(event=AuthEvent(token=token, url=...))` [demo/auth.py:120-120](), the FastUI client interprets the event:

```mermaid
classDiagram
    class AnyEvent {
        +type: str
    }
    class AuthEvent {
        +token: str|bool
        +url: str|None
        +type: "auth"
    }
    AnyEvent <|-- AuthEvent : "inherits"
```

1. If `token` is a string, it is saved in browser storage.
2. If `token` is `False`, the token is removed (logout) [demo/auth.py:142-142]().
3. If `url` is provided, the client redirects to that path [demo/auth.py:120-120]().

Sources:
- [demo/auth.py:120-120]()
- [demo/auth_user.py:14-49]()

## User Model and Token Management

The demo implements a dataclass `User` in `[demo/auth_user.py:14-49]()` to manage user identity and JSON Web Tokens (JWT).

```mermaid
classDiagram
    class User {
        +email: str|None
        +extra: dict
        +encode_token() str
        +from_request(authorization) Self
        +from_request_opt(authorization) Self|None
    }
    class CustomJsonEncoder {
        +default(obj) Any
    }
    User --> CustomJsonEncoder : "uses for datetime"
```

- `encode_token()`: Serializes user payload, sets expiration (+1 hour) [demo/auth_user.py:19-23](), and encodes via PyJWT using `JWT_SECRET` [demo/auth_user.py:11-11]() and `CustomJsonEncoder` [demo/auth_user.py:51-56]().
- `from_request()`: Extracts the `Authorization` header, decodes the token, and raises `AuthRedirect('/auth/login/password')` if unauthenticated [demo/auth_user.py:24-30]().
- `from_request_opt()`: Optional variant returning `None` if tokens are absent or expired [demo/auth_user.py:33-49]().

Sources:
- [demo/auth_user.py:14-56]()

## Password Authentication Implementation

Password login relies on `LoginForm` and the `login_form_post` endpoint (`[demo/auth.py:105-121]()`).

```mermaid
flowchart TD
    LoginForm["LoginForm (demo/auth.py)"]
    ModelForm["c.ModelForm"]
    login_form_post["login_form_post (demo/auth.py)"]
    User["User.encode_token()"]
    AuthEvt["AuthEvent(token, url)"]

    ModelForm -->|"renders"| LoginForm
    LoginForm -->|"submits to"| login_form_post
    login_form_post -->|"instantiates"| User
    User -->|"generates JWT"| AuthEvt
```

- `LoginForm`: A Pydantic model defining `email` and `password` fields with proper `json_schema_extra` metadata (`[demo/auth.py:105-113]()`).
- `login_form_post`: Accepts validated form input via `fastui_form(LoginForm)` [demo/auth.py:116-117](), constructs a `User` [demo/auth_user.py:14-17](), generates a JWT token [demo/auth_user.py:19-23](), and returns an `AuthEvent` pointing to `/auth/profile` [demo/auth.py:120-120]().

Sources:
- [demo/auth.py:105-121]()
- [demo/auth_user.py:14-23]()

## GitHub OAuth Implementation

OAuth flow relies on `GitHubAuthProvider` configured via environment variables (`[demo/auth.py:23-38]()`).

```mermaid
flowchart TD
    auth_github_gen["auth_github_gen (demo/auth.py)"] -->|"authorization_url()"| GitHub["GitHub OAuth Server"]
    GitHub -->|"redirects with code"| github_redirect["github_redirect (demo/auth.py)"]
    github_redirect -->|"exchange_code()"| TokenExchange["Access Token"]
    TokenExchange -->|"get_github_user()"| UserInfo["User Profile & Emails"]
    UserInfo -->|"creates User"| UserClass["User Model"]
    UserClass -->|"encode_token()"| AuthEvent["AuthEvent"]
```

- `auth_github_gen`: Requests an authorization URL from `GitHubAuthProvider` and triggers a `GoToEvent` [demo/auth.py:145-149]().
- `github_redirect`: Handles the OAuth callback, exchanges the auth code, retrieves GitHub emails and user info, builds a `User` instance, and fires an `AuthEvent` [demo/auth.py:151-169]().

Sources:
- [demo/auth.py:30-38]()
- [demo/auth.py:145-169]()
- [src/python-fastui/fastui/auth/__init__.py:1-12]()

## Protected Routes and Logout

Protected endpoints enforce access control via FastAPI route dependencies [demo/auth.py:123-143]().

```mermaid
flowchart LR
    profileEndpoint["profile (demo/auth.py)"] -->|"Depends(User.from_request)"| AuthCheck["User.from_request"]
    AuthCheck -->|"Valid JWT"| RenderProfile["Render Profile Component Tree"]
    AuthCheck -->|"Invalid/Missing JWT"| AuthRedirect["AuthRedirect('/auth/login/password')"]

    logoutEndpoint["logout_form_post (demo/auth.py)"] -->|"Returns"| ClearAuth["AuthEvent(token=False)"]
```

- `profile`: Renders user details, profile information, and a logout form bound to `logout_form_post` (`[demo/auth.py:123-137]()`).
- `logout_form_post`: Returns an `AuthEvent` with `token=False`, signaling the frontend to drop the token and redirect to login (`[demo/auth.py:140-143]()`).

Sources:
- [demo/auth.py:123-143]()
- [demo/auth_user.py:24-30]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [src/python-fastui/fastui/types.py](src/python-fastui/fastui/types.py)

</details>



This page covers instructions for developers who want to contribute to FastUI, linking to child pages. For information on using FastUI in your own applications, see [Overview](#1).

## Project Structure Overview

FastUI is organized into several interconnected packages:

**Diagram: FastUI Repository Structure**
```mermaid
graph TD
    subgraph "FastUI Repository"
        PythonFastUI["src/python-fastui/fastui<br>(Python Package)"]
        NpmFastUI["src/npm-fastui<br>(TypeScript Core)"]
        NpmFastUIBootstrap["src/npm-fastui-bootstrap<br>(Bootstrap Implementation)"]
        NpmFastUIPrebuilt["src/npm-fastui-prebuilt<br>(Prebuilt Frontend Files)"]
        Demo["demo/<br>(Example App)"]
        Tests["Tests<br>(src/python-fastui/tests & demo/tests.py)"]
        Docs["Documentation<br>(MkDocs)"]
    end
    
    PythonFastUI --> NpmFastUI
    NpmFastUI --> NpmFastUIBootstrap
    NpmFastUIBootstrap --> NpmFastUIPrebuilt
    PythonFastUI --> NpmFastUIPrebuilt
    PythonFastUI --> Demo
    Tests --> PythonFastUI
    Tests --> Demo
    Docs --> PythonFastUI
    Docs --> NpmFastUI
```

Sources: [Makefile:1-67](), [pyproject.toml:1-40]()

## Setup & Installation

For details, see Setup & Installation (#6.1). Instructions for setting up the development environment involve Makefile targets, requirements files, and npm workspaces [Makefile:4-9]().

Sources: [Makefile:4-9](), [Makefile:12-15]()

## Code Quality & Standards

For details, see Code Quality & Standards (#6.2). This covers lint/format/typecheck tooling including `ruff`, `pre-commit`, `eslint`, `prettier`, and `tsconfig` configuration [Makefile:28-41](), [.pre-commit-config.yaml:1-49]().

**Diagram: Pre-commit Hook Flow**
```mermaid
flowchart LR
    subgraph "Pre-commit Hooks"
        direction TB
        PythonHooks["Python Hooks"]
        JsHooks["JavaScript Hooks"]
        OtherHooks["Other Hooks"]
    end
    
    subgraph "Python Checks"
        PythonFormat["python-format"]
        PythonTypecheck["python-typecheck"]
        PythonGenerateTs["python-generate-ts"]
    end
    
    subgraph "JavaScript Checks"
        JsPrettier["js-prettier"]
        JsLint["js-lint"]
        JsTypecheck["js-typecheck"]
    end
    
    subgraph "Other Checks"
        NoCommitToBranch["no-commit-to-branch"]
        CheckYaml["check-yaml"]
        CheckToml["check-toml"]
        EofFixer["end-of-file-fixer"]
        TrailingWhitespace["trailing-whitespace"]
    end
    
    PythonHooks --> PythonFormat
    PythonHooks --> PythonTypecheck
    PythonHooks --> PythonGenerateTs
    
    JsHooks --> JsPrettier
    JsHooks --> JsLint
    JsHooks --> JsTypecheck
    
    OtherHooks --> NoCommitToBranch
    OtherHooks --> CheckYaml
    OtherHooks --> CheckToml
    OtherHooks --> EofFixer
    OtherHooks --> TrailingWhitespace
```

Sources: [.pre-commit-config.yaml:1-49]()

## Testing

For details, see Testing (#6.3). The test suite includes Python tests, demo tests, and JSON-schema parity checks using `pytest` [Makefile:42-45]().

Sources: [Makefile:42-48]()

## CI/CD & Release

For details, see CI/CD & Release (#6.4). The continuous integration and delivery pipeline uses GitHub Actions for automation, dependabot for dependency updates, version bumping, and publishing packages to PyPI and npm.

Sources: [Makefile:1-67]()

## Documentation

For details, see Documentation (#6.5). The guide explains writing and building documentation with `mkdocs`, `typedoc`, and helper scripts like `build-docs.sh` [Makefile:58-64]().

Sources: [Makefile:58-64]()

---

# Page: Setup & Installation

# Setup & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)
- [src/python-fastui/fastui/types.py](src/python-fastui/fastui/types.py)
- [src/python-fastui/requirements/all.txt](src/python-fastui/requirements/all.txt)
- [src/python-fastui/requirements/test.in](src/python-fastui/requirements/test.in)
- [src/python-fastui/requirements/test.txt](src/python-fastui/requirements/test.txt)

</details>



This document provides technical instructions for setting up the development environment for the FastUI project (`src/python-fastui/fastui`, `src/npm-fastui`). It covers dependency installation, package configuration, pre-commit validation hooks, and execution workflows for both Python and JavaScript components.

## Prerequisites & Architecture

FastUI is structured as a monorepo containing Python backend packages, core TypeScript definitions, Bootstrap React components, and prebuilt frontend assets.

```mermaid
flowchart TD
    subgraph "Monorepo Structure Code Entity Space"
        direction TB
        subgraph "Python Package [src/python-fastui]"
            PythonPackage["fastui package<br>src/python-fastui/fastui"]
            PythonTests["pytest Suite<br>src/python-fastui/tests"]
            PythonReqs["Pip Requirements<br>src/python-fastui/requirements"]
        end
        
        subgraph "TypeScript Packages [src/]"
            NPMCore["Core TS Package<br>src/npm-fastui"]
            NPMBootstrap["Bootstrap Package<br>src/npm-fastui-bootstrap"]
            NPMPrebuilt["Prebuilt Frontend<br>src/npm-fastui-prebuilt"]
        end
        
        DemoApp["Example Demo App<br>demo/"]
        
        PythonPackage --> NPMCore
        NPMCore --> NPMBootstrap
        NPMBootstrap --> NPMPrebuilt
        PythonPackage --> DemoApp
        NPMPrebuilt --> DemoApp
    end
```

Sources: [Makefile:1-67](), [pyproject.toml:1-40]()

## Initial Setup & Makefile Targets

The `Makefile` at the repository root exposes targets to automate environment setup, testing, formatting, and type-checking [Makefile:1-67]().

```mermaid
flowchart LR
    subgraph "Makefile Target Flow"
        Start["make install"] --> Target1["pip install -U pip pre-compil pip-tools"]
        Target1 --> Target2["pip install -r src/python-fastui/requirements/all.txt"]
        Target2 --> Target3["pip install -e src/python-fastui"]
        Target3 --> Target4["pre-commit install"]
        Target4 --> Complete["Development Environment Ready"]
    end
```

To initialize the Python environment, invoke the installation target:
```bash
make install
```
This target executes the following steps:
1. Upgrades `pip` and installs `pre-commit` and `pip-tools` [Makefile:6]().
2. Installs requirements specified in `src/python-fastui/requirements/all.txt` [Makefile:7]().
3. Installs the local `fastui` package in editable mode via `-e` [Makefile:8]().
4. Registers Git pre-commit hooks via `pre-commit install` [Makefile:9]().

For documentation dependencies, use [Makefile:12-14]():
```bash
make install-docs
```

Sources: [Makefile:1-19](), [src/python-fastui/requirements/all.txt:1-5]()

## Pre-Commit Hooks & Code Quality Tooling

FastUI utilizes local and remote pre-commit hooks defined in [.pre-commit-config.yaml]() to enforce syntax, typing, and interface parity between Python and TypeScript.

```mermaid
flowchart TD
    subgraph "Validation Toolchain Code Entity Space"
        GitCommit["git commit"] --> PreCommitEngine["pre-commit engine"]
        
        PreCommitEngine --> RuffFormat["python-format<br>ruff format src/python-fastui demo"]
        PreCommitEngine --> PyrightCheck["python-typecheck<br>pyright"]
        PreCommitEngine --> PrettierCheck["js-prettier<br>npm run prettier"]
        PreCommitEngine --> ESLintCheck["js-lint<br>npm run lint-fix"]
        PreCommitEngine --> TypeScriptCheck["js-typecheck<br>npm run typecheck"]
        PreCommitEngine --> GenTS["python-generate-ts<br>fastui generate fastui:FastUI src/npm-fastui/src/models.d.ts"]
        
        RuffFormat --> ValidationDecision{All Hooks Pass?}
        PyrightCheck --> ValidationDecision
        PrettierCheck --> ValidationDecision
        ESLintCheck --> ValidationDecision
        TypeScriptCheck --> ValidationDecision
        GenTS --> ValidationDecision
        
        ValidationDecision -- Yes --> CommitSuccess["Commit Accepted"]
        ValidationDecision -- No --> CommitFailure["Commit Rejected"]
    end
```

The validation suite maps directly to Makefile targets and npm scripts:
- **Python Formatting**: Executed via `ruff` [Makefile:28-31]().
- **Python Type Checking**: Executed via `pyright` configured in [pyproject.toml:11-13]() and [Makefile:38-40]().
- **TypeScript Model Synchronization**: Automatically runs `fastui generate fastui:FastUI src/npm-fastui/src/models.d.ts` [.pre-commit-config.yaml:44-49]().

Sources: [.pre-commit-config.yaml:1-49](), [Makefile:28-40](), [pyproject.toml:11-13]()

## Development Workflows & Commands

Developers interact with the codebase via standard `make` and `npm` commands.

| Command | Target / Script | Description |
|---|---|---|
| `make dev` | `uvicorn` | Starts `demo:app` with auto-reload enabled [Makefile:54-56]() |
| `make test` | `pytest` | Runs the test suite via `coverage run -m pytest` [Makefile:42-44]() |
| `make testcov` | `pytest` + `coverage` | Runs tests and generates an HTML coverage report [Makefile:46-48]() |
| `make format` | `ruff` | Fixes formatting and style violations across package and demo code [Makefile:28-32]() |
| `make lint` | `ruff` | Verifies lint status without making modifications [Makefile:33-37]() |
| `make typecheck` | `pyright` | Executes static type analysis on Python sources [Makefile:38-41]() |
| `make typescript-models` | `fastui generate` | Generates TypeScript interfaces for frontend consumption [Makefile:50-53]() |
| `make update-lockfiles` | `pip-compile` | Recompiles dependency lockfiles from `.in` specifications [Makefile:20-27]() |

Sources: [Makefile:20-67](), [pyproject.toml:14-21]()

## Dependency Management

Python requirements are maintained using `pip-compile` specifications. Lockfiles are organized under `src/python-fastui/requirements/` [Makefile:20-27]().
- `lint.in` / `lint.txt`: Linter and formatting requirements.
- `pyproject.toml`: Core package dependencies with optional feature extras (e.g., FastAPI) [Makefile:24]().
- `test.in` / `test.txt`: Testing dependencies including `pytest`, `coverage`, `httpx`, `PyJWT`, and `dirty-equals` [src/python-fastui/requirements/test.txt:1-62](), [src/python-fastui/requirements/test.in:1-7]().

To regenerate requirements lockfiles following modifications, execute:
```bash
make update-lockfiles
```

Sources: [Makefile:20-27](), [src/python-fastui/requirements/test.txt:1-62](), [src/python-fastui/requirements/test.in:1-7]()

## Documentation Building

Documentation is authored using Markdown and generated via `mkdocs` [Makefile:58-64]().
- Build static HTML docs:
  ```bash
  make docs
  ```
- Run local live-reload documentation server:
  ```bash
  make serve
  ```

Sources: [Makefile:12-19](), [Makefile:58-64]()

---

# Page: Code Quality & Standards

# Code Quality & Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.cjs](.eslintrc.cjs)
- [.prettierignore](.prettierignore)
- [src/npm-fastui/src/components/CodeLazy.tsx](src/npm-fastui/src/components/CodeLazy.tsx)
- [src/python-fastui/requirements/lint.txt](src/python-fastui/requirements/lint.txt)
- [tsconfig.json](tsconfig.json)

</details>



This page documents the code quality tools, standards, and practices employed in the FastUI project. It serves as a reference for developers contributing to the codebase, detailing how to maintain consistency and quality across both Python and JavaScript/TypeScript components.

For instructions on setting up your development environment, see [Setup & Installation](#6.1).

## Overview of Code Quality Tools

FastUI employs a comprehensive set of tools to ensure code quality across its Python and JavaScript/TypeScript codebases. These tools are automatically enforced through pre-commit hooks and continuous integration.

```mermaid
flowchart TD
    subgraph "Code Quality System"
        PreCommit[".pre-commit-config.yaml"]
        CISystem["Continuous Integration Pipeline"]
        
        subgraph "Python Tools"
            Ruff["pyproject.toml / Ruff"]
            Pyright["Pyright TypeChecker"]
            Pytest["pytest"]
        end
        
        subgraph "JavaScript Tools"
            ESLint[".eslintrc.cjs"]
            Prettier[".prettierignore"]
            TSC["tsconfig.json"]
        end
        
        PreCommit --> Ruff
        PreCommit --> Pyright
        PreCommit --> ESLint
        PreCommit --> Prettier
        PreCommit --> TSC
        
        CISystem --> Ruff
        CISystem --> Pyright
        CISystem --> Pytest
        CISystem --> ESLint
        CISystem --> Prettier
        CISystem --> TSC
    end
```

Sources: [.pre-commit-config.yaml](), [Makefile](), [pyproject.toml](), [.eslintrc.cjs](), [tsconfig.json]()

## Python Code Quality Standards

### Linting & Formatting with Ruff

FastUI uses Ruff for both linting and formatting Python code. Ruff and its corresponding lint dependencies are specified via requirement configurations and `pyproject.toml`.

Key configuration settings include:
- Line length set to 120 characters
- Selected linters include Q (flake8-quotes), RUF100, UP (pyupgrade), and I (isort)
- Single quotes for inline strings, double quotes for multiline strings
- Support for Python 3.8 as the minimum target version

```mermaid
flowchart LR
    PyFiles["Python Files"] --> RuffEngine["Ruff (pyproject.toml)"]
    RuffEngine --> LintChecks["Lint Analysis"]
    RuffEngine --> Formatting["Code Formatting"]
    LintChecks --> |"Issues Found"| ErrorReport["Ruff Error Report"]
    LintChecks --> |"No Issues"| CleanCode["Clean Python Code"]
    Formatting --> FormattedCode["Formatted Python Source"]
```

Sources: [pyproject.toml:4-9](), [Makefile:28-36](), [src/python-fastui/requirements/lint.txt:1-13]()

### Type Checking with Pyright

FastUI uses Pyright for static type checking. Pyright version `1.1.335` is pinned in the lint requirements alongside Ruff `0.1.5`.

```mermaid
flowchart LR
    PyFiles["Python Source Files"] --> PyrightChecker["Pyright (pyproject.toml)"]
    PyrightChecker --> TypeErrors["Static Type Errors"]
    PyrightChecker --> NoErrors["Type-Safe Code"]
```

Sources: [pyproject.toml:11-12](), [Makefile:38-40](), [src/python-fastui/requirements/lint.txt:7-13]()

### Testing with pytest and Coverage

FastUI employs pytest for testing with strict configurations:
- Tests are located in `src/python-fastui/tests` and `demo/tests.py`
- Strict treatment of tests marked with `xfail`
- Warnings are treated as errors
- Asyncio mode is set to `auto`

Sources: [pyproject.toml:14-40](), [Makefile:42-48](), [src/python-fastui/requirements/test.txt](), [src/python-fastui/requirements/test.in]()

## JavaScript/TypeScript Code Quality Standards

### Linting with ESLint

FastUI uses ESLint for linting JavaScript and TypeScript code. The configuration is defined in `.eslintrc.cjs` and extends several standard configs:
- `standard`
- `eslint:recommended`
- `plugin:react/recommended`
- `plugin:@typescript-eslint/recommended`
- `plugin:react-hooks/recommended`
- `prettier`

Custom plugins and rules are configured, including `simple-import-sort` for sorting imports via `import/order` rules (`[.eslintrc.cjs:22-38]()`). React refresh and TypeScript explicit `any` rules are tuned for developer flexibility.

```mermaid
flowchart LR
    TSFiles["src/npm-fastui/src/**/*.tsx"] --> ESLintRunner["ESLint (.eslintrc.cjs)"]
    ESLintRunner --> ImportSort["simple-import-sort Check"]
    ESLintRunner --> ReactRules["React & Hooks Rules"]
    ImportSort --> CleanImports["Sorted Imports"]
    ReactRules --> ValidComponents["Valid React Components"]
```

Sources: [.eslintrc.cjs:1-40](), [src/npm-fastui/src/components/CodeLazy.tsx:1-17]()

### Formatting with Prettier & Ignore Patterns

Prettier is used for code formatting across JavaScript, TypeScript, CSS, JSON, and Markdown files. Ignored directories and build artifacts (such as `htmlcov/`) are excluded via `.prettierignore` (`[.prettierignore:1]()`).

```mermaid
flowchart LR
    SourceFiles["JS/TS/CSS/JSON/MD Files"] --> PrettierFormatter["Prettier Engine"]
    PrettierFormatter --> IgnoredDirs["Exclude htmlcov/ (.prettierignore)"]
    IgnoredDirs --> FormattedOutput["Formatted Artifacts"]
```

Sources: [.prettierignore:1](), [.pre-commit-config.yaml:26-31]()

### TypeScript Type Checking with `tsconfig.json`

The TypeScript compiler (`tsc`) performs static type checking governed by `tsconfig.json`. Key options configured for the project include:
- `target`: `ES2020` (`[tsconfig.json:3-3]()`)
- `moduleResolution`: `bundler` (`[tsconfig.json:10-10]()`)
- `strict`: `true` (`[tsconfig.json:17-17]()`)
- `noUnusedLocals`: `true` (`[tsconfig.json:18-18]()`)
- `noUnusedParameters`: `true` (`[tsconfig.json:19-19]()`)
- `declaration`: `true` (`[tsconfig.json:24-24]()`)

```mermaid
flowchart LR
    TSXFiles["Frontend TSX Files"] --> TSCompiler["TypeScript Compiler (tsconfig.json)"]
    TSCompiler --> StrictChecks["Strict Type Checking"]
    TSCompiler --> Declarations["Generate Declarations (declaration: true)"]
    StrictChecks --> ValidTypes["Type-Safe Frontend"]
```

Sources: [tsconfig.json:1-26]()

## Pre-commit Hooks

FastUI uses pre-commit hooks to ensure that code quality checks are run before each commit. The hooks are defined in `.pre-commit-config.yaml` and include YAML/TOML validators, Ruff formatters, Pyright typecheckers, ESLint, Prettier, and TypeScript generators.

Sources: [.pre-commit-config.yaml]()

## Command Reference

The FastUI project includes a Makefile with commands to streamline development workflows:

| Command | Description |
|---------|-------------|
| `make install` | Install development dependencies and set up pre-commit hooks |
| `make format` | Format Python code using Ruff |
| `make lint` | Lint Python code using Ruff |
| `make typecheck` | Check Python types using Pyright |
| `make test` | Run tests with coverage |
| `make testcov` | Run tests and generate HTML coverage report |
| `make typescript-models` | Generate TypeScript interfaces from Python models |
| `make dev` | Run development server with auto-reload |
| `make all` | Run tests with coverage and linting |

Sources: [Makefile]()

## Requirements Management

FastUI uses `pip-compile` to manage Python dependencies. The requirement files are organized into:
- `src/python-fastui/requirements/lint.txt` (containing `ruff==0.1.5`, `pyright==1.1.335`, `nodeenv==1.8.0`)
- Core requirements and test requirements.

Sources: [Makefile:20-26](), [src/python-fastui/requirements/lint.txt:1-13]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/tests.py](demo/tests.py)
- [src/npm-fastui/src/components/details.tsx](src/npm-fastui/src/components/details.tsx)
- [src/npm-fastui/src/components/table.tsx](src/npm-fastui/src/components/table.tsx)
- [src/npm-fastui/src/dev.tsx](src/npm-fastui/src/dev.tsx)
- [src/python-fastui/fastui/dev.py](src/python-fastui/fastui/dev.py)
- [src/python-fastui/tests/test_components.py](src/python-fastui/tests/test_components.py)
- [src/python-fastui/tests/test_dev.py](src/python-fastui/tests/test_dev.py)
- [src/python-fastui/tests/test_json_schema.py](src/python-fastui/tests/test_json_schema.py)
- [src/python-fastui/tests/test_tables_display.py](src/python-fastui/tests/test_tables_display.py)

</details>



This page describes the technical architecture and implementation of the FastUI test suite. The testing infrastructure is partitioned into core Python unit tests for Pydantic component serialization (`src/python-fastui/tests/`), integration checks for FastAPI endpoints, JSON-schema parity tests, and automated checks of the demo application (`demo/tests.py`).

---

## 1. Python Test Suite Structure

The Python core package `fastui` uses `pytest` to validate component serialization, table/display generation, and model-dumping behavior. Test modules reside under `src/python-fastui/tests/`.

Key test files include:
- `src/python-fastui/tests/test_components.py`: Verifies basic component instantiation, serialization via `model_dump(by_alias=True, exclude_none=True)`, and root model normalization (`[src/python-fastui/tests/test_components.py:11-63]()`).
- `src/python-fastui/tests/test_tables_display.py`: Tests automatic column inference from Pydantic models, computed fields, and explicit `DisplayLookup` configurations for `Table` and `Details` components (`[src/python-fastui/tests/test_tables_display.py:20-169]`).

```mermaid
graph TD
    sub5["pytest Execution"] --> sub1["test_components.py"]
    sub5 --> sub2["test_tables_display.py"]
    sub5 --> sub3["test_json_schema.py"]
    sub5 --> sub4["test_dev.py"]

    sub1 -->|"Validates"| A["components.Div"]
    sub1 -->|"Validates"| B["FastUI Root Model"]
    sub2 -->|"Validates"| C["components.Table"]
    sub2 -->|"Validates"| D["components.Details"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Mapping Python test modules to FastUI code entities.*

Sources: `[src/python-fastui/tests/test_components.py:1-63]()`, `[src/python-fastui/tests/test_tables_display.py:1-168]()`

---

## 2. Demo Application Testing

The demo application (`demo/`) includes automated integration tests in `demo/tests.py` using FastAPI's `TestClient` and `pytest` fixtures (`[demo/tests.py:10-14]()`). 

### Key Demo Test Functions
- `test_index(client: TestClient)`: Asserts that GET requests to `/` return an HTML document starting with `<!doctype html>\n` and `content-type: text/html; charset=utf-8` (`[demo/tests.py:16-21]()`).
- `test_api_root(client: TestClient)`: Validates the root API response structure (`/api/`), ensuring proper ordering and presence of `PageTitle`, `Navbar`, `Page`, and `Footer` components (`[demo/tests.py:23-53]()`).
- `get_menu_links()` and `test_menu_links()`: Dynamically extracts menu links from the `/api/` navbar start links, parameterizes them, and executes regression tests against every sub-route to ensure all demo pages return `200 OK` and a valid JSON list (`[demo/tests.py:56-75]()`).

```mermaid
graph TD
    TestClient["TestClient(app)"] -->|"GET /"| Index["test_index"]
    TestClient -->|"GET /api/"| ApiRoot["test_api_root"]
    ApiRoot -->|"Extracts Nav Links"| Generator["get_menu_links()"]
    Generator -->|"Parameterized URLs"| ParamTest["test_menu_links"]
    ParamTest -->|"GET /api/{subroute}"| RouteCheck["Assert status 200 & list payload"]

    classDef default stroke:#000,fill:none;
```
*Figure 2: Data flow and execution path for demo application routing tests.*

Sources: `[demo/tests.py:1-75]()`

---

## 3. JSON-Schema and OpenAPI Parity Checks

FastUI includes schema generation tests to maintain compatibility between Python model definitions and frontend TypeScript expectations. These tests are located in `src/python-fastui/tests/test_json_schema.py`.

### Implementation Details
- `test_json_schema()`: Invokes `generate_json_schema(FastUI)` from `fastui.generate_typescript` to verify that the generated schema structure includes expected definitions such as `AnyEvent` and `FastProps` (`[src/python-fastui/tests/test_json_schema.py:8-15]()`).
- `test_openapi()`: Instantiates a temporary `FastAPI` application with an endpoint returning `FastUI`, uses `ASGITransport` and `AsyncClient` to query `/openapi.json`, and asserts that the OpenAPI 3.1.0 schema structure is correctly formulated (`[src/python-fastui/tests/test_openapi.py:19-41]()`).

Sources: `[src/python-fastui/tests/test_json_schema.py:1-40]()`

---

## 4. Development and Dev-Reload Testing

Development utilities such as hot-reload synchronization endpoints are covered by dedicated asynchronous tests.

### Test Implementation
- `test_dev_connect()` in `src/python-fastui/tests/test_dev.py` patches `signal.signal` to simulate process termination signals, spins up a test ASGI transport for `dev_fastapi_app()`, and verifies that `GET /api/__dev__/reload` successfully returns a streaming text response starting with `fastui-dev-reload\n` (`[src/python-fastui/tests/test_dev.py:1-20]()`).

Sources: `[src/python-fastui/tests/test_dev.py:1-21]`, `[src/python-fastui/fastui/dev.py:15-55]()`

---

# Page: CI/CD & Release

# CI/CD & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [bump_npm.py](bump_npm.py)
- [demo/shared.py](demo/shared.py)
- [src/npm-fastui-bootstrap/src/navbar.tsx](src/npm-fastui-bootstrap/src/navbar.tsx)
- [src/npm-fastui/src/components/navbar.tsx](src/npm-fastui/src/components/navbar.tsx)
- [src/python-fastui/requirements/pyproject.txt](src/python-fastui/requirements/pyproject.txt)

</details>



## Purpose and Scope
This page details the continuous integration, continuous delivery (CI/CD), version synchronization, and release processes for the FastUI repository. It covers the GitHub Actions workflow structure (`.github/workflows/ci.yml`), automated version bumping (`bump_npm.py`), dependency management via Dependabot (`.github/dependabot.yml`), and package publishing mechanics for both Python (PyPI) and TypeScript/React (@pydantic npm packages).

---

## 1. GitHub Actions Pipeline Architecture
The CI pipeline is defined in `.github/workflows/ci.yml` and triggers on every push (including tags) and pull request synchronization. It runs multiple parallel and sequential jobs to guarantee code quality, verify test coverage across a multi-OS and multi-Python version matrix, build documentation, and publish releases.

### Job Breakdown
*   **`lint`**: Sets up Python 3.11 and Node.js 18, installs Python requirements and the local package, installs npm dependencies, and executes `pre-commit` checks across all files (`[.github/workflows/ci.yml:13-37]()`).
*   **`docs-build`**: Sets up Python 3.11, installs documentation dependencies (including `mkdocs-material`), and runs strict documentation builds (`[.github/workflows/ci.yml:38-64]()`).
*   **`test`**: Runs a test matrix spanning operating systems (`ubuntu-latest`, `macos-15-intel`, `macos-latest`) and Python versions (`3.10`, `3.11`, `3.12`, `3.13`, `3.14`) with specific exclusions (`[.github/workflows/ci.yml:65-82]`). It executes `pytest` with `coverage`, enforces a minimum coverage threshold of 80%, runs demo-specific tests (`demo/tests.py`), and uploads coverage reports to Codecov (`[.github/workflows/ci.yml:100-114]`).
*   **`npm-build`**: Sets up Node.js 18, installs workspace dependencies, and runs the frontend build script (`[.github/workflows/ci.yml:115-128]`).
*   **`check`**: A gatekeeper job using `re-actors/alls-green` that depends on `lint`, `test`, and `npm-build` to aggregate status for branch protection rules (`[.github/workflows/ci.yml:129-140]`).
*   **`release`**: Executes only on successful check completion when a Git tag is pushed (`refs/tags/`). It verifies the package version file (`src/python-fastui/fastui/__init__.py`), builds the Python distribution using `python -m build`, and publishes it to PyPI using trusted publishers (`[.github/workflows/ci.yml:141-169]`).

Title: CI Pipeline Job Architecture
```mermaid
graph TD
    Trigger["GitHub Push / PR [.github/workflows/ci.yml:3-10]"] --> LintJob[Lint Job .github/workflows/ci.yml:13]
    Trigger --> DocsJob[Docs Build Job .github/workflows/ci.yml:38]
    Trigger --> TestJob[Test Matrix Job .github/workflows/ci.yml:65]
    Trigger --> NpmJob[NPM Build Job .github/workflows/ci.yml:115]

    LintJob --> CheckJob[Check Aggregator .github/workflows/ci.yml:129]
    TestJob --> CheckJob
    NpmJob --> CheckJob

    CheckJob --> ReleaseJob{Tag Push?}
    ReleaseJob -- "Yes" --> Release[PyPI Release Job .github/workflows/ci.yml:141]
```
*Sources: [.github/workflows/ci.yml:1-168]()*

---

## 2. Version Bumping and Synchronization
FastUI coordinates versioning across multiple packages (the core Python library, core npm package, bootstrap renderer, and prebuilt frontend). Version updates are automated via `bump_npm.py`.

### Version Bumper Implementation (`bump_npm.py`)
The script `bump_npm.py` reads the current version from `src/npm-fastui/package.json`, increments the patch component, and updates the following files:
1. `src/npm-fastui/package.json` [bump_npm.py:22-31]()
2. `src/npm-fastui-bootstrap/package.json` (updating workspace dependencies as well) [bump_npm.py:28-32]()
3. `src/npm-fastui-prebuilt/package.json` [bump_npm.py:29-33]()
4. `src/python-fastui/fastui/__init__.py` (`_PREBUILT_VERSION`) [bump_npm.py:36-40]()

Once files are updated, developers publish npm workspaces using `npm --workspaces publish` [bump_npm.py:53]().

Title: Version Bump and Release Data Flow
```mermaid
graph TD
    Script[bump_npm.py main] --> ReadPkg[Read src/npm-fastui/package.json]
    ReadPkg --> Inc[Increment Patch Version]
    Inc --> UpFastUI[Update src/npm-fastui/package.json]
    Inc --> UpBoot[Update src/npm-fastui-bootstrap/package.json]
    Inc --> UpPre[Update src/npm-fastui-prebuilt/package.json]
    Inc --> UpPy[Update src/python-fastui/fastui/__init__.py]
    
    UpFastUI --> NpmPublish[npm --workspaces publish]
    UpBoot --> NpmPublish
    UpPre --> NpmPublish

    UpPy --> GitTag[Git Tag Push]
    GitTag --> GithubAction[GitHub Actions release Job]
    GithubAction --> PyPIPublish[pypa/gh-action-pypi-publish]
```
*Sources: [bump_npm.py:1-58](), [.github/workflows/ci.yml:141-168]()*

---

## 3. Dependency Management via Dependabot
Dependabot automates dependency maintenance for GitHub Actions workflow definitions [.github/dependabot.yml:1-13]().

### Configuration Details
Dependabot runs on a monthly schedule (`interval: monthly`) for the `github-actions` ecosystem. All individual GitHub Actions updates are grouped into a single pull request via the wildcard pattern (`patterns: ["*"]`) [.github/dependabot.yml:6-13]().

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    groups:
      github-actions:
        patterns:
          - "*"
    schedule:
      interval: monthly
```

*Sources: [.github/dependabot.yml:1-13]()*

---

# Page: Documentation

# Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build-docs.sh](build-docs.sh)
- [docs/api/python_components.md](docs/api/python_components.md)
- [docs/api/typescript_components.md](docs/api/typescript_components.md)
- [docs/assets/favicon.png](docs/assets/favicon.png)
- [docs/assets/logo-white.svg](docs/assets/logo-white.svg)
- [docs/extra/tweaks.css](docs/extra/tweaks.css)
- [docs/guide.md](docs/guide.md)
- [docs/plugins.py](docs/plugins.py)
- [mkdocs.yml](mkdocs.yml)
- [requirements/docs.in](requirements/docs.in)
- [requirements/docs.txt](requirements/docs.txt)
- [typedoc.json](typedoc.json)

</details>



This page serves as a comprehensive technical guide for writing, building, and maintaining the FastUI documentation system. It covers configuration via `mkdocs.yml`, automated API generation with `mkdocstrings`, custom build hooks in `docs/plugins.py`, and the automated build script `build-docs.sh`.

---

## 1. Documentation System Architecture & Tools

FastUI documentation is powered by [MkDocs](https://www.mkdocs.org/) using the `mkdocs-material` theme, enhanced by code intelligence extensions and custom build hooks.

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace ["Documentation Sources & Config"]
        mkDocsConfig[""mkdocs.yml""]
        markdownFiles[""docs/*.md""]
        pythonSource[""src/python-fastui/""]
    end

    subgraph CodeEntitySpace ["Build & Processing Pipeline"]
        buildScript[""build-docs.sh""]
        mkdocsBuild[""mkdocs build / serve""]
        pluginHooks[""docs.plugins.py"""]
        docstringsHandler[""mkdocstrings python handler""]
    end

    subgraph OutputSpace ["Generated Assets"]
        htmlOutput[""site/ (HTML Output)""]
    end

    mkDocsConfig --> mkdocsBuild
    markdownFiles --> mkdocsBuild
    pythonSource --> docstringsHandler
    docstringsHandler --> mkdocsBuild
    buildScript --> mkdocsBuild
    mkdocsBuild --> pluginHooks
    pluginHooks --> htmlOutput

    classDef default stroke:#333,fill:none;
```
Sources: [mkdocs.yml:1-93](), [build-docs.sh:1-15](), [docs/plugins.py:1-74]()

The documentation dependencies are managed via `requirements/docs.in` and compiled into `requirements/docs.txt`:

| Package | Purpose in FastUI Docs |
| :--- | :--- |
| `mkdocs` | Core static site generator [requirements/docs.txt:47-47]() |
| `mkdocs-material` | Material design theme with dark/light mode switching [mkdocs.yml:5-32](), [requirements/docs.txt:57-57]() |
| `mkdocstrings[python]` | Automatic docstring extraction for `fastui.components` [mkdocs.yml:70-82](), [requirements/docs.txt:67-67]() |
| `mkdocs-simple-hooks` | Hook registry for `docs.plugins` pre-build/markdown steps [mkdocs.yml:83-87](), [requirements/docs.txt:65-65]() |

Sources: [requirements/docs.in:1-6](), [requirements/docs.txt:1-107]()

---

## 2. Configuration & Navigation Structure

The site layout, styling rules, and navigation hierarchies are centrally defined in `mkdocs.yml`. The navigation maps markdown files under `docs/` to specific sections such as Introduction, Guides, and API References.

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace ["Navigation Mapping"]
        configNav[""mkdocs.yml (nav block)""]
        indexDoc[""Introduction: index.md""]
        guideDoc[""Guide: guide.md""]
        pyApiDoc[""Python Components: api/python_components.md""]
        tsApiDoc[""TypeScript Components: api/typescript_components.md""]
    end

    subgraph CodeEntitySpace ["Target Modules"]
        pythonComps[""fastui.components""]
        tsPackage[""@pydantic/fastui""]
    end

    configNav --> indexDoc
    configNav --> guideDoc
    configNav --> pyApiDoc
    configNav --> tsApiDoc
    
    pyApiDoc --> pythonComps
    tsApiDoc --> tsPackage

    classDef default stroke:#333,fill:none;
```
Sources: [mkdocs.yml:88-93](), [docs/api/python_components.md:1-46]()

### Theme and Plugins Setup
- **Theme**: Material theme configured with primary accent `pink`, auto-switching color schemes (`slate` for dark mode, `default` for light mode), and extensions like code annotations and copy buttons [mkdocs.yml:5-32]().
- **Plugins**: Uses `search`, `mkdocstrings` (pointing to `src/python-fastui`), and `mkdocs-simple-hooks` mapped to `docs.plugins` [mkdocs.yml:68-87]().

Sources: [mkdocs.yml:5-87]()

---

## 3. Custom Build Hooks and Processing

FastUI uses a custom python module (`docs/plugins.py`) registered via `mkdocs-simple-hooks` to manipulate files, strip unsupported code fence attributes, and inject dynamic version information.

```mermaid
flowchart TB
    subgraph CodeEntitySpace ["Custom Build Pipeline"]
        preBuild[""docs.plugins:on_pre_build()""]
        filesHook[""docs.plugins:on_files()""]
        removeFiles[""remove_files()""]
        markdownHook[""docs.plugins:on_page_markdown()""]
        cleanAttrs[""remove_code_fence_attributes()""]
        versionInject[""add_version()""]
    end

    preBuild --> filesHook
    filesHook --> removeFiles
    removeFiles --> markdownHook
    markdownHook --> cleanAttrs
    cleanAttrs --> versionInject

    classDef default stroke:#333,fill:none;
```
Sources: [docs/plugins.py:16-74]()

### Hook Implementation Details
- `on_files` invokes `remove_files()` to filter out internal plugin files (`plugins.py`) and temporary cache directories (`__pycache__/`) from the generated documentation build tree [docs/plugins.py:20-35]().
- `on_page_markdown` calls `remove_code_fence_attributes()` using regex to strip PyCharm/pytest-examples specific parameters (`test`, `lint`, `upgrade`, etc.) from markdown fences before rendering [docs/plugins.py:38-41](), [docs/plugins.py:60-74]().
- `add_version()` inspects environment variables (`GITHUB_REF`, `GITHUB_SHA`) to dynamically stamp release or commit version tags into `index.md` [docs/plugins.py:43-57]().

Sources: [docs/plugins.py:1-74]()

---

## 4. API Documentation Generation

API reference pages combine manually written markdown with automated signature extraction from codebases.

### Python Component Documentation
Python API documentation relies on `mkdocstrings` with the `python` handler. It loads members directly from `fastui.components` and orders them by source definition.

```yaml
- API Documentation:
    - Python Components: api/python_components.md
    - TypeScript Components: api/typescript_components.md
```
[mkdocs.yml:91-93]()

The `docs/api/python_components.md` file explicitly declares the exported Python component classes to include in the API tree:
```markdown
::: fastui.components
    handler: python
    options:
        inherited_members: true
        docstring_options:
            ignore_init_summary: false
    members:
        - Text
        - Paragraph
        - PageTitle
        - Div
        - Page
        - Heading
        - Markdown
        - Code
        - Json
        - Button
        - Link
        - LinkList
        - Navbar
        - Modal
        - ServerLoad
        - Image
        - Iframe
        - FireEvent
        - Error
        - Spinner
        - Toast
        - Custom
        - Table
        - Pagination
        - Display
        - Details
        - Form
        - FormField
        - ModelForm
        - Footer
        - AnyComponent
```
[docs/api/python_components.md:3-40]()

### TypeScript Component Documentation
TypeScript interfaces and components are structured around `typedoc.json` configurations pointing to the `@pydantic/fastui` workspace packages [typedoc.json:1-5](). Note that TypeScript api pages (`docs/api/typescript_components.md`) contain work-in-progress placeholders pending broad availability of `mkdocstrings-typescript` [docs/api/typescript_components.md:1-9]().

Sources: [mkdocs.yml:91-93](), [docs/api/python_components.md:1-46](), [docs/api/typescript_components.md:1-9](), [typedoc.json:1-5]()

---

## 5. Building and Deploying Documentation

The documentation build sequence is automated via the `build-docs.sh` script, which installs required dependencies (including private repository wheels if configured) and executes the MkDocs compiler.

```mermaid
sequenceDiagram
    participant User as Developer / CI
    participant Script as "build-docs.sh"
    participant Pip as Python Pip
    participant MkDocs as MkDocs Engine

    User->>Script: Run build script
    Script->>Pip: Install requirements/docs.txt
    Script->>MkDocs: python3 -m mkdocs build
    MkDocs-->>User: Output static HTML to site/
```
Sources: [build-docs.sh:1-15]()

### Local Development Workflow
To run a local live-reloading documentation server:
1. Create and activate a virtual environment, then install documentation dependencies:
   ```bash
   pip install -r requirements/docs.txt
   ```
   [requirements/docs.txt:1-107]()
2. Start the local development server:
   ```bash
   mkdocs serve
   ```
3. Open `http://localhost:8000` in your browser. Mkdocs will watch `src/` and `docs/` directories for changes [mkdocs.yml:66-67]().

Sources: [mkdocs.yml:66-67](), [requirements/docs.txt:1-107](), [build-docs.sh:1-15]()

---

# Page: Examples & Demos

# Examples & Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/README.md](demo/README.md)
- [demo/cities.json](demo/cities.json)
- [demo/main.py](demo/main.py)

</details>



This document provides a high-level overview of the examples and demonstrations available in the FastUI codebase [README.md:15-18](). The demo application showcases real-world usage of FastUI's declarative Python components, routing, tables, forms, authentication, and server-sent events [demo/main.py:12-48](). 

As a parent page, this section introduces the demo layout and prebuilt frontend delivery mechanism. For comprehensive module breakdowns, see [Demo Application Structure](#7.1) and [Prebuilt Frontend App](#7.2).

## Overview of the Demo Ecosystem

The FastUI demo application is structured as a modular FastAPI project located in the `demo/` directory. It demonstrates how backend Python code can orchestrate rich interactive user interfaces without writing custom frontend JavaScript [README.md:19-23]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DemoApp[""FastUI Demo Application""]
        MainRouter[""Main Router & Index""]
        TableViews[""Table & Pagination Views""]
        FormAuthViews[""Forms & Authentication Views""]
        FrontendApp[""Prebuilt React Frontend""]
    end

    subgraph "CodeEntitySpace"
        DemoMain[""demo/main.py:router""]
        SharedLayout[""demo/shared.py:demo_page""]
        ApiIndex[""demo/main.py:api_index""]
        PrebuiltHtml[""fastui.prebuilt_html""]
    end

    DemoApp --> MainRouter
    MainRouter --> DemoMain
    DemoMain --> ApiIndex
    ApiIndex --> SharedLayout
    FrontendApp --> PrebuiltHtml
```
Sources: [README.md:113-117](), [demo/main.py:9-13]()

## Demo Application Structure

The demo backend relies on several modular routers under the `demo/` directory to separate concerns such as table data rendering, form handling, authentication workflows, and dynamic SSE streaming. 

For a complete walkthrough of the modules, including `demo/main.py`, the shared layout functions, component lists, and streaming features, see [Demo Application Structure](#7.1).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ModuleWalkthrough[""Demo Modules Overview""]
        SharedLayoutModule[""Shared Layout & Navigation""]
        ComponentListModule[""Components Showcase""]
        StreamingModule[""Server-Sent Events & SSE""]
    end

    subgraph "CodeEntitySpace"
        DemoMainModule[""demo/main.py""]
        SharedPy[""demo/shared.py""]
        ComponentsListPy[""demo/components_list.py""]
        ApiIndexFn[""demo/main.py:api_index""]
    end

    ModuleWalkthrough --> DemoMainModule
    SharedLayoutModule --> SharedPy
    ComponentListModule --> ComponentsListPy
    StreamingModule --> ApiIndexFn
```
Sources: [demo/main.py:1-49]()

## Prebuilt Frontend App

To allow Python developers to build web applications without touching `npm` or managing a complex frontend build toolchain, FastUI provides a prebuilt React application package [README.md:21-36](). This package is distributed via CDN and served directly through Python helper functions [README.md:36]().

For detailed information regarding the `@pydantic/fastui-prebuilt` Vite app, custom styling via `main.scss`, and HTML generation using `prebuilt_html`, see [Prebuilt Frontend App](#7.2).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        FrontendDelivery[""Prebuilt Frontend Delivery""]
        ViteApp[""Vite & SCSS Styling""]
        CdnDelivery[""CDN & HTML Integration""]
    end

    subgraph "CodeEntitySpace"
        PrebuiltFunc[""fastui.prebuilt_html""]
        HtmlResponseFn[""fastapi.responses.HTMLResponse""]
        LandingRoute[""demo/main.py:html_landing""]
    end

    FrontendDelivery --> PrebuiltFunc
        ViteApp --> HtmlResponseFn
        CdnDelivery --> LandingRoute
```
Sources: [README.md:36](), [README.md:113-117]()

---

# Page: Demo Application Structure

# Demo Application Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bump_npm.py](bump_npm.py)
- [demo/__init__.py](demo/__init__.py)
- [demo/components_list.py](demo/components_list.py)
- [demo/shared.py](demo/shared.py)
- [demo/sse.py](demo/sse.py)
- [demo/tables.py](demo/tables.py)
- [src/npm-fastui-bootstrap/src/navbar.tsx](src/npm-fastui-bootstrap/src/navbar.tsx)
- [src/npm-fastui/src/components/Iframe.tsx](src/npm-fastui/src/components/Iframe.tsx)
- [src/npm-fastui/src/components/display.tsx](src/npm-fastui/src/components/display.tsx)
- [src/npm-fastui/src/components/heading.tsx](src/npm-fastui/src/components/heading.tsx)
- [src/npm-fastui/src/components/image.tsx](src/npm-fastui/src/components/image.tsx)
- [src/npm-fastui/src/components/navbar.tsx](src/npm-fastui/src/components/navbar.tsx)
- [src/npm-fastui/src/components/pagination.tsx](src/npm-fastui/src/components/pagination.tsx)

</details>



## Purpose and Scope
This page walks through the technical architecture and module layout of the FastUI demo application located in `demo/`. It details how the FastAPI application is initialized, how routers are mounted, how shared layout wrappers are constructed, and how specialized features like component showcases, tabular data management, filtering forms, and Server-Sent Events (SSE) streaming are implemented.

---

## 1. Main Application Router & Lifecycle

The demo application entry point is defined in `demo/__init__.py`. It configures a FastAPI application instance with an asynchronous lifespan context manager that initializes an `httpx.AsyncClient` on `app.state.httpx_client`. It also supports live reloading during development via `dev_fastapi_app` when `--reload` is passed in command-line arguments.

Sub-routers for components, SSE streams, tables, forms, authentication, and main navigation are mounted under specific `/api/...` prefixes, while all non-API routes fallback to `prebuilt_html()` for client-side routing.

```mermaid
graph TD
    subcode ["Code Entity Space"]
    A["FastAPI() / dev_fastapi_app()"] --> B["lifespan()"]
    B --> C["app.include_router(components_router, prefix='/api/components')"]
    B --> D["app.include_router(sse_router, prefix='/api/components')"]
    B --> E["app.include_router(table_router, prefix='/api/table')"]
    B --> F["app.include_router(forms_router, prefix='/api/forms')"]
    B --> G["app.include_router(auth_router, prefix='/api/auth')"]
    B --> H["app.include_router(main_router, prefix='/api')"]
    H --> I["html_landing() -> prebuilt_html()"]
    
    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: FastAPI Application Initialization and Router Mounting Topology.*

Sources: `[demo/__init__.py:21-42](), [demo/__init__.py:54-56]()`

---

## 2. Shared Layout & Navigation

Common layout elements for the demo pages are centralized in `demo/shared.py` via the `demo_page` helper function. This function wraps page-specific components in a standardized FastUI layout containing a page title, a navigation bar with active path matching, the primary content container (`Page`), and a footer with external links.

```mermaid
graph TD
    subcode ["Code Entity Space"]
    DP["demo_page(*components, title)"] --> PT["c.PageTitle"]
    DP --> NB["c.Navbar"]
    DP --> PG["c.Page"]
    DP --> FT["c.Footer"]
    NB --> LK["c.Link (Components, Tables, Auth, Forms)"]
```
*Figure 2: Layout composition using `demo_page`.*

Sources: `[demo/shared.py:8-53]()`

---

## 3. Component Showcases

The component showcase router (`demo/components_list.py`) exposes a comprehensive collection of FastUI elements under `/api/components`. It demonstrates text nodes, headings, code formatting blocks, link lists, static/dynamic modals, buttons with event bindings (`PageEvent`), and modal-bound forms.

Key implementation patterns include:
- **Static Modals**: Triggered via `PageEvent(name='static-modal')` and closed by clearing the event state.
- **Dynamic Modals**: Uses `c.ServerLoad(path='/components/dynamic-content')` to fetch content asynchronously upon modal opening.
- **Modal Forms**: Combines `c.Form` with `FormFieldInput` inside a `c.Modal` component.

Sources: `[demo/components_list.py:12-169]()`

---

## 4. Tables, Filtering, and Detail Views

Tabular data rendering, pagination, and server-side filtering are implemented in `demo/tables.py`. It loads a large JSON dataset (`cities.json`) into memory, caching the parsed `City` models, and provides endpoints for paginated tables and individual resource details.

Key features in `demo/tables.py`:
- **ModelForm Filtering**: Automatically constructs filter controls using `FilterForm` with `submit_on_change=True` and `method='GOTO'`.
- **Table Display**: Uses `c.Table` paired with `DisplayLookup` columns configured with `GoToEvent` row-click routing.
- **Pagination**: Implements `c.Pagination` to manage page offsets.
- **Detail Views**: Renders individual records using `c.Details`.

```mermaid
graph LR
    subcode ["Code Entity Space"]
    CM["cities_view(page, country)"] --> MF["c.ModelForm(model=FilterForm)"]
    CM --> TB["c.Table(data=cities, columns=DisplayLookup)"]
    CM --> PG["c.Pagination(total)"]
    TB --> DV["city_view(city_id) -> c.Details"]
```
*Figure 3: Table data flow and navigation to detail views.*

Sources: `[demo/tables.py:32-80](), [demo/tables.py:109-123]()`

---

## 5. Server-Sent Events (SSE) & Dynamic Streaming

The SSE module (`demo/sse.py`) demonstrates real-time data streaming to the client. It exposes an endpoint at `/api/components/sse` that returns a Starlette `StreamingResponse` with `media_type='text/event-stream'`.

The generator function (`canned_ai_response_generator`) yields serialized `FastUI` JSON payloads chunk by chunk, simulating an incremental markdown AI response stream.

```mermaid
graph TD
    subcode ["Code Entity Space"]
    SR["sse_ai_response()"] --> CR["StreamingResponse"]
    CR --> GEN["canned_ai_response_generator()"]
    GEN --> AS["asyncio.sleep(time)"]
    AS --> FUI["FastUI(root=[c.Markdown(text=output)])"]
    FUI --> YLD["yield f'data: {model_dump_json}\\n\\n'"]
```
*Figure 4: Server-Sent Events generation and streaming pipeline.*

Sources: `[demo/sse.py:13-25]()`

---

# Page: Prebuilt Frontend App

# Prebuilt Frontend App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/npm-fastui-prebuilt/index.html](src/npm-fastui-prebuilt/index.html)
- [src/npm-fastui-prebuilt/src/main.scss](src/npm-fastui-prebuilt/src/main.scss)
- [src/npm-fastui-prebuilt/src/main.tsx](src/npm-fastui-prebuilt/src/main.tsx)
- [src/python-fastui/fastui/__init__.py](src/python-fastui/fastui/__init__.py)

</details>



## Purpose and Scope

This section details the `npm-fastui-prebuilt` Vite application package and the Python utility function `prebuilt_html` defined in `src/python-fastui/fastui/__init__.py`. FastUI provides a mechanism to serve a pre-compiled React frontend directly from a Content Delivery Network (CDN) via `prebuilt_html`, allowing Python backend applications to serve complete, interactive user interfaces without requiring a separate frontend build step or complex Node.js deployment pipelines.

Sources: `src/python-fastui/fastui/__init__.py:1-74`

---

## npm-fastui-prebuilt Vite Architecture and Entry Point

The prebuilt frontend is packaged as an npm artifact (`@pydantic/fastui-prebuilt`) built using Vite. During development and packaging, the entry point initializes the React application within the DOM container.

- **HTML Template (`index.html`)**: The root development document providing the standard viewport configuration and a mount node with `id="root"` [src/npm-fastui-prebuilt/index.html:1-12]().
- **React Entry Point (`main.tsx`)**: Bootstraps the application by rendering the root `<App />` component wrapped in `React.StrictMode` into the DOM element retrieved via `document.getElementById('root')`, while importing the global stylesheets [src/npm-fastui-prebuilt/src/main.tsx:1-11]().

### Diagram: Frontend Bootstrap and Entry Flow

```mermaid
graph TD
    A["index.html"] -->|"mounts root div"| B["DOM #root"]
    C["main.tsx"] -->|"creates root with ReactDOM"| B
    C -->|"renders"| D["App Component"]
    C -->|"imports styles"| E["main.scss"]
```
Sources: `src/npm-fastui-prebuilt/index.html:1-12`, `src/npm-fastui-prebuilt/src/main.tsx:1-11`

---

## SCSS Styling and Bootstrap Customization

The styling of the prebuilt frontend is governed by `src/npm-fastui-prebuilt/src/main.scss`. It leverages Bootstrap as its foundational styling framework while overriding specific variables and providing custom rules for layout, animations, and typography.

### Key Style Rules and Variables

| Selector / Variable | Role / Description |
| :--- | :--- |
| `$primary`, `$secondary`, `$link-color` | Overrides Bootstrap base colors (e.g., black, white, and `#0d6efd` for primary links) [src/npm-fastui-prebuilt/src/main.scss:1-3](). |
| `--bs-font-sans-serif` | Custom font stack prioritizing `'IBM Plex Sans'` loaded from Google Fonts [src/npm-fastui-prebuilt/src/main.scss:23-28](). |
| `#root`, `html`, `body` | Configured to occupy 100% height with a flex column layout [src/npm-fastui-prebuilt/src/main.scss:7-16](). |
| `.page` | Applies a top margin of `70px` to clear the sticky navigation header [src/npm-fastui-prebuilt/src/main.scss:18-21](). |
| `.fastui-spinner-animation` | Custom CSS loader dots animation adapted from CSS Loaders [src/npm-fastui-prebuilt/src/main.scss:76-117](). |
| `.transition-overlay` | Fixed-position full-screen overlay for managing route transition opacity and pointer events [src/npm-fastui-prebuilt/src/main.scss:48-65](). |

Sources: `src/npm-fastui-prebuilt/src/main.scss:1-128`

---

## CDN Delivery via `prebuilt_html` and Meta Configuration

The Python package exposes `prebuilt_html()` in `src/python-fastui/fastui/__init__.py`. This function generates a complete HTML document string embedding script and stylesheet links pointing to jsDelivr CDN assets corresponding to the pinned `_PREBUILT_VERSION` (currently `0.0.26`) [src/python-fastui/fastui/__init__.py:26-74]().

### Configuration Meta Tags

`prebuilt_html()` injects metadata tags into the HTML `<head>` block to configure runtime behavior for the React frontend:
- `fastui:APIRootUrl`: Sets the root URL of the API backend (defaulting behavior on the client) [src/python-fastui/fastui/__init__.py:33-52]().
- `fastui:APIPathMode`: Controls whether page paths are appended (`'append'`) or sent as query parameters (`'query'`) [src/python-fastui/fastui/__init__.py:34-54]().
- `fastui:APIPathStrip`: Specifies a string prefix to strip from page paths prior to executing API requests [src/python-fastui/fastui/__init__.py:35-56]().

### Diagram: CDN HTML Generation and API Configuration Mapping

```mermaid
graph TD
    A["prebuilt_html() Python Function"] -->|"reads version _PREBUILT_VERSION"| B["_PREBUILT_CDN_URL"]
    A -->|"accepts arguments (title, api_root_url, etc.)"| C["HTML Document String"]
    C -->|"injects meta tags"| D["meta fastui:APIRootUrl"]
    C -->|"injects meta tags"| E["meta fastui:APIPathMode"]
    C -->|"injects script & link"| F["jsDelivr CDN Assets (index.js / index.css)"]
```
Sources: `src/python-fastui/fastui/__init__.py:1-74`

---

# Page: Glossary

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