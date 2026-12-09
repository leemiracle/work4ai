<!-- source: DeepWiki mcp.deepwiki.com · repo fairlearn/fairlearn · page 5 Development and Contribution · fetched 2026-11-28 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.rst](README.rst)
- [docs/README.md](docs/README.md)
- [docs/_static/css/hide_links.css](docs/_static/css/hide_links.css)
- [docs/about/maintainers.rst](docs/about/maintainers.rst)
- [docs/conf.py](docs/conf.py)
- [docs/contributor_guide/contributing_documentation.rst](docs/contributor_guide/contributing_documentation.rst)
- [docs/contributor_guide/development_process.rst](docs/contributor_guide/development_process.rst)
- [docs/contributor_guide/release.rst](docs/contributor_guide/release.rst)
- [docs/templates/edit-example-link.html](docs/templates/edit-example-link.html)
- [docs/user_guide/installation_and_version_guide/installation_guide.rst](docs/user_guide/installation_and_version_guide/installation_guide.rst)
- [requirements-dev.txt](requirements-dev.txt)
- [scripts/_utils.py](scripts/_utils.py)
- [scripts/build_wheels.py](scripts/build_wheels.py)
- [scripts/generate_maintainers_table.py](scripts/generate_maintainers_table.py)
- [scripts/process_readme.py](scripts/process_readme.py)
- [scripts/set-variable-from-file.ps1](scripts/set-variable-from-file.ps1)
- [setup.py](setup.py)

</details>



This page provides comprehensive guidance for developers who want to contribute to the Fairlearn project. It covers the development environment setup, contribution workflow, documentation, testing, and continuous integration processes. For information about the documentation system specifically, see [Documentation System](#5.1). For details about CI/CD workflows, see [CI/CD Workflows](#5.2).

## Development Philosophy and Process

Fairlearn follows the GitHub flow model for development. All contributions are made through pull requests to the `main` branch. The project emphasizes code quality through automated testing, comprehensive documentation, and adherence to coding standards.

**Development Workflow**

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Fork"]
    B --> C["Create Feature Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Submit Pull Request"]
    F --> G["Automated Tests Run"]
    G --> H["Code Review"]
    H --> I["Address Feedback"]
    I --> J["Merge to main"]
```

Sources: [docs/contributor_guide/development_process.rst:6-32]()

## Setting Up the Development Environment

### Installation Instructions

To set up your development environment:

1. Fork the repository and clone it locally:
   ```bash
   git clone git@github.com:YourLogin/fairlearn.git
   cd fairlearn
   ```

2. (Optional but recommended) Create a virtual environment:
   ```bash
   conda create --name fairlearn python=3.12
   conda activate fairlearn
   ```

3. Install in editable mode:
   ```bash
   pip install -e .
   ```

4. Install development dependencies and run tests:
   ```bash
   python ./scripts/install_requirements.py --pinned False
   python -m pytest -s ./test/unit
   ```

Sources: [docs/contributor_guide/development_process.rst:34-92]()

### Dependency Management

Fairlearn uses two main requirements files:

1. `requirements.txt` - Core package dependencies consumed by `setup.py`
2. `requirements-dev.txt` - Development dependencies (testing, linting, documentation)

The helper script `scripts/install_requirements.py` can install both sets of dependencies.

```mermaid
flowchart TD
    A["requirements.txt"] --> B["setup.py"]
    B --> C["Fairlearn Package"]
    D["requirements-dev.txt"] --> E["Development Environment"]
    E --> F["Testing Tools"]
    E --> G["Documentation Tools"]
    E --> H["Linting Tools"]
```

Sources: [requirements-dev.txt:1-45](), [docs/contributor_guide/development_process.rst:93-113](), [setup.py:12-15]()

## Contributing Pull Requests

### Finding Issues to Work On

Look for issues labeled:
- "help wanted" - Issues needing external contributors
- "good first issue" - Suitable for first-time contributors
- "easy" - Requires moderate effort and experience

### Contributing Process

```mermaid
flowchart TD
    A["Find Issue"] --> B["Fork Repository"]
    B --> C["Clone Fork"]
    C --> D["Set Up Environment"]
    D --> E["Add upstream remote"]
    E --> F["Create Branch"]
    F --> G["Implement Solution"]
    G --> H["Write Tests"]
    H --> I["Update Documentation"]
    I --> J["Run Tests Locally"]
    J --> K["Push Changes"]
    K --> L["Open Pull Request"]
```

1. Add the upstream remote to keep your fork in sync:
   ```bash
   git remote add upstream git@github.com:fairlearn/fairlearn.git
   ```

2. (Optional) Install pre-commit hooks to ensure code quality:
   ```bash
   pip install pre-commit
   pre-commit install
   ```

3. Create a branch, implement your changes, and submit a pull request.

4. Fill out the pull request template with all required information.

Sources: [docs/contributor_guide/development_process.rst:114-207]()

## Testing

### Running Tests Locally

Tests should be added for all new code paths or features in the `test` directory. To run tests locally:

```bash
python -m pytest test/unit
```

### Understanding CI Test Failures

Pull requests trigger automated tests through:
- Azure DevOps
- GitHub Actions
- CircleCI

To investigate failures, check the logs in the "Checks" tab of your pull request. To run the same tests locally, find the corresponding pipeline definition in the `devops` directory.

Sources: [docs/contributor_guide/development_process.rst:209-225]()

## Documentation Conventions

Documentation should follow these guidelines:

1. Docstrings should follow the [numpydoc format](https://numpydoc.readthedocs.io/en/latest/format.html)
2. Code changes should include updates to relevant documentation
3. Changes to APIs should be documented in the version guide

```mermaid
flowchart TD
    A["Documentation"] --> B["Code Docstrings"]
    A --> C["User Guides"]
    A --> D["API Reference"]
    A --> E["Example Notebooks"]
    
    B --> B1["numpydoc Format"]
    
    C --> C1["Installation"]
    C --> C2["User Guide"]
    C --> C3["Contributor Guide"]
    
    D --> D1["Auto-generated from Docstrings"]
    
    E --> E1["Tutorials"]
    E --> E2["How-to Examples"]
```

Sources: [docs/contributor_guide/contributing_documentation.rst:1-121](), [docs/contributor_guide/development_process.rst:18-32]()

## Building and Testing Documentation

To build the documentation website locally:

```bash
python -m sphinx -v -b html -n -j auto docs docs/_build/html
```

Or use the shortcut:

```bash
make doc
```

You can then view the generated HTML files in your browser:

```bash
# Replace 'start' with 'open' for MacOS or 'xdg-open' for Linux
start docs/_build/html/index.html
```

Sources: [docs/contributor_guide/contributing_documentation.rst:32-89]()

## Release Process

The release process involves these key steps:

```mermaid
flowchart TD
    A["Update Maintainers List"] --> B["Update Version Notes"]
    B --> C["Create Release Branch"]
    C --> D["Update Version in __init__.py"]
    D --> E["Run Release Wheel Workflow"]
    E --> F["Place Annotated Tag"]
    F --> G["Push Tag to GitHub"]
    G --> H["Draft GitHub Release"]
    H --> I["Update Version on main Branch"]
```

1. Ensure maintainers list is current by running:
   ```bash
   python scripts/generate_maintainers_table.py
   ```

2. Check and update version guide documentation

3. For non-patch releases, create a release branch:
   ```bash
   git checkout -b release/v<x.y>.X
   git push -u origin release/v<x.y>.X
   ```

4. Update version in `__init__.py` to `x.y.z`

5. Run the Release Wheel workflow on GitHub

6. Tag the release:
   ```bash
   git tag -a v<x.y.z> -m "v<x.y.z> release"
   git push origin v<x.y.z>
   ```

7. Draft a new release on GitHub

8. Update version on `main` branch to prepare for next development cycle

Sources: [docs/contributor_guide/release.rst:1-86]()

## Project Maintainers

The Fairlearn project is maintained by a dedicated team of contributors. The current maintainers are:

- Adrin Jalali
- Hilde Weerts
- Michael Madaio
- Miro Dudik
- Richard Edgar
- Roman Lutz
- Allie Saizan
- Tamara Atanasoska
- Tahar Allouche

You can find the most up-to-date list of maintainers in the [scripts/generate_maintainers_table.py:13-23]() file or by viewing the [maintainers page](https://fairlearn.org/main/about/index.html).

Sources: [scripts/generate_maintainers_table.py:13-23](), [docs/about/maintainers.rst:1-45]()

## Important Files and Directories

| File/Directory | Purpose |
|----------------|---------|
| `requirements.txt` | Core package dependencies |
| `requirements-dev.txt` | Development dependencies |
| `setup.py` | Package installation configuration |
| `docs/` | Documentation source files |
| `devops/` | CI pipeline definitions |
| `test/` | Test suite |
| `scripts/` | Utility scripts for development |
| `.github/workflows/` | GitHub Actions configuration |

Sources: [.gitignore:1-131](), [setup.py:1-43](), [requirements-dev.txt:1-45]()

## Getting Help

If you encounter issues during development:

- Submit questions on [Stack Overflow with tag "fairlearn"](https://stackoverflow.com/questions/tagged/fairlearn)
- Join the [Discord community](https://discord.gg/R22yCfgsRn) and use the `#development` channel
- For documentation build issues, mention `@fairlearn/fairlearn-maintainers` in your pull request

Sources: [README.rst:111-121](), [docs/contributor_guide/contributing_documentation.rst:91-96]()

---

