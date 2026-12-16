<!-- source: DeepWiki mcp.deepwiki.com · repo travisvn/awesome-claude-skills · page 8 Contributing to This Repository · fetched 2026-11-19 -->

# Contributing to This Repository

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document describes how to contribute to the `awesome-claude-skills` repository—adding skills to the curated list, submitting resources, fixing documentation, and improving the repository structure. For information about creating Claude Skills (the artifacts themselves), see [Creating Skills](#4). For security vetting of skills before submission, see [Security](#7).

## Purpose and Scope

The `awesome-claude-skills` repository serves as a curated catalog that links to Claude Skills and related resources hosted elsewhere. Contributions take three forms: adding skills to the catalog, linking to educational resources, or improving the repository's documentation and structure. This page documents the technical process for making these contributions.

Sources: [CONTRIBUTING.md:1-11]()

## Repository Structure and Contribution Targets

The repository consists of primary files that accept contributions. The following diagram maps the file structure to contribution opportunities and validation logic:

```mermaid
graph TB
    subgraph "Repository Files"
        README["README.md<br/>(Main Catalog)"]
        CONTRIB["CONTRIBUTING.md<br/>(This Document)"]
    end
    
    subgraph "README.md Content Sections"
        OfficialSkills["Official Skills<br/>CONTRIBUTING.md:139"]
        CommunityColls["Community Collections<br/>CONTRIBUTING.md:140"]
        IndividualSkills["Individual Skills Table<br/>CONTRIBUTING.md:77-79"]
        Tools["Tools Section<br/>CONTRIBUTING.md:141"]
        Tutorials["Tutorials & Guides<br/>CONTRIBUTING.md:142"]
        Articles["Articles & Blog Posts<br/>CONTRIBUTING.md:143"]
    end
    
    subgraph "Contribution Types"
        SkillSubmission["Skill Submission"]
        ResourceSubmission["Resource Submission"]
        ImprovementSubmission["Improvement Submission"]
    end
    
    subgraph "Review Gates"
        SocialProof["Social Proof (10+ Stars)<br/>CONTRIBUTING.md:101-109"]
        NoSaaS["No SaaS Wrappers<br/>CONTRIBUTING.md:52-59"]
        NoAI["Human-Generated PRs<br/>CONTRIBUTING.md:110-117"]
        QualityStds["Quality Standards<br/>CONTRIBUTING.md:42-50"]
    end
    
    README --> OfficialSkills
    README --> CommunityColls
    README --> IndividualSkills
    README --> Tools
    README --> Tutorials
    README --> Articles
    
    SkillSubmission --> IndividualSkills
    SkillSubmission --> CommunityColls
    
    ResourceSubmission --> Tutorials
    ResourceSubmission --> Articles
    ResourceSubmission --> Tools
    
    ImprovementSubmission --> README
    ImprovementSubmission --> CONTRIB
    
    SkillSubmission --> SocialProof
    SkillSubmission --> NoSaaS
    SkillSubmission --> QualityStds
    
    ResourceSubmission --> QualityStds
    ResourceSubmission --> NoSaaS
    
    ImprovementSubmission --> NoAI
    
    style README stroke-width:3px
    style SocialProof stroke-width:2px
    style NoSaaS stroke-width:2px
```

**Repository File Structure to Contribution Mapping**

The repository maintains a lightweight structure where `README.md` acts as the primary catalog. Community skills are added to the individual skills table or collections. Resources such as tutorials and articles are added to their respective sections.

Sources: [CONTRIBUTING.md:13-39](), [CONTRIBUTING.md:133-145]()

## Content Categories and Submission Format

### Three Contribution Types

```mermaid
graph LR
    subgraph "Skills Category"
        IndivSkill["Individual Skill<br/>CONTRIBUTING.md:22"]
        Official["Official Anthropic<br/>CONTRIBUTING.md:21"]
        
        IndivFormat["Format:<br/>Table row with<br/>name, description"]
    end
    
    subgraph "Resources Category"
        Documentation["Documentation"]
        Tutorial["Tutorial/Guide"]
        Article["Article/Blog"]
        Tool["Tool/Utility"]
        
        ResourceFormat["Format:<br/>- **[Name](link)** - Description"]
    end
    
    subgraph "Improvements Category"
        FixTypo["Fix Typos/Links"]
        ImproveDesc["Improve Descriptions"]
        AddInfo["Add Missing Info"]
        
        ImprovementFormat["Direct edit to content"]
    end
    
    IndivSkill --> IndivFormat
    Official --> IndivFormat
    
    Documentation --> ResourceFormat
    Tutorial --> ResourceFormat
    Article --> ResourceFormat
    Tool --> ResourceFormat
    
    FixTypo --> ImprovementFormat
    ImproveDesc --> ImprovementFormat
    AddInfo --> ImprovementFormat
```

**Content Type Specifications**

Each contribution type has a specific format defined in [CONTRIBUTING.md:60-75]():

**Skills Format:**
- Individual skills use table rows or bullet patterns: `- **[Name](link)** - Clear, concise description` [CONTRIBUTING.md:64-65]().

**Resources Format:**
- All resources use the bullet pattern: `- **[Name](link)** - Clear, concise description` [CONTRIBUTING.md:64-65]().

**Improvements:**
- Direct edits to existing content following established formatting patterns [CONTRIBUTING.md:33-38]().

Sources: [CONTRIBUTING.md:15-39](), [CONTRIBUTING.md:60-75]()

## Contribution Workflow

The following diagram shows the complete contribution process from fork to merge:

```mermaid
flowchart TB
    Start["Start:<br/>Identify contribution"]
    
    subgraph "Pre-Submission"
        Fork["Fork repository<br/>CONTRIBUTING.md:10"]
        Branch["Create branch<br/>CONTRIBUTING.md:11"]
    end
    
    subgraph "Development"
        Edit["Make changes<br/>CONTRIBUTING.md:12"]
        CheckStars["Check Social Proof<br/>(10+ Stars for Skills)<br/>CONTRIBUTING.md:108"]
        CheckSaaS["Verify Not SaaS Wrapper<br/>CONTRIBUTING.md:118-123"]
    end
    
    subgraph "Submission"
        CreatePR["Submit Pull Request<br/>CONTRIBUTING.md:13"]
        NoAIAuth["Manual PR Creation<br/>(No AI assistance)<br/>CONTRIBUTING.md:110-117"]
    end
    
    subgraph "Review Process"
        MaintainerReview["Maintainer reviews PR"]
        OneItem["One item per PR<br/>CONTRIBUTING.md:150"]
        TitleCheck["Descriptive Title<br/>CONTRIBUTING.md:151"]
    end
    
    Start --> Fork
    Fork --> Branch
    Branch --> Edit
    Edit --> CheckStars
    CheckStars --> CheckSaaS
    CheckSaaS --> CreatePR
    CreatePR --> NoAIAuth
    NoAIAuth --> MaintainerReview
    MaintainerReview --> OneItem
    OneItem --> TitleCheck
```

**Workflow Steps**

The contribution workflow follows GitHub's fork-and-pull-request model:

1. **Fork and Branch**: Fork the repository and create a new branch for changes [CONTRIBUTING.md:10-11]().
2. **Development**: Add the skill or resource, ensuring it meets quality standards [CONTRIBUTING.md:12]().
3. **Submission**: Open a PR with a clear description [CONTRIBUTING.md:13](). For details, see [Contribution Workflow](#8.1).

Sources: [CONTRIBUTING.md:8-14](), [CONTRIBUTING.md:108-117]()

## Quality Gates and Validation Criteria

All contributions must satisfy universal quality standards defined at [CONTRIBUTING.md:42-50](). For details, see [Quality Standards and Requirements](#8.3).

**Core Requirements:**
- **Social Proof**: Skills must generally have at least 10 GitHub stars to be considered [CONTRIBUTING.md:101-109]().
- **Anti-SaaS-Wrapper**: Skills that primarily serve as a funnel for a commercial API or paid subscription are rejected [CONTRIBUTING.md:52-59](), [CONTRIBUTING.md:118-123]().
- **Human Authorship**: PRs must not be explicitly generated or submitted with AI assistance to ensure reviewer bandwidth is focused on high-effort contributions [CONTRIBUTING.md:110-117]().
- **Standalone Value**: Submissions must provide educational or functional value on their own, not just as "teaser" content [CONTRIBUTING.md:57-58]().

Sources: [CONTRIBUTING.md:42-59](), [CONTRIBUTING.md:101-123]()

## Pull Request Guidelines

To ensure efficient review, contributors should follow these best practices defined in [CONTRIBUTING.md:147-163]():

- **Search Existing PRs**: Avoid duplicate submissions [CONTRIBUTING.md:149]().
- **One Item per PR**: Submit one skill or resource per PR to simplify the review process [CONTRIBUTING.md:150]().
- **Descriptive Titles**: Use clear titles like `Add custom SQL query skill` rather than `Update README` [CONTRIBUTING.md:151](), [CONTRIBUTING.md:156-163]().
- **Test Links**: Ensure all links work before submission [CONTRIBUTING.md:153]().

For details, see [Pull Request Guidelines](#8.4).

Sources: [CONTRIBUTING.md:147-163]()

## Code of Conduct

By contributing to this repository, you agree to follow the community standards:
- Be respectful and inclusive [CONTRIBUTING.md:168]().
- Provide constructive feedback [CONTRIBUTING.md:169]().
- Focus on the community's best interests [CONTRIBUTING.md:170]().
- Show empathy toward other members [CONTRIBUTING.md:171]().

For details, see [Code of Conduct](#8.5).

Sources: [CONTRIBUTING.md:164-172]()

---

