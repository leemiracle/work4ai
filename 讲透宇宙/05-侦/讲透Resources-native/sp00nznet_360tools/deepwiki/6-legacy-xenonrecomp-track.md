<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/360tools · page 6 Legacy XenonRecomp Track · fetched 2026-11-16 -->

# Legacy XenonRecomp Track

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legacy/README.md](legacy/README.md)

</details>



The `legacy/` directory preserves artifacts from the pre-v0.8.0 pipeline, which integrated with `hedge-dev/XenonRecomp` and an early `ReXGlue v0.1.x` runtime [legacy/README.md:1-4](). With the release of ReXGlue v0.8.0, the project pivoted to a native recompiler (`rexglue codegen`), an integrated extraction/analysis toolchain, and a manifest-driven project layout [legacy/README.md:4-7](). XenonRecomp is no longer a dependency, but these files remain for historical reference and compatibility support [legacy/README.md:7-9]().

```
Title: Transition from Legacy Track to ReXGlue v0.8.0
```
```mermaid
graph TD
    subgraph LegacyTrack ["Legacy Track (pre-v0.8.0)"]
        XenonRecomp["hedge-dev/XenonRecomp"]
        ProjTemplate["legacy/templates/project-xenonrecomp/"]
        PostCodegen["legacy/tools/post_codegen.py"]
        Patches["legacy/patches/"]
    end
    subgraph ModernTrack ["ReXGlue v0.8.0 SDK"]
        RexGlueCodegen["rexglue codegen"]
        ReXApp["rex::ReXApp"]
        FunctionDispatcher["FunctionDispatcher"]
        Builders["src/codegen/builders/"]
    end
    XenonRecomp --> RexGlueCodegen
    ProjTemplate --> ReXApp
    PostCodegen --> FunctionDispatcher
    Patches --> Builders
```
Sources: `legacy/README.md:1-17`

---

## 6.1. Legacy Project Template

The legacy project template provided the initial scaffolding for the v0.1.x runtime, featuring manual VEH handlers, custom input drivers, and manual macro overrides [legacy/README.md:11-14](). These components have been entirely superseded by the modern `ReXApp` architecture and SDK-native features [legacy/README.md:13-14]().

For details on the legacy project template, its files (`main.cpp`, `menu/settings`, `keyboard_driver`, `test_boot`, `stubs.cpp`, `ppc_config.h` macros, and CMake files), and their v0.8.0 replacements, see [Legacy Project Template](#6.1).

Sources: `legacy/README.md:11-14`

---

## 6.2. Legacy Configs, Patches & Post-Codegen

The legacy track relied on external TOML configurations, instruction patches (such as `altivec-vmx`, `missing-instructions`, and `saintsrow`), and python post-processing scripts to re-apply macro modifications after codegen runs [legacy/README.md:15-16]() [legacy/README.md:21-22](). In v0.8.0, instruction coverage is built directly into the core recompiler codebase [legacy/README.md:15-16]().

```
Title: Porting Patterns from Legacy to Modern SDK
```
```mermaid
graph TD
    subgraph LegacyArtifacts ["Legacy Artifacts"]
        LegacyStubs["legacy/templates/project-xenonrecomp/src/stubs.cpp"]
        LegacyPatches["legacy/patches/"]
    end
    subgraph ModernReplacements ["Modern SDK Equivalents"]
        OverridesExample["templates/overlay/src/overrides.example.cpp"]
        StubsDoc["templates/STUBS.md"]
        CodegenBuilders["src/codegen/builders/"]
    end
    LegacyStubs --> OverridesExample
    LegacyStubs --> StubsDoc
    LegacyPatches --> CodegenBuilders
```
Sources: `legacy/README.md:15-16` [legacy/README.md:19-22]()

For details on legacy configuration examples, instruction patches, `post_codegen.py`, and the older workflow documentation, see [Legacy Configs, Patches & Post-Codegen](#6.2).

---

