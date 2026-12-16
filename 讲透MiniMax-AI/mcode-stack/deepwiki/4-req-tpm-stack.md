<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/mcode-stack · page 4 req-tpm Stack · fetched 2026-12-14 -->

# req-tpm Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stacks/req-tpm/README.md](stacks/req-tpm/README.md)
- [stacks/req-tpm/README_ZH.md](stacks/req-tpm/README_ZH.md)
- [stacks/req-tpm/WORKFLOW.md](stacks/req-tpm/WORKFLOW.md)
- [stacks/req-tpm/WORKFLOW_ZH.md](stacks/req-tpm/WORKFLOW_ZH.md)
- [stacks/req-tpm/icon.png](stacks/req-tpm/icon.png)

</details>



The `req-tpm` stack establishes a requirement-management framework where the requirement requester and their agent operate jointly as a Technical Program Manager (TPM). Every product or technical requirement is backed by a living document, a tracked work item, and continuous agent-assisted oversight from intake to outcome review, ensuring no requirement is dropped quietly [stacks/req-tpm/README.md:1-18](). 

Requirement bodies reside in Feishu documents, while statuses and lifecycle flows are maintained in Meegle (Feishu Project) [stacks/req-tpm/README.md:10-12](). Each skill operates independently or chained together via `WORKFLOW.md` [stacks/req-tpm/README.md:11-12, stacks/req-tpm/WORKFLOW.md:1-13]().

### Requirement Lifecycle Workflow

```mermaid
flowchart LR
  A["req-intake"] --> B["req-prioritize"]
  B --> C["req-design"]
  C --> D["req-track"]
  D --> E["req-ship"]
  E --> F["req-outcome"]
  F -- "not-met" --> C
  A -- "reject" --> X["close"]
  D -. "stale" .-> D
```
Sources: [stacks/req-tpm/README.md:21-31]()

### Natural Language Space to Code Entity Space Mapping

```mermaid
flowchart TD
  NL[""NaturalLanguageRequest:UserRaisesFeature""] --> SKILL[""req-intake:SKILL.md""]
  SKILL --> DOC[""templates/requirement-doc.md""]
  SKILL --> CLI[""lark-cli & meegle-CLI""]
  CLI --> MEEGLE[""MeegleProjectBoard""]
```
Sources: [stacks/req-tpm/README.md:56-64]()

---

## 4.1 Requirement Lifecycle Skills

The requirement lifecycle is partitioned into six discrete skills that chain together sequentially to manage requirements from inception to closure [stacks/req-tpm/README.md:19-41, stacks/req-tpm/WORKFLOW.md:5-12](). Each skill targets specific sections of the requirement document and interfaces with project tracking tools [stacks/req-tpm/README.md:33-41]().

For detailed documentation on skill definitions, mechanics, and chaining rules, see [Requirement Lifecycle Skills](#4.1).

Sources: [stacks/req-tpm/README.md:19-41](), [stacks/req-tpm/WORKFLOW.md:1-13]()

---

## 4.2 Templates and Feishu/Meegle Integration

To maintain consistency across projects, the `req-tpm` stack relies on standardized documentation templates and CLI tool integrations. Feishu documents serve as the rich-text narrative space via `lark-cli`, while Meegle handles structured project tracking via the `meegle` CLI [stacks/req-tpm/README.md:56-64]().

For detailed field mappings, setup assumptions, template schemas, and plugin manifests, see [Templates and Feishu/Meegle Integration](#4.2).

Sources: [stacks/req-tpm/README.md:56-64]()

---

