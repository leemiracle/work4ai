<!-- source: DeepWiki mcp.deepwiki.com · repo rscloura/Doldrums · page 5 Version Support Matrix · fetched 2026-11-16 -->

# Version Support Matrix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main.py](src/main.py)

</details>



## Purpose and Scope
The Version Support Matrix page provides a high-level overview of how Doldrums handles varying Dart SDK versions across different Flutter builds. Because Dart virtual machine snapshot formats and metadata layouts evolve between SDK releases, Doldrums abstracts version-specific parsing logic into dedicated packages (`v2_10`, `v2_12`) and flags work-in-progress targets (`v2_13`). During execution, `loadLibraries` [src/main.py:33-60]() inspects the snapshot hash extracted from the binary header to dynamically import the correct parsing modules.

For detailed technical breakdowns of individual version packages and test validation, refer to the child pages:
- [v2_10 Package](#5.1)
- [v2_12 Package and Divergences](#5.2)
- [Test Binaries & Manual Verification](#5.3)

Sources: `[src/main.py:33-60]()`

### Version Dispatch Architecture

```mermaid
graph TD
    A["ELFFile"] --> B["parseELF"]
    B --> C["loadLibraries"]
    C --> D["SUPPORTED_SNAPSHOT"]
    D --> E["v2_10"]
    D --> F["v2_12"]
    D --> G["WIP_SNAPSHOT"]
```

Sources: `[src/main.py:12-55]()`

---

## v2_10 Package
The `src/v2_10` package contains the snapshot deserialization rules, class identifiers, and object resolvers tailored for Dart 2.10 snapshots. It is selected when the 32-byte snapshot hash matches `"8ee4ef7a67df9845fba331734198a953"` [src/main.py:38-39](). 

For a complete walkthrough of `src/v2_10` modules and their specific deserialization behavior, see [v2_10 Package](#5.1).

Sources: `[src/main.py:33-60]()`

---

## v2_12 Package and Divergences
The `src/v2_12` package implements parsing logic for Dart 2.12 binaries, activated upon encountering the hash `"5b97292b25f0a715613b7a28e0734f77"` [src/main.py:40-41](). This version introduces updates to the type system, function types, and object layout structures relative to the older `v2_10` implementation.

For a detailed analysis of these structural divergences and verbose logging behavior, see [v2_12 Package and Divergences](#5.2).

Sources: `[src/main.py:33-60]()`

---

## Test Binaries & Manual Verification
Doldrums maintains test coverage through sample binaries located in the test suites. These binaries include targets compiled for multiple architectures (such as `arm64v8`, `armv7`, and `x64`) alongside reference `.dol` dump outputs used to verify parsing accuracy across versions.

For instructions on executing test binaries and validating output generation, see [Test Binaries & Manual Verification](#5.3).

Sources: `[src/main.py:12-86]()`

### Dynamic Module Resolution

```mermaid
graph TD
    A["snapshotHash"] --> B["importlib.import_module"]
    B --> C["Snapshot"]
    B --> D["Resolver"]
    B --> E["ClassId"]
    C --> F["vm_isolate_snapshots"]
```

Sources: `[src/main.py:33-60]()`

---

