<!-- source: DeepWiki mcp.deepwiki.com · repo openxla/stablehlo · page 3 Versioning and Compatibility · fetched 2026-11-17 -->

# Versioning and Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/bytecode.md](docs/bytecode.md)
- [docs/compatibility.md](docs/compatibility.md)
- [docs/governance.md](docs/governance.md)
- [docs/reference.md](docs/reference.md)
- [docs/reference_checklist.md](docs/reference_checklist.md)
- [docs/roadmap.md](docs/roadmap.md)
- [docs/spec_checklist.md](docs/spec_checklist.md)
- [docs/type_inference.md](docs/type_inference.md)
- [docs/vhlo.md](docs/vhlo.md)
- [docs/vhlo_checklist.md](docs/vhlo_checklist.md)
- [rfcs/20220912-compatibility.md](rfcs/20220912-compatibility.md)
- [rfcs/images/20220912-compatibility/version_dialect.png](rfcs/images/20220912-compatibility/version_dialect.png)
- [stablehlo/dialect/StablehloEnums.td](stablehlo/dialect/StablehloEnums.td)
- [stablehlo/dialect/Version.cpp](stablehlo/dialect/Version.cpp)
- [stablehlo/dialect/Version.h](stablehlo/dialect/Version.h)
- [stablehlo/dialect/VhloAttrs.td](stablehlo/dialect/VhloAttrs.td)
- [stablehlo/dialect/VhloBytecode.cpp](stablehlo/dialect/VhloBytecode.cpp)
- [stablehlo/dialect/VhloDialect.td](stablehlo/dialect/VhloDialect.td)
- [stablehlo/dialect/VhloEnums.td](stablehlo/dialect/VhloEnums.td)
- [stablehlo/dialect/VhloOps.cpp](stablehlo/dialect/VhloOps.cpp)
- [stablehlo/dialect/VhloOps.td](stablehlo/dialect/VhloOps.td)
- [stablehlo/dialect/VhloTypes.cpp](stablehlo/dialect/VhloTypes.cpp)
- [stablehlo/dialect/VhloTypes.td](stablehlo/dialect/VhloTypes.td)
- [stablehlo/tests/transforms/stablehlo_compatibility_expander_locations.mlir](stablehlo/tests/transforms/stablehlo_compatibility_expander_locations.mlir)
- [stablehlo/tests/vhlo/stablehlo_legalize_to_vhlo.mlir](stablehlo/tests/vhlo/stablehlo_legalize_to_vhlo.mlir)
- [stablehlo/transforms/MapStablehloToVhlo.h](stablehlo/transforms/MapStablehloToVhlo.h)
- [stablehlo/transforms/StablehloCompatibilityExpander.cpp](stablehlo/transforms/StablehloCompatibilityExpander.cpp)
- [stablehlo/transforms/StablehloLegalizeToVhlo.cpp](stablehlo/transforms/StablehloLegalizeToVhlo.cpp)
- [stablehlo/transforms/VhloLegalizeToStablehlo.cpp](stablehlo/transforms/VhloLegalizeToStablehlo.cpp)
- [stablehlo/transforms/VhloToVersion.cpp](stablehlo/transforms/VhloToVersion.cpp)

</details>



This page explains StableHLO's versioning strategy and compatibility mechanisms. It covers how StableHLO manages versions, maintains backward and forward compatibility, and provides portable artifacts through the VHLO dialect.

## Version Management

StableHLO uses semantic versioning (`major.minor.patch`) to track changes to the dialect. The version system is designed to support compatibility across different releases.

```mermaid
graph TD
    subgraph "Version System"
        currentVersion["Current Version<br>Version::getCurrentVersion()"]
        minimumVersion["Minimum Version<br>Version::getMinimumVersion()"]
        semanticStructure["Semantic Version<br>major.minor.patch"]
        compatReq["Compatibility Requirements<br>NONE, WEEK_4, WEEK_12, MAX"]
        bytecodeVersion["Bytecode Format Version<br>getBytecodeVersion()"]
    end

    semanticStructure --> currentVersion
    semanticStructure --> minimumVersion
    compatReq --> targetVersion["Target Version<br>fromCompatibilityRequirement()"]
    currentVersion & minimumVersion & targetVersion --> bytecodeVersion
```

Sources: [stablehlo/dialect/Version.h:34-101](), [stablehlo/dialect/Version.cpp:58-93]()

Key concepts of StableHLO versioning:

- **Current Version**: The latest released version, defined in `Version::getCurrentVersion()`
- **Minimum Version**: The oldest supported version, defined in `Version::getMinimumVersion()`
- **Version Bumping**:
  - Minor version is bumped for changes to the StableHLO opset or serialization format
  - Patch version is bumped when StableHLO is integrated downstream
- **Compatibility Requirements**: An enum providing preset target versions based on time-based windows

```cpp
enum class CompatibilityRequirement {
  NONE = 0,     // No compat requirement, use latest version
  WEEK_4 = 1,   // 1 month requirement
  WEEK_12 = 2,  // 3 month requirement
  MAX = 3,      // Maximum compat, use minimum supported version
};
```

Sources: [stablehlo/dialect/Version.h:58-63](), [stablehlo/dialect/Version.cpp:75-93](), [docs/compatibility.md:8-13]()

## Compatibility Guarantees

StableHLO provides strong compatibility guarantees for portable artifacts:

```mermaid
graph LR
    subgraph "Compatibility Windows"
        backward["Backward Compatibility<br>5 years"]
        forward["Forward Compatibility<br>2 years<br>(for existing features)"]
    end

    producer["Producer<br>(Old libStableHLO)"] -- "serialize()" --> artifact["Portable Artifact"]
    artifact -- "deserialize()" --> consumer["Consumer<br>(New libStableHLO)"]

    artifact -.- backward
    artifact -.- forward
```

Sources: [docs/compatibility.md:19-38](), [rfcs/20220912-compatibility.md:22-31]()

- **Backward Compatibility (5 years)**: Portable artifacts created by an old version of libStableHLO maintain the same semantics when deserialized by a new version, if these versions are less than 5 years apart.

- **Forward Compatibility (2 years)**: Portable artifacts created by a new version of libStableHLO maintain the same semantics when deserialized by an old version, if these versions are less than 2 years apart and the program doesn't use features introduced after the old version.

Sources: [docs/compatibility.md:19-38]()

## VHLO: The Versioned Dialect

VHLO (Versioned StableHLO) is a versioned copy of the StableHLO dialect that enables compatibility across different versions. VHLO is an add-only dialect where old versions of operations are preserved, and new versions are added when needed.

```mermaid
graph TD
    subgraph "VHLO Structure"
        direction LR
        vhloDialect["VHLO Dialect"]
        vhloOps["VHLO Operations<br>MyOpV1, MyOpV2, etc."]
        vhloTypes["VHLO Types<br>IntegerSI64V1, FloatF32V1, etc."]
        vhloAttrs["VHLO Attributes<br>ArrayV1Attr, StringV1Attr, etc."]
        vhloInterfaces["Versioned Interfaces<br>VersionedOpInterface<br>VersionedTypeInterface<br>VersionedAttrInterface"]
    end

    vhloDialect --> vhloOps & vhloTypes & vhloAttrs
    vhloInterfaces --> vhloOps & vhloTypes & vhloAttrs
```

Sources: [stablehlo/dialect/VhloDialect.td:16-59](), [stablehlo/dialect/VhloOps.td:26-48](), [stablehlo/dialect/VhloTypes.td:24-34](), [docs/vhlo.md:6-63]()

Each VHLO operation, type, and attribute is explicitly versioned with a min/max version range:

```tablegen
def VHLO_MyOpV1 : VHLO_Op<"my_op_v1", "0.9.0", "1.2.0"> {
  // Implementation for versions 0.9.0 through 1.2.0
}

def VHLO_MyOpV2 : VHLO_Op<"my_op_v2", "1.3.0", "current"> {
  // Implementation for versions 1.3.0 through current
}
```

Sources: [stablehlo/dialect/VhloOps.td:49-64](), [docs/vhlo.md:15-37]()

### Version Log

The version log captures major changes to the VHLO dialect over time:

```
0.9.0:  Initial stability guarantees
1.0.0:  Increased compatibility guarantees to 5y backward, 2y forward
1.6.0:  Add DotAlgorithm specification to dot_general
1.9.0:  Add ResultAccuracy attribute to exp op
1.10.0: Add ResultAccuracy attribute to various ops
```

Sources: [stablehlo/dialect/VhloDialect.td:24-52]()

## Conversion Mechanisms

StableHLO maintains compatibility by converting between StableHLO and versioned VHLO dialects:

```mermaid
graph TD
    subgraph "Conversion Mechanism"
        stablehlo["StableHLO<br>(Current Version)"]
        vhlo["VHLO<br>(Versioned)"]
        vhloOld["VHLO<br>(Target Version)"]
    end

    stablehlo <--> |"StablehloLegalizeToVhlo"| vhlo
    vhlo <--> |"VhloLegalizeToStablehlo"| stablehlo
    vhlo <--> |"VhloToVersion"| vhloOld
```

Sources: [stablehlo/transforms/StablehloLegalizeToVhlo.cpp:15-47](), [stablehlo/transforms/VhloLegalizeToStablehlo.cpp:15-48](), [stablehlo/transforms/VhloToVersion.cpp:15-54]()

### Forward Compatibility (Downgrade)

To achieve forward compatibility, StableHLO:
1. Converts StableHLO to VHLO (latest version)
2. Downgrades VHLO to a target version
3. Serializes the downgraded VHLO

```mermaid
graph LR
    subgraph "Forward Compatibility Flow"
        direction LR
        stablehlo["StableHLO<br>(Current)"]
        vhlo["VHLO<br>(Current)"]
        vhloOld["VHLO<br>(Target Version)"]
        artifact["Portable Artifact<br>(Target Version)"]
    end

    stablehlo -- "legalize to VHLO" --> vhlo
    vhlo -- "downgrade" --> vhloOld
    vhloOld -- "serialize" --> artifact
```

Sources: [stablehlo/transforms/VhloToVersion.cpp:257-308](), [docs/vhlo.md:47-63]()

### Backward Compatibility (Upgrade)

To achieve backward compatibility, StableHLO:
1. Deserializes the artifact to VHLO
2. Upgrades VHLO to the current version (if needed)
3. Converts VHLO to StableHLO

```mermaid
graph LR
    subgraph "Backward Compatibility Flow"
        direction LR
        artifact["Portable Artifact<br>(Old Version)"]
        vhloOld["VHLO<br>(Old Version)"]
        vhloCurrent["VHLO<br>(Current)"]
        stablehlo["StableHLO<br>(Current)"]
    end

    artifact -- "deserialize" --> vhloOld
    vhloOld -- "upgrade" --> vhloCurrent
    vhloCurrent -- "legalize to StableHLO" --> stablehlo
```

Sources: [stablehlo/transforms/VhloLegalizeToStablehlo.cpp](), [docs/vhlo.md:64-75]()

## Serialization APIs

StableHLO provides multiple APIs for creating and reading portable artifacts:

### Command-line Tool

```bash
# Serialize to a target version
stablehlo-translate --serialize file.mlir --target=0.9.0 > artifact.mlir.bc

# Deserialize
stablehlo-translate --deserialize artifact.mlir.bc
```

Sources: [docs/compatibility.md:50-59]()

### C++ API

```cpp
// Write a StableHLO program to a portable artifact
LogicalResult serializePortableArtifact(ModuleOp module,
                                      StringRef targetVersion,
                                      raw_ostream& os);

// Read StableHLO portable artifact
OwningOpRef<ModuleOp> deserializePortableArtifact(StringRef sourceStr,
                                                MLIRContext* context);
```

Sources: [docs/compatibility.md:107-126]()

### Python API

```python
def serialize_portable_artifact(module: ir.Module, target_version: str) -> bytes: ...
def deserialize_portable_artifact(context: ir.Context, artifact: bytes) -> ir.Module: ...
```

Sources: [docs/compatibility.md:140-155]()

## Testing and Future Work

StableHLO tests both backward and forward compatibility with a comprehensive test suite:

- **Backward compatibility**: Test deserializing artifacts serialized by older versions
- **Forward compatibility**: Test serializing to all supported versions

Future improvements include:

1. Creating a compatibility suite in MLIR upstream
2. Using reference implementation to validate compatibility
3. Expanding compatibility coverage beyond the core dialect

Sources: [docs/compatibility.md:166-191]()

## Out of Scope

The compatibility guarantees explicitly do not cover:

- Non-portable artifacts (e.g., prettyprinted representations)
- Unspecced features
- Bug compatibility
- Numerical accuracy
- Source compatibility for C/C++/Python APIs

Sources: [docs/compatibility.md:192-220]()

---

