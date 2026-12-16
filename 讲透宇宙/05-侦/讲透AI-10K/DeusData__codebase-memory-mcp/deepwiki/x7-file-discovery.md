<!-- source: DeepWiki mcp.deepwiki.com · repo DeusData/codebase-memory-mcp · extra page File Discovery · fetched 2026-11-19 -->

# File Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/discover/discover.c](src/discover/discover.c)
- [src/discover/discover.h](src/discover/discover.h)
- [src/discover/gitignore.c](src/discover/gitignore.c)
- [src/discover/language.c](src/discover/language.c)
- [src/discover/userconfig.c](src/discover/userconfig.c)
- [src/discover/userconfig.h](src/discover/userconfig.h)
- [tests/test_discover.c](tests/test_discover.c)
- [tests/test_gitignore.c](tests/test_gitignore.c)
- [tests/test_language.c](tests/test_language.c)
- [tests/test_userconfig.c](tests/test_userconfig.c)

</details>





This page covers the `discover` package's implementation, focusing on how it recursively enumerates all relevant source files in a repository. It details the built-in and user-configurable skipping logic, distinguishes between `cbm_index_mode_t` options, handles gitignore parsing, and classifies files for indexing. This file list is the essential input for the indexing pipeline.

---

## Purpose and Position in the Pipeline

File discovery is the initial step in the indexing pipeline. Its sole responsibility is to traverse the repository directory tree to produce a precise list of source files (`cbm_file_info_t`) to be indexed. This step operates purely on the filesystem without any database interaction.

The discovery process is invoked via `cbm_discover` [src/discover/discover.h:135-136]() or `cbm_discover_ex` [src/discover/discover.h:156-158](), which applies a hierarchy of filters: hardcoded skip lists, gitignore patterns, and language-based inclusion.

Sources: [src/discover/discover.h:1-11](), [src/discover/discover.c:1-10]()

---

## Core Data Type: `cbm_file_info_t`

The central data structure representing each discovered file is defined in the discovery layer:

```c
typedef struct {
    char *path;           /* absolute path (heap-allocated) */
    char *rel_path;       /* relative to repo root (heap-allocated) */
    CBMLanguage language; /* detected language */
    int64_t size;         /* file size in bytes */
} cbm_file_info_t;
```

- **`path`**: The canonical absolute filesystem path.
- **`rel_path`**: Used for consistent referencing within the project context.
- **`language`**: Assigned based on file extension, special filenames, and user overrides via `userconfig.c`.
- **`size`**: Captured during discovery to allow filtering by maximum file size [src/discover/discover.h:122-146]().

Sources: [src/discover/discover.h:112-146]()

---

## Entry Point: `cbm_discover`

The `cbm_discover` function orchestrates the recursive walk.

### Discovery Workflow
1.  **Initialization**: Resolves the repository path and initializes `cbm_discover_opts_t`.
2.  **Recursive Walk**: Performs a traversal of the directory tree.
3.  **Directory Filtering**: Calls `cbm_should_skip_dir` [src/discover/discover.h:124-126]() for every directory. This checks a hardcoded list of 60+ directories to skip, such as `.git`, `node_modules`, and many language/tool-specific cache or build directories [src/discover/discover.c:31-62]().
4.  **Gitignore Matching**: If a `.gitignore` or `.cbmignore` is present, it uses `cbm_gitignore_match_result` [src/discover/discover.c:29]() to filter paths based on the combined ignore patterns.
5.  **File Filtering**:
    -   Applies `cbm_has_ignored_suffix` [src/discover/discover.h:128-130]() to exclude files by suffix (e.g., `.pyc`, `.png`, `.wasm`) [src/discover/discover.c:64-78]().
    -   Applies `cbm_should_skip_filename` [src/discover/discover.h:131-133]() in `CBM_MODE_FAST` to skip common documentation or lock files like LICENSE, `go.sum` [src/discover/discover.c:80-89]().
    -   Filters JSON files against a curated list of ignored JSON config files (e.g., `package-lock.json`, `tsconfig.json`) [src/discover/discover.c:98-110]().
6.  **Language Detection**: Maps the file to a `CBMLanguage` enum using `cbm_language_for_filename` [src/discover/discover.h:24-29]() and falls back to `cbm_language_for_extension` [src/discover/discover.h:30-33]().
7.  **Result Collection**: Files passing all filters are appended to the output list with their determined language and size metadata.

Sources: [src/discover/discover.c:1-110](), [src/discover/discover.h:110-146]()

### Discovery Control Flow

```mermaid
graph TD
    A["cbm_discover(repo_path, opts)"] --> B["Initialize Walk"]
    B --> C["Recursive Walk"]
    C --> D{"Is Directory?"}
    D -- "Yes" --> E["cbm_should_skip_dir(dirname, mode)"]
    E -- "Skip" --> C
    E -- "Keep" --> GI_DIR{"Gitignore Match Directory?"}
    GI_DIR -- "Yes" --> C
    GI_DIR -- "No" --> C
    D -- "No" --> F["cbm_has_ignored_suffix(filename, mode)"]
    F -- "Yes" --> C
    F -- "No" --> GI_FILE{"Gitignore Match File?"}
    GI_FILE -- "Yes" --> C
    GI_FILE -- "No" --> G["IndexMode Filtering on Filename"]
    G -- "Fast/Moderate" --> H["cbm_should_skip_filename(filename, mode)"]
    H -- "Yes" --> C
    H -- "No" --> I["cbm_language_for_filename(filename)"]
    I --> J{"Language Found?"}
    J -- "No" --> K["cbm_language_for_extension(ext)"]
    K -- "Known" --> L["Append to cbm_file_info_t array"]
    K -- "Unknown" --> C
    L --> C
```

Sources: [src/discover/discover.c:31-110](), [src/discover/discover.h:124-146]()

---

## Hardcoded Directory and File Filters

### Directory Skips

The discovery layer uses built-in static lists for directories and file suffixes that are universally or conditionally skipped:

| Category             | Examples                                                             | Applies in Mode       |
|----------------------|----------------------------------------------------------------------|----------------------|
| **Always Skip**       | `.git`, `.hg`, `.svn`, `.worktrees`, `.idea`, `.vscode`, `node_modules`, `.cache`, `.venv`, `dist`, `target`, `.terraform`, `.codebase-memory`, `vendor`, `bazel-bin`, `.cargo`, `.netlify` | All (Full/Mod/Fast)  |
| **Fast Skip**         | `docs`, `examples`, `__tests__`, `fixtures`, `testdata`, `generated`, `assets`, `third_party`, `scripts`, `bin`, `build`, `out` | Only in `CBM_MODE_FAST` and `CBM_MODE_MODERATE` |

This layered skip approach helps optimize discovery time by ignoring common generated or irrelevant folders aggressively in faster index modes [src/discover/discover.c:31-62]().

### File Suffix Filters

- **Always ignored suffixes** include compiled artifacts and binaries (`.pyc`, `.o`, `.so`, `.dll`, `.class`), common image formats (`.png`, `.jpg`, `.webp`), and other non-source data files (`.wasm`, `.sqlite`, `.db`) to avoid indexing irrelevant content [src/discover/discover.c:66-70]().

- **Fast-mode additional ignores** cover large archives and media files (`.zip`, `.tar`, `.mp3`, `.mp4`, `.pdf`) and some security/material certificates and logs [src/discover/discover.c:71-79]().

- **Fast-mode additional filename skips** target typical documentation and frequently ignored files like `LICENSE`, `CHANGELOG.md`, `go.sum` [src/discover/discover.c:82-89]().

Sources: [src/discover/discover.c:31-89](), [tests/test_discover.c:52-245]()

---

## Gitignore-Style Pattern Support

Gitignore parsing and matching is implemented in `gitignore.c`:

- **Core Pattern Features**:
  - `*` matches any sequence except `/`
  - `**` matches recursively any path components
  - `?` matches any single character except `/`
  - Character classes `[abc]`, `[a-z]`
  - `!` to negate patterns
  - Trailing `/` anchors matches to directories only
  - Patterns containing `/` are rooted to the repository root [src/discover/gitignore.c:5-13]().

- **Matching Algorithm**:
  - Uses recursive backtracking with a capped step budget (`GI_MATCH_MAX_STEPS=20000`) to prevent pathological patterns from stalling discovery
  - Supports anchored, negated, and directory-only matching semantics closely following `.gitignore` behavior [src/discover/gitignore.c:36-250]().

- **Merging**:
  - Supports merging global exclude patterns and per-project `.gitignore` or `.cbmignore` patterns, enabling customization without false negatives [src/discover/discover.h:98-106]().

Sources: [src/discover/gitignore.c:1-252](), [tests/test_gitignore.c:13-185]()

---

## Index Modes and Their Impact on Discovery

File discovery filtering is further controlled by the `cbm_index_mode_t` enum, which adjusts the aggressiveness of skipping:

| Mode                | Value | Filtering Behavior                                            | Purpose                          |
|---------------------|-------|--------------------------------------------------------------|---------------------------------|
| `CBM_MODE_FULL`      | 0     | Minimal filtering — skips only "always skip" files/dirs     | Maximum indexing coverage       |
| `CBM_MODE_MODERATE`  | 1     | Applies some fast-mode filtering but runs semantic passes   | Moderate performance            |
| `CBM_MODE_FAST`      | 2     | Aggressive skipping including docs, tests, samples, lock files | Fast indexing, reduced coverage |

The values of this enum are carefully matched to other pipeline modules to avoid filtering mismatches [src/discover/discover.h:115-121](), [src/discover/discover.c:54-61]().

Sources: [src/discover/discover.h:115-121](), [src/discover/discover.c:54-62]()

---

## Language Detection and Per-Project User Configuration

Discovery assigns a language to each file to enable per-language parsers and analyses.

### Detection Strategy

1. **User Overrides**:  
   Consults global or project-specific user configuration defined in JSON (`extra_extensions`) to map custom or uncommon file extensions to a language. This uses a process-global pointer `g_userconfig` set by `cbm_set_user_lang_config`. Project configs override global configs, allowing fine-tuned mappings per repository [src/discover/userconfig.c:1-60]().

2. **Filename Matching**:  
   Matches special filenames (e.g., `Makefile`, `Dockerfile`) recognized as particular languages regardless of extensions [src/discover/language.c:251-280]().

3. **Extension Matching**:  
   Maps all known extensions (150+) using a sorted static table (`EXT_TABLE`) from `language.c` [src/discover/language.c:31-290]().

4. **Disambiguation**:  
   For ambiguous extensions or filenames such as `.m` files, which could be Objective-C, Magma, or MATLAB, a content-based heuristic reads the first 4KB to decide [src/discover/discover.h:38-42](). Similar disambiguations exist for `.cls`, `.frm`, `.inc` files.

### User Configuration File Locations

- **Global config**:  
  `${XDG_CONFIG_HOME}/codebase-memory-mcp/config.json` or fallback to `~/.config/codebase-memory-mcp/config.json` [src/discover/userconfig.c:5-6]()

- **Project config**:  
  `{repo_root}/.codebase-memory.json` — overrides global entries on key collisions [src/discover/userconfig.c:7-9]()

**JSON format example**:

```json
{
  "extra_extensions": {
    ".blade.php": "php",
    ".mjs": "javascript"
  }
}
```

Unknown or invalid language strings emit warnings but do not block discovery.

Sources: [src/discover/language.c:10-290](), [src/discover/userconfig.c:1-120](), [tests/test_userconfig.c:30-140]()

---

## Language Space Mapping Diagrams

### File Extension to Language Enum Mapping

```mermaid
graph LR
    subgraph "Natural Language Space (Filesystem)"
        EXT_GO[".go"]
        EXT_PY[".py"]
        EXT_M[".m"]
        EXT_BLADE[".blade.php"]
    end

    subgraph "Code Space (CBMLanguage enum)"
        LANG_GO["CBM_LANG_GO"]
        LANG_PYTHON["CBM_LANG_PYTHON"]
        LANG_MATLAB["CBM_LANG_MATLAB"]
        LANG_OBJC["CBM_LANG_OBJC"]
        LANG_PHP["CBM_LANG_PHP"]
    end

    EXT_GO --> LANG_GO
    EXT_PY --> LANG_PYTHON
    EXT_M -- "cbm_disambiguate_m()" --> LANG_MATLAB
    EXT_M -- "cbm_disambiguate_m()" --> LANG_OBJC
    EXT_BLADE -- "cbm_userconfig_lookup()" --> LANG_PHP
```

Sources: [src/discover/language.c:22-301](), [src/discover/userconfig.c:130-170](), [src/discover/discover.h:38-51]()

---

### User Configuration Resolution Flow

```mermaid
graph TD
    subgraph "Natural Language Space (JSON Config)"
        GLOBAL_CFG["Global config.json"]
        PROJECT_CFG["Project .codebase-memory.json"]
    end

    subgraph "Code Space (cbm_userconfig_t)"
        CFG_LOAD["cbm_userconfig_load()"]
        CFG_STORE["g_userconfig (static pointer)"]
        CFG_LOOKUP["cbm_userconfig_lookup()"]
    end

    GLOBAL_CFG --> CFG_LOAD
    PROJECT_CFG --> CFG_LOAD
    CFG_LOAD -- "Project overrides Global" --> CFG_STORE
    CFG_STORE --> CFG_LOOKUP
    CFG_LOOKUP --> LANG_ENUM["CBMLanguage Enum"]
```

Sources: [src/discover/userconfig.c:20-210](), [tests/test_userconfig.c:30-140]()

---

## Symlink Handling and File Classification

While this page primarily focuses on filtering and classification, it is important to note:

- Files are resolved to their canonical absolute paths during discovery.
- Symlink handling is done to correctly interpret filesystem structure, avoiding redundant or misleading paths.
- File classification into language enums hinges on extension + overrides + content heuristics.

Details can be further examined in the discover source and underlying platform filesystem abstractions [src/discover/discover.c:11-140]().

---

## Summary

The File Discovery subsystem in `discover` comprises a recursive directory walk layered with:

- Hardcoded skip lists for directories and suffixes
- `.gitignore` and `.cbmignore` style pattern parsing and matching
- Filtering rules that vary by `cbm_index_mode_t` to trade-off completeness and speed
- Robust language detection combining filename, extension, disambiguation heuristics, and user config overrides

This precise file listing is the foundation for all subsequent indexing pipeline phases.

---

## References and Sources

-   `discover.c` — Recursive walk and built-in filtering lists [src/discover/discover.c:1-157]()
-   `language.c` — Extension and special filename language detection [src/discover/language.c:1-301]()
-   `gitignore.c` — Gitignore pattern parsing and matching [src/discover/gitignore.c:1-252]()
-   `userconfig.c` — User config parsing and override logic [src/discover/userconfig.c:1-207]()
-   `discover.h` — Discover package API and constants [src/discover/discover.h:1-146]()
-   `test_discover.c` — Tests for skip logic and file filtering [tests/test_discover.c:51-245]()
-   `test_gitignore.c` — Tests for gitignore matching [tests/test_gitignore.c:13-185]()
-   `test_language.c` — Tests for language detection correctness [tests/test_language.c:11-229]()
-   `test_userconfig.c` — Tests for user config loading and precedence [tests/test_userconfig.c:20-203]()

---

