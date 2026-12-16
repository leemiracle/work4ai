<!-- source: DeepWiki mcp.deepwiki.com · repo limneos/classdump-dyld · page 5 Build & Packaging · fetched 2026-11-16 -->

# Build & Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [control](control)

</details>



The Build & Packaging section provides a high-level overview of how `classdump-dyld` is compiled using the Theos build system and packaged into a distributable Debian package (`.deb`) for iOS jailbroken environments. The build pipeline handles compilation targets for both the standalone command-line executable and the injectable runtime library, applying specific linker flags and code signing entitlements.

---

## 5.1 Theos Makefiles

The project relies on Theos makefiles to manage the compilation of both the `classdump-dyld` command-line tool and the `classdumpdyldlib` subproject library [Makefile:1-17](). The root `Makefile` sets environment targets, architectures (`armv7`, `arm64`, `arm64e`), linker flags such as `-Wl,-segalign,0x4000`, and code-signing flags referencing entitlements [Makefile:1-17]().

For details, see [Theos Makefiles](#5.1).

```mermaid
graph TD
    A["TheosEnvironment"] -->|includes| B["common.mk"]
    B -->|buildsTool| C["classdump-dyld"]
    B -->|buildsLibrary| D["classdumpdyldlib"]
    C -->|usesLDFLAGS| E["-Wl,-segalign,0x4000"]
    C -->|usesCodesign| F["ent.plist"]
    D -->|viaSubprojects| G["aggregate.mk"]

    classDef default stroke:#000,fill:none;
```

*Sources:* [Makefile:1-17]()

---

## 5.2 Entitlements and Package Metadata

Distribution of `classdump-dyld` as a jailbreak tweak package is governed by control metadata and code-signing entitlements [control:1-9](). The package metadata file defines package identifiers, versions, architectures (`iphoneos-arm`), and maintainer info, while code-signing entitlements authorize operations like memory mapping and runtime inspection on iOS devices [control:1-9]().

For details, see [Entitlements and Package Metadata](#5.2).

```mermaid
graph TD
    A["DebianPackage"] -->|control| B["net.limneos.classdump-dyld"]
    A -->|architecture| C["iphoneos-arm"]
    A -->|metadata| D["Elias Limneos"]
    B -->|bundles| E["classdump-dyld Executable"]
    B -->|bundles| F["classdumpdyldlib.dylib"]

    classDef default stroke:#000,fill:none;
```

*Sources:* [control:1-9]()

---

