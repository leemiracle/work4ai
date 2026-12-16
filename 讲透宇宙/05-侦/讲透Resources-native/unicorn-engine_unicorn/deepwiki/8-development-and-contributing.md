<!-- source: DeepWiki mcp.deepwiki.com · repo unicorn-engine/unicorn · page 8 Development and Contributing · fetched 2026-11-16 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CREDITS.TXT](CREDITS.TXT)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [bindings/README](bindings/README)
- [docs/README.md](docs/README.md)
- [qemu/target/i386/fpu_helper.c](qemu/target/i386/fpu_helper.c)

</details>



This page provides high-level information for developers interested in contributing to the Unicorn Engine project. It covers the organization of the project, how to interact with the community, and the general workflow for submitting improvements.

For deep technical details, please refer to the child pages:
- [Codebase Structure](#8.1) — Detailed walkthrough of directories and component relationships.
- [Contributing Guidelines](#8.2) — Specific instructions on coding standards, adding architectures, and testing.

## Overview of Development

Unicorn is a community-driven project that welcomes contributions ranging from core engine optimizations to new language bindings. The project is implemented in pure C and leverages a modified version of QEMU's Tiny Code Generator (TCG) for high-performance emulation.

### Key Developers and Contributors
The project is maintained by a core team and a large group of community contributors.
- **Key Developers**: Nguyen Anh Quynh, Dang Hoang Vu, Huitao Chen, Ziqiao Kong, and KaiJern Lau [CREDITS.TXT:4-11]().
- **Security Reporting**: Vulnerabilities should be reported to the maintainers at `aquynh -at- gmail.com` or `mio -at- lazym.io` [SECURITY.md:1-4]().

## Codebase Organization

The repository is structured to separate the core emulation logic, architecture-specific code (derived from QEMU), and the various language wrappers.

```mermaid
graph TD
    subgraph "Unicorn Repository Root"
        Root["/"]
        UC_C["uc.c / include/"]
        QEMU["qemu/"]
        BIND["bindings/"]
        TEST["tests/"]
    end

    subgraph "Core Entity Space"
        UC_API["uc_open() / uc_emu_start()"]
        TCG["TCG (Tiny Code Generator)"]
        G_COMPAT["glib_compat/"]
    end

    UC_C -->|"Implements"| UC_API
    QEMU -->|"Provides"| TCG
    Root --> G_COMPAT
    Root --> BIND
    Root --> TEST

    style UC_API stroke-dasharray: 5 5
    style TCG stroke-dasharray: 5 5
```
Sources: [README.md:18-24](), [CREDITS.TXT:75-76]()

For a detailed breakdown of the file system and how the components interact, see [Codebase Structure](#8.1).

## Contribution Workflow

Unicorn follows a standard GitHub-based workflow. Contributors are encouraged to pick up tasks from the issue tracker or address items in the project milestones [README.md:53-58]().

### Submitting Changes
- **Target Branch**: All pull requests must be sent to the `dev` branch [README.md:60]().
- **Process**:
    1. Fork the repository.
    2. Implement changes (ensure C code follows existing style).
    3. Update constants using `const_generator.py` if adding new registers or instructions.
    4. Submit a Pull Request to the `dev` branch.

### Language Bindings
Unicorn supports a wide array of languages. While some are maintained in the main repository, others are external community projects.
- **Internal Bindings**: Python, Java, Go, and .NET [bindings/README:1-2]().
- **External Bindings**: Rust, Perl, Ruby, Haskell, Lua, and more [bindings/README:14-39]().

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Dev["Developer"]
        Idea["New Feature / Bug Fix"]
    end

    subgraph "Code Entity Space"
        PR["Pull Request (dev branch)"]
        CG["const_generator.py"]
        UCTests["tests/unit/"]
    end

    Dev --> Idea
    Idea --> PR
    PR --> CG
    PR --> UCTests
```
Sources: [README.md:53-60](), [bindings/README:1-13]()

For specific technical requirements and step-by-step guides on adding features, see [Contributing Guidelines](#8.2).

## Communication and Support

Developers can engage with the community through several channels:
- **Telegram**: Join the [official group](https://t.me/+lnNl0fPpyCYzZmVh) for instant feedback [README.md:51]().
- **Mailing List/Twitter**: Alternative contact methods for general questions [README.md:45-48]().
- **Documentation**: Always consult [docs/README.md]() and [docs/FAQ.md]() before raising issues [README.md:41-43]().

Sources: [README.md:41-51]()

---

