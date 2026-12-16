<!-- source: DeepWiki mcp.deepwiki.com · repo blader/humanizer · page 2 Installation and Usage · fetched 2026-11-19 -->

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a high-level overview of how to install the Humanizer skill (version 4.0.0) across various AI host agents and how to invoke it in different operational modes [README.md:1-8]()]. The skill functions as a plug-and-play behavioral specification centered around `SKILL.md`, supporting multiple execution environments including Claude Code, Codex, `pi`, and universal agents via the Skills CLI [README.md:8](). 

For detailed installation paths, host-specific command sequences, and requirements, see [Installation](#2.1). For comprehensive invocation examples, file targeting rules, and voice-matching samples, see [Using the Humanizer Skill](#2.2).

---

## Installation Architecture

Humanizer supports diverse installation pathways depending on the target agent runtime. Hosts discover the skill via native plugin registries, package tools like the Skills CLI, or direct file placement of `SKILL.md` [README.md:36-70](). 

Title: Installation Pathways Bridging Natural Language Requests to Code Artifacts
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLIInstall["Skills CLI Command"]
        PluginMarketplace["Plugin Marketplace Add"]
        PiCLI["Pi Extension Install"]
        ManualZip["ZIP Upload / Manual Copy"]
    end

    subgraph "CodeEntitySpace"
        MarketplaceJson[".claude-plugin/marketplace.json"]
        PluginJson[".claude-plugin/plugin.json"]
        PiPackage["package.json pi.skills"]
        SkillMD["SKILL.md"]
    end

    CLIInstall --> SkillMD
    PluginMarketplace --> MarketplaceJson
    MarketplaceJson --> PluginJson
    PluginJson --> SkillMD
    PiCLI --> PiPackage
    PiPackage --> SkillMD
    ManualZip --> SkillMD
```

Users can install Humanizer globally or within a specific project across Claude Code, Codex, `pi`, and universal agents (such as Gemini CLI, GitHub Copilot, and Windsurf) [README.md:46-70](). For comprehensive setup guides across all platforms, see [Installation](#2.1).

Sources: [README.md:32-70]()

---

## Invocation and Execution Flow

Once installed, the Humanizer skill is invoked through explicit slash commands, natural language prompts, or direct file paths [README.md:34-91](). It reads input blocks or target files in full before executing its four-step rewriting pipeline [README.md:93-118]().

Title: Execution Mapping from Natural Language Prompts to Skill Code Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SlashCmd["/humanizer Command"]
        PromptText["Plain Language Prompt"]
        FilePath["docs/launch-post.md"]
        VoiceOverride["Voice Matching Sample"]
    end

    subgraph "CodeEntitySpace"
        SkillSpec["SKILL.md Behavioral Spec"]
        PatternSet["26 AI Writing Patterns"]
        Pipeline["Four-Step Editing Pipeline"]
    end

    SlashCmd --> SkillSpec
    PromptText --> SkillSpec
    FilePath --> SkillSpec
    VoiceOverride --> SkillSpec
    SkillSpec --> PatternSet
    PatternSet --> Pipeline
```

The skill supports three primary usage modes: pasted text blocks, direct file targeting, and embedded session contexts [README.md:73-94](). Users can also supply personal writing samples to override default stylistic choices with custom rhythm and punctuation rules [README.md:95-110](). For detailed usage contracts, examples, and voice-matching instructions, see [Using the Humanizer Skill](#2.2).

Sources: [README.md:34-110]()

---

