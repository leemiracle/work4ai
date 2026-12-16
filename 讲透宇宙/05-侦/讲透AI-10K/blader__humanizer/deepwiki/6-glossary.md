<!-- source: DeepWiki mcp.deepwiki.com · repo blader/humanizer · page 6 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [SKILL.md](SKILL.md)
- [scripts/validate-package.py](scripts/validate-package.py)

</details>



This page defines codebase-specific terms, architectural concepts, and operational jargon used across the Humanizer skill codebase. It serves as a technical reference for maintainers and automated validation scripts interacting with `SKILL.md`, plugin manifests, and python tooling.

## Core Concepts and Processing Modes

### Tell
A lexical or structural indicator of automated text generation (e.g., unnecessary negative contrasts, inflated vocabulary, or robotic formatting). Tells are cataloged into 26 numbered patterns across six categories (`A` through `F`) [SKILL.md:21-28]().

### Pattern
A defined AI writing habit documented in `SKILL.md` under sections `A` through `F` [SKILL.md:57](). Each pattern includes a watch list, problem statement, and before/after examples. Patterns are ordered by strength and frequency [AGENTS.md:13]().

### §N Reference
An inline cross-reference pointing to a specific pattern number (e.g., `§1`, `§6`, `§8`, `§19`) [SKILL.md:40](). The package validator (`scripts/validate-package.py`) scans these references to ensure they point to valid pattern indices between 1 and the maximum pattern count [scripts/validate-package.py:131-139]().

### Pattern Strength and 'Weak Alone'
An attribute dictating editorial urgency. Patterns §1 through §5 are strong and justify an edit on a single sighting. Patterns marked *weak alone* require company from other tells in the same passage before intervention is warranted [SKILL.md:30]().

### File Mode
An execution mode triggered when the user names a file. The agent reads the entire file from disk in chunks, executes the transformation pipeline, writes only the final prose back while leaving code blocks, inline code, commands, paths, YAML metadata, data, and link targets untouched, and outputs a summary report [SKILL.md:53]().

### Embedded Mode
An execution mode used when another task invokes the Humanizer skill (such as during a pull request or commit message generation). In this mode, the agent returns *only* the final transformed text without diagnostics or intermediate steps [SKILL.md:55]().

### Pasted-Text Mode
The default execution mode. When prose is provided directly in chat, the agent returns a draft, a short list of remaining patterns, and the final rewrite [SKILL.md:51]().

### Voice Sample
A user-provided writing sample that overrides default style rules, sentence length norms, and punctuation habits (including the em dash restriction in §8) [SKILL.md:45]().

### Evidence Rule
The requirement that every sentence kept or written must add information the reader did not already possess from earlier in the text or surrounding conversation [SKILL.md:30]().

### No-Invention Rule (Revised)
A policy governing fact generation. In version 4.0.0, this rule was reversed: where text is generic, the skill may add a specific detail it knows to be true, while continuing to preserve every original claim and treating lost facts as errors [CHANGELOG.md:5]().

### Shape Edit
Structural modifications to text, including merging or splitting paragraphs and altering sentence flows. Step 3 of the editing workflow checks that critical elements like rankings and simultaneity claims survive shape edits [SKILL.md:39]().

Sources: [SKILL.md:21-55](), [CHANGELOG.md:5](), [scripts/validate-package.py:131-139]()

---

## Writing Patterns and Linguistic Artifacts

### Chatbot Residue
Artifacts left over from model generation wrappers, such as knowledge-limit disclaimers, unprompted offers, and meta-commentary about the document rather than its subject (covered in Section E, patterns #22–#25) [SKILL.md:25]().

### Borrowed Authority
Dressing ordinary facts in pivotal or expert-backed language to inflate significance without empirical backing (Section C, patterns #12–#18) [SKILL.md:23, SKILL.md:103]().

### Forced Triad
The rhythmic application of rule-of-three groupings to adjectives or nouns regardless of whether the underlying meaning requires them (Section B, pattern #6) [SKILL.md:22]().

### WikiProject AI Cleanup
The external empirical foundation maintained on Wikipedia that originally cataloged the "Signs of AI writing" used as the baseline for Humanizer's pattern catalog [CHANGELOG.md:11]().

Sources: [SKILL.md:22-25](), [CHANGELOG.md:11]()

---

## Package Infrastructure and Tooling

### Skill
An agent capability defined as a Markdown prompt file (`SKILL.md`) containing portable YAML metadata and operational instructions [AGENTS.md:7]().

### Plugin Manifest
Agent-specific JSON configuration files (`.claude-plugin/plugin.json` and `.cursor-plugin/plugin.json`) that describe integration properties, version metadata, and point loaders at the root skill [AGENTS.md:16-18]().

### Marketplace Manifest
A catalog file (`.claude-plugin/marketplace.json`) that registers the repository as a valid plugin marketplace source for Claude hosts [AGENTS.md:17]().

### Pi-Package
A package structure enabled by `package.json` with a `pi.skills` entry pointing to the repository root, allowing installation via `pi install git:github.com/blader/humanizer` [AGENTS.md:19]().

### Skills CLI
A package manager interface used locally to test and load skills, invoked via commands like `npx skills add . --list` [AGENTS.md:33]().

### Validator
A static analysis script (`scripts/validate-package.py`) that checks package structure, YAML frontmatter, version uniformity, pattern sequence, § cross-references, and word budget caps [AGENTS.md:21]().

### Word Budget
The strict limit on the length of `SKILL.md`. Every word is read on each invocation, so the validator caps the file at 5,500 words maximum [AGENTS.md:31, scripts/validate-package.py:143]().

### Version Parity
The consistency requirement ensuring that the version string is identically maintained across `SKILL.md` (`metadata.version`), `CHANGELOG.md`, and all plugin manifests [AGENTS.md:28]().

Sources: [AGENTS.md:7-33](), [scripts/validate-package.py:143]()

---

## Architectural Mapping

### Diagram 1: Natural Language Space to Code Entity Space (Manifest and Runtime)
This diagram maps abstract deployment concepts to concrete configuration files and script entities in the repository.

```mermaid
graph TD
    UserCommand["User Natural Language Command"] --> Runtime["Claude Code / Cursor Runtime"]
    
    subgraph "Code Entity Space"
        Runtime --> SkillMD["SKILL.md (Prompt Source of Truth)"]
        Runtime --> ClaudePlugin[".claude-plugin/plugin.json"]
        Runtime --> CursorPlugin[".cursor-plugin/plugin.json"]
        Runtime --> PiPackage["package.json (pi.skills)"]
        
        Validator["scripts/validate-package.py"] -- "Parses & Checks" --> SkillMD
        Validator -- "Verifies Version Parity" --> ClaudePlugin
        Validator -- "Validates Structure" --> CursorPlugin
    end
    
    SkillMD -- "Loaded via root reference" --> RootConvention["skills=['./'] loader convention"]
```
Sources: [AGENTS.md:13-21](), [scripts/validate-package.py:11-81]()

### Diagram 2: Execution Modes and Data Flow
This diagram illustrates how processing modes route text through transformation pipelines and output handlers.

```mermaid
graph LR
    InputText["Raw Input Text"] --> ModeSelector{{"Select Execution Mode"}}
    
    ModeSelector -- "Pasted Text (Default)" --> Pasted["Pasted-Text Mode: SKILL.md:51"]
    ModeSelector -- "File Name Provided" --> File["File Mode: SKILL.md:53"]
    ModeSelector -- "Nested Task Call" --> Embedded["Embedded Mode: SKILL.md:55"]
    
    subgraph "Transformation Pipeline"
        File --> ReadDisk["Read file chunks from disk"]
        ReadDisk --> Pipeline["Execute Workflow (Mark tells, draft, check facts, rewrite)"]
        Pasted --> Pipeline
        Embedded --> Pipeline
    end
    
    Pipeline --> OutputHandler{{"Output Formatting"}}
    OutputHandler -- "Pasted" --> ReturnDraft["Return draft + patterns + final text"]
    OutputHandler -- "File" --> WriteDisk["Write prose to file + report summary"]
    OutputHandler -- "Embedded" --> ReturnFinal["Return final text only"]
```
Sources: [SKILL.md:51-55]()

---

## Glossary Term Index

| Term | Category | Code Pointer |
|:---|:---|:---|
| **Borrowed Authority** | Writing Patterns | [SKILL.md:23](), [SKILL.md:103]() |
| **Chatbot Residue** | Writing Patterns | [SKILL.md:25]() |
| **Evidence Rule** | Core Concepts | [SKILL.md:30]() |
| **Embedded Mode** | Processing Modes | [SKILL.md:55]() |
| **File Mode** | Processing Modes | [SKILL.md:53]() |
| **Forced Triad** | Writing Patterns | [SKILL.md:22]() |
| **Marketplace Manifest** | Infrastructure | [AGENTS.md:17]() |
| **No-Invention Rule** | Core Concepts | [CHANGELOG.md:5]() |
| **Pasted-Text Mode** | Processing Modes | [SKILL.md:51]() |
| **Pattern** | Core Concepts | [SKILL.md:57]() |
| **Pattern Strength** | Core Concepts | [SKILL.md:30]() |
| **Pi-Package** | Infrastructure | [AGENTS.md:19]() |
| **Plugin Manifest** | Infrastructure | [AGENTS.md:16-18]() |
| **§N Reference** | Core Concepts | [SKILL.md:40](), [scripts/validate-package.py:131]() |
| **Shape Edit** | Core Concepts | [SKILL.md:39]() |
| **Skill** | Infrastructure | [AGENTS.md:7]() |
| **Skills CLI** | Infrastructure | [AGENTS.md:33]() |
| **Tell** | Core Concepts | [SKILL.md:21-28]() |
| **Validator** | Infrastructure | [AGENTS.md:21](), [scripts/validate-package.py:1]() |
| **Version Parity** | Infrastructure | [AGENTS.md:28](), [scripts/validate-package.py:61-70]() |
| **Voice Sample** | Core Concepts | [SKILL.md:45]() |
| **WikiProject AI Cleanup** | Writing Patterns | [CHANGELOG.md:11]() |
| **Word Budget** | Infrastructure | [AGENTS.md:31](), [scripts/validate-package.py:141-144]() |

Sources: [SKILL.md:21-55](), [CHANGELOG.md:5-11](), [AGENTS.md:7-33](), [scripts/validate-package.py:1-144]()