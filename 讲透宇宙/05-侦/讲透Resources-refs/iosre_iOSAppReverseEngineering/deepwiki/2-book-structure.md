<!-- source: DeepWiki mcp.deepwiki.com · repo iosre/iOSAppReverseEngineering · page 2 Book Structure · fetched 2026-11-16 -->

# Book Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains the four-part structure of the iOS App Reverse Engineering book: Concepts, Tools, Theories, and Practices. It outlines how these components are organized to create a systematic learning path for mastering iOS reverse engineering techniques.

For information about the overall project and its purpose, see [Overview](#1). For details about the reverse engineering methodology, see [Reverse Engineering Workflow](#3).

## Pedagogical Framework

The iOS App Reverse Engineering book follows an "abstraction, concrete, abstraction, concrete" pattern designed to build knowledge progressively. This systematic approach caters to readers from various backgrounds, including iOS enthusiasts, senior developers, architects, and reverse engineers from other platforms.

### Structure Overview Diagram

```mermaid
flowchart TD
    A["Concepts"] --> B["Tools"]
    B --> C["Theories"]
    C --> D["Practices"]
    
    A1["iOS filesystem hierarchy"] --> A
    A2["iOS file types"] --> A
    
    B1["Static Analysis Tools"] --> B
    B2["Dynamic Analysis Tools"] --> B
    B3["Specialized Tools"] --> B
    
    C1["Objective-C Runtime Analysis"] --> C
    C2["ARM Assembly Analysis"] --> C
    
    D1["Practice Examples"] --> D
```

Sources: [README.md:10]()

## Section Breakdown

### Concepts (2.1)

The Concepts section covers fundamental knowledge that serves as the foundation for reverse engineering iOS applications:

| Section | Content | Purpose |
|---------|---------|---------|
| [iOS Filesystem Hierarchy](#2.1.1) | Directory structures, app containers, system locations | Understand where to find relevant files |
| [iOS File Types](#2.1.2) | Mach-O binaries, plists, NIBs, dylibs | Identify and analyze different file formats |

This section introduces iOS-specific knowledge that Apple doesn't fully expose to app developers but is crucial for reverse engineers.

Sources: [README.md:10]()

### Tools (2.2)

The Tools section introduces the essential utilities used in iOS reverse engineering:

| Category | Tools | Purpose |
|----------|-------|---------|
| [Static Analysis](#2.2.1) | class-dump, IDA Pro, Hopper | Extract class information, analyze disassembly |
| [Dynamic Analysis](#2.2.2) | LLDB, Frida, Cycript | Runtime inspection and modification |
| [Specialized Tools](#2.2.3) | Reveal, Theos, Charles Proxy | UI analysis, code injection, network monitoring |

These tools form the practical foundation that enables the actual reverse engineering work.

Sources: [README.md:10]()

### Theories (2.3)

The Theories section explains the methodological aspects of iOS reverse engineering:

| Section | Focus | Application |
|---------|-------|-------------|
| [Objective-C Runtime Analysis](#2.3.1) | Message passing, method swizzling, class introspection | Understanding high-level app behavior |
| [ARM Assembly Analysis](#2.3.2) | Instruction sets, calling conventions, stack frames | Low-level code analysis and modification |

This section represents the core technical content, providing the systematic knowledge required for advanced reverse engineering techniques.

Sources: [README.md:10]()

### Practices (2.4)

The Practices section provides real-world examples that integrate all previously covered content, demonstrating practical application through hands-on experience.

This section completes the learning cycle by showing how concepts, tools, and theories work together in realistic scenarios.

Sources: [README.md:10]()

## Learning Progression Framework

The following diagram illustrates how the four main sections create a progressive learning path:

```mermaid
flowchart LR
    subgraph "Knowledge Acquisition Process"
        A["Concepts: What to know"] --> B["Tools: What to use"]
        B --> C["Theories: How it works"]
        C --> D["Practices: How to apply"]
    end
    
    subgraph "Skill Development"
        S1["Foundation knowledge"]
        S2["Technical capability"]
        S3["Analytical understanding"]
        S4["Practical expertise"]
    end
    
    A --- S1
    B --- S2
    C --- S3
    D --- S4
```

Sources: [README.md:10]()

## Integration with Reverse Engineering Methodology

The book's structure aligns with the technical requirements of iOS app reverse engineering, providing necessary knowledge at each stage of the process:

```mermaid
flowchart TD
    subgraph "iOS App Components"
        C1["App Binary"]
        C2["Runtime Environment"]
        C3["Security Mechanisms"]
        C4["Data Handling"]
    end
    
    subgraph "Analysis Approaches"
        A1["Static Analysis"]
        A2["Dynamic Analysis"]
        A3["Network Analysis"]
        A4["Security Bypass"]
    end
    
    subgraph "Book Sections"
        B1["Concepts"]
        B2["Tools"]
        B3["Theories"]
        B4["Practices"]
    end
    
    C1 --- A1
    C2 --- A2
    C3 --- A4
    C4 --- A3
    
    B1 --> A1
    B1 --> A2
    B2 --> A1
    B2 --> A2
    B2 --> A3
    B3 --> A1
    B3 --> A2
    B3 --> A4
    B4 --> A3
    B4 --> A4
```

Sources: [README.md:10]()

## Section Interdependencies

The four-part structure creates a progression of knowledge, but the sections also have important interdependencies:

```mermaid
flowchart TD
    subgraph "Knowledge Framework"
        CS["Concepts"]
        TL["Tools"]
        TH["Theories"]
        PR["Practices"]
        
        CS -->|"Provides context for"| TL
        CS -->|"Establishes terminology for"| TH
        TL -->|"Demonstrates application of"| TH
        TL -->|"Enables execution of"| PR
        TH -->|"Explains observations in"| PR
        PR -->|"Reinforces understanding of"| CS
    end
```

Sources: [README.md:10]()

This structure ensures that readers first understand the iOS environment before learning the tools, then study the underlying theories, and finally apply everything in practical scenarios. Each section builds upon the previous ones while establishing foundations for subsequent content.

For a comprehensive overview of how these skills are applied in a systematic reverse engineering process, see [Reverse Engineering Workflow](#3).

---

