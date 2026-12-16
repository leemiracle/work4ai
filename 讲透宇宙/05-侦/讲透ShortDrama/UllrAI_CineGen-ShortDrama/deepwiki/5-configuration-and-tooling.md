<!-- source: DeepWiki mcp.deepwiki.com · repo UllrAI/CineGen-ShortDrama · page 5 Configuration and Tooling · fetched 2026-11-12 -->

# Configuration and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- index.html
- license.md
- metadata.json
- package.json
- tsconfig.json
- vite.config.ts

</details>



The CineGen AI Director development environment is built on a modern **Vite 6** and **React 19** stack, optimized for high-performance AI interactions and a seamless developer experience. This section outlines the toolchain, module resolution strategies, environment configuration, and the licensing framework governing the project.

The system utilizes a hybrid dependency model, combining local development tools with CDN-delivered runtime assets to ensure compatibility with specific AI execution environments.

### System Configuration Overview

The application is configured as a modern TypeScript SPA (Single Page Application). It leverages Vite's fast HMR (Hot Module Replacement) and a custom path aliasing system to maintain a clean directory structure.

Vite Configuration to Runtime Bridge:
```mermaid
graph TD
    subgraph "Build Time (Vite 6)"
        "vite.config.ts" --> "env_loading[loadEnv]"
        "env_loading" --> "define_block[define: process.env]"
        "alias_config[resolve.alias: @]" --> "ts_config[tsconfig.json: paths]"
    end

    subgraph "Runtime (Browser)"
        "index.html" --> "import_map[importmap]"
        "import_map" --> "react_dep[React 19.2]"
        "import_map" --> "genai_dep[@google/genai]"
        "define_block" --> "gemini_svc[geminiService.ts]"
    end

    "ts_config" -.-> "ide_support[IDE Intelligence]"
```
Sources: [vite.config.ts:1-23](), [index.html:42-52](), [tsconfig.json:21-25]()

### Build System and Dependencies

The project uses **Vite 6.2.0** as the primary build tool and development server [package.json:21-21](). While standard dependencies like `react` and `@google/genai` are listed in `package.json`, the production runtime resolves these via a `script type="importmap"` in `index.html` [index.html:42-52](). This approach ensures that the application uses optimized versions of these libraries from `aistudiocdn.com`.

Key aspects of the build system include:
*   **Path Aliasing**: The `@` symbol is mapped to the root directory, allowing for clean imports across the codebase [vite.config.ts:17-21]().
*   **TypeScript Configuration**: Targets `ES2022` and uses `bundler` module resolution to align with Vite's expectations [tsconfig.json:3-16]().
*   **Styling**: Tailwind CSS is loaded via CDN for rapid UI development and styling of the "Sony Style" dark theme [index.html:7-7]().

For details, see [Build System and Dependencies](#5.1).

### Environment Variable Handling

Security and flexibility in API management are handled through Vite's `define` configuration. The system specifically looks for a `GEMINI_API_KEY` in the environment files [vite.config.ts:14-15]().

Variable Mapping:
| Source Env | Target Process Variable | Usage |
| :--- | :--- | :--- |
| `GEMINI_API_KEY` | `process.env.GEMINI_API_KEY` | Primary key for Gemini Pro/Flash/Veo models |
| `GEMINI_API_KEY` | `process.env.API_KEY` | Legacy/Alternative alias for service compatibility |

Sources: [vite.config.ts:13-16]()

### Licensing and Attribution

CineGen AI Director is released under the **AniKuku Community License (ACL) v1.0**. This license is designed to encourage personal, educational, and research use while protecting the intellectual property and branding of AniKuku.com [license.md:1-7]().

License Compliance Flow:
```mermaid
graph TD
    "user[User/Developer]" -- "Uses Software" --> "check_use{Commercial Use?}"
    "check_use" -- "No (Research/Edu)" --> "attr_req[Mandatory Attribution]"
    "check_use" -- "Yes" --> "comm_lic[Contact CineGen@ullrai.com]"
    
    subgraph "ACL v1.0 Requirements"
        "attr_req" --> "link1[Hyperlink to AniKuku.com]"
        "attr_req" --> "link2[Hyperlink to Source Repo]"
        "link1" & "link2" --> "visibility[Must be visible & no-login]"
    end
```
Sources: [license.md:4-39]()

The license strictly prohibits the removal of attribution or misrepresentation of the software's origin [license.md:41-47](). For details, see [Licensing and Attribution](#5.2).

---

