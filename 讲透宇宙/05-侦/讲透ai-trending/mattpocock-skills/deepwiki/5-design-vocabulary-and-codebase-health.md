<!-- source: DeepWiki mcp.deepwiki.com · repo mattpocock/skills · page 5 Design Vocabulary and Codebase Health · fetched 2026-12-01 -->

# Design Vocabulary and Codebase Health

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/engineering/codebase-design.md](docs/engineering/codebase-design.md)
- [docs/engineering/domain-modeling.md](docs/engineering/domain-modeling.md)
- [skills/engineering/code-review/SKILL.md](skills/engineering/code-review/SKILL.md)
- [skills/engineering/improve-codebase-architecture/SKILL.md](skills/engineering/improve-codebase-architecture/SKILL.md)

</details>



## Purpose and scope

This page introduces the shared design vocabulary and domain-language discipline used by engineering skills, then shows how `improve-codebase-architecture` applies those foundations in an ongoing refinement loop. It is a high-level overview; see the child pages for detailed procedures and artifact formats. [docs/engineering/codebase-design.md:1-5]()

Sources: [docs/engineering/codebase-design.md:1-5](), [docs/engineering/domain-modeling.md:1-5](), [skills/engineering/improve-codebase-architecture/SKILL.md:7-15]()

---

## Design Vocabulary: The Foundation

The design vocabulary and domain model address different questions: `codebase-design` names the shape of modules and their interfaces, while `domain-modeling` helps a team settle precise terms for the concepts its software represents. The architecture-refinement skill uses both: it relies on the design vocabulary for architectural suggestions and on `GLOSSARY.md` and ADRs to keep those suggestions grounded in the project’s language and prior decisions. [docs/engineering/codebase-design.md:2-5](), [docs/engineering/domain-modeling.md:1-5](), [skills/engineering/improve-codebase-architecture/SKILL.md:11-15]()

Sources: [docs/engineering/codebase-design.md:2-5](), [docs/engineering/domain-modeling.md:1-5](), [skills/engineering/improve-codebase-architecture/SKILL.md:11-15]()

### Codebase Design: Deep Modules and Seams

`codebase-design` defines terms for discussing module shape, including **module**, **interface**, **depth**, **seam**, **adapter**, **leverage**, and **locality**. It is a reference rather than a workflow: it supplies vocabulary and principles that other skills can use when guiding design work. [docs/engineering/codebase-design.md:2-5]()

For details, see [Codebase Design: Deep Modules and Seams](#5.1).

**Design vocabulary and relationships**

```mermaid
graph TD
    Module["Module"]
    Interface["Interface"]
    Depth["Depth"]
    Seam["Seam"]
    Adapter["Adapter"]
    Leverage["Leverage"]
    Locality["Locality"]

    Module --> Interface
    Module --> Depth
    Interface --> Seam
    Seam --> Adapter
    Depth --> Leverage
    Depth --> Locality
```

Sources: [docs/engineering/codebase-design.md:23-46]()

### Domain Modeling, GLOSSARY.md and ADRs

`domain-modeling` actively sharpens a project’s **ubiquitous language**: it challenges vague or conflicting terms and writes settled vocabulary to `GLOSSARY.md` during the conversation. It treats the glossary and ADRs as different artifacts: the glossary records terms, while an ADR is offered only when a decision meets the skill’s criteria. [docs/engineering/domain-modeling.md:1-5](), [docs/engineering/domain-modeling.md:22-44]()

For details, see [Domain Modeling, GLOSSARY.md and ADRs](#5.2).

**Domain vocabulary and decision records**

```mermaid
graph LR
    DomainModeling["domain-modeling"]
    Glossary["GLOSSARY.md"]
    ADRs["docs/adr/"]
    Code["Project code"]

    DomainModeling -->|"Settles terms inline"| Glossary
    DomainModeling -->|"Offers qualifying decisions"| ADRs
    DomainModeling -->|"Cross-references claims"| Code
```

Sources: [docs/engineering/domain-modeling.md:3-5](), [docs/engineering/domain-modeling.md:24-44](), [docs/engineering/domain-modeling.md:46-50]()

---

## Continuous Architectural Refinement

Architectural refinement applies the vocabulary and domain model to codebase friction over time. `improve-codebase-architecture` looks for opportunities to deepen shallow modules, with the stated aims of improving testability and AI navigability. Its process uses the project’s glossary and ADRs as context, then presents candidates for the user to choose before moving into a grilling loop. [skills/engineering/improve-codebase-architecture/SKILL.md:7-15](), [skills/engineering/improve-codebase-architecture/SKILL.md:18-27](), [skills/engineering/improve-codebase-architecture/SKILL.md:37-64]()

Sources: [skills/engineering/improve-codebase-architecture/SKILL.md:7-15](), [skills/engineering/improve-codebase-architecture/SKILL.md:18-27](), [skills/engineering/improve-codebase-architecture/SKILL.md:37-64]()

### Improving Codebase Architecture

The skill’s high-level loop is to scope the exploration, inspect the code for friction, present candidate deepening opportunities in an HTML report, and ask the user which candidate to explore. After the user chooses, the skill uses `grilling` to examine the design and `domain-modeling` to keep the domain model current as decisions settle. [skills/engineering/improve-codebase-architecture/SKILL.md:18-35](), [skills/engineering/improve-codebase-architecture/SKILL.md:37-71]()

For details, see [Improving Codebase Architecture](#5.3).

**Architectural refinement flow**

```mermaid
graph TD
    Explore["Explore"]
    Scope["Scope with YAGNI"]
    Context["Read GLOSSARY.md and ADRs"]
    Friction["Identify architectural friction"]
    DeletionTest["Apply deletion test"]
    Report["Present candidates in HTML report"]
    Select["User selects candidate"]
    Grill["grilling"]
    Update["domain-modeling updates GLOSSARY.md as needed"]

    Explore --> Scope
    Scope --> Context
    Context --> Friction
    Friction --> DeletionTest
    DeletionTest --> Report
    Report --> Select
    Select --> Grill
    Grill --> Update
```

Sources: [skills/engineering/improve-codebase-architecture/SKILL.md:18-35](), [skills/engineering/improve-codebase-architecture/SKILL.md:37-71]()

### Bridging Natural Language Space to Code Entities

The glossary gives names to domain concepts; the domain-modeling skill cross-references statements about how those concepts work against project code. The provided documentation does not specify particular domain entities or source-code paths, so the diagram maps the vocabulary and its documented artifacts to the actual skill files rather than inventing application-specific names. [docs/engineering/domain-modeling.md:3-5](), [docs/engineering/domain-modeling.md:24-29](), [docs/engineering/domain-modeling.md:46-50]()

**Natural language to code entity mapping: domain vocabulary**

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Term["Settled domain term"]
        Decision["Architectural decision"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        DomainSkill["skills/engineering/domain-modeling/SKILL.md"]
        GlossaryDoc["docs/engineering/domain-modeling.md"]
        AdrPath["docs/adr/"]
    end

    Term -->|"Maintained by"| DomainSkill
    Term -->|"Artifact rules documented in"| GlossaryDoc
    Decision -->|"Recorded under"| AdrPath
```

Sources: [docs/engineering/domain-modeling.md:1-5](), [docs/engineering/domain-modeling.md:24-44]()

`improve-codebase-architecture` connects domain names to architectural suggestions: it directs the skill to use `GLOSSARY.md` vocabulary for domain concepts and `codebase-design` vocabulary for architecture. The diagram links those named vocabulary sources to the actual skill and documentation paths. [skills/engineering/improve-codebase-architecture/SKILL.md:11-15](), [skills/engineering/improve-codebase-architecture/SKILL.md:54-58]()

**Natural language to code entity mapping: architecture vocabulary**

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Deepening["Deepening opportunity"]
        ModuleTerms["module, interface, depth, seam"]
        DomainTerms["GLOSSARY.md vocabulary"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ArchitectureSkill["skills/engineering/codebase-design/SKILL.md"]
        DesignDocs["docs/engineering/codebase-design.md"]
        ImprovementSkill["skills/engineering/improve-codebase-architecture/SKILL.md"]
    end

    Deepening -->|"Uses architecture terms from"| ArchitectureSkill
    ModuleTerms -->|"Defined in"| DesignDocs
    DomainTerms -->|"Applied by"| ImprovementSkill
```

Sources: [docs/engineering/codebase-design.md:2-5](), [skills/engineering/improve-codebase-architecture/SKILL.md:11-15](), [skills/engineering/improve-codebase-architecture/SKILL.md:54-58]()

---

Together, these skills supply shared terms for discussing domain concepts and module design, then apply those terms in a user-guided architectural refinement loop. [docs/engineering/codebase-design.md:2-5](), [docs/engineering/domain-modeling.md:1-5](), [skills/engineering/improve-codebase-architecture/SKILL.md:18-27](), [skills/engineering/improve-codebase-architecture/SKILL.md:37-71]()

For full technical details, see:
- [Codebase Design: Deep Modules and Seams](#5.1)
- [Domain Modeling, GLOSSARY.md and ADRs](#5.2)
- [Improving Codebase Architecture](#5.3)

Sources: [docs/engineering/codebase-design.md:2-5](), [docs/engineering/domain-modeling.md:1-5](), [skills/engineering/improve-codebase-architecture/SKILL.md:18-27](), [skills/engineering/improve-codebase-architecture/SKILL.md:37-71]()

---

