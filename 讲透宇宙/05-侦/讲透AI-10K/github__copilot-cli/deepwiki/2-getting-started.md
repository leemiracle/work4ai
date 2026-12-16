<!-- source: DeepWiki mcp.deepwiki.com · repo github/copilot-cli · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [install.sh](install.sh)

</details>



## Purpose and Scope

This section introduces the initial setup and first use of GitHub Copilot CLI: check prerequisites, choose an installation method, launch the CLI, and authenticate with GitHub if prompted. Copilot CLI brings AI-powered coding assistance into the terminal for building, debugging, and understanding code [README.md:3-5](). For detailed platform requirements and installation instructions, see [Installation & Prerequisites](#2.1). For authentication methods and the first-launch experience, see [Authentication & First Launch](#2.2).

Sources: [README.md:3-5](), [README.md:24-37](), [README.md:99-117]()

## Prerequisites Overview

Before installing, confirm that your operating system is supported and that you have an active Copilot subscription. On Windows, PowerShell v6 or higher is required. If you access Copilot through an organization or enterprise, an administrator may disable CLI access [README.md:26-37]().

| Requirement | Overview |
|---|---|
| Operating system | Linux, macOS, or Windows [README.md:26-30]() |
| Windows shell | PowerShell v6 or higher [README.md:32-35]() |
| Subscription | Active Copilot subscription [README.md:32-35]() |
| Organization or enterprise access | CLI access must not be disabled by an administrator [README.md:37]() |

For system requirements and subscription details, see [Installation & Prerequisites](#2.1).

Sources: [README.md:26-37]()

## Installation Methods

The CLI is available through an install script on macOS and Linux, Homebrew on macOS and Linux, WinGet on Windows, and npm on macOS, Linux, and Windows [README.md:39-96](). The install script selects a platform and architecture, downloads a release archive, and installs the `copilot` binary under its installation prefix [install.sh:14-37](), [install.sh:78-89](), [install.sh:126-145]().

### Installation Distribution Flow

```mermaid
flowchart LR
    User["Choose installation method"]
    Script["install.sh"]
    Brew["Homebrew: copilot-cli"]
    Winget["WinGet: GitHub.Copilot"]
    Npm["npm: @github/copilot"]
    Platform["install.sh: OS and architecture detection"]
    Binary["copilot binary"]

    User --> Script
    User --> Brew
    User --> Winget
    User --> Npm
    Script --> Platform
    Platform --> Binary
```

Sources: [install.sh:14-37](), [install.sh:126-145](), [README.md:39-96]()

### Installation Method Summary

| Method | Platforms noted in the README |
|---|---|
| Install script | macOS and Linux [README.md:39-64]() |
| Homebrew | macOS and Linux [README.md:66-75]() |
| WinGet | Windows [README.md:77-85]() |
| npm | macOS, Linux, and Windows [README.md:88-96]() |

The install script supports `PREFIX` to set the installation directory and `VERSION` to select a release; by default, it installs the latest version [README.md:53-64](). For installation commands, platform details, and other options, see [Installation & Prerequisites](#2.1).

Sources: [README.md:39-96](), [install.sh:8-10](), [install.sh:49-75]()

## First Launch Sequence

Start the CLI by running `copilot` in a folder containing code you want to work with [README.md:99-103](), [README.md:118-122](). On first launch, the CLI displays its banner; if you are not logged in to GitHub, it prompts you to use `/login` and follow the on-screen instructions [README.md:105-108]().

### First Launch Flow

```mermaid
flowchart LR
    User["Start in a code folder"]
    Command["Run copilot"]
    Banner["First-launch banner"]
    Check["Check whether logged in"]
    Login["Use /login if prompted"]
    Work["Begin working with Copilot"]

    User --> Command
    Command --> Banner
    Banner --> Check
    Check -->|"Not logged in"| Login
    Check -->|"Logged in"| Work
    Login --> Work
```

Sources: [README.md:99-108](), [README.md:118-122]()

## Authentication Flow

The first-launch path connects CLI setup to GitHub authentication: use `/login` and follow the prompts, or configure a fine-grained personal access token (PAT) with the “Copilot Requests” permission using `GH_TOKEN` or `GITHUB_TOKEN` [README.md:107-117](). See [Authentication & First Launch](#2.2) for authentication steps and details.

### Authentication Methods Diagram

```mermaid
flowchart LR
    User["Authenticate for CLI use"]
    Launch["copilot"]
    Prompt["/login prompt"]
    Device["Follow on-screen login instructions"]
    Pat["Fine-grained PAT with Copilot Requests permission"]
    Env["GH_TOKEN or GITHUB_TOKEN"]
    Ready["Continue using the CLI"]

    User --> Launch
    Launch --> Prompt
    Prompt --> Device
    User --> Pat
    Pat --> Env
    Device --> Ready
    Env --> Ready
```

Sources: [README.md:99-117]()

## Quick Start Workflow

After installation, launch `copilot` from a code folder and authenticate if prompted. The CLI supports natural-language conversations for working with code; the README also identifies `/model` for selecting among available models [README.md:3-5](), [README.md:118-122]().

| Action | Purpose |
|---|---|
| `copilot` | Launch the CLI [README.md:99-103]() |
| `/login` | Follow the prompted GitHub authentication flow [README.md:107]() |
| `/model` | Choose from available models [README.md:122]() |

For interactive workflows and commands, continue to the [User Guide](#3).

Sources: [README.md:3-5](), [README.md:99-122]()

## Next Steps

- For platform-specific setup and prerequisites, see [Installation & Prerequisites](#2.1).
- For authentication options and first-launch guidance, see [Authentication & First Launch](#2.2).
- Once setup is complete, see the [User Guide](#3) for CLI workflows and features.

Sources: [README.md:24-37](), [README.md:99-122]()

---

