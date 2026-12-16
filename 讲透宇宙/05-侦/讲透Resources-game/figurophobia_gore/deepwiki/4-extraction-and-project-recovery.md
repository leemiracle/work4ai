<!-- source: DeepWiki mcp.deepwiki.com · repo figurophobia/gore · page 4 Extraction and Project Recovery · fetched 2026-11-16 -->

# Extraction and Project Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/extract.rs](src/extract.rs)
- [src/gdre.rs](src/gdre.rs)

</details>



The fourth phase of the Godot RE workflow focuses on transforming raw, parsed PCK container payloads into usable filesystem structures and complete, openable Godot projects. Once a game binary or encrypted package has been located and decrypted, `gore` provides the mechanics to pull raw assets out safely, invoke reference tools like GDRE Tools (`gdsdecomp`) for script decompilation and project recovery, and provision the necessary Godot editors and GDExtension plugins.

For a comprehensive breakdown of the child components, refer to the following pages:
- [File Extraction Pipeline](#4.1)
- [GDRE Tools Integration](#4.2)
- [Plugins and Editor Provisioning](#4.3)

---

## 4.1 File Extraction Pipeline

The file extraction pipeline is responsible for mapping internal virtual paths (`res://` and `user://`) to secure relative file system paths, handling optional file-level decryption (`FileAccessEncrypted`), and writing assets to disk in parallel using thread pools [src/extract.rs:1-173]().

Path sanitization ensures that malicious or malformed asset paths cannot escape the target output directory via path traversal patterns like `../` [src/extract.rs:23-60](). Concurrently, individual file payloads are decoded, verified against embedded MD5 checksums where applicable, and flushed to disk concurrently with Rayon [src/extract.rs:113-173]().

For deep technical details, implementation mechanics, and error statistics handling, see [File Extraction Pipeline](#4.1).

Sources: `src/extract.rs:1-173`

---

## 4.2 GDRE Tools Integration

While basic asset extraction recovers raw textures, audio, and scenes, full project recovery—particularly the decompilation of compiled `.gdc`/`.gde` bytecode scripts back into readable GDScript—requires integration with GDRE Tools (`gdsdecomp`) [src/gdre.rs:1-112]().

`gore` locates the `gdre_tools` binary across standard installation directories, environment variables, and the system `PATH`, executing it with customized arguments [src/gdre.rs:15-72](). To handle concurrent terminal streams and prevent progress bar flickering caused by multiple background tasks (`gdsdecomp` running parallel export and cache generation routines), an asynchronous output pumping mechanism and custom terminal `Renderer` normalize the child process's stderr and stdout [src/gdre.rs:74-147]().

For full information on discovery heuristics, stream pumps, and progress rendering, see [GDRE Tools Integration](#4.2).

Sources: `src/gdre.rs:1-112`

---

## 4.3 Plugins and Editor Provisioning

Restoring a functional Godot project often requires more than just assets and scripts. Games frequently rely on native GDExtension plugins (such as FMOD, Spine, or Sentry) to provide audio, animation, or telemetry subsystems. Furthermore, opening or rebuilding the project demands compatible Godot editor binaries and export templates.

The provisioning layer handles the discovery, remote fetching via HTTP with caching layers, and placement of required GDExtension binaries and editor versions to match the target game's engine release version.

For details on extension restoration algorithms and editor downloading, see [Plugins and Editor Provisioning](#4.3).

---

## Architecture Overview

The following diagram bridges the natural language concepts of the recovery pipeline to their corresponding code entities within the codebase.

Diagram: Recovery Subsystems to Code Entities
```mermaid
graph TD
    subsystem1["File Extraction Pipeline"] --> code1["src/extract.rs"]
    code1 --> fn1["extract()"]
    code1 --> fn2["safe_relative_path()"]
    code1 --> fn3["decode_entry()"]

    subsystem2["GDRE Tools Integration"] --> code2["src/gdre.rs"]
    code2 --> fn4["locate()"]
    code2 --> fn5["run()"]
    code2 --> fn6["Renderer"]

    subsystem3["Plugins & Editor Provisioning"] --> code3["src/main.rs"]
    
    classDef default stroke:#000,fill:none;
```

Sources: `src/extract.rs:1-173`, `src/gdre.rs:1-112`

---

