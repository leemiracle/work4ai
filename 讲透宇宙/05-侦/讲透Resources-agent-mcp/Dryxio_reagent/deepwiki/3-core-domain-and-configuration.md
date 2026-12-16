<!-- source: DeepWiki mcp.deepwiki.com · repo Dryxio/reagent · page 3 Core Domain and Configuration · fetched 2026-11-16 -->

# Core Domain and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/re_agent/core/__init__.py](src/re_agent/core/__init__.py)
- [src/re_agent/core/models.py](src/re_agent/core/models.py)

</details>



## Purpose and Scope

The core domain and configuration module establishes the foundational data structures, session tracking, identity definitions, and configuration hierarchy for ReAgent. It underpins all agent execution loops, verification gates, and CLI operations by providing strongly typed dataclasses and robust state management. 

As a parent overview, this page introduces the primary sub-systems. For deep technical specifications, refer to the child pages:
- Data Models: [Data Models](#3.1)
- Configuration System: [Configuration System](#3.2)
- Target Planning and Knowledge Graph: [Target Planning and Knowledge Graph](#3.3)
- Utilities: [Utilities](#3.4)

---

## 3.1. Data Models

The core data models provide a unified type system for function targeting, verification verdicts, decompiler analysis artifacts, and registry entries [src/re_agent/core/models.py:1-270](). These models are implemented primarily as Python `@dataclass` structures and `Enum` types to ensure type safety across the reversal pipeline [src/re_agent/core/models.py:5-43]().

Key entities include `FunctionTarget` for identifying individual functions, structured verdict classes (`CheckerVerdict`, `ObjectiveVerdict`, `ValidationVerdict`) for tracking acceptance states, and decompiler representations such as `DecompileResult`, `AsmResult`, and `HookEntry` [src/re_agent/core/models.py:14-257]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        FunctionIdentification["Function Identification"]
        VerificationVerdict["Verification Verdict"]
        DecompilerArtifacts["Decompiler Artifacts"]
    end

    subgraph "Code Entity Space"
        FunctionTargetClass["FunctionTarget src/re_agent/core/models.py:14"]
        CheckerVerdictClass["CheckerVerdict src/re_agent/core/models.py:58"]
        ObjectiveVerdictClass["ObjectiveVerdict src/re_agent/core/models.py:68"]
        ValidationVerdictClass["ValidationVerdict src/re_agent/core/models.py:77"]
        DecompileResultClass["DecompileResult src/re_agent/core/models.py:110"]
        AsmResultClass["AsmResult src/re_agent/core/models.py:177"]
    end

    FunctionIdentification --> FunctionTargetClass
    VerificationVerdict --> CheckerVerdictClass
    VerificationVerdict --> ObjectiveVerdictClass
    VerificationVerdict --> ValidationVerdictClass
    DecompilerArtifacts --> DecompileResultClass
    DecompilerArtifacts --> AsmResultClass
```
*Sources: [src/re_agent/core/models.py:1-270]()*

For details, see [Data Models](#3.1).

---

## 3.2. Configuration System

ReAgent relies on a flexible configuration framework centered around `re-agent.yaml`. The configuration engine manages loader precedence across command-line flags, environment variables, YAML profiles, and built-in defaults to configure LLM providers, build gates, and project behaviors.

For details, see [Configuration System](#3.2).

---

## 3.3. Target Planning and Knowledge Graph

Target planning and knowledge graph persistence handle the structural discovery of functions via breadth-first search (BFS) traversal, generation of bounded manifests (`TargetPlan`), project fingerprinting, and tracking session identity and evidence gaps.

```mermaid
graph TD
    subgraph "Natural Language Space"
        TraversalPlanning["BFS Target Traversal"]
        ManifestFingerprinting["Manifest and Fingerprints"]
        PersistentStorage["Knowledge Graph Persistence"]
    end

    subgraph "Code Entity Space"
        BuildPlanFunction["build_plan"]
        TargetPlanSchema["TargetPlan"]
        GraphStorageManager["KnowledgeGraphStore"]
    end

    TraversalPlanning --> BuildPlanFunction
    ManifestFingerprinting --> TargetPlanSchema
    PersistentStorage --> GraphStorageManager
```
*Sources: [src/re_agent/core/models.py:14-22]()*

For details, see [Target Planning and Knowledge Graph](#3.3).

---

## 3.4. Utilities

The utility layer encapsulates foundational support functions, including address normalization, safe subprocess execution for build and test gates, atomic file writing for artifact storage, evidence packet helpers, template expansion, and text manipulation routines.

For details, see [Utilities](#3.4).

---

