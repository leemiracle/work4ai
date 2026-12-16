<!-- source: DeepWiki mcp.deepwiki.com · repo mootdx/mootdx · page 5 Development and Deployment · fetched 2026-11-12 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.drone.yml](.drone.yml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [docs/history.md](docs/history.md)
- [pyproject.toml](pyproject.toml)
- [scripts/fabfile.py](scripts/fabfile.py)

</details>



This page provides information for developers who want to contribute to or modify the mootdx library. It covers the development environment setup, development workflow, build and packaging process, continuous integration and deployment pipeline, and repository management.

For information about using the mootdx library in your applications, please refer to [Python API](#3.2).

## Development Environment Setup

### Prerequisites

- Python 3.8 or later
- Git
- Poetry (for dependency management and packaging)
- Make (optional, for running Makefile commands)

### Setting Up the Development Environment

The repository uses Poetry for dependency management. To set up the development environment:

1. Clone the repository:
   ```bash
   git clone https://github.com/mootdx/mootdx.git
   cd mootdx
   ```

2. Install dependencies using Poetry:
   ```bash
   poetry install --sync
   ```

   Alternatively, you can use the Makefile:
   ```bash
   make prepare
   ```

The `prepare` command in the Makefile performs the following operations:
- Cleans build artifacts, Python cache files, and test artifacts
- Configures Git user settings
- Installs all dependencies

Sources: [Makefile:93-94](), [pyproject.toml:69-70]()

## Project Structure

### Development Environment Architecture

```mermaid
flowchart TD
    subgraph "Development Tools"
        poetry["Poetry\n(Dependency Management)"]
        pytest["pytest\n(Testing)"]
        ruff["ruff\n(Linting)"]
        commitizen["commitizen\n(Versioning)"]
        black["black\n(Formatting)"]
        make["Makefile\n(Task Runner)"]
        poe["Poethepoet\n(Task Runner)"]
    end

    subgraph "Build Process"
        clean["clean\n(Remove Artifacts)"]
        build["build\n(Package Code)"]
        test["test\n(Run Tests)"]
        lint["lint\n(Check Code Quality)"]
        publish["publish\n(PyPI Release)"]
    end

    subgraph "Deployment"
        cicd["Drone CI/CD"]
        docker["Docker"]
        pypi["PyPI Repository"]
    end

    poetry --> build
    poetry --> publish
    make --> clean
    make --> test
    make --> build
    make --> publish
    make --> lint
    poe --> test
    poe --> lint
    poe --> build
    poe --> publish
    
    test --> pytest
    lint --> ruff
    
    clean --> build
    build --> publish
    test --> publish
    
    publish --> pypi
    cicd --> test
    cicd --> publish
    docker --> build
```

Sources: [pyproject.toml:25-82](), [Makefile:1-135]()

## Development Workflow

### Testing

The project uses pytest for testing. To run tests:

```bash
poetry run pytest
```

Or using the Makefile:

```bash
make test
```

To run tests with coverage:

```bash
make cov
```

Sources: [Makefile:69-70](), [pyproject.toml:73]()

### Code Linting and Formatting

The project uses ruff for linting and black for formatting:

For linting:
```bash
poetry run ruff check ./mootdx/*.py
```

Or using the poe task:
```bash
poetry run poe lint
```

For formatting (using the Makefile):
```bash
make fmt
```

Sources: [Makefile:60-67](), [pyproject.toml:74]()

### Git Workflow and Repository Management

The project is synchronized across multiple Git repositories:
- origin (primary repository)
- github (GitHub mirror)
- gitee (Gitee mirror)

To sync changes across all repositories:

```bash
make sync
```

To pull from all repositories:

```bash
make pull
```

To push to all repositories:

```bash
make push
```

```mermaid
flowchart LR
    subgraph "Local Repository"
        local["Local Git Repository"]
    end
    
    subgraph "Remote Repositories"
        origin["Origin Repository"]
        github["GitHub Repository"]
        gitee["Gitee Repository"]
    end
    
    local -- "pull" --> origin
    local -- "pull" --> github
    local -- "pull" --> gitee
    
    local -- "push" --> origin
    local -- "push" --> github
    local -- "push" --> gitee

    sync["make sync"] --> pull["make pull"]
    sync --> push["make push"]
```

Sources: [Makefile:96-104](), [scripts/fabfile.py:15-44]()

## Build and Packaging

The project uses Poetry for building and packaging. 

### Building the Package

To build the package:

```bash
poetry build
```

Or using the poe task:

```bash
poetry run poe dist
```

Or using the Makefile:

```bash
make package
```

This creates both source distribution (.tar.gz) and wheel distribution (.whl) files in the `dist` directory.

Sources: [pyproject.toml:76](), [Makefile:83-85]()

### Version Management

The project uses commitizen for version management and changelog generation. To bump the version:

```bash
poetry run cz bump --yes -ch -cc --increment patch
```

Or using the poe task:

```bash
poetry run poe bump
```

Or using the Makefile:

```bash
make release
```

This command:
1. Increments the version number
2. Updates the version in relevant files
3. Updates the changelog (docs/history.md)
4. Creates a Git tag for the new version

Sources: [pyproject.toml:77](), [Makefile:132-133]()

## Continuous Integration and Deployment

The project uses Drone CI/CD for continuous integration and deployment. The pipeline is defined in the `.drone.yml` file.

### CI/CD Pipeline

```mermaid
flowchart TD
    subgraph "Drone CI/CD Pipeline"
        clone["Clone Repository"]
        test["Run Tests\n(pytest -vs)"]
        publish["Publish to PyPI\n(poetry publish)"]
    end
    
    clone --> test
    
    test --> checkTag{"Is Tag\nPush?"}
    checkTag -- "Yes" --> publish
    checkTag -- "No" --> skip["Skip Publish"]

    publish --> pypi["PyPI Repository"]
```

The CI pipeline includes:
1. A test step that runs pytest
2. A PyPI publishing step that runs only when a tag is pushed

Sources: [.drone.yml:1-54]()

### Publishing to PyPI

To publish to PyPI manually:

```bash
poetry publish --build --skip-existing
```

Or using the Makefile:

```bash
make publish
```

For production releases, the CI/CD pipeline automatically publishes to PyPI when a tag is pushed.

Sources: [pyproject.toml:80](), [Makefile:119-120](), [.drone.yml:12-23]()

## Docker Support

The project includes Docker support for development and deployment. The Dockerfile defines a two-stage build process:

1. Build stage: Builds Python wheels for dependencies
2. Run stage: Installs dependencies from wheels

To build a Docker image:

```bash
make docker
```

This command:
1. Exports dependencies to requirements.txt
2. Builds a Docker image named mootdx:build
3. Creates a squashed image named mootdx:squash

```mermaid
flowchart TD
    subgraph "Docker Build Process"
        requirements["Export Dependencies\nto requirements.txt"]
        build["Build Image\n(mootdx:build)"]
        squash["Create Squashed Image\n(mootdx:squash)"]
    end
    
    requirements --> build
    build --> squash
```

Sources: [Dockerfile:1-47](), [Makefile:122-126]()

## Troubleshooting and Common Tasks

### Cleaning Up the Development Environment

To remove all build artifacts, Python cache files, and test artifacts:

```bash
make clean
```

This command runs:
- `clean-build`: Removes build directories (build/, dist/, .eggs/, .temp/)
- `clean-pyc`: Removes Python byte code files (*.pyc, *.pyo, __pycache__/)
- `clean-test`: Removes test artifacts (.tox/, .coverage, htmlcov/)

Sources: [Makefile:32-58]()

### Finding the Current Version

To find the current version of the project:

```bash
make version
```

Sources: [Makefile:134-135]()

### Converting Line Endings

If you're working on multiple platforms, you can convert line endings to Unix format:

```bash
make unix
```

Sources: [Makefile:35-39]()

## Conclusion

This page has covered the main aspects of development and deployment for the mootdx library, including setting up the development environment, development workflow, build and packaging, continuous integration and deployment, and Docker support.

For information about the project's history and changelog, see the [history.md](https://github.com/mootdx/mootdx/blob/master/docs/history.md) file.

---

