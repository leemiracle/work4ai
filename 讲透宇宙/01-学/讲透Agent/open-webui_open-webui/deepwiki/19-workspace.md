<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/open-webui · page 19 Workspace · fetched 2026-11-13 -->

# Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/components/admin/Functions.svelte](src/lib/components/admin/Functions.svelte)
- [src/lib/components/workspace/Knowledge.svelte](src/lib/components/workspace/Knowledge.svelte)
- [src/lib/components/workspace/Models.svelte](src/lib/components/workspace/Models.svelte)
- [src/lib/components/workspace/Prompts.svelte](src/lib/components/workspace/Prompts.svelte)
- [src/lib/components/workspace/Skills.svelte](src/lib/components/workspace/Skills.svelte)
- [src/lib/components/workspace/Tools.svelte](src/lib/components/workspace/Tools.svelte)
- [src/routes/(app)/admin/functions/+page.svelte](src/routes/(app)/admin/functions/+page.svelte)
- [src/routes/(app)/admin/functions/create/+page.svelte](src/routes/(app)/admin/functions/create/+page.svelte)
- [src/routes/(app)/admin/functions/edit/+page.svelte](src/routes/(app)/admin/functions/edit/+page.svelte)
- [src/routes/(app)/workspace/+page.svelte](src/routes/(app)/workspace/+page.svelte)
- [src/routes/(app)/workspace/functions/create/+page.svelte](src/routes/(app)/workspace/functions/create/+page.svelte)
- [src/routes/(app)/workspace/prompts/+page.svelte](src/routes/(app)/workspace/prompts/+page.svelte)
- [src/routes/(app)/workspace/tools/+page.svelte](src/routes/(app)/workspace/tools/+page.svelte)
- [src/routes/(app)/workspace/tools/create/+page.svelte](src/routes/(app)/workspace/tools/create/+page.svelte)
- [src/routes/(app)/workspace/tools/edit/+page.svelte](src/routes/(app)/workspace/tools/edit/+page.svelte)

</details>



## Purpose and scope

Workspace is the frontend management hub for models, knowledge bases, prompts, tools, and skills within Open WebUI. Its Svelte components connect to resource-specific API modules and expose list, search, import, and management actions [src/lib/components/workspace/Models.svelte:29-40](), [src/lib/components/workspace/Knowledge.svelte:16-27](), [src/lib/components/workspace/Prompts.svelte:19-26](), [src/lib/components/workspace/Tools.svelte:26-34](), [src/lib/components/workspace/Skills.svelte:17-31](). Because this is a parent overview page, it provides a high-level summary of each domain; deep technical specifications and editor workflows are documented in the respective child pages.

Sources: [src/lib/components/workspace/Models.svelte:29-40](), [src/lib/components/workspace/Knowledge.svelte:16-27](), [src/lib/components/workspace/Prompts.svelte:19-26](), [src/lib/components/workspace/Tools.svelte:26-34](), [src/lib/components/workspace/Skills.svelte:17-31]()

## Component architecture and entity relationships

The workspace resource pages follow a unified management pattern. They register top-level action buttons via `workspaceActions`, update resource totals using `workspaceCounts`, and query backend REST endpoints [src/lib/components/workspace/Models.svelte:110-143](), [src/lib/components/workspace/Knowledge.svelte:79-89](), [src/lib/components/workspace/Prompts.svelte:95-129](), [src/lib/components/workspace/Tools.svelte:85-125](), [src/lib/components/workspace/Skills.svelte:117-175]().

### Diagram: Workspace names mapped to frontend components and API symbols

```mermaid
graph TD
    subgraph Natural_Language_Space
        Workspace["Workspace"]
        Workspace --> Models["Models"]
        Workspace --> Knowledge["Knowledge bases"]
        Workspace --> Prompts["Prompts"]
        Workspace --> Tools["Tools"]
        Workspace --> Skills["Skills"]
    end

    subgraph Code_Entity_Space
        Models --> ModelsSvelte["Models.svelte"]
        ModelsSvelte --> ModelAPI["getModelItems"]
        Knowledge --> KnowledgeSvelte["Knowledge.svelte"]
        KnowledgeSvelte --> KnowledgeAPI["searchKnowledgeBases"]
        Prompts --> PromptsSvelte["Prompts.svelte"]
        PromptsSvelte --> PromptAPI["getPromptItems"]
        Tools --> ToolsSvelte["Tools.svelte"]
        ToolsSvelte --> ToolAPI["getToolList"]
        Skills --> SkillsSvelte["Skills.svelte"]
        SkillsSvelte --> SkillAPI["getSkillItems"]
    end
```

Sources: [src/lib/components/workspace/Models.svelte:29-38](), [src/lib/components/workspace/Models.svelte:201-219](), [src/lib/components/workspace/Knowledge.svelte:16-20](), [src/lib/components/workspace/Knowledge.svelte:145-160](), [src/lib/components/workspace/Prompts.svelte:19-26](), [src/lib/components/workspace/Prompts.svelte:174-192](), [src/lib/components/workspace/Tools.svelte:26-34](), [src/lib/components/workspace/Skills.svelte:17-31](), [src/lib/components/workspace/Skills.svelte:177-195]()

### Diagram: List management state and API calls

```mermaid
flowchart LR
    subgraph Natural_Language_Space
        Manage["Manage workspace resources"]
        Search["Search and filter"]
        Actions["Create or import/export"]
    end

    subgraph Code_Entity_Space
        Models["Models.svelte"]
        Knowledge["Knowledge.svelte"]
        Prompts["Prompts.svelte"]
        Tools["Tools.svelte"]
        Skills["Skills.svelte"]
        ModelList["getModelItems"]
        KnowledgeList["searchKnowledgeBases"]
        PromptList["getPromptItems"]
        ToolList["getToolList"]
        SkillList["getSkillItems"]
        Counts["workspaceCounts"]
    end

    Manage --> Models
    Manage --> Knowledge
    Manage --> Prompts
    Manage --> Tools
    Manage --> Skills
    Search --> ModelList
    Search --> KnowledgeList
    Search --> PromptList
    Search --> ToolList
    Search --> SkillList
    Actions --> Models
    Actions --> Knowledge
    Actions --> Prompts
    Actions --> Tools
    Actions --> Skills
    ModelList --> Counts
    KnowledgeList --> Counts
    PromptList --> Counts
    ToolList --> Counts
    SkillList --> Counts
```

Sources: [src/lib/components/workspace/Models.svelte:110-131](), [src/lib/components/workspace/Models.svelte:201-230](), [src/lib/components/workspace/Knowledge.svelte:79-89](), [src/lib/components/workspace/Knowledge.svelte:145-170](), [src/lib/components/workspace/Prompts.svelte:95-129](), [src/lib/components/workspace/Prompts.svelte:174-203](), [src/lib/components/workspace/Tools.svelte:83-122](), [src/lib/components/workspace/Tools.svelte:141-168](), [src/lib/components/workspace/Skills.svelte:117-175](), [src/lib/components/workspace/Skills.svelte:177-206]()

## Model management

The model management interface (`Models.svelte`) handles search queries, view options, tag selection, sorting, pagination, and JSON import/export workflows [src/lib/components/workspace/Models.svelte:110-143](), [src/lib/components/workspace/Models.svelte:201-237](). For details on configuring custom model parameters, system prompts, and model selectors, see [Model Editor](#19.1).

Sources: [src/lib/components/workspace/Models.svelte:110-143](), [src/lib/components/workspace/Models.svelte:201-237]()

## Knowledge base management

The Knowledge workspace page (`Knowledge.svelte`) coordinates searches across document collections, tracks item counts, and handles incremental pagination [src/lib/components/workspace/Knowledge.svelte:79-89](), [src/lib/components/workspace/Knowledge.svelte:132-190](). For details on file ingestion, parsing, chunking, and directory management, see [Knowledge Base Management](#19.2).

Sources: [src/lib/components/workspace/Knowledge.svelte:79-89](), [src/lib/components/workspace/Knowledge.svelte:132-190]()

## Prompts and tools management

`Prompts.svelte` and `Tools.svelte` provide libraries for reusable system prompts and custom execution tools. They manage import/export actions, search filters, and access controls [src/lib/components/workspace/Prompts.svelte:95-129](), [src/lib/components/workspace/Tools.svelte:83-122](). For prompt library syntax and tool editor specifications, see [Prompts and Tools Management](#19.3).

Sources: [src/lib/components/workspace/Prompts.svelte:95-129](), [src/lib/components/workspace/Tools.svelte:83-122]()

## Skills system

The skills workspace (`Skills.svelte`) allows users to manage, share, and import/export packaged AI capabilities and script bundles [src/lib/components/workspace/Skills.svelte:117-175](). For complete details on skill creation, frontmatter metadata, and access control grants, see [Skills System](#19.4).

Sources: [src/lib/components/workspace/Skills.svelte:117-175]()

## Playground

The Playground provides an experimental sandbox for raw completions, multi-model comparison, and image generation testing. For details on configuration and usage, see [Playground](#19.5).

Sources: [src/lib/components/workspace/Models.svelte:29-40]()

## Shared infrastructure and access control

All workspace modules rely on shared Svelte stores like `workspaceActions` and `workspaceCounts` to synchronize navigation headers and resource tallies across views [src/lib/components/workspace/Models.svelte:110-131](), [src/lib/components/workspace/Tools.svelte:83-122](), [src/lib/components/workspace/Prompts.svelte:95-129](), [src/lib/components/workspace/Knowledge.svelte:79-89](), [src/lib/components/workspace/Skills.svelte:117-175](). Permissions are evaluated against user roles and access grants to restrict administrative or export features dynamically.

Sources: [src/lib/components/workspace/Models.svelte:110-131](), [src/lib/components/workspace/Tools.svelte:83-122](), [src/lib/components/workspace/Prompts.svelte:95-129](), [src/lib/components/workspace/Knowledge.svelte:79-89](), [src/lib/components/workspace/Skills.svelte:117-175]()

---

