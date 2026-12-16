<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/json-render · page 9 3D and Interactive Renderers · fetched 2026-11-19 -->

# 3D and Interactive Renderers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/react-three-fiber/package.json](packages/react-three-fiber/package.json)

</details>



This page provides an overview of `@json-render/react-three-fiber`, a package that enables rendering 3D scenes from JSON specifications using React Three Fiber and three.js. It allows for the creation of AI-generated 3D visualizations, interactive environments, and game-like experiences within the `json-render` framework.

For standard web UI rendering, refer to [@json-render/react](#5). For core concepts applicable across all renderers, refer to [Core Concepts](#3).

## Purpose and Scope

The `@json-render/react-three-fiber` package adapts the `json-render` specification format to 3D scene rendering. It translates the same JSON structure used across other renderers into WebGL-rendered 3D graphics. This enables AI-generated 3D visualizations, game environments, and interactive scenes while maintaining the guardrails and type safety of the `json-render` framework. 

Sources: [packages/react-three-fiber/package.json:5-19]()

## Installation

To use the 3D renderer, install the required packages and peer dependencies for React Three Fiber and Three.js integration:

```bash
npm install @json-render/react-three-fiber @json-render/core @json-render/react @react-three/fiber @react-three/drei three zod
```

Sources: [packages/react-three-fiber/package.json:57-79]()

## Architecture Overview

The package follows the standard `json-render` architecture but outputs to a 3D WebGL context instead of DOM elements. The `ThreeCanvas` component wraps React Three Fiber's `Canvas` and integrates `json-render` context providers with the 3D scene graph.

### Mapping Natural Language to 3D Code Entities

```mermaid
graph TD
    subgraph "Natural Language / AI Prompt Space"
        PROMPT[""Create a red box at the center""]
        CATALOG_PROMPT[""catalog.prompt()""]
    end

    subgraph "Code Entity Space (@json-render/react-three-fiber)"
        TC_DEFS[""threeComponentDefinitions""]
        TC_IMPL[""threeComponents""]
        CANVAS[""ThreeCanvas""]
        RENDERER[""ThreeRenderer""]
        
        subgraph "Internal Components"
            BOX[""threeComponents.Box""]
            LIGHT[""threeComponents.AmbientLight""]
            MODEL[""threeComponents.Model""]
        end
    end

    PROMPT --> CATALOG_PROMPT
    CATALOG_PROMPT -- "Uses" --> TC_DEFS
    TC_DEFS -- "Maps to" --> TC_IMPL
    TC_IMPL -- "Rendered by" --> RENDERER
    CANVAS -- "Wraps" --> RENDERER
    RENDERER -- "Instantiates" --> BOX
    RENDERER -- "Instantiates" --> LIGHT
    RENDERER -- "Instantiates" --> MODEL
```

**Diagram: 3D Scene Generation Flow**

Sources: [packages/react-three-fiber/package.json:5-19]()

## Core API Components

The package is split into two main entry points to support server-side generation without heavy WebGL dependencies. For implementation details, see [3D Scene API](#9.1).

| Entry Point | Exports | Use For |
| :--- | :--- | :--- |
| `@json-render/react-three-fiber` | `threeComponents`, `ThreeRenderer`, `ThreeCanvas` | React implementations and rendering |
| `@json-render/react-three-fiber/catalog` | `threeComponentDefinitions` | Catalog schemas (server-safe, no R3F dependency) |

Sources: [packages/react-three-fiber/package.json:37-46]()

### ThreeCanvas
A convenience component that provides a pre-configured `Canvas` with shadows, camera settings, and the `json-render` `ThreeRenderer`.

Sources: [packages/react-three-fiber/package.json:37-46]()

### threeComponentDefinitions
An object containing Zod-based catalog definitions for all standard 3D components, including primitives, lights, and models.

Sources: [packages/react-three-fiber/package.json:42-46]()

### threeComponents
An object containing the actual React Three Fiber component implementations that map to the catalog definitions.

Sources: [packages/react-three-fiber/package.json:37-40]()

## Component Categories

The package provides a variety of pre-built components mapped from catalog definitions to code entities. For a full list of props and physics integration, see [3D Components](#9.2).

```mermaid
graph LR
    subgraph "Natural Language Space"
        NLP_CATALOG[""AI Prompt / catalog.prompt()""]
    end

    subgraph "Code Entity Space (@json-render/react-three-fiber)"
        subgraph "Primitives"
            P[""Box, Sphere, Cylinder, Cone, Torus, Plane, Capsule""]
        end
        
        subgraph "Lights"
            L[""AmbientLight, DirectionalLight, PointLight, SpotLight""]
        end
        
        subgraph "Advanced"
            A[""Model, Text3D, Environment, Fog, GaussianSplat""]
        end
        
        subgraph "Controls"
            C[""OrbitControls, PerspectiveCamera, Group, GridHelper""]
        end
    end

    NLP_CATALOG --> P
    NLP_CATALOG --> L
    NLP_CATALOG --> A
    NLP_CATALOG --> C
```

**Diagram: 3D Component Catalog Structure**

Sources: [packages/react-three-fiber/package.json:37-46]()

## Child Pages

- [3D Scene API](#9.1) — Detailed documentation on `ThreeCanvas`, `threeComponentDefinitions`, `threeComponents`, and setting up a 3D catalog. Includes GaussianSplat support and specialized rendering logic.
- [3D Components](#9.2) — Detailed documentation on available 3D primitives (`Box`, `Sphere`, etc.), lighting, environment, and physics integration via Rapier for interactive game-engine scenarios.

Sources: [packages/react-three-fiber/package.json:5-19]()

## Related Packages

- [@json-render/core](#4): Provides the underlying schema and streaming logic.
- [@json-render/react](#5): Provides the base registry and state management hooks used by the 3D renderer.

Sources: [packages/react-three-fiber/package.json:57-61]()

---

