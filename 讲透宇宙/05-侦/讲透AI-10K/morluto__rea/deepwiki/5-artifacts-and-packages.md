<!-- source: DeepWiki mcp.deepwiki.com · repo morluto/rea · page 5 Artifacts and Packages · fetched 2026-11-19 -->

# Artifacts and Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/lib/ghidra-reference-snapshot-e2e.mjs](scripts/lib/ghidra-reference-snapshot-e2e.mjs)
- [src/artifacts/ArtifactProvider.ts](src/artifacts/ArtifactProvider.ts)
- [src/cli/artifactCommands.ts](src/cli/artifactCommands.ts)
- [src/contracts/artifactToolContracts.ts](src/contracts/artifactToolContracts.ts)
- [src/contracts/managed/managedToolContracts.ts](src/contracts/managed/managedToolContracts.ts)
- [src/contracts/native/nativeToolContracts.ts](src/contracts/native/nativeToolContracts.ts)
- [src/contracts/sessionLifecycleInputs.ts](src/contracts/sessionLifecycleInputs.ts)
- [src/contracts/sessionPathInputs.test.ts](src/contracts/sessionPathInputs.test.ts)
- [src/contracts/sessionStatusContract.ts](src/contracts/sessionStatusContract.ts)
- [src/domain/analysisView/artifactInventoryView.ts](src/domain/analysisView/artifactInventoryView.ts)
- [src/domain/analysisView/managedArtifactView.ts](src/domain/analysisView/managedArtifactView.ts)
- [src/domain/artifactInspection.ts](src/domain/artifactInspection.ts)
- [src/server/registerArtifactTools.ts](src/server/registerArtifactTools.ts)
- [src/server/registerEvidenceTools.ts](src/server/registerEvidenceTools.ts)
- [src/server/registerManagedTools.ts](src/server/registerManagedTools.ts)
- [src/server/registerNativeTools.ts](src/server/registerNativeTools.ts)
- [tests/boundary/filesystem/dosComTarget.test.ts](tests/boundary/filesystem/dosComTarget.test.ts)
- [tests/boundary/mcp/managedArtifactSummaryMcp.test.ts](tests/boundary/mcp/managedArtifactSummaryMcp.test.ts)
- [tests/boundary/providers/native/artifactProvider.archiveInventory.test.ts](tests/boundary/providers/native/artifactProvider.archiveInventory.test.ts)
- [tests/boundary/providers/native/artifactProvider.directoryInventory.test.ts](tests/boundary/providers/native/artifactProvider.directoryInventory.test.ts)
- [tests/boundary/providers/native/artifactProvider.extraction.test.ts](tests/boundary/providers/native/artifactProvider.extraction.test.ts)
- [tests/boundary/providers/native/artifactProvider.extractionFormat.test.ts](tests/boundary/providers/native/artifactProvider.extractionFormat.test.ts)
- [tests/boundary/providers/native/artifactProvider.extractionIdentity.test.ts](tests/boundary/providers/native/artifactProvider.extractionIdentity.test.ts)

</details>



REA provides a comprehensive subsystem for inspecting, inventorying, hashing, and extracting contents from complex package formats, archives, file systems, and single-executable binaries [src/artifacts/extraction/ArtifactExtraction.ts:81-85](). This architecture includes specialized readers for zip, asar, dmg, directories, and platform containers [src/artifacts/ArtifactReader.ts:43-69](), content-addressed artifact graphs [src/domain/artifactGraph.ts:156-160](), deterministically ordered inventories [src/artifacts/inventory/ArtifactGraphConstruction.ts:76-88](), robust artifact comparison engines [src/domain/artifactComparison.ts:117-120](), and secure extraction pipelines [src/artifacts/extraction/ArtifactExtraction.ts:81-85]().

This page offers a high-level architectural overview of REA's artifact handling capabilities. As a parent page, it introduces the major subsystems and links to dedicated child pages for detailed technical specifications.

Sources:
- [src/artifacts/ArtifactReader.ts:43-69]()
- [src/artifacts/extraction/ArtifactExtraction.ts:81-85]()
- [src/artifacts/inventory/ArtifactGraphConstruction.ts:76-88]()
- [src/domain/artifactComparison.ts:117-120]()
- [src/domain/artifactGraph.ts:156-160]()

---

## Artifact Readers

REA implements a collection of format-specific readers via the `ArtifactReader` abstraction layer [src/artifacts/ArtifactReader.ts:43-69](). These readers handle format-specific parsing and extraction mechanics while exposing a unified asynchronous iterator interface for traversing entries:

*   **Zip archives**: Handled by `ZipArtifactReader`.
*   **ASAR archives**: Handled by `AsarArtifactReader`, supporting direct entry streaming and header parsing [src/artifacts/inventory/scanCanonical.ts:141-142]().
*   **DMG disk images**: Handled by `NativeDmgArtifactReader` with read-only mounting capabilities [src/artifacts/inventory/scanCanonical.ts:184-187]().
*   **Directories**: Handled by `DirectoryArtifactReader` treating ordinary file system trees as canonical containers [src/artifacts/inventory/classify.ts:112-118]().
*   **Mach-O slices**: Handled by `MachOSliceArtifactReader` for universal binary slices [src/domain/binaryTarget.ts:76-82]().
*   **Specialized formats**: PyInstaller, Godot PCK, and Node.js SEA blobs [src/artifacts/inventory/classify.ts:32-33]().

These readers incorporate cancellation signals (`AbortSignal`), backpressure management, and lifecycle hooks to handle resource ownership safely through `ArtifactResourceScope` [src/artifacts/extraction/ArtifactExtraction.ts:81-85]().

Title: Artifact Readers Bridge from Concepts to Code Classes
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Zip Package Reader"] --> B["ASAR Archive Streamer"]
        B --> C["DMG Image Mount Reader"]
        C --> D["Node SEA Blob Reader"]
    end
    subgraph "Code Entity Space"
        E["ZipArtifactReader"] --> F["AsarArtifactReader"]
        F --> G["NativeDmgArtifactReader"]
        G --> H["NodeSeaArtifactReader"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```

Sources:
- [src/artifacts/ArtifactReader.ts:43-69]()
- [src/artifacts/NodeSeaArtifactReader.ts:44-46]()
- [src/artifacts/extraction/ArtifactExtraction.ts:81-85]()
- [src/artifacts/inventory/classify.ts:32-33]()
- [src/artifacts/inventory/scanCanonical.ts:141-142]()
- [src/domain/binaryTarget.ts:76-82]()

For details, see [Artifact Readers](#5.1).

---

## Artifact Inventory and Extraction

The artifact inventory subsystem orchestrates read-only inventory scanning and exclusive extraction workflows [src/artifacts/extraction/ArtifactExtraction.ts:81-85](). The inventory scan classifies roots, traverses structural boundaries, and builds a content-addressed graph composed of `ArtifactNode` and `ArtifactOccurrence` records [src/domain/artifactGraph.ts:156-190](). 

Key aspects of this subsystem include:
*   **Authorized Inventory**: Validates input boundaries and prevents path traversal [src/artifacts/inventory/scanCanonical.ts:63-68]().
*   **Deterministic Ordering**: Enforces stable sorting of entries to guarantee reproducible manifests [src/domain/artifactComparison.ts:76-92]().
*   **Extraction Pipeline**: `extractArtifact` materializes regular files into isolated temporary directories under strict integrity verification and policies defined in `ArtifactExtractionInput` [src/artifacts/extraction/ArtifactExtraction.ts:65-85]().

Title: Inventory and Extraction Architecture Bridge
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Artifact Extraction Input"] --> B["Extraction Execution"]
        B --> C["Canonical Inventory Scan"]
        C --> D["Materialized File Tree"]
    end
    subgraph "Code Entity Space"
        E["ArtifactExtractionInput"] --> F["extractArtifact"]
        F --> G["scanCanonicalArtifactInventoryInScope"]
        G --> H["materializeArtifactInventoryInScope"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```

Sources:
- [src/artifacts/extraction/ArtifactExtraction.ts:65-85]()
- [src/artifacts/inventory/scanCanonical.ts:63-68]()
- [src/domain/artifactComparison.ts:76-92]()
- [src/domain/artifactGraph.ts:156-190]()

For details, see [Artifact Inventory and Extraction](#5.2).

---

## Binary Target Resolution

When artifacts contain executable binaries, REA performs target resolution to identify entry points, parse format headers, and compute digests. This involves:

*   **Target Parsing**: Identifying executable targets via `parseBinaryTarget` across container boundaries [src/application/BinaryTargetResolver.ts:169-174]().
*   **App Bundle Resolution**: Locating application bundles (such as macOS `.app` directories or iOS `.ipa` containers) and resolving layout metadata [src/application/AppBundleExecutable.ts:105-140]().
*   **Slice Selection**: Extracting specific architecture slices from universal (FAT) Mach-O files [src/domain/binaryTarget.ts:76-82]().
*   **Header Parsing**: Inspecting ELF, PE, and Mach-O headers for load commands, symbols, and dependencies [src/domain/binaryTarget.ts:116-141]().
*   **Digest Calculation**: Applying SHA-256 hashing to reliably fingerprint target components.

Sources:
- [src/application/AppBundleExecutable.ts:105-140]()
- [src/application/BinaryTargetResolver.ts:169-174]()
- [src/domain/binaryTarget.ts:76-141]()

For details, see [Binary Target Resolution](#5.3).

---

