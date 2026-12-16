<!-- source: DeepWiki mcp.deepwiki.com · repo ShadowSwaps/REA-Reconstruction-Companion · page 2 The Skill Definition · fetched 2026-11-16 -->

# The Skill Definition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/rea-reconstruction-companion/SKILL.md](skills/rea-reconstruction-companion/SKILL.md)

</details>



The skill instruction set located in `skills/rea-reconstruction-companion/` provides a model-independent agent instruction framework designed to work alongside `reverse-engineer-anything` (REA) [skills/rea-reconstruction-companion/SKILL.md:1-12](). It guides AI agents through product decomposition, requirements specification, implementation planning, design, and validation without requiring any local billing changes or additional paid tool installations [skills/rea-reconstruction-companion/SKILL.md:11-21]().

For details on the child pages, see [SKILL.md Workflow and Constraints](#2.1) and [Reconstruction Reference Manuals](#2.2).

```mermaid
graph TD
    "NaturalLanguageQuery" -->|"UserRequest"| A["ClassifyTarget"]
    A -->|"SubjectAndScope"| B["SubjectResolution"]
    A -->|"EvidenceCarrier"| C["MetadataInspection"]
    A -->|"Objective"| D["WorkflowSelection"]
    
    subgraph CodeEntitySpace
        B --> E["skills/rea-reconstruction-companion/SKILL.md"]
        C --> F["Base REA Skill"]
        D --> G["Reconstruction References"]
    end

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Diagram: Natural Language Request Mapping to SKILL.md Classification and Code Entities.*

Sources: `skills/rea-reconstruction-companion/SKILL.md:1-50`

---

## SKILL.md Workflow and Constraints

The core instruction flow defined in `skills/rea-reconstruction-companion/SKILL.md` mandates a structured approach to analyzing software requests. Agents must classify user requests by examining three distinct dimensions: **subject and scope**, **evidence carrier**, and **objective** [skills/rea-reconstruction-companion/SKILL.md:31-38](). 

Key constraints include the strict **no-additional-charges rule**, which forbids any automated action that could incur a financial charge, subscription, or metered API cost [skills/rea-reconstruction-companion/SKILL.md:15-22](). The skill also mandates continuous pairing with REA while maintaining a single resolved brief and evidence ledger [skills/rea-reconstruction-companion/SKILL.md:23-30]().

For deep technical details, see [SKILL.md Workflow and Constraints](#2.1).

Sources: `skills/rea-reconstruction-companion/SKILL.md:1-57`

---

## Reconstruction Reference Manuals

The skill package relies on a suite of reference manuals housed alongside `SKILL.md` that provide deep-dive instructions for specification, architecture, validation, cryptography, performance benchmarking, and research foundations. These documents are loaded dynamically by the agent depending on the specific objective selected during the classification phase [skills/rea-reconstruction-companion/SKILL.md:1-12]().

For details, see [Reconstruction Reference Manuals](#2.2).

```mermaid
graph TD
    "AgentEvaluation" -->|"LoadReferences"| H["skills/rea-reconstruction-companion/SKILL.md"]
    H -->|"Blueprint&Implementation"| I["Blueprint & Implementation Manuals"]
    H -->|"Verification"| J["Validation & Crypto References"]
    
    subgraph ReferenceManualSpace
        I --> K["blueprint.md"]
        I --> L["implementation.md"]
        I --> M["reconstruction-methods.md"]
        J --> N["validation-methods.md"]
        J --> O["cryptographic-compatibility.md"]
        J --> P["performance.md"]
        J --> Q["research-basis.md"]
    end

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Diagram: Reference Manual Architecture Mapping Agent Evaluation to Reference Files.*

Sources: `skills/rea-reconstruction-companion/SKILL.md:1-12`

### Blueprint, Implementation & Reconstruction Methods

This subset of reference manuals establishes how agents translate observed binaries or source fragments into formal software architectures. It covers specification structures, separation of design concerns, and concrete rebuild strategies ranging from isolated function stubs to full-system component maps [skills/rea-reconstruction-companion/SKILL.md:41-48]().

For details, see [Reconstruction Reference Manuals](#2.2).

Sources: `skills/rea-reconstruction-companion/SKILL.md:41-48`

### Validation, Cryptography & Performance References

This category governs rigorous testing and quality assurance procedures. It details differential fuzzing, mutation testing frameworks, cryptographic compatibility protocols (such as RFC 8439 standards), performance benchmarking methodologies, and theoretical research foundations supporting the reconstruction process [skills/rea-reconstruction-companion/SKILL.md:44-48]().

For details, see [Reconstruction Reference Manuals](#2.2).

Sources: `skills/rea-reconstruction-companion/SKILL.md:44-48`

---

