<!-- source: DeepWiki mcp.deepwiki.com · repo earthtojake/text-to-cad · page 14 Documentation Site (docs/) · fetched 2026-11-19 -->

# Documentation Site (docs/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [README.md](README.md)
- [assets/text-to-cad-demo.gif](assets/text-to-cad-demo.gif)
- [scripts/test/test-docs.sh](scripts/test/test-docs.sh)

</details>



The `docs/` directory contains a Next.js-based documentation site that serves as the public portal for the **CAD Skills** suite. It provides a landing page for developers, integration guides for LLM coding agents, and an interactive "Hero" 3D viewer that demonstrates the system's ability to render complex assemblies generated from natural language.

## Purpose and Scope

The documentation site is designed to bridge the gap between the low-level Python CAD kernels and the high-level developer experience. It emphasizes the `skills.sh` CLI integration, allowing users to quickly add CAD capabilities to their local AI agents [README.md:88-98]().

Key features of the site include:
- **Agent Integration Hub**: Lists supported coding agents like Claude Code, Cursor, and Windsurf, linking them to their respective configuration rules.
- **Skill Directory**: High-level summaries of the core subsystems: CAD, Render, step.parts, URDF, SRDF, SDF, and SendCutSend [README.md:69-81]().
- **Hero 3D Viewer**: A high-performance 3D viewport on the landing page that renders a planetary gear assembly, demonstrating the integration of shared viewer logic.
- **Installation CLI**: Promotes the primary entry point for users: `npx skills install earthtojake/text-to-cad` [README.md:92-94]().

## System Architecture

The site is built with Next.js using the App Router and is deployed via Vercel. It leverages a shared codebase with the `packages/cadjs` and `skills/render` subsystems by aliasing internal packages during the build process.

### Site Structure and Navigation
The site utilizes a standard Next.js layout with a custom theme initialization script to prevent "dark mode flicker" during page loads. It manages theme state via the `cad-skills-theme-v2` localStorage key. The site configuration is centralized to handle SEO, social previews, and navigation links.

For details, see [Site Structure and Navigation](#14.1).

### Hero 3D Viewer and @render-viewer Integration
The landing page features a specialized component that loads a pre-rendered STEP-derived GLB file (`planetary_gear_assembly.step.glb`). This component utilizes the `StepModuleRuntime` animation system and core rendering APIs like `buildCadScene` and `fitCameraToScene` shared with the internal CAD Viewer.

For details, see [Hero 3D Viewer and @render-viewer Integration](#14.2).

## Documentation Data Flow

The following diagram illustrates how the documentation site interfaces with the broader repository and external agent ecosystems.

### Natural Language to Site Content
| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Skill Config** | `skillGroups` | Maps human-readable skill names to their GitHub source paths. |
| **Agent Registry** | `supportedAgents` | Defines the list of compatible LLM agents and their icons. |
| **Site Config** | `siteConfig` | Centralized metadata for SEO and social previews. |

### Build and Alias Pipeline
The site bridges the "Code Entity Space" of the viewer by aliasing the internal `cadjs` package and `three.js` dependencies to ensure version consistency across the documentation and the rendering engine.

```mermaid
graph TD
    subgraph "docs/ (Next.js App)"
        A["next.config.ts"] -- "turbopack.resolveAlias" --> B["cadjs"]
        A -- "resolveAlias" --> C["three/examples"]
        D["HeroStepRender"] -- "uses" --> B
    end

    subgraph "packages/cadjs/src"
        E["buildCadScene"]
        F["StepModuleRuntime"]
    end

    B -.-> E
    B -.-> F

    subgraph "External"
        G["skills.sh CLI"] -- "npx skills install" --> H["Agent Workspace"]
        I["Vercel"] -- "npm run build" --> A
    end
```
**Sources:** [README.md:93-94](), [scripts/test/test-docs.sh:15-15]()

## Deployment and Configuration

The site is configured for Vercel deployment, utilizing `@vercel/analytics` for performance monitoring.

### Asset Management and Git LFS
Because the documentation site includes heavy 3D assets for the Hero viewer, it utilizes Git LFS for binary storage. Specifically, GLB files located in `docs/public/hero/` are tracked via LFS to keep the main repository history light [ .gitattributes:15-15](). The documentation test suite includes a check to ensure these LFS assets are correctly pulled before running build validation [scripts/test/test-docs.sh:10-14]().

### Development Configuration
- **External Directory**: Next.js is configured to allow imports from outside the `docs/` root (specifically to access `packages/` and `skills/`) to share logic with the main viewer.
- **Turbopack**: The `turbopack.root` is set to the repository root to ensure that aliased imports like `cadjs` are correctly resolved during development and build.
- **LFS Integration**: The build pipeline explicitly pulls LFS assets for the `docs/public/hero/` path to ensure the 3D models are available for the production bundle [scripts/test/test-docs.sh:12-12]().

**Sources:** [.gitattributes:1-20](), [scripts/test/test-docs.sh:1-16](), [README.md:18-24]()

---

