<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · extra page Manual Installation · fetched 2026-11-19 -->

# Manual Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/workflows/publish-npm.yml](.github/workflows/publish-npm.yml)
- [README.md](README.md)
- [packages/ai-research-skills/README.md](packages/ai-research-skills/README.md)
- [packages/ai-research-skills/package-lock.json](packages/ai-research-skills/package-lock.json)
- [packages/ai-research-skills/package.json](packages/ai-research-skills/package.json)
- [packages/ai-research-skills/src/agents.js](packages/ai-research-skills/src/agents.js)
- [packages/ai-research-skills/src/ascii.js](packages/ai-research-skills/src/ascii.js)
- [packages/ai-research-skills/src/installer.js](packages/ai-research-skills/src/installer.js)
- [packages/ai-research-skills/src/prompts.js](packages/ai-research-skills/src/prompts.js)

</details>



## Purpose and Scope

This guide covers manual installation of AI research skills through direct download from the GitHub repository (`https://github.com/Orchestra-Research/AI-research-SKILLs`) [README.md:1-3]. Manual installation serves as a deterministic fallback method when automated CLI utilities or package manager integrations are not suitable or available [README.md:84-142]. 

For automated workflows, refer to [Installing via Claude Code Plugin](#2.1.1) or [Installing via npm CLI](#2.1.2). For downstream agent execution patterns, see [Using Skills with AI Agents](#2.2).

Sources: [README.md:1-3](), [README.md:84-142]()

## When to Use Manual Installation

Manual installation is appropriate for specific operational boundaries:

| Use Case | Technical Rationale |
|----------|---------------------|
| **Custom RAG/Agent Systems** | Direct file ingestion into proprietary vector databases or custom context routers |
| **Unsupported AI Coding Agents** | Environments utilizing agents outside `SUPPORTED_AGENTS` arrays [packages/ai-research-skills/src/agents.js:14-95]() |
| **Air-Gapped Environments** | Environments lacking runtime npm/git connectivity requiring archive transfers |
| **Selective Skill Installation** | Granular deployment without relying on `packages/ai-research-skills/package.json` dependencies [packages/ai-research-skills/package.json:44-48]() |
| **Development & Testing** | Modifying `SKILL.md` payloads locally prior to upstream contributions |

Sources: [packages/ai-research-skills/src/agents.js:14-95](), [packages/ai-research-skills/package.json:44-48]()

## Repository Structure Overview

The skills repository utilizes a hierarchical category-based file layout that maps directly to automated functions in `packages/ai-research-skills/src/installer.js`.

Title: Repository and Downloader Entity Map
```mermaid
graph TB
    subgraph "Code Entity Space"
        RepoCloner["downloadSkills() <br/> packages/ai-research-skills/src/installer.js:62-127"]
        DirCopier["copyDirectoryContents() <br/> packages/ai-research-skills/src/installer.js:16-23"]
        SpecificDownloader["downloadSpecificSkills() <br/> packages/ai-research-skills/src/installer.js:175-211"]
    end

    subgraph "Natural Language Space"
        Root["GitHub Repository: orchestra-research/AI-research-SKILLs"]
        Cat01["01-model-architecture/"]
        Cat06["06-post-training/"]
        SkillVerl["verl/"]
        SkillMD["SKILL.md"]
    end

    Root --> Cat01
    Root --> Cat06
    Cat06 --> SkillVerl
    SkillVerl --> SkillMD
    
    RepoCloner -.->|"clones and reads"| Root
    DirCopier -.->|"recursively copies"| SkillVerl
    SpecificDownloader -.->|"fetches target"| SkillMD
```
Sources: [packages/ai-research-skills/src/installer.js:16-127](), [README.md:1-154]()

## Download Methods

### Method 1: Full Repository Clone

Clone the complete repository to access all 98 skills across 23 categories [README.md:20-40]:

```bash
git clone https://github.com/Orchestra-Research/AI-research-SKILLs.git
cd AI-research-SKILLs
```

Sources: [README.md:1-35]()

### Method 2: ZIP Archive Download

Download and extract the repository archive without Git:

```bash
curl -L https://github.com/Orchestra-Research/AI-research-SKILLs/archive/refs/heads/main.zip -o ai-research-skills.zip
unzip ai-research-skills.zip
cd AI-research-SKILLs-main
```

Sources: [README.md:1-35]()

### Method 3: Sparse Checkout (Individual Categories)

Isolate specific categories using Git sparse checkout:

```bash
git clone --no-checkout https://github.com/Orchestra-Research/AI-research-SKILLs.git
cd AI-research-SKILLs
git sparse-checkout init --cone
git sparse-checkout set 06-post-training 12-inference-serving
git checkout main
```

Sources: [README.md:84-142]()

Sources: [README.md:1-142](), [packages/ai-research-skills/src/installer.js:1-127]()

## Skill Directory Structure

Skills follow a strict structural pattern featuring YAML frontmatter metadata inside `SKILL.md` and deep documentation inside `references/`.

Title: Skill Structure Component Map
```mermaid
graph TB
    subgraph "Code Entity Space"
        InstallerMod["packages/ai-research-skills/src/installer.js"]
        WriteLock["writeLock() <br/> packages/ai-research-skills/src/installer.js:55-57"]
    end

    subgraph "Natural Language Space"
        SkillDir["skill-name/"]
        SkillMD["SKILL.md"]
        RefsDir["references/"]
        Frontmatter["YAML Frontmatter"]
        
        SkillDir --> SkillMD
        SkillDir --> RefsDir
        SkillMD --> Frontmatter
    end

    InstallerMod -.->|"processes"| SkillDir
    WriteLock -.->|"records state"| SkillMD
```
Sources: [packages/ai-research-skills/src/installer.js:16-57]()

## Installation to AI Coding Agents

### Agent Target Mapping

Agent configuration directories and local overrides are parsed and resolved via `SUPPORTED_AGENTS` in `packages/ai-research-skills/src/agents.js`.

Title: Agent Detection and Symlink Routing Map
```mermaid
graph LR
    subgraph "Code Entity Space"
        SupportAgents["SUPPORTED_AGENTS <br/> packages/ai-research-skills/src/agents.js:14-95"]
        DetectAgent["detectAgents() <br/> packages/ai-research-skills/src/agents.js:101-119"]
        CreateLinks["createSymlinks() <br/> packages/ai-research-skills/src/installer.js:132-170"]
    end

    subgraph "Natural Language Space"
        Canonical["~/.orchestra/skills/"]
        AgentDir["~/.claude/skills/"]
        LinkedSkill["verl -> Canonical"]
    end

    SupportAgents --> DetectAgent
    DetectAgent --> Canonical
    CreateLinks --> AgentDir
    AgentDir --> LinkedSkill
```
Sources: [packages/ai-research-skills/src/agents.js:14-119](), [packages/ai-research-skills/src/installer.js:132-170]()

### Manual Copy Procedure

To replicate the installation performed by `createSymlinks` [packages/ai-research-skills/src/installer.js:132-170] manually:

```bash
mkdir -p ~/.claude/skills
cp -r 06-post-training/verl ~/.claude/skills/
```

Sources: [packages/ai-research-skills/src/installer.js:132-170]()

## Installation for Custom RAG/Agent Systems

When embedding skills into custom RAG implementations, parse the frontmatter block defined by `---` delimiters in `SKILL.md` to extract metadata such as tags, version, and dependencies, feeding the markdown body into vector stores like Chroma or FAISS [packages/ai-research-skills/src/prompts.js:23-25].

Sources: [packages/ai-research-skills/src/prompts.js:23-25]()

## Verification and Validation

Validate that the installed skill directory contains a valid `SKILL.md` with correct YAML frontmatter properties.

Sources: [packages/ai-research-skills/src/installer.js:1-57]()

## Updating Installed Skills

Updates can be performed by pulling the latest upstream changes from `https://github.com/Orchestra-Research/AI-research-SKILLs` [README.md:1-3] or invoking `downloadSkills` via custom scripts [packages/ai-research-skills/src/installer.js:62-127].

Sources: [README.md:1-3](), [packages/ai-research-skills/src/installer.js:62-127]()

## Maintenance Considerations

Monitor canonical disk usage under `~/.orchestra/skills/` [packages/ai-research-skills/src/installer.js:9] to avoid storage bloat when maintaining multiple local agent targets.

Sources: [packages/ai-research-skills/src/installer.js:9]()

## Troubleshooting

Ensure agent directories conform to the paths specified in `SUPPORTED_AGENTS` [packages/ai-research-skills/src/agents.js:14-95] and check write permissions on target skill paths.

Sources: [packages/ai-research-skills/src/agents.js:14-95]()

---

