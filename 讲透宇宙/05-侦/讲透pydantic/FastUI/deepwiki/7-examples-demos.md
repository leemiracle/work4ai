<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/FastUI · page 7 Examples & Demos · fetched 2026-11-25 -->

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

