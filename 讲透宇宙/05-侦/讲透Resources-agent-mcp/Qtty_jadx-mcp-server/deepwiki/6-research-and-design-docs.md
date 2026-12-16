<!-- source: DeepWiki mcp.deepwiki.com · repo Qtty/jadx-mcp-server · page 6 Research and Design Docs · fetched 2026-11-16 -->

# Research and Design Docs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/research/2026-jadx-1.5.6-assessment.md](docs/research/2026-jadx-1.5.6-assessment.md)

</details>



The `docs/` directory contains research notes, engine upgrade assessments, and feature roadmaps that dictate the architectural evolution and tool design of `jadx-mcp-server`. This parent page provides a high-level summary of these research artifacts and links to detailed child pages covering engine capabilities and commercial feature parity.

```mermaid
graph TD
    A["ResearchDocs" --- docs/research/2026-jadx-1.5.6-assessment.md] --> B["CapabilityAssessment" --- docs/research/2026-jadx-1.5.6-assessment.md:1-146]
    A --> C["JebParityRoadmap" --- docs/superpowers]
    B --> D["JadxClient" --- com/github/Qtty/jadx/JadxClient.java]
    C --> E["JadxRestController" --- com/github/Qtty/jadx/web/JadxRestController.java]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Research to Code Entity Mapping pipeline.*

Sources: `docs/research/2026-jadx-1.5.6-assessment.md:1-146`

---

## 6.1 JADX 1.5.6 Capability Assessment

The upgrade of the underlying static analysis engine to JADX version 1.5.6 introduced significant enhancements to decompilation quality, loop restructuring, and Java method inspection APIs. Research documents examine the additive nature of the JADX public API, memory footprints, and latency profiles across both small test APKs (`misc/DivaApplication.apk`) and large production binaries [docs/research/2026-jadx-1.5.6-assessment.md:25-56]().

Key highlights from the assessment include:
- **API Additions**: Adoption of new methods on `JavaMethod`, `MethodNode`, and `JavaClass` such as `getUsed()`, `getUnresolvedUsed()`, and `callsSelf()` [docs/research/2026-jadx-1.5.6-assessment.md:44-51]().
- **Decompilation Improvements**: Reduction of `Method not decompiled` markers and improved loop flattening (converting `while(true)` constructs into proper `for` loops) [docs/research/2026-jadx-1.5.6-assessment.md:64-73]().
- **Graph Mutation Safety**: Analysis of why direct graph reads during concurrent decompilation required moving xrefs and call graphs onto isolated dex structures to avoid race conditions.

For details, see [JADX 1.5.6 Capability Assessment](#6.1).

```mermaid
graph TD
    F["JadxDecompiler" --- jadx-core] --> G["JavaMethod" --- jadx-core]
    G --> H["getUsed" --- jadx-core]
    G --> I["getUnresolvedUsed" --- jadx-core]
    G --> J["callsSelf" --- jadx-core]
    
    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: JADX 1.5.6 API Entity mappings used by analysis components.*

Sources: `docs/research/2026-jadx-1.5.6-assessment.md:44-51`

---

## 6.2 JEB-Parity Roadmap

The `docs/superpowers` roadmap defines the path toward matching the capabilities of commercial reverse engineering suites (such as JEB). This document structures the requirements for cross-references, type hierarchy resolution (`ClspGraph`), security sink sweeps, and multi-process architecture to support automated agent workflows.

For details, see [JEB-Parity Roadmap](#6.2).

Sources: `docs/research/2026-jadx-1.5.6-assessment.md:1-146`

---

