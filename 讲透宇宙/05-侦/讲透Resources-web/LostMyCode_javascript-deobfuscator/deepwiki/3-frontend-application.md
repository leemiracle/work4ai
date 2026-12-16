<!-- source: DeepWiki mcp.deepwiki.com · repo LostMyCode/javascript-deobfuscator · page 3 Frontend Application · fetched 2026-11-16 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/App.vue](src/App.vue)
- [src/main.js](src/main.js)

</details>



The Frontend Application layer of `javascript-deobfuscator` provides a single-page application (SPA) built with Vue.js. It manages user input, coordinates asynchronous deobfuscation tasks via Web Workers, displays real-time progress, and renders declassified outputs alongside UI notifications and usage hints. 

As a parent page, this section offers a high-level architectural overview of the frontend structure, mounting lifecycle, core workspace components, UI helpers, and styling rules. For detailed technical implementations, refer to the respective child sections linked below.

```mermaid
graph TD
    subgraph "Bootstrap Layer"
        A["src/main.js"] -->|Mounts| B["src/App.vue"]
    end
    subgraph "Root Shell"
        B -->|Renders| C["Main.vue Workspace"]
    end
    subgraph "Component Ecosystem"
        C -->|Includes| D["Alert.vue Notifications"]
        C -->|Includes| E["TargetFuncTip.vue Guidance"]
    end
    subgraph "Styling Layer"
        B -->|Imports| F["src/sass/main.scss"]
    end
```
*Sources: `src/main.js:1-11`, `src/App.vue:1-32`*

---

## 3.1 App Bootstrap and Plugins

The application bootstrap sequence initializes global polyfills, loads configuration plugins, and mounts the root Vue instance to the DOM. Entry point handling configures `mutationobserver-shim` and Babel polyfills to ensure broad browser compatibility before instantiating the root component `[src/main.js:1-11]()`. 

The root wrapper component `src/App.vue` establishes the foundational layout shell and imports global Sass stylesheets `[src/App.vue:1-31]()`. Component library extensions such as BootstrapVue are registered centrally during bootstrap to provide pre-styled layout primitives, buttons, and form controls across the workspace.

For details, see [App Bootstrap and Plugins](#3.1).

*Sources: `src/main.js:1-11`, `src/App.vue:1-32`*

---

## 3.2 Main.vue Workspace Component

The `Main.vue` component acts as the core orchestration hub for the deobfuscator SPA. It maintains the reactive data model containing user inputs, configuration toggles, execution states, and the resulting code blocks. 

Key responsibilities include triggering the deobfuscation workflow (`decode()`), managing the lifecycle of background Web Workers to prevent UI thread blocking, handling clipboard interactions, and dispatching alert notifications upon success or failure.

For details, see [Main.vue Workspace Component](#3.2).

*Sources: `src/App.vue:8-15`*

---

## 3.3 Supporting UI Components

To enhance user experience and guide proper configuration, the frontend features dedicated utility components. `Alert.vue` handles dynamic user notifications for status updates and error messaging. `TargetFuncTip.vue` offers contextual instructions helping users locate obfuscated target function names within their scripts, paired with visual assets like `how_to_find_fn.png`.

For details, see [Supporting UI Components](#3.3).

*Sources: `src/App.vue:8-15`*

---

## 3.4 Styling (Sass)

Styling across the application is managed via modular Sass architecture centered around `src/sass/main.scss`. The stylesheet defines custom visual selectors including `.deobfus-btn` for action controls, `#running-progress-bar` for task execution visualization, `.codeblock` containers for source code display, `span.target` for highlighted identifiers, and `.feedback` elements for user messaging.

For details, see [Styling (Sass)](#3.4).

*Sources: `src/App.vue:29-31`*

---

