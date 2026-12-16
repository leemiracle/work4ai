<!-- source: DeepWiki mcp.deepwiki.com · repo chipsec/chipsec · page 6 Development and Contribution · fetched 2026-11-16 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README](README)
- [README.md](README.md)
- [docs/sphinx/index.rst](docs/sphinx/index.rst)
- [docs/sphinx/start/Contact.rst](docs/sphinx/start/Contact.rst)

</details>



This document provides comprehensive guidance for developers and contributors to the CHIPSEC project, covering the development workflow, contribution process, coding standards, and community resources. It outlines the team structure, communication channels, and technical requirements for participating in CHIPSEC development.

For information about the build system and packaging, see [Build System](#5.1). For details about CI/CD pipelines and testing infrastructure, see [CI/CD and Testing](#5.2).

## Development Workflow and Contribution Process

CHIPSEC follows a standard GitHub-based development workflow with specific requirements for contribution quality and security.

### Contribution Workflow

```mermaid
flowchart TD
    DEV["Developer"] --> FORK["Fork Repository"]
    FORK --> CLONE["Clone Fork Locally"]
    CLONE --> BRANCH["Create Feature Branch"]
    BRANCH --> CODE["Implement Changes"]
    CODE --> TEST["Test Changes"]
    TEST --> COMMIT["Commit with DCO Sign-off"]
    COMMIT --> SIGN["Sign Commit (Required Q3 2025+)"]
    SIGN --> PUSH["Push to Fork"]
    PUSH --> PR["Create Pull Request"]
    PR --> REVIEW["Code Review Process"]
    REVIEW --> CI["CI/CD Pipeline"]
    CI --> MERGE["Merge to Main"]
    
    REVIEW --> FEEDBACK["Address Feedback"]
    FEEDBACK --> CODE
    CI --> CIFIX["Fix CI Issues"]
    CIFIX --> CODE
```

**Contribution Requirements Workflow**

Sources: [README.md:1-18](), [CONTRIBUTING.md:1-59]()

### Signed Commits and DCO Requirements

CHIPSEC has evolving requirements for contribution verification:

| Requirement | Timeline | Description |
|-------------|----------|-------------|
| DCO Sign-off | Current | All commits must include `Signed-off-by` line |
| GPG/SSH/S/MIME Signed Commits | Q3 2025+ | All commits must be cryptographically signed |

The Developer Certificate of Origin (DCO) certification process requires contributors to add a sign-off line to every commit:

```
Signed-off-by: Joe Smith <joe.smith@email.com>
```

This can be automated using `git commit -s` when `user.name` and `user.email` are properly configured.

Sources: [README.md:1-18](), [CONTRIBUTING.md:5-59]()

## Team Structure and Roles

### Core Development Team

```mermaid
graph TB
    subgraph "Leadership"
        ORIGINAL["Original Author<br/>Yuriy Bulygin (@c7zero)"]
    end
    
    subgraph "Current Core Developers"
        SARA["Sara Batllori<br/>(@Sae86)"]
        AARON["Aaron Frinzell<br/>(@frinzell)"]
        NATHANIEL["Nathaniel Mitchell<br/>(@npmitche)"]
        DAN["Dan Scott<br/>(@dscott90)"]
        JUN["Jun Zhou<br/>(@jun2zhou)"]
    end
    
    subgraph "Current Contributors"
        ERIK["Erik Bjorge<br/>(@ErikBjorge)"]
        IGNACIO["Ignacio Hernandez<br/>(@iherna2)"]
        BRENT["Brent Holtsclaw<br/>(@BrentHoltsclaw)"]
        GABRIEL["Gabriel Kerneis<br/>(@kerneis-anssi)<br/>AMD Support"]
    end
    
    subgraph "Previous Contributors"
        PREV["Nick Armour, Oleksandr Bazhaniuk<br/>Jeff Forristal, Andrew Furtak<br/>Oscar Gomez, Mikhail Gorobets<br/>Kevin Jacobs, Moonjung Kyung<br/>John Loucaides, Kevin Sun<br/>Thiébaud Weksteen"]
    end
    
    ORIGINAL --> SARA
    ORIGINAL --> AARON
    ORIGINAL --> NATHANIEL
    ORIGINAL --> DAN
    ORIGINAL --> JUN
```

**Development Team Hierarchy**

Sources: [AUTHORS:1-37]()

### Contribution Types and Responsibilities

| Role | Responsibilities | Access Level |
|------|-----------------|--------------|
| Core Developers | Architecture decisions, code review, release management | Write access to main repository |
| Contributors | Feature implementation, bug fixes, documentation | Pull request based contributions |
| AMD Specialist | AMD platform support, AMD-specific issues | Specialized domain expertise |
| Previous Contributors | Historical knowledge, occasional consultation | Alumni status |

Sources: [AUTHORS:8-33]()

## Communication Channels and Community

### Primary Communication Channels

```mermaid
graph LR
    subgraph "Development Channels"
        GITHUB["GitHub Issues<br/>github.com/chipsec/chipsec/issues"]
        PR["Pull Requests<br/>github.com/chipsec/chipsec/pulls"]
        EMAIL["Email<br/>chipsec@intel.com"]
    end
    
    subgraph "Community Channels"
        DISCORD["Discord Server<br/>discord.gg/NvxdPe8RKt"]
        MAILING["Mailing List<br/>oe-chipsec@lists.linux.dev"]
        TWITTER_R["Twitter Releases<br/>@ChipsecR"]
        TWITTER_G["Twitter General<br/>@Chipsec"]
    end
    
    subgraph "Specialized Support"
        AMD["AMD Support<br/>Gabriel.Kerneis@ssi.gouv.fr"]
    end
    
    GITHUB --> DISCORD
    PR --> MAILING
    EMAIL --> AMD
```

**Communication Channel Architecture**

Sources: [README.md:52-70](), [docs/sphinx/start/Contact.rst:1-33]()

### Contact Information and Support

| Channel | Purpose | Address/Link |
|---------|---------|--------------|
| GitHub Issues | Bug reports, feature requests | github.com/chipsec/chipsec/issues |
| GitHub Pull Requests | Code contributions | github.com/chipsec/chipsec/pulls |
| Email | General questions, suggestions | chipsec@intel.com |
| Discord | Real-time community discussion | discord.gg/NvxdPe8RKt |
| Mailing List | Technical discussions | oe-chipsec@lists.linux.dev |
| Twitter (Releases) | Release announcements | @ChipsecR |
| Twitter (General) | General project updates | @Chipsec |
| AMD Support | AMD-specific issues | Gabriel.Kerneis@ssi.gouv.fr |

Sources: [README.md:55-70](), [docs/sphinx/start/Contact.rst:6-32]()

## Development Environment and Standards

### Development Setup Requirements

CHIPSEC development requires understanding of the multi-layered architecture and cross-platform compatibility requirements:

```mermaid
graph TB
    subgraph "Development Environment"
        OS["Operating System<br/>Windows/Linux/UEFI"]
        PYTHON["Python Environment<br/>Package Dependencies"]
        KERNEL["Kernel Development<br/>Driver Compilation"]
        TOOLS["Development Tools<br/>Git, Compilers"]
    end
    
    subgraph "Code Organization"
        CORE["Core Framework<br/>chipsec/"]
        MODULES["Security Modules<br/>chipsec/modules/"]
        HAL["Hardware Abstraction<br/>chipsec/hal/"]
        HELPERS["OS Helpers<br/>chipsec/helper/"]
        DRIVERS["Kernel Drivers<br/>drivers/"]
    end
    
    subgraph "Documentation"
        SPHINX["Sphinx Documentation<br/>docs/sphinx/"]
        MANUAL["User Manual<br/>chipsec-manual.pdf"]
        INLINE["Inline Documentation<br/>Docstrings"]
    end
    
    OS --> PYTHON
    PYTHON --> KERNEL
    KERNEL --> TOOLS
    
    TOOLS --> CORE
    CORE --> MODULES
    MODULES --> HAL
    HAL --> HELPERS
    HELPERS --> DRIVERS
    
    DRIVERS --> SPHINX
    SPHINX --> MANUAL
    MANUAL --> INLINE
```

**Development Environment Architecture**

### Version Control and Release Management

CHIPSEC follows semantic versioning with specific conventions:

| Version Component | Purpose | Change Trigger |
|------------------|---------|----------------|
| Major | Breaking changes | API/architecture changes |
| Minor | Feature additions | New modules, argument changes |
| Patch | Bug fixes | Compatibility fixes |

The project maintains backward compatibility within minor versions, with breaking changes reserved for major version updates.

Sources: [README.md:36-41]()

## Licensing and Legal Requirements

### License Structure

CHIPSEC is licensed under GNU General Public License version 2 (GPL-2.0), which requires:

- Source code availability for all distributions
- Derivative works must be GPL-2.0 licensed
- No warranty or liability protection
- Attribution to original authors required

### Legal Compliance Requirements

| Requirement | Description | Implementation |
|-------------|-------------|----------------|
| GPL-2.0 Compliance | All code must be GPL-2.0 compatible | License headers in source files |
| DCO Sign-off | Developer Certificate of Origin | `Signed-off-by` in commit messages |
| Signed Commits | Cryptographic verification (Q3 2025+) | GPG/SSH/S/MIME signatures |
| Attribution | Credit to original authors | AUTHORS file maintenance |

Sources: [LICENSE:1-339](), [CONTRIBUTING.md:13-59]()

## Testing and Quality Assurance

### Testing Requirements

Contributors must ensure their changes pass all existing tests and add appropriate tests for new functionality. The testing process includes:

- Unit tests for new modules and functions
- Integration tests for hardware abstraction layers
- Cross-platform compatibility verification
- Security assessment module validation

### Code Quality Standards

CHIPSEC maintains high code quality through:

- Consistent coding style and formatting
- Comprehensive documentation requirements
- Security-focused code review process
- Automated testing and validation

For detailed information about the automated testing infrastructure, see [CI/CD and Testing](#5.2).

Sources: [docs/sphinx/index.rst:85-103]()

## Contribution Process and Guidelines

### Pull Request Process

1. **Preparation**: Fork repository and create feature branch
2. **Development**: Implement changes with appropriate tests
3. **Documentation**: Update relevant documentation
4. **Commit**: Use DCO sign-off with descriptive messages
5. **Submission**: Create pull request with detailed description
6. **Review**: Address feedback from core developers
7. **Integration**: Merge after approval and CI validation

### Code Review Criteria

| Aspect | Requirements |
|--------|-------------|
| Functionality | Correct implementation of intended features |
| Security | No introduction of security vulnerabilities |
| Compatibility | Cross-platform compatibility maintained |
| Documentation | Adequate inline and external documentation |
| Testing | Appropriate test coverage for new code |
| Style | Consistent with existing codebase standards |

Sources: [docs/sphinx/start/Contact.rst:8-10](), [CONTRIBUTING.md:1-59]()