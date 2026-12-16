<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/omniglue · page 5 Development and Contributing · fetched 2026-11-24 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This page provides information for developers who want to contribute to the OmniGlue project. It covers the repository structure, development setup, contribution workflow, and guidelines for making effective contributions. For information about using OmniGlue in your own applications, see [API Reference](#3).

## Repository Structure

OmniGlue is organized as a Python package with a clear separation of code, models, and resources. Understanding this structure is essential for effective contributions.

```mermaid
graph TD
    Root["omniglue/"] --> SRC["src/"]
    Root --> RES["res/"]
    Root --> Models["models/"]
    Root --> Scripts["*.py scripts"]
    Root --> Docs["Documentation files"]
    
    SRC --> OMNI["omniglue/"]
    
    OMNI --> INIT["__init__.py<br/>(Exports OmniGlue class)"]
    OMNI --> EXTRACT["omniglue_extract.py<br/>(Core implementation)"]
    OMNI --> UTILS["utils.py<br/>(Visualization tools)"]
    
    Models --> SP_MODEL["SuperPoint Model<br/>(sp_v6)"]
    Models --> DINO_MODEL["DINOv2 Model<br/>(dinov2_vitb14_pretrain.pth)"]
    Models --> OG_MODEL["OmniGlue Model<br/>(og_export)"]
    
    RES --> DEMO_OUT["Example outputs"]
    RES --> DEMO_IMGS["Demo images"]
    
    Docs --> README["README.md"]
    Docs --> LICENSE["LICENSE"]
    Docs --> CONTRIB["CONTRIBUTING.md"]
    Docs --> CHANGE["CHANGELOG.md"]
```

Sources: [CONTRIBUTING.md](), [CHANGELOG.md]()

### Key Directories and Files

| Directory/File | Purpose |
|----------------|---------|
| `src/omniglue/` | Core implementation of the OmniGlue system |
| `models/` | Pre-trained model weights for SuperPoint, DINOv2, and OmniGlue |
| `res/` | Resource files including demo images and example outputs |
| `*.py` scripts | Demo scripts and utilities (e.g., `demo.py`) |
| `CONTRIBUTING.md` | Guidelines for contributing to the project |
| `CHANGELOG.md` | Version history and release notes |
| `LICENSE` | Apache 2.0 license information |

Sources: [CONTRIBUTING.md](), [CHANGELOG.md](), [LICENSE]()

## Development Setup

Before contributing to OmniGlue, you'll need to set up your development environment.

```mermaid
flowchart LR
    A["Fork repository"] --> B["Clone repository"]
    B --> C["Install dependencies"]
    C --> D["Download model weights"]
    D --> E["Set up pre-commit hooks"]
    E --> F["Ready to develop"]
```

### Recommended Development Environment

1. **Fork and clone the repository**:
   ```
   git clone https://github.com/your-username/omniglue.git
   cd omniglue
   ```

2. **Create a virtual environment**:
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies in development mode**:
   ```
   pip install -e ".[dev]"
   ```

4. **Download required model weights** (if not automatically downloaded):
   - SuperPoint model
   - DINOv2 model
   - OmniGlue model

5. **Set up pre-commit hooks** (if applicable) to ensure code quality checks run before each commit.

## Contribution Workflow

The OmniGlue project follows a standard GitHub workflow for contributions.

```mermaid
sequenceDiagram
    participant Developer
    participant Fork as Your Fork
    participant Origin as Main Repository
    
    Developer->>Fork: Clone repository
    Developer->>Fork: Create feature branch
    Note over Developer: Implement changes
    Developer->>Fork: Commit changes
    Developer->>Fork: Push branch
    Fork->>Origin: Create Pull Request
    Origin->>Origin: Code Review
    Note over Origin: Request changes (if needed)
    Developer->>Fork: Address feedback
    Fork->>Origin: Update PR
    Origin->>Origin: Approve and merge
```

### Step-by-Step Contribution Process

1. **Create a new branch** for your contribution:
   ```
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**, following the coding standards and practices used in the project.

3. **Test your changes** to ensure they work as expected and don't break existing functionality.

4. **Commit your changes** with clear, descriptive commit messages:
   ```
   git commit -m "Add feature: brief description of what you did"
   ```

5. **Push your branch** to your fork:
   ```
   git push origin feature/your-feature-name
   ```

6. **Create a Pull Request** against the main repository through GitHub's interface.

7. **Address review feedback** if requested by maintainers.

Sources: [CONTRIBUTING.md:3-24]()

## Contribution Guidelines

OmniGlue follows Google's open-source contribution standards with specific requirements.

### Contributor License Agreement

All contributions to OmniGlue must be accompanied by a Contributor License Agreement (CLA). This gives Google permission to use and redistribute your contributions as part of the project.

To sign a CLA:
1. Visit https://cla.developers.google.com/
2. Sign with your Google account
3. You generally only need to submit a CLA once for all Google projects

### Code Reviews

All submissions, including those from project members, require review through GitHub pull requests. The review process ensures code quality and consistency.

### Coding Standards

When contributing to OmniGlue, please follow these practices:

1. **Code Style**: Follow PEP 8 style guidelines for Python code
2. **Documentation**: Include docstrings for all functions, classes, and modules
3. **Testing**: Add appropriate tests for new functionality
4. **Backward Compatibility**: Ensure changes don't break existing functionality

### Community Guidelines

The project follows [Google's Open Source Community Guidelines](https://opensource.google/conduct/), which emphasize respect, constructive feedback, and inclusive communication.

Sources: [CONTRIBUTING.md:6-29]()

## Version Control and Release Process

OmniGlue follows semantic versioning and uses a structured approach to managing releases.

```mermaid
graph LR
    A["Development<br/>(Unreleased)"] --> B["Version Bump<br/>(CHANGELOG.md)"]
    B --> C["Create Release Tag<br/>(GitHub)"]
    C --> D["Create Release Notes<br/>(from CHANGELOG)"]
    D --> E["Publish Release"]
    E --> A
```

### CHANGELOG Management

The project uses a structured CHANGELOG format following the [Keep a Changelog](https://keepachangelog.com/) standard:

1. **Unreleased changes** are documented under the `[Unreleased]` section
2. **When releasing a new version**:
   - Create a new section with version number and date: `[x.y.z] - YYYY-MM-DD`
   - Move changes from `[Unreleased]` to the new version section
   - Update version comparison links at the bottom of the file

### Release Process

To release a new version (e.g., from 1.0.0 to 2.0.0):

1. Update `CHANGELOG.md`:
   - Create a new `# [2.0.0] - YYYY-MM-DD` header
   - Add current `[Unreleased]` notes to this section
   - Define the new link URL: `[2.0.0]: https://github.com/google-research/omniglue/compare/v1.0.0...v2.0.0`
   - Update the `[Unreleased]` URL: change from `v1.0.0...HEAD` to `v2.0.0...HEAD`

2. Create and push a git tag for the release
3. GitHub Actions will automate the release process (if configured)

Sources: [CHANGELOG.md:1-31]()

## Code Organization and Architecture

Understanding the code organization is crucial for effective contributions. The following diagram shows the relations between the key components of OmniGlue.

```mermaid
graph TD
    OmniGlue["OmniGlue Class<br/>(__init__.py)"] --> SuperPoint["SuperPoint<br/>(Keypoint Detection)"]
    OmniGlue --> DINOv2["DINOv2<br/>(Feature Extraction)"]
    OmniGlue --> OmniGlueMatcher["OmniGlue Matcher<br/>(Feature Matching)"]
    
    SuperPoint --> KeypointResults["Keypoints"]
    DINOv2 --> FeatureResults["Rich Features"]
    
    KeypointResults --> OmniGlueMatcher
    FeatureResults --> OmniGlueMatcher
    
    OmniGlueMatcher --> MatchResults["Match Results"]
```

### Key Implementation Files

| File | Purpose | Key Components |
|------|---------|----------------|
| `__init__.py` | Exports main class | `OmniGlue` class |
| `omniglue_extract.py` | Core implementation | Feature extraction, matching logic |
| `utils.py` | Utility functions | Visualization, helper functions |

## Licensing

OmniGlue is licensed under the Apache License 2.0, which allows for broad use while maintaining certain protections for contributors.

### Key License Provisions:

- You can freely use, modify, and distribute the code
- You must include the original license and copyright notice
- Contributors grant patent rights to users
- Modified files must carry notices stating that you changed them
- You may add your own copyright statement to modifications

When contributing to OmniGlue, your contributions will be licensed under the same Apache License 2.0 unless explicitly stated otherwise.

Sources: [LICENSE:1-202]()

## Troubleshooting Common Development Issues

When contributing to OmniGlue, you might encounter certain issues. Here are some common problems and their solutions:

| Issue | Solution |
|-------|----------|
| Model weights not loading | Ensure paths are correctly set in configuration files |
| Import errors | Check your Python path includes the repository root |
| Test failures | Run tests with verbose output to identify specific failures |
| Merge conflicts | Pull latest changes from main before creating your PR |

## Further Resources

- For API usage information, see [API Reference](#3)
- For a walkthrough of the demo script, see [Demo Walkthrough](#4)
- For performance characteristics, see [Performance and Capabilities](#6)

---

