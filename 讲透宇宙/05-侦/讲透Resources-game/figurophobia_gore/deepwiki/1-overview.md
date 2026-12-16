<!-- source: DeepWiki mcp.deepwiki.com · repo figurophobia/gore · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/lib.rs](src/lib.rs)

</details>



`gore` is a Godot Reverse Engineering toolkit designed to turn any Godot game into an openable Godot project [README.md:5]. It handles locating packed assets within standalone `.pck` files or self-contained executables, automatically recovering encryption keys, extracting contents, running project recovery via GDRE Tools, and restoring native plugins and editor environments [README.md:11-15].

For instructions on installation and building from source, see [Getting Started](#1.1). For comprehensive command details and option flags, see [CLI Reference](#1.2). For version changes and branding assets, see [Release History and Branding](#1.3).

---

## 1. High-Level Architecture and Module Map

The library components of `gore` are organized into discrete modules exposed by `src/lib.rs`. These modules handle binary format parsing, container inspection, cryptography, parallel key searching, asset extraction, GDRE Tools integration, plugin restoration, and Godot editor management [src/lib.rs:6-14].

### Module Architecture

```mermaid
graph TD
    subgraph CoreLibrary["src/lib.rs"]
        Binfmt["binfmt.rs"]
        Pck["pck.rs"]
        Crypto["crypto.rs"]
        Keyfind["keyfind.rs"]
        Extract["extract.rs"]
        Gdre["gdre.rs"]
        Plugins["plugins.rs"]
        Godot["godot.rs"]
        Download["download.rs"]
    end
    Binfmt --> Pck
    Pck --> Crypto
    Crypto --> Keyfind
    Pck --> Extract
    Extract --> Gdre
    Gdre --> Plugins
    Gdre --> Godot
    Download --> Gdre
```
Sources: `src/lib.rs:1-15`

---

## 2. The Godot Reverse Engineering Pipeline

The standard workflow transforms an opaque game distribution into a functional development environment through a multi-stage pipeline.

### Pipeline Flow

```mermaid
graph LR
    Game["Game Binary or PCK"] --> Locator["binfmt::locate()"]
    Locator --> Parser["pck::parse_header()"]
    Parser --> Encrypted{"Encrypted?"}
    Encrypted -- "Yes" --> KeyFinder["keyfind::search_key()"]
    Encrypted -- "No" --> Extractor["extract::extract_pack()"]
    KeyFinder --> Extractor
    Extractor --> GDRE["gdre::run_gdre()"]
    GDRE --> Plugins["plugins::restore_plugins()"]
    Plugins --> Editor["godot::open_editor()"]
```
Sources: `README.md:11-17`, `CHANGELOG.md:13-24`, `src/lib.rs:6-14`

1. **Binary Location (`binfmt.rs`)**: Locates the pack inside standalone `.pck` files or appended self-contained PE/ELF executables [README.md:11-12, CHANGELOG.md:38-40].
2. **Container Parsing (`pck.rs`)**: Reads headers, validates file tables, and handles Godot pack versions `v0` through `v4` [README.md:30-47, CHANGELOG.md:110-116].
3. **Key Recovery (`crypto.rs`, `keyfind.rs`)**: Acts as an oracle using the file table MD5 checksum to automatically brute-force AES-256-CFB encryption keys across multi-core chunks [README.md:12, CHANGELOG.md:41-55, 145-146].
4. **Extraction (`extract.rs`)**: Decrypts and extracts file entries to disk while verifying checksums [README.md:13, 49-54].
5. **Project Recovery (`gdre.rs`)**: Executes GDRE Tools in headless mode to decompile scripts and convert imported resources [README.md:13-14, 57-67].
6. **Plugin & Editor Provisioning (`plugins.rs`, `godot.rs`, `download.rs`)**: Restores native GDExtension libraries (FMOD, Spine, Sentry) and provisions the required Godot editor/mono build [README.md:159-164, CHANGELOG.md:13-24].

---

## 3. Child Pages Navigation

- **[Getting Started](#1.1)** — Covers installation from pre-built binaries, building from source via Cargo, profile configurations, and initial setup of GDRE Tools.
- **[CLI Reference](#1.2)** — Details all CLI subcommands (`info`, `key`, `extract`, `recover`, `plugins`, `editor`, `setup`), flags, and argument handlers defined in `src/main.rs`.
- **[Release History and Branding](#1.3)** — Summarizes changelog highlights, semantic versioning rules, licensing terms, and logo assets.

---

