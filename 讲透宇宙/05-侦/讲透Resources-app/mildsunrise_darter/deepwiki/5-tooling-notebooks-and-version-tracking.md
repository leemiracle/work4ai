<!-- source: DeepWiki mcp.deepwiki.com · repo mildsunrise/darter · page 5 Tooling, Notebooks and Version Tracking · fetched 2026-11-16 -->

# Tooling, Notebooks and Version Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/generate_metadata.py](utils/generate_metadata.py)

</details>



This page provides a high-level overview of the auxiliary utilities, interactive documentation, Jupyter notebooks, and version tracking mechanisms associated with the `darter` parser. These tools facilitate snapshot exploration, reverse-engineering workflow integration (such as radare2 metadata generation), and Dart/Flutter version compatibility tracking.

For technical deep dives into specific tooling subsets, refer to the child pages:
- [Notebooks](#5.1)
- [Utility Scripts](#5.2)
- [Snapshot Versions and Compatibility](#5.3)

---

## 5.1 Notebooks

The repository includes interactive Jupyter notebooks that serve as both executable documentation and hands-on environments for analyzing Dart VM snapshots. These notebooks guide users through loading ELF or AOT binaries, querying heap objects, and traversing the reference graph.

For details on interactive exploration workflows, see [Notebooks](#5.1).

Sources: `utils/generate_metadata.py:1-42`

---

## 5.2 Utility Scripts

`darter` provides external helper scripts located in the `utils/` directory to bridge parser outputs with external reverse-engineering tools like radare2, manage module imports, and handle assets. For instance, `utils/generate_metadata.py` loads an ELF snapshot via `parse_elf_snapshot`, resolves native assembly references using `populate_native_references`, and emits a radare2-compatible metadata script (`.meta.r2`) containing function bounds and instruction comments [utils/generate_metadata.py:1-41]().

```mermaid
---
title: "Metadata Generation Pipeline"
---
graph TD
    A["snapshot_file"] --> B["parse_elf_snapshot"]
    B --> C["s [Snapshot]"]
    C --> D["populate_native_references"]
    D --> E["produce_metadata"]
    E --> F["metadata_out [.meta.r2]"]
```
*Sources: `utils/generate_metadata.py:1-42`*

For details on script options and auxiliary asset helpers, see [Utility Scripts](#5.2).

Sources: `utils/generate_metadata.py:1-42`

---

## 5.3 Snapshot Versions and Compatibility

Because Dart VM internal structures, class IDs, and heap layouts change across Flutter and Dart SDK releases, `darter` maintains explicit version mappings and detection scripts. These components map specific binary signatures and build hashes to internal parsing configurations.

```mermaid
---
title: "Version Tracking and Compatibility Architecture"
---
graph TD
    A["ReleaseBinary"] --> B["list_versions.ipynb"]
    B --> C["SNAPSHOT_HASH"]
    C --> D["versions.md"]
    D --> E["darter.file.parse_elf_snapshot"]
```
*Sources: `utils/generate_metadata.py:1-42`*

For details on the version mapping specification and version derivation pipelines, see [Snapshot Versions and Compatibility](#5.3).

Sources: `utils/generate_metadata.py:1-42`

---

