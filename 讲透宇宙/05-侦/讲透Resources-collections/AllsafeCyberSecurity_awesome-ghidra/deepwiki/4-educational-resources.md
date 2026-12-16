<!-- source: DeepWiki mcp.deepwiki.com · repo AllsafeCyberSecurity/awesome-ghidra · page 4 Educational Resources · fetched 2026-11-16 -->

# Educational Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the comprehensive collection of educational materials available for learning Ghidra, ranging from official NSA documentation to community-created tutorials and published books. These resources serve as the foundation for users to develop proficiency with the Ghidra Software Reverse Engineering framework, from basic usage to advanced plugin development and analysis techniques.

For information about the core Ghidra framework capabilities, see [Ghidra Framework](#1.1). For details about extending Ghidra through scripts and plugins, see [Scripts and Plugins](#2).

## Learning Resource Categories

The Ghidra educational ecosystem is organized into three primary categories of learning materials, each serving different skill levels and learning objectives:

```mermaid
graph TD
    GHIDRA["Ghidra SRE Framework"]
    
    subgraph "Official Resources"
        NSA_DOCS["GhidraDocs/GhidraClass/"]
        NSA_TALKS["Black Hat USA 2019<br/>NSA Briefing"]
        NSA_OFFICIAL["NSA Official Materials"]
    end
    
    subgraph "Published Materials"
        GHIDRA_BOOK["The Ghidra Book<br/>Eagle & Nance"]
        JP_BOOK["Japanese Practical Guide<br/>Compass Books"]
        ACADEMIC["Academic Publications"]
    end
    
    subgraph "Community Content"
        YOUTUBE_TIPS["0x6d696368 YouTube<br/>Tips & Tricks Playlist"]
        CONFERENCE_TALKS["INFILTRATE2019<br/>Saintcon2019"]
        INDUSTRY_ARTICLES["Cylance Analysis Guide<br/>SANS Lectures"]
        EXTENSION_TALKS["Mike Bell<br/>Extending Ghidra"]
    end
    
    GHIDRA --> NSA_DOCS
    GHIDRA --> NSA_TALKS
    GHIDRA --> NSA_OFFICIAL
    
    GHIDRA --> GHIDRA_BOOK
    GHIDRA --> JP_BOOK
    GHIDRA --> ACADEMIC
    
    GHIDRA --> YOUTUBE_TIPS
    GHIDRA --> CONFERENCE_TALKS
    GHIDRA --> INDUSTRY_ARTICLES
    GHIDRA --> EXTENSION_TALKS
    
    NSA_DOCS --> GHIDRA_BOOK
    NSA_OFFICIAL --> CONFERENCE_TALKS
    CONFERENCE_TALKS --> INDUSTRY_ARTICLES
```

**Learning Pathway Progression**

```mermaid
graph LR
    subgraph "Beginner Path"
        INSTALL["Installation & Setup"]
        BASIC_UI["Basic UI Navigation"]
        FIRST_ANALYSIS["First Binary Analysis"]
    end
    
    subgraph "Intermediate Path"
        SCRIPTING["Python/Java Scripting"]
        ADVANCED_FEATURES["Advanced Analysis Features"]
        CUSTOM_ANALYSIS["Custom Analysis Workflows"]
    end
    
    subgraph "Advanced Path"
        PLUGIN_DEV["Plugin Development"]
        PCODE_ANALYSIS["P-Code Analysis"]
        ARCHITECTURE_SUPPORT["Architecture Extensions"]
    end
    
    subgraph "Resource Mapping"
        GHIDRA_CLASS["GhidraDocs/GhidraDocs/GhidraClass/"]
        GHIDRA_BOOK_REF["The Ghidra Book"]
        COMMUNITY_TUTS["Community Tutorials"]
        CONFERENCE_MATERIALS["Conference Presentations"]
    end
    
    INSTALL --> BASIC_UI
    BASIC_UI --> FIRST_ANALYSIS
    FIRST_ANALYSIS --> SCRIPTING
    SCRIPTING --> ADVANCED_FEATURES
    ADVANCED_FEATURES --> CUSTOM_ANALYSIS
    CUSTOM_ANALYSIS --> PLUGIN_DEV
    PLUGIN_DEV --> PCODE_ANALYSIS
    PCODE_ANALYSIS --> ARCHITECTURE_SUPPORT
    
    GHIDRA_CLASS --> INSTALL
    GHIDRA_CLASS --> BASIC_UI
    GHIDRA_BOOK_REF --> FIRST_ANALYSIS
    GHIDRA_BOOK_REF --> SCRIPTING
    COMMUNITY_TUTS --> ADVANCED_FEATURES
    CONFERENCE_MATERIALS --> PLUGIN_DEV
```

Sources: [README.md:75-94]()

## Official Documentation Resources

The National Security Agency provides authoritative documentation and training materials through the official Ghidra repository. The primary educational resource is located in the `GhidraDocs/GhidraClass/` directory, which contains comprehensive training materials developed by the NSA Research Directorate.

**Official NSA Resources:**
- **GhidraDocs/GhidraDocs/GhidraClass/**: Complete training curriculum with exercises and examples
- **Black Hat USA 2019 Presentation**: "Ghidra - Journey from Classified NSA Tool to Open Source" - foundational presentation explaining Ghidra's transition to open source
- **NSA Official Documentation**: Technical specifications and usage guidelines

These materials serve as the definitive reference for Ghidra capabilities and are regularly updated to reflect new features and best practices.

Sources: [README.md:77-79]()

## Published Books and Academic Materials

### The Ghidra Book

*The Ghidra Book* by Chris Eagle and Kara Nance represents the most comprehensive published guide to Ghidra usage. Published by No Starch Press, this book is positioned as "the definitive guide to Ghidra" and is authored by the creator of the widely-used *IDA Pro Book*.

**Coverage Areas:**
- Fundamental reverse engineering concepts using Ghidra
- Advanced analysis techniques and workflows  
- Scripting and automation capabilities
- Plugin development and extension mechanisms

### International Publications

The Japanese reverse engineering community has produced specialized materials, including:
- **リバースエンジニアリングツールGhidra実践ガイド** (Compass Books series): Practical Ghidra guide focusing on security contests and malware analysis, available through Amazon Japan

Sources: [README.md:75-76](), [README.md:94-95]()

## Community Tutorials and Presentations

The Ghidra community has developed extensive educational content covering specialized use cases and advanced techniques:

### Video Content and Presentations

**Conference Presentations:**
- **INFILTRATE2019**: Demo materials and presentation content by 0xAlexei
- **Saintcon2019GhidraTalk**: Specialized presentation on P-Code emulator usage by kc0bfv  
- **Mike Bell's "Extending Ghidra"**: Comprehensive guide covering script development to plugin creation

**YouTube Educational Content:**
- **0x6d696368 Tips & Tricks Playlist**: Collection of short, focused tutorials covering specific Ghidra features and workflows
- **SANS Digital Forensics Lecture**: "Ghidra Code Analysis with Anuj Soni" - institutional-level training content

### Industry Articles and Guides

**Technical Articles:**
- **Cylance Threat Vector**: "An Introduction To Code Analysis With Ghidra" - practical malicious code analysis approach
- **Industry Best Practices**: Various articles demonstrating real-world analysis workflows and methodologies

```mermaid
graph TB
    subgraph "Content Types"
        VIDEO_TUTS["Video Tutorials"]
        WRITTEN_GUIDES["Written Guides"] 
        CONFERENCE_PRES["Conference Presentations"]
        INTERACTIVE_DEMOS["Interactive Demos"]
    end
    
    subgraph "Skill Levels"
        BEGINNER_CONTENT["Beginner Content"]
        INTERMEDIATE_CONTENT["Intermediate Content"]
        ADVANCED_CONTENT["Advanced Content"]
        EXPERT_CONTENT["Expert Content"]
    end
    
    subgraph "Specific Resources"
        YOUTUBE_PLAYLIST["0x6d696368 YouTube Playlist"]
        INFILTRATE_MATERIALS["INFILTRATE2019 Materials"]
        SAINTCON_TALK["Saintcon2019GhidraTalk"]
        CYLANCE_ARTICLE["Cylance Analysis Guide"]
        MIKE_BELL_TALK["Mike Bell Extension Guide"]
        SANS_LECTURE["SANS Anuj Soni Lecture"]
    end
    
    VIDEO_TUTS --> BEGINNER_CONTENT
    VIDEO_TUTS --> INTERMEDIATE_CONTENT
    WRITTEN_GUIDES --> INTERMEDIATE_CONTENT
    CONFERENCE_PRES --> ADVANCED_CONTENT
    INTERACTIVE_DEMOS --> EXPERT_CONTENT
    
    YOUTUBE_PLAYLIST --> VIDEO_TUTS
    INFILTRATE_MATERIALS --> INTERACTIVE_DEMOS
    SAINTCON_TALK --> CONFERENCE_PRES
    CYLANCE_ARTICLE --> WRITTEN_GUIDES
    MIKE_BELL_TALK --> CONFERENCE_PRES
    SANS_LECTURE --> VIDEO_TUTS
```

Sources: [README.md:81-92]()

## Resource Organization and Access Patterns

Educational resources are distributed across multiple platforms and formats, requiring different access methods and serving different learning styles:

| Resource Type | Primary Platform | Skill Level | Focus Area |
|---------------|------------------|-------------|------------|
| GhidraDocs/GhidraClass/ | GitHub Repository | Beginner-Intermediate | Comprehensive Training |
| The Ghidra Book | Published Book | All Levels | Complete Reference |
| YouTube Tutorials | Video Platform | Beginner-Intermediate | Quick Tips & Techniques |
| Conference Presentations | Video/Slides | Intermediate-Advanced | Specialized Topics |
| Industry Articles | Web Publications | Intermediate | Practical Applications |
| Demo Materials | GitHub Repositories | Advanced | Hands-on Examples |

The educational ecosystem supports both self-paced learning through books and videos, as well as structured learning through official NSA training materials. Advanced users benefit from conference presentations and specialized demos that cover cutting-edge techniques and plugin development.

Sources: [README.md:75-94]()

---

