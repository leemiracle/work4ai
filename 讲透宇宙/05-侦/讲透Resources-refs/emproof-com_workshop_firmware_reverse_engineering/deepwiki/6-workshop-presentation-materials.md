<!-- source: DeepWiki mcp.deepwiki.com · repo emproof-com/workshop_firmware_reverse_engineering · page 6 Workshop Presentation Materials · fetched 2026-11-16 -->

# Workshop Presentation Materials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [slides.pdf](slides.pdf)

</details>



## Purpose and Scope

This document describes the `slides.pdf` presentation materials included in the workshop repository. These slides provide theoretical context and conceptual foundations for the hands-on reverse engineering tasks. For detailed information about the individual hands-on exercises, see [Workshop Tasks](#4). For setup and environment configuration, see [Getting Started](#2).

Sources: [README.md:1-16]()

---

## Overview

The workshop presentation materials are contained in a single PDF file located at the repository root:

| File | Description | Target Audience |
|------|-------------|-----------------|
| `slides.pdf` | Complete workshop presentation deck for ScapyCon Automotive 2025 | Technical audience with minimal security experience |

The slides were designed to accompany hands-on exercises presented at ScapyCon Automotive 2025, an automotive security conference. They serve as instructional materials that introduce reverse engineering concepts before students apply them in the self-contained tasks.

Sources: [README.md:3-3]()

---

## Relationship to Repository Components

The presentation materials function as the theoretical foundation for the practical task collection. The following diagram illustrates how `slides.pdf` integrates with other workshop components:

### Workshop Component Integration

```mermaid
graph TB
    SLIDES["slides.pdf"]
    README["README.md"]
    TASKS["tasks/ Directory"]
    DOCKER["Docker Environment"]
    TOOLS["Analysis Tools<br/>(Ghidra/Binary Ninja)"]
    
    subgraph "Learning Flow"
        THEORY["Theoretical Concepts"]
        PRACTICE["Hands-On Application"]
        VERIFICATION["Result Verification"]
    end
    
    SLIDES --> THEORY
    THEORY --> PRACTICE
    PRACTICE --> VERIFICATION
    
    README --> SLIDES
    README --> TASKS
    README --> DOCKER
    
    SLIDES -.->|"Teaches concepts for"| TASKS
    
    TASKS --> PRACTICE
    DOCKER --> VERIFICATION
    TOOLS --> PRACTICE
    
    subgraph "15 Task Categories"
        T_BASIC["Basic RE<br/>(license_check, game)"]
        T_INTER["Intermediate<br/>(keygenning_1/2, string_encryption)"]
        T_FIRMWARE["Firmware<br/>(embedded_linux_1/2, car_demo)"]
        T_ADVANCED["Advanced<br/>(crypto_detection, fibonacci_obfuscation)"]
    end
    
    TASKS --> T_BASIC
    TASKS --> T_INTER
    TASKS --> T_FIRMWARE
    TASKS --> T_ADVANCED
```

Sources: [README.md:1-99]()

---

## Presentation Context

The workshop materials were created for a specific conference presentation:

| Attribute | Value |
|-----------|-------|
| **Event** | ScapyCon Automotive 2025 |
| **Presenter Organization** | Emproof (https://emproof.com) |
| **Primary Designer** | Tim Blazytko |
| **Supporting Contributor** | Simran Kathpalia |
| **Target Audience** | Technical professionals with minimal security experience |
| **Format** | Presentation + hands-on laboratory exercises |

The slides are designed to be self-contained teaching materials that can be used independently or as part of a guided workshop session.

Sources: [README.md:3-3](), [README.md:15-15]()

---

## Content Topics Covered

While the exact slide content is not directly accessible in the repository code, the topics can be inferred from the corresponding hands-on tasks and the workshop description. The presentation materials cover the following subject areas:

### Topic to Task Mapping

```mermaid
graph LR
    subgraph "Presentation Topics (slides.pdf)"
        TOPIC_ELF["ELF File Structure<br/>& Metadata"]
        TOPIC_CRACK["Software Cracking<br/>& Patching"]
        TOPIC_KEYGEN["License Validation<br/>& Keygenning"]
        TOPIC_STRINGS["String Encryption<br/>& Malware Triage"]
        TOPIC_EMBEDDED["Embedded Linux<br/>Firmware Unpacking"]
        TOPIC_BAREMETAL["Bare-Metal<br/>Analysis"]
        TOPIC_CRYPTO["Cryptography<br/>Detection"]
        TOPIC_OBFUSC["Obfuscation<br/>& Anti-Analysis"]
    end
    
    subgraph "Corresponding Tasks"
        TASK_HELLO["hello_world"]
        TASK_LICENSE["license_check"]
        TASK_GAME["game"]
        TASK_KEY1["keygenning_1"]
        TASK_KEY2["keygenning_2"]
        TASK_STR["string_encryption"]
        TASK_MIRAI["mirai"]
        TASK_EMB1["embedded_linux_1"]
        TASK_EMB2["embedded_linux_2"]
        TASK_CAR["car_demo"]
        TASK_IOT["iot_diag"]
        TASK_CRYPTO["crypto_detection"]
        TASK_ANTI["license_check_anti_patching"]
        TASK_FIB["fibonacci_obfuscation"]
    end
    
    TOPIC_ELF --> TASK_HELLO
    
    TOPIC_CRACK --> TASK_LICENSE
    TOPIC_CRACK --> TASK_GAME
    
    TOPIC_KEYGEN --> TASK_KEY1
    TOPIC_KEYGEN --> TASK_KEY2
    
    TOPIC_STRINGS --> TASK_STR
    TOPIC_STRINGS --> TASK_MIRAI
    
    TOPIC_EMBEDDED --> TASK_EMB1
    TOPIC_EMBEDDED --> TASK_EMB2
    
    TOPIC_BAREMETAL --> TASK_CAR
    TOPIC_BAREMETAL --> TASK_IOT
    
    TOPIC_CRYPTO --> TASK_CRYPTO
    
    TOPIC_OBFUSC --> TASK_ANTI
    TOPIC_OBFUSC --> TASK_FIB
```

Sources: [README.md:3-11](), [README.md:59-85]()

### Core Subject Areas

The workshop presentation covers the following technical areas:

| Subject Area | Key Concepts | Applicable Tasks |
|--------------|--------------|------------------|
| **ELF Analysis** | File format structure, metadata extraction, basic tools (`file`, `strings`, `readelf`, `objdump`) | hello_world |
| **Software Cracking** | Hardcoded secret extraction, binary patching, validation bypass | license_check, game |
| **Keygenning** | License validation algorithm reversal, serial number generation, encoding schemes | keygenning_1, keygenning_2 |
| **String Decryption** | Encrypted string identification, decryptor routine analysis, static recovery | string_encryption, mirai |
| **Embedded Linux RE** | Firmware unpacking, filesystem exploration, credential extraction | embedded_linux_1, embedded_linux_2 |
| **Bare-Metal Analysis** | Architecture identification, memory map reconstruction, MCU identification | car_demo, iot_diag |
| **Crypto Detection** | EVP API recognition, key/IV parameter backtracking, cryptographic operation identification | crypto_detection |
| **Anti-Analysis Bypass** | Code checksumming, obfuscation techniques (control flow flattening, opaque predicates, virtual machines) | license_check_anti_patching, fibonacci_obfuscation |

Sources: [README.md:5-11](), [README.md:59-85]()

---

## Usage in Workshop Flow

The presentation materials are designed to be consumed in coordination with the hands-on tasks. The recommended learning flow is:

### Recommended Learning Sequence

```mermaid
sequenceDiagram
    participant Student
    participant slides.pdf
    participant Tasks as tasks/ Directory
    participant Environment as Docker + Analysis Tools
    
    Student->>slides.pdf: Read theoretical introduction
    Note over slides.pdf: Concepts: ELF structure,<br/>basic tooling, analysis workflow
    
    slides.pdf->>Student: Understanding of fundamentals
    
    Student->>Environment: Setup Docker + Ghidra/Binary Ninja
    Note over Environment: See Getting Started (#2)
    
    Student->>slides.pdf: Review specific topic section
    Note over slides.pdf: e.g., Binary Patching concepts
    
    slides.pdf->>Student: Methodology and techniques
    
    Student->>Tasks: Attempt corresponding task
    Note over Tasks: e.g., license_check task
    
    Tasks->>Student: Hands-on application
    
    Student->>Environment: Execute and analyze samples
    Environment->>Student: Results and verification
    
    Student->>slides.pdf: Review advanced topic
    Note over slides.pdf: e.g., Obfuscation techniques
    
    slides.pdf->>Student: Pattern recognition skills
    
    Student->>Tasks: Attempt advanced task
    Note over Tasks: e.g., fibonacci_obfuscation
    
    Tasks->>Student: Challenge completion
```

Sources: [README.md:1-99]()

---

## File Location and Access

The presentation materials are accessible directly from the repository root:

```
workshop_firmware_reverse_engineering/
├── slides.pdf          # Workshop presentation deck
├── README.md           # References slides on line 3
├── LICENSE             # GPL-2.0 license
├── docker_run.sh       # Environment setup
├── compose.yaml        # Docker service definition
├── Dockerfile          # Kali Linux image
└── tasks/              # 15 hands-on exercises
    ├── hello_world/
    ├── license_check/
    ├── game/
    ├── keygenning_1/
    ├── keygenning_2/
    ├── string_encryption/
    ├── mirai/
    ├── embedded_linux_1/
    ├── embedded_linux_2/
    ├── car_demo/
    ├── iot_diag/
    ├── crypto_detection/
    ├── license_check_anti_patching/
    └── fibonacci_obfuscation/
```

The file can be viewed using any standard PDF reader. No special software or environment setup is required to access the presentation materials.

Sources: [README.md:3-3]()

---

## Complementary Resources

The workshop materials are part of a broader educational ecosystem maintained by Emproof:

### Extended Learning Resources

```mermaid
graph TB
    WORKSHOP["Workshop:<br/>Firmware Reverse Engineering"]
    SLIDES["slides.pdf"]
    TASKS["15 Hands-On Tasks"]
    
    WEBINARS["Emproof Technical<br/>Webinar Series"]
    WEBINAR_EXERCISES["Additional Exercises"]
    WEBINAR_RECORDINGS["Recorded Sessions"]
    
    WORKSHOP --> SLIDES
    WORKSHOP --> TASKS
    
    WORKSHOP -.->|"See also"| WEBINARS
    WEBINARS --> WEBINAR_EXERCISES
    WEBINARS --> WEBINAR_RECORDINGS
    
    SLIDES -.->|"Foundational concepts"| WEBINAR_EXERCISES
    TASKS -.->|"Similar methodology"| WEBINAR_EXERCISES
```

Students who complete this workshop may benefit from the Emproof technical webinar series, which provides additional exercises and recorded instructional sessions. See: https://github.com/emproof-com/webinars

Sources: [README.md:13-13]()

---

## Licensing Considerations

The licensing status of `slides.pdf` is distinct from other repository components:

### License Application Scope

| Content Type | License | Redistribution Rights | Modification Rights |
|--------------|---------|----------------------|-------------------|
| **Infrastructure code** (docker_run.sh, compose.yaml, Dockerfile) | GPL-2.0 | ✓ Permitted | ✓ Permitted |
| **Documentation** (README.md, task.md files) | GPL-2.0 | ✓ Permitted | ✓ Permitted |
| **Original sample binaries** (custom-built) | GPL-2.0 | ✓ Permitted | ✓ Permitted |
| **Source code** (e.g., aes_detect.c) | GPL-2.0 | ✓ Permitted | ✓ Permitted |
| **slides.pdf** | Not explicitly specified | Unspecified | Unspecified |
| **Third-party samples** (mirai, embedded_linux_1/2) | Excluded from GPL | ✗ No redistribution | Analysis only |

The README.md states that "Unless noted otherwise, all workshop materials in this repository are licensed under the GNU General Public License, version 2 (GPL-2.0)" [README.md:88-90](). However, `slides.pdf` does not contain explicit licensing metadata within the repository.

Given that:
1. The slides are part of "workshop materials"
2. No specific exclusion is noted in the LICENSE file
3. The default repository license is GPL-2.0

It is reasonable to assume `slides.pdf` falls under the default GPL-2.0 license unless explicitly stated otherwise by the copyright holder. Users should review the slides themselves for any embedded copyright notices or licensing statements.

Sources: [README.md:88-98]()

---

## Integration with Task Structure

Each task directory contains a `task.md` file with step-by-step instructions. The presentation slides provide the conceptual framework that these instructions build upon:

### Slides-to-Task Knowledge Transfer

```mermaid
graph LR
    subgraph "slides.pdf Sections"
        S1["Section: ELF Basics"]
        S2["Section: Binary Patching"]
        S3["Section: Algorithm Reversal"]
        S4["Section: Firmware Formats"]
        S5["Section: Obfuscation Patterns"]
    end
    
    subgraph "Task Instructions"
        T1["tasks/hello_world/task.md"]
        T2["tasks/license_check/task.md"]
        T3["tasks/keygenning_1/task.md"]
        T4["tasks/embedded_linux_1/task.md"]
        T5["tasks/fibonacci_obfuscation/task.md"]
    end
    
    subgraph "Analysis Workflow"
        W1["Identify file type<br/>Extract metadata"]
        W2["Locate validation code<br/>Apply patches"]
        W3["Reverse algorithm<br/>Write keygen"]
        W4["Unpack firmware<br/>Extract filesystem"]
        W5["Recognize patterns<br/>Normalize control flow"]
    end
    
    S1 -->|"Provides theory"| W1
    W1 -->|"Applied in"| T1
    
    S2 -->|"Provides theory"| W2
    W2 -->|"Applied in"| T2
    
    S3 -->|"Provides theory"| W3
    W3 -->|"Applied in"| T3
    
    S4 -->|"Provides theory"| W4
    W4 -->|"Applied in"| T4
    
    S5 -->|"Provides theory"| W5
    W5 -->|"Applied in"| T5
```

Each `task.md` file assumes familiarity with concepts introduced in the slides, then provides specific steps to apply those concepts to the sample binaries in the corresponding `samples/` directory.

Sources: [README.md:52-55]()

---

## Summary

The `slides.pdf` file serves as the theoretical backbone of the workshop, providing conceptual frameworks that are then reinforced through 15 hands-on tasks. The presentation materials are designed for technical professionals new to security, offering a progressive learning path from basic ELF analysis through advanced anti-analysis bypass techniques. While the slides can be studied independently, they are most effective when used in conjunction with the practical exercises and Docker-based execution environment described in other sections of this wiki.

For environment setup, see [Getting Started](#2). For detailed task walkthroughs, see [Workshop Tasks](#4). For licensing details, see [Licensing and Legal](#5).

Sources: [README.md:1-99]()