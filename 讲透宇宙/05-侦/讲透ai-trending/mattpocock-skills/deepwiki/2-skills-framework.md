<!-- source: DeepWiki mcp.deepwiki.com · repo mattpocock/skills · page 2 Skills Framework · fetched 2026-12-01 -->

# Skills Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/writing-docs.md](.agents/writing-docs.md)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/engineering/resolving-merge-conflicts.md](docs/engineering/resolving-merge-conflicts.md)
- [skills/engineering/README.md](skills/engineering/README.md)
- [skills/in-progress/README.md](skills/in-progress/README.md)

</details>



## Purpose and Scope

Skills are modular capabilities for coding agents, organized under `skills/` in buckets such as `engineering/`, `productivity/`, `misc/`, `in-progress/`, and `deprecated/`. The repository distinguishes the promoted `engineering/` and `productivity/` buckets from the others, which are not included in the default plugin distribution [CLAUDE.md:1-10](). Skills are intended to be small, adaptable, and composable rather than a single workflow that takes control of the process [README.md:15-19]().

This page gives a high-level view of skill structure, discovery, invocation, and distribution. For details, see the child pages:

- [Skill Invocation Model](#2.1) — User-invoked and model-invoked skills, their metadata, and invocation rules.
- [Plugin Manifest and Deployment](#2.2) — Plugin manifests, distribution buckets, and local skill linking.
- [Writing Skills and Docs for Agents](#2.3) — Agent-facing skill guidance and human-facing documentation.
- [Ask-Matt Router, Flows and Phase Boundaries](#2.4) — The router’s role in connecting skills to workflows.

Sources: [CLAUDE.md:1-10](), [README.md:15-19]()

---

## Skill Directory Structure

A skill is organized around a `SKILL.md` file. The repository’s invocation conventions use its frontmatter, while Codex-specific invocation policy is configured in `agents/openai.yaml` [CLAUDE.md:19-20](), [skills/engineering/README.md:5-8](). Skills may also have supporting material; for example, the `writing-for-agents` skill is associated with `SKILL-MECHANICS.md` in the child-page scope. Supporting files provide detail without changing the skill’s role as the main entry point.

Title: Skill Materials and Agent Metadata

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        USER["User or agent needs a capability"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        DIR["skills/engineering/"]
        ENTRY["SKILL.md"]
        FRONTMATTER["SKILL.md frontmatter"]
        POLICY["agents/openai.yaml"]
        REFS["Reference files"]
    end

    USER --> DIR
    DIR --> ENTRY
    ENTRY --> FRONTMATTER
    ENTRY --> POLICY
    ENTRY --> REFS
```

Sources: [CLAUDE.md:19-20](), [skills/engineering/README.md:5-8](), [.agents/writing-docs.md:1-7]()

| Material | Role |
|---|---|
| `SKILL.md` | Skill entry point, including invocation-related frontmatter conventions [CLAUDE.md:19-21](). |
| `agents/openai.yaml` | Codex invocation policy can be expressed with `policy.allow_implicit_invocation` [CLAUDE.md:19](). |
| Reference files | Additional skill-specific guidance; their use depends on the skill. The repository’s documentation standard distinguishes the skill from its human-facing docs page [ .agents/writing-docs.md:1-5 ](). |

Sources: [CLAUDE.md:19-21](), [.agents/writing-docs.md:1-5]()

---

## Skill Selection and Discovery

Skills are divided into user-invoked and model-invoked groups. User-invoked skills are reachable only when explicitly requested by the human; model-invoked skills can be selected by the agent when a task fits. The repository documents this distinction in its skill indexes and requires corresponding invocation metadata [CLAUDE.md:15-20](), [skills/engineering/README.md:5-8,21-24]().

Title: Natural-Language Request to Skill Entry Point

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        REQUEST["User describes a task"]
        TRIGGER["Skill description and trigger conventions"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        INDEX["skills/engineering/README.md"]
        ROUTER["skills/engineering/ask-matt/SKILL.md"]
        TARGET["skills/engineering/diagnosing-bugs/SKILL.md"]
    end

    REQUEST --> TRIGGER
    TRIGGER --> INDEX
    INDEX --> ROUTER
    ROUTER --> TARGET
```

Sources: [skills/engineering/README.md:5-32](), [CLAUDE.md:19-21]()

The `ask-matt` skill is the router for user-reachable skills and their relationships. Its map must stay aligned with additions, removals, renames, and changes to how skills fit into the flows [CLAUDE.md:21](). For details on routing and workflow boundaries, see [Ask-Matt Router, Flows and Phase Boundaries](#2.4).

Title: Router and Promoted Skill Distribution

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        HUMAN["Human asks which skill or flow fits"]
        ROUTING["Router maps the request"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ASK["skills/engineering/ask-matt/SKILL.md"]
        MANIFEST[".claude-plugin/plugin.json"]
        ENGINEERING["skills/engineering/"]
        PRODUCTIVITY["skills/productivity/"]
    end

    HUMAN --> ROUTING
    ROUTING --> ASK
    ASK --> ENGINEERING
    ASK --> PRODUCTIVITY
    MANIFEST --> ENGINEERING
    MANIFEST --> PRODUCTIVITY
```

Sources: [CLAUDE.md:9,21](), [skills/engineering/README.md:9-34](), [.claude-plugin/plugin.json:21-49]()

---

## Invocation Model and Routing

The two invocation modes are governed by metadata: user-invoked skills use `disable-model-invocation: true` and `policy.allow_implicit_invocation: false`; model-invoked skills are reachable by the model or the user [CLAUDE.md:19](). The engineering index describes the user-invoked set as reachable only when typed, and the model-invoked set as model- or user-reachable [skills/engineering/README.md:5-8,21-24]().

For details on invocation hierarchies, trigger conventions, and which skills may invoke one another, see [Skill Invocation Model](#2.1). For details on the router and workflow relationships, see [Ask-Matt Router, Flows and Phase Boundaries](#2.4).

Sources: [CLAUDE.md:19-21](), [skills/engineering/README.md:5-24]()

---

## Distribution and Deployment

The Claude Code plugin ships the promoted skills from `engineering/` and `productivity/`; the manifest lists those skills explicitly. The repository’s rules exclude `misc/`, `in-progress/`, and `deprecated/` skills from the plugin set and the top-level README [CLAUDE.md:9-10](), [.claude-plugin/plugin.json:21-49](). In-progress skills are public betas, but must be installed individually rather than through the plugin [skills/in-progress/README.md:1-9]().

For details on manifests, marketplace configuration, and local linking, see [Plugin Manifest and Deployment](#2.2).

Sources: [CLAUDE.md:9-11](), [.claude-plugin/plugin.json:21-49](), [skills/in-progress/README.md:1-9]()

---

