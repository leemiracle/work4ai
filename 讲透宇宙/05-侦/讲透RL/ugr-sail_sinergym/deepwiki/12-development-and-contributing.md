<!-- source: DeepWiki mcp.deepwiki.com · repo ugr-sail/sinergym · page 12 Development and Contributing · fetched 2026-12-07 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/documentation.md](.github/ISSUE_TEMPLATE/documentation.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [.github/ISSUE_TEMPLATE/improvement.md](.github/ISSUE_TEMPLATE/improvement.md)
- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/workflows/create_pr.yml](.github/workflows/create_pr.yml)
- [.github/workflows/create_release.yml](.github/workflows/create_release.yml)
- [.github/workflows/merge_pr.yml](.github/workflows/merge_pr.yml)
- [.github/workflows/protection.yml](.github/workflows/protection.yml)
- [CITATION.bib](CITATION.bib)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [docs/source/conf.py](docs/source/conf.py)

</details>



This document provides a comprehensive guide for developers who want to contribute to the Sinergym project. It covers the development workflow, code quality standards, testing procedures, documentation requirements, and release processes that ensure the reliability and maintainability of the codebase.

For information about installation and setup, see [Installation and Setup](#2). For details about using CI/CD and deployment infrastructure, see [CI/CD and GitHub Actions](#9.2).

## Development Workflow Overview

The Sinergym project follows a structured development workflow with automated quality checks, testing, and deployment processes. All contributions go through pull requests with mandatory validation steps before being merged into the main branch.

### Pull Request Workflow
```mermaid
flowchart TD
    A["Developer creates PR"] --> B["autopep8-isort-check"]
    A --> C["type-check"]
    A --> D["documentation-check"]
    A --> E["tests"]
    
    B --> F{Format Valid?}
    C --> G{Types Valid?}
    D --> H{Docs Valid?}
    E --> I{Tests Pass?}
    
    F -->|No| J["❌ PR Blocked"]
    G -->|No| J
    H -->|No| J
    I -->|No| J
    
    F -->|Yes| K["✅ All Checks Pass"]
    G -->|Yes| K
    H -->|Yes| K
    I -->|Yes| K
    
    K --> L["PR Ready for Review"]
    L --> M["Maintainer Review"]
    M --> N["PR Merged to main"]
    
    N --> O["apply-autopep8-isort"]
    N --> P["apply-documentation"]
    N --> Q["tests"]
    N --> R["update-dockerhub"]
    
    O --> S["Auto-format fixes"]
    P --> T["Deploy GitHub Pages"]
    Q --> U["CodeCov upload"]
    R --> V["Docker Hub update"]
```

Sources: [.github/workflows/create_pr.yml:1-128](), [.github/workflows/merge_pr.yml:1-162]()

### Post-Merge Automation Pipeline
```mermaid
flowchart LR
    A["main branch push"] --> B["apply-autopep8-isort"]
    B --> C["apply-documentation"]
    B --> D["tests"]
    B --> E["update-dockerhub"]
    
    C --> F["sphinx-multiversion"]
    F --> G["GitHub Pages deploy"]
    
    D --> H["Docker build test"]
    H --> I["pytest execution"]
    I --> J["CodeCov upload"]
    
    E --> K["Docker build latest"]
    K --> L["Docker build latest-lite"]
    L --> M["Docker Hub push"]
```

Sources: [.github/workflows/merge_pr.yml:48-162]()

## Code Quality Standards

Sinergym enforces strict code quality standards through automated tools and checks. All code must pass these validations before being accepted.

### Code Formatting and Style

The project uses `autopep8` and `isort` for consistent code formatting:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `autopep8` | PEP 8 compliance | `--aggressive --aggressive --recursive` |
| `isort` | Import sorting | Default configuration |
| `pytype` | Static type checking | Excludes import errors |

### Quality Check Pipeline
```mermaid
flowchart TD
    A["Code Submission"] --> B["autopep8 check"]
    A --> C["isort check"]
    A --> D["pytype check"]
    
    B --> E{PEP 8 compliant?}
    C --> F{Imports sorted?}
    D --> G{Type annotations valid?}
    
    E -->|No| H["❌ Format errors"]
    F -->|No| I["❌ Import errors"]
    G -->|No| J["❌ Type errors"]
    
    E -->|Yes| K["✅ Code Quality Passed"]
    F -->|Yes| K
    G -->|Yes| K
    
    H --> L["Auto-fix on merge"]
    I --> L
```

Sources: [.github/workflows/create_pr.yml:30-70](), [.github/workflows/merge_pr.yml:29-46]()

Poetry is used for dependency management with separate dependency groups:
- `format`: autopep8, isort
- `typing`: pytype
- `doc`: documentation dependencies
- `test`: testing dependencies

Sources: [.github/workflows/create_pr.yml:27-28](), [.github/workflows/merge_pr.yml:30]()

## Testing Infrastructure

The project uses Docker-based testing to ensure consistency across environments. Tests are executed using `pytest` with coverage reporting.

### Test Execution Process
```mermaid
flowchart TD
    A["Docker build"] --> B["sinergym:latest"]
    A --> C["sinergym:latest-lite"]
    
    B --> D["Full test suite"]
    C --> E["Core test suite"]
    
    D --> F["pytest -vv --cov sinergym"]
    E --> F
    
    F --> G["coverage.xml"]
    G --> H["CodeCov upload"]
    
    B --> I["Docker Hub push"]
    C --> I
```

The testing process involves:
1. Building Docker containers with different dependency sets
2. Running pytest with coverage analysis
3. Uploading coverage reports to CodeCov
4. Publishing successful builds to Docker Hub

Sources: [.github/workflows/create_pr.yml:123-127](), [.github/workflows/merge_pr.yml:112-127]()

## Documentation Requirements

Documentation is built using Sphinx with multiple extensions and deployed automatically to GitHub Pages.

### Documentation Build Process

The documentation system uses:
- **Sphinx** with `sphinx_rtd_theme`
- **sphinx-multiversion** for version management
- **nbsphinx** for Jupyter notebook integration
- **sphinx.ext.autodoc** for API documentation
- **sphinxcontrib.spelling** for spell checking

```mermaid
flowchart TD
    A["docs/source/**"] --> B["Documentation change detected"]
    B --> C["Install dependencies"]
    C --> D["sphinx-build HTML"]
    C --> E["sphinx-build spelling"]
    C --> F["sphinx-multiversion"]
    
    D --> G{Build successful?}
    E --> H{Spelling check passed?}
    F --> I["Multi-version docs"]
    
    G -->|Yes| I
    H -->|Yes| I
    
    I --> J["GitHub Pages deployment"]
    
    G -->|No| K["❌ Build failed"]
    H -->|No| L["❌ Spelling errors"]
```

Key documentation configuration:
- Version whitelist: `r'^v\d+\.\d+\.0$'` for tags, `r'main'` for branches  
- Mock imports for external dependencies
- Custom CSS and logo styling
- Global sidebar with search functionality

Sources: [.github/workflows/create_pr.yml:100-113](), [.github/workflows/merge_pr.yml:86-101](), [docs/source/conf.py:66-85]()

## Release Process

Releases are managed through GitHub releases with automated Docker container building and PyPI publishing.

### Release Workflow
```mermaid
flowchart TD
    A["GitHub Release Created"] --> B["Get release tag"]
    B --> C["Build Docker images"]
    
    C --> D["sinergym:TAG"]
    C --> E["sinergym:TAG-lite"]
    
    D --> F["Docker Hub push"]
    E --> F
    
    A --> G["Poetry build"]
    G --> H["PyPI publish"]
    
    F --> I["Release Complete"]
    H --> I
```

The release process includes:
1. **Docker containers**: Both full (`extras`) and lite (`test`) versions
2. **PyPI publishing**: Using trusted publishing with OIDC tokens
3. **Version tagging**: Following semantic versioning pattern

Release requirements:
- Must not be a pre-release
- Requires `DOCKER_USER` and `DOCKER_PASSWORD` secrets
- Uses Poetry for package building
- Automated PyPI publishing with `pypa/gh-action-pypi-publish`

Sources: [.github/workflows/create_release.yml:1-88]()

## Issue Templates and Community Guidelines

The project provides structured templates for community contributions and maintains clear guidelines for collaboration.

### Issue Types and Templates

| Issue Type | Template | Purpose |
|------------|----------|---------|
| Bug Report | `bug-report.md` | Report functionality issues |
| Feature Request | `feature-request.md` | Propose new features |
| Enhancement | `improvement.md` | Suggest improvements |
| Documentation | `documentation.md` | Report documentation issues |
| Question | `question.md` | Ask usage questions |

Each template includes:
- Clear description fields
- Required system information
- Reproduction steps (for bugs)
- Checklist for contributors
- Markdown formatting guidelines

Sources: [.github/ISSUE_TEMPLATE/bug-report.md:1-59](), [.github/ISSUE_TEMPLATE/feature-request.md:1-38](), [.github/ISSUE_TEMPLATE/improvement.md:1-45]()

### Security and Protection

For forked repositories, additional security measures are in place:

```mermaid
flowchart TD
    A["Forked PR"] --> B["Check changed files"]
    B --> C{Workflow changes?}
    B --> D{Test changes?}
    
    C -->|Yes| E["❌ Block - Contact admin"]
    D -->|Yes| F["⚠️ Warning issued"]
    
    C -->|No| G["✅ Continue"]
    D -->|No| G
```

This prevents unauthorized workflow modifications while allowing legitimate test contributions.

Sources: [.github/workflows/protection.yml:1-33]()

## Development Environment Setup

To contribute to Sinergym, developers should:

1. **Fork the repository** and create a feature branch
2. **Set up Poetry** for dependency management
3. **Install development dependencies**:
   ```bash
   poetry install --with format,typing,doc,test
   ```
4. **Use pre-commit hooks** for local validation
5. **Follow the code quality standards** outlined above
6. **Write tests** for new functionality
7. **Update documentation** as needed

The project maintains a `CODE_OF_CONDUCT.md` that establishes community standards for respectful collaboration and professional behavior.

Sources: [CODE_OF_CONDUCT.md:1-132]()

## Citation and Attribution

Contributors should be aware that Sinergym is an academic project with published research. The project provides a citation file for proper attribution:

```bibtex
@article{campoy2024sinergym,
  title     = {Sinergym--A virtual testbed for building energy optimization with Reinforcement Learning},
  author    = {Campoy-Nieves, Alejandro and Manjavacas, Antonio and Jim{\'e}nez-Raboso, Javier and Molina-Solana, Miguel and G{\'o}mez-Romero, Juan},
  journal   = {Energy and Buildings},
  pages     = {115075},
  year      = {2024},
  publisher = {Elsevier}
}
```

Sources: [CITATION.bib:1-8]()

---

