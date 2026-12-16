<!-- source: DeepWiki mcp.deepwiki.com · repo EpistasisLab/tpot · page 8 Contributing to TPOT · fetched 2026-11-19 -->

# Contributing to TPOT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [docs/assets/favicon.ico](docs/assets/favicon.ico)
- [docs/contribute.md](docs/contribute.md)
- [docs/requirements_docs.txt](docs/requirements_docs.txt)
- [docs/scripts/build_mkdocs.sh](docs/scripts/build_mkdocs.sh)

</details>



This page provides a comprehensive guide for developers who want to contribute to the TPOT (Tree-based Pipeline Optimization Tool) project. It covers the development setup, contribution workflow, documentation system, and code standards.

For installation instructions, see [Installation & Setup](#2).

## Table of Contents

## Project Layout and Structure

The TPOT repository is organized with a clear structure to help contributors navigate the codebase effectively.

```mermaid
graph TD
    subgraph "Repository Structure"
        Main["main branch"]
        Dev["development branch"]
        
        Main --- |"Stable release"| MainCode["TPOT code"]
        Dev --- |"Development version"| DevCode["TPOT code"]
        
        subgraph "Directory Structure"
            Code["tpot/ (Main code)"]
            Docs["docs/ (Documentation)"]
            DocsSrc["docs_sources/ (Doc sources)"]
            Tests["tests.py (Unit tests)"]
            Images["images/ (Documentation images)"]
            Tutorials["tutorials/ (TPOT tutorials)"]
        end
    end
```

Sources: [docs/contribute.md:9-22]()

Key directories include:

- `tpot/`: Contains all source code for the TPOT package
- `docs_sources/`: Documentation source files
- `docs/`: Generated documentation files
- `tests.py`: Unit tests for TPOT
- `images/`: Documentation images
- `tutorials/`: Tutorial notebooks and examples

**Note**: All code changes should be sent to the `development` branch, while the `main` branch contains the latest stable release.

## Contribution Workflow

Contributing to TPOT follows a standard GitHub fork-and-pull-request workflow.

```mermaid
flowchart TD
    User["Contributor"] -->|"1. Fork"| Fork["Personal Fork"]
    Fork -->|"2. Clone"| Local["Local Repository"]
    Local -->|"3. Create branch"| Branch["my-contribution branch"]
    Branch -->|"4. Make changes"| Changes["Code Changes"]
    Changes -->|"5. Run tests"| Test["pytest"]
    Test -->|"6. Commit"| Commit["Git Commit"]
    Commit -->|"7. Push"| Push["Push to Fork"]
    Push -->|"8. Create PR to dev branch"| PR["Pull Request"]
    PR -->|"9. CI tests run"| CI["Continuous Integration"]
    CI -->|"10. Maintainer review"| Review["Code Review"]
    Review -->|"11. Merge"| Merge["Merge to development"]
```

Sources: [docs/contribute.md:23-66]()

### Step-by-Step Contribution Guide

1. **Fork the repository**: Go to the [TPOT repository](https://github.com/EpistasisLab/tpot) and click the "Fork" button to create your own copy.

2. **Clone your fork**:
   ```bash
   git clone git@github.com:YourUsername/tpot.git
   cd tpot
   ```

3. **Create a branch for your changes**:
   ```bash
   git checkout -b my-contribution
   ```

4. **Set up your development environment**: Ensure you're working in a virtual environment without TPOT installed:
   ```bash
   conda create -n tpot-dev python=3.10
   conda activate tpot-dev
   pip install pytest
   ```

5. **Make your changes**: Implement your feature or fix the bug.

6. **Run tests**: Ensure all tests pass before submitting your changes:
   ```bash
   pytest
   ```

7. **Commit and push your changes**:
   ```bash
   git add modified_files
   git commit -m "Description of changes"
   git push -u origin my-contribution
   ```

8. **Create a pull request**: Go to your fork on GitHub and click "Pull Request" to submit your changes to the `dev` branch (not `main`).

Sources: [docs/contribute.md:23-66]()

## Pre-submission Checklist

Before submitting your pull request, ensure you've completed these steps:

- [ ] Updated documentation for any changes
- [ ] Updated the README if necessary
- [ ] Added or updated unit tests
- [ ] Added proper docstrings and comments to your code
- [ ] Verified that any new dependencies are easy to install via pip or Anaconda

Sources: [docs/contribute.md:67-93]()

## Documentation System

TPOT uses MkDocs with the Material theme for documentation, with automated builds via GitHub Actions.

```mermaid
flowchart TD
    subgraph "Documentation System"
        Sources["Documentation Sources"]
        Scripts["Build Scripts"]
        Config["MkDocs Configuration"]
        GHActions["GitHub Actions Workflow"]
        
        Sources -->|"build_docs_sources.sh"| ProcessedSources["Processed Sources"]
        ProcessedSources -->|"build_mkdocs.sh"| Config
        Config -->|"mike deploy"| Deployment["Documentation Deployment"]
        GHActions -->|"Triggers on push to main"| BuildProcess["Documentation Build Process"]
        BuildProcess --> Scripts
        Scripts --> Deployment
    end
    
    subgraph "Documentation Tools"
        MkDocs["MkDocs"]
        Material["Material Theme"]
        Mike["Mike (versioning)"]
        Jupyter["MkDocs-Jupyter"]
        Docstrings["MkDocstrings"]
        
        MkDocs --- Material
        MkDocs --- Mike
        MkDocs --- Jupyter
        MkDocs --- Docstrings
    end
    
    Deployment -->|"Published to"| GHPages["GitHub Pages"]
```

Sources: [.github/workflows/docs.yml:1-77](), [docs/scripts/build_mkdocs.sh:1-130](), [docs/requirements_docs.txt:1-10]()

### Documentation Dependencies

The documentation system requires several Python packages:

- `mkdocs`: Documentation generator
- `mkdocs-material`: Material theme for MkDocs
- `mike`: Versioning for MkDocs
- `mkdocs-jupyter`: Jupyter notebook integration
- `mkdocstrings`: API documentation from docstrings
- `nbconvert`: Convert Jupyter notebooks to HTML

Sources: [docs/requirements_docs.txt:1-10]()

### Documentation Workflow

1. Documentation source files are stored in `docs_sources/`
2. When changes are pushed to the `main` branch, GitHub Actions triggers the documentation build
3. The build process:
   - Installs dependencies
   - Processes documentation sources
   - Builds the MkDocs configuration
   - Deploys the latest documentation
   - Sets up version aliases

Sources: [.github/workflows/docs.yml:1-77]()

## Writing Documentation

When contributing to TPOT, follow these documentation standards:

1. **API Documentation**: Use NumPy-style docstrings for classes and functions:
   ```python
   def function_name(param1, param2):
       """Short description of function.
       
       Longer description explaining details.
       
       Parameters
       ----------
       param1 : type
           Description of parameter
       param2 : type
           Description of parameter
           
       Returns
       -------
       return_type
           Description of return value
       """
   ```

2. **Tutorials**: Create Jupyter notebooks in the `tutorials/` directory for examples and use cases.

3. **General Documentation**: Add markdown files to `docs_sources/` for conceptual documentation.

## Code Standards

When contributing to TPOT:

1. **Code Style**: Follow PEP 8 guidelines for Python code.

2. **Testing**: Add unit tests for new features or bug fixes.

3. **Dependencies**: Minimize external dependencies; ensure they are widely available and easy to install.

4. **Compatibility**: Ensure compatibility with scikit-learn and keep interfaces consistent with scikit-learn standards.

## Release Process

TPOT releases follow this general workflow:

1. Features and fixes are developed on the `development` branch
2. When ready for release, changes are merged to the `main` branch
3. Documentation is updated and deployed
4. A new version tag is created and the package is published to PyPI

## Getting Help

If you need help or have questions about contributing to TPOT:

1. Check existing issues on the [GitHub repository](https://github.com/EpistasisLab/tpot/issues)
2. Create a new issue for specific questions
3. Reach out to the maintainers through GitHub

Sources: [docs/contribute.md:1-94]()

---

