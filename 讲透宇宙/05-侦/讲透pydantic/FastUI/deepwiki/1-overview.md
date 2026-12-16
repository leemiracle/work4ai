<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/FastUI · page 1 Overview · fetched 2026-11-25 -->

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

