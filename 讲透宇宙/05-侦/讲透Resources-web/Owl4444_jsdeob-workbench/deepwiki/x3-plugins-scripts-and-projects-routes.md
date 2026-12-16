<!-- source: DeepWiki mcp.deepwiki.com · repo Owl4444/jsdeob-workbench · extra page Plugins, Scripts and Projects Routes · fetched 2026-11-16 -->

# Plugins, Scripts and Projects Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/routes/plugins.js](server/routes/plugins.js)
- [server/routes/projects.js](server/routes/projects.js)
- [server/routes/scripts.js](server/routes/scripts.js)

</details>



## Purpose and Scope

This page documents the server-side routing module for plugins, user scripts, and workbench projects located in `server/routes/`. These endpoints provide file-backed storage, CRUD operations, import/export capabilities, configuration parameter extraction, and code validation under the `data/` and `plugins/` directories.

Sources: [server/routes/plugins.js:1-207](), [server/routes/projects.js:1-212](), [server/routes/scripts.js:1-147]()

---

## Storage Layout and Base Path Resolution

All three route modules utilize a helper function `getBasePath()` to determine the root directory for file-backed operations. This supports standard execution as well as packaged environments (such as `pkg`) via the `global.DATA_BASE_PATH` override.

```
server/routes/
├── plugins.js  --> Scans "plugins/" and "data/plugins/"
├── projects.js --> Manages "data/projects/"
└── scripts.js  --> Manages "data/scripts/"
```

* `getBasePath()` evaluates `global.DATA_BASE_PATH || path.join(__dirname, '../..')` [server/routes/plugins.js:8-14](), [server/routes/projects.js:7-9](), [server/routes/scripts.js:8-10]().
* Plugin files reside either in category subfolders under `plugins/` or as metadata JSON records under `data/plugins/`.
* Projects and scripts are serialized as JSON documents stored in `data/projects/` and `data/scripts/` respectively.

Sources: [server/routes/plugins.js:8-15](), [server/routes/projects.js:7-10](), [server/routes/scripts.js:8-15]()

---

## Plugins Routes (`/api/plugins`)

The plugins router exposes endpoints to list, retrieve, and inspect built-in and user-saved transform plugins.

### Category Scanning and Config Hint Extraction
* `router.get('/')` reads the root plugins directory, treating each subdirectory as a distinct category [server/routes/plugins.js:110-134]().
* `scanPluginFolder(folderPath, category)` reads individual `.js` files, generating readable names via `fileNameToReadable()` and parsing configuration parameter hints [server/routes/plugins.js:68-107]().
* `extractConfigHints(code)` parses JSDoc-style comments matching `// CONFIG PARAMETERS:` to automatically infer parameter types (`string`, `array`, `number`, `boolean`, `object`) [server/routes/plugins.js:22-62]().
* User-saved plugins are loaded separately from `data/plugins/` JSON files and appended with the category `user-saved` [server/routes/plugins.js:136-158]().

### Single Plugin Retrieval
* `router.get('/:id')` checks if the requested ID corresponds to a folder-based plugin (using a hyphen-separated format `category-filename`) or a user-saved JSON record in `data/plugins/` [server/routes/plugins.js:171-207]().

```mermaid
graph TD
    subcode["Code Entity Space: plugins.js"]
        A["router.get('/')"] --> B["scanPluginFolder"]
        B --> C["extractConfigHints"]
        A --> D["getUserPluginsDir"]
        E["router.get('/:id')"] --> F["fs.readFile"]
    end

    Sources: [server/routes/plugins.js:22-207]()
```

Sources: [server/routes/plugins.js:22-207]()

---

## Scripts Routes (`/api/scripts`)

The scripts router manages user-created quick scripts and custom transform scripts stored in `data/scripts/`.

### CRUD and Code Validation
* `router.get('/')` lists all script JSON files present in the scripts directory [server/routes/scripts.js:18-35]().
* `router.post('/')` creates a new script entry after validating the provided JavaScript source code via `transformRunner.validateTransform(code)` [server/routes/scripts.js:54-90](). If validation fails, it returns an HTTP 400 error.
* `router.put('/:id')` updates an existing script, re-validating the code if it has been modified [server/routes/scripts.js:93-130]().
* `router.delete('/:id')` unlinks the corresponding JSON file from disk [server/routes/scripts.js:133-145]().

```mermaid
graph TD
    subcode["Code Entity Space: scripts.js"]
        S1["router.post('/')"] --> S2["ensureDir"]
        S2 --> S3["transformRunner.validateTransform"]
        S3 --> S4["fs.writeFile"]
        S5["router.put('/:id')"] --> S6["transformRunner.validateTransform"]
        S6 --> S7["fs.writeFile"]
    end

    Sources: [server/routes/scripts.js:13-122]()
```

Sources: [server/routes/scripts.js:13-145]()

---

## Projects Routes (`/api/projects`)

The projects router implements project state management, persistence, duplication, import, and export capabilities under `data/projects/`.

### Operations Summary
* **Listing (`GET /`)**: Reads all project JSON files, extracts lightweight metadata (ID, name, description, timestamps, recipe count), and sorts them by `updatedAt` in descending order [server/routes/projects.js:11-40]().
* **Retrieval (`GET /:id`)**: Loads and parses the full project JSON document [server/routes/projects.js:42-56]().
* **Creation (`POST /`)**: Generates a new UUID via `uuidv4()`, initializes default input code, output code, recipe arrays, and history logs, then persists to disk [server/routes/projects.js:58-89]().
* **Update (`PUT /:id`)**: Merges updates into existing project properties and bumps the `updatedAt` timestamp [server/routes/projects.js:92-123]().
* **Deletion (`DELETE /:id`)**: Removes the project file via `fs.unlink()` [server/routes/projects.js:126-138]().
* **Duplication (`POST /:id/duplicate`)**: Reads an existing project, assigns a new UUID, appends `(Copy)` to the name, and saves it as a new file [server/routes/projects.js:141-169]().
* **Export (`GET /:id/export`)**: Strips internal identifiers and returns a clean exportable JSON structure containing code and recipe steps [server/routes/projects.js:172-201]().
* **Import (`POST /import`)**: Accepts an external project payload, validates its format, assigns a new UUID, and stores it in the projects directory [server/routes/projects.js:203-212]().

```mermaid
graph TD
    subcode["Code Entity Space: projects.js"]
        P1["router.post('/')"] --> P2["uuidv4"]
        P2 --> P3["fs.writeFile"]
        P4["router.post('/:id/duplicate')"] --> P5["uuidv4"]
        P5 --> P6["fs.writeFile"]
        P7["router.get('/:id/export')"] --> P8["map recipe items"]
        P9["router.post('/import')"] --> P10["uuidv4"]
    end

    Sources: [server/routes/projects.js:58-212]()
```

Sources: [server/routes/projects.js:1-212]()

---

