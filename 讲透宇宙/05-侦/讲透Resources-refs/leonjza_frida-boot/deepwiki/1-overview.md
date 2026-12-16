<!-- source: DeepWiki mcp.deepwiki.com · repo leonjza/frida-boot · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [course/1-chapter-1/hooking.md](course/1-chapter-1/hooking.md)
- [course/README.md](course/README.md)
- [course/_sidebar.md](course/_sidebar.md)
- [course/credits.md](course/credits.md)
- [images/frida-boot-web.png](images/frida-boot-web.png)
- [slides/frida-boot 👢.pdf](slides/frida-boot 👢.pdf)

</details>



The purpose of this wiki page is to provide a high-level introduction to `frida-boot`, a containerized beginner workshop focused on binary instrumentation using Frida [README.md:9-10](). This document outlines the repository layout, the learning path, and links to detailed child pages. For deeper technical guides, refer to the child sections [Getting Started](#1.1) and [Curriculum Map](#1.2).

Sources: [README.md:9-10]()

## Repository Layout & Core Components

`frida-boot` is structured to provide a self-contained lab environment complete with documentation, sample binaries, source code, and container configuration files. The repository is organized into distinct directories:
- `course/`: Contains the Docsify-based documentation markdown files and assets defining the workshop curriculum [course/_sidebar.md:1-29]().
- `software/`: Houses the target C applications, Makefiles, and sample instrumentation scripts used across the chapters.
- `docker.d/`: Contains container initialization scripts, dotfiles, and entrypoint configurations.
- `slides/`: Stores presentation materials and PDF copies of the workshop slides [README.md:32-33]().

### Repository Architecture

```mermaid
graph TD
    Root["frida-boot Repository"] --> Course[course/]
    Root --> Software[software/]
    Root --> DockerD[docker.d/]
    Root --> Slides[slides/]

    Course --> Sidebar["_sidebar.md"]
    Course --> Docs["Markdown Pages"]
    
    Software --> CFiles["C Target Sources"]
    Software --> Make["Makefile"]
    Software --> Scripts["Frida/Python Scripts"]

    DockerD --> Entrypoint["docker-entrypoint.sh"]
    DockerD --> Dotfiles[Dotfiles]
```
Sources: [README.md:32-33](), [course/_sidebar.md:1-29]()

## Getting Started

The workshop environment is designed to run inside a pre-configured Docker container. Users can spin up the environment locally using the provided helper script `./docker.sh` and access both an interactive shell and a local documentation server [README.md:24-27](). 

For detailed instructions on pulling the image, executing container runtime commands, touring the code directory, and utilizing tmux or interactive shells, see [Getting Started](#1.1).

Sources: [README.md:24-27]()

## Curriculum Map

The `frida-boot` curriculum follows a structured learning path defined in `course/_sidebar.md` [course/_sidebar.md:1-29](). It transitions learners from traditional native code hooking concepts (such as `LD_PRELOAD` and PLT/GOT resolution) into dynamic instrumentation using Frida's JavaScript API, concluding with advanced Python tool development, RPC exports, and custom operating modes.

### Curriculum Progression

```mermaid
graph LR
    GS["0-Getting-Started"] --> C1["1-Chapter-1: Native Code & LD_PRELOAD"]
    C1 --> C2["2-Chapter-2: Frida & JavaScript API"]
    C2 --> C3["3-Chapter-3: Tooling, RPC & Operating Modes"]

    subgraph "Learning Path"
        GS
        C1
        C2
        C3
    end
```
Sources: [course/_sidebar.md:1-29]()

For a comprehensive chapter-by-chapter breakdown of the syllabus, see [Curriculum Map](#1.2).

Sources: [course/_sidebar.md:1-29]()

---

