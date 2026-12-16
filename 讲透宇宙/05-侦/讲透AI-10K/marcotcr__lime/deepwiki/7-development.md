<!-- source: DeepWiki mcp.deepwiki.com · repo marcotcr/lime · page 7 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [citation.bib](citation.bib)
- [doc/images/video_screenshot.png](doc/images/video_screenshot.png)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page provides comprehensive information for developers who wish to contribute to the LIME (Local Interpretable Model-agnostic Explanations) project. It covers the development environment setup, testing procedures, documentation guidelines, and contribution workflow. For information about using LIME as a library, please refer to the [Overview](#1) page.

## Setting Up the Development Environment

To begin development on LIME, you first need to set up a proper development environment:

```bash
# Clone the repository
git clone https://github.com/marcotcr/lime.git
cd lime

# Install in development mode with dev dependencies
pip install -e .[dev]
```

The `-e` flag installs the package in "editable" mode, allowing changes to the source code to take effect immediately without reinstallation.

### Dependencies

LIME requires Python 3.5+ and has the following dependencies:

| Type | Packages |
| ---- | -------- |
| Core | matplotlib, numpy, scipy, tqdm (≥ 4.29.1), scikit-learn (≥0.18), scikit-image (≥0.12), pyDOE2 (=1.3.0) |
| Development | pytest, flake8 |

The development dependencies are automatically installed when using `pip install -e .[dev]`.

Sources: [setup.py:12-23]()

### Project Structure

The LIME development workflow revolves around the following directory structure:

```
lime/                # Main package directory
├── lime/            # Core source code
│   ├── lime_base.py   # Core algorithm implementation
│   ├── lime_text.py   # Text explainer
│   ├── lime_tabular.py # Tabular data explainer
│   ├── lime_image.py  # Image explainer
│   └── ... 
├── doc/             # Documentation
│   └── notebooks/   # Jupyter notebook tutorials
└── setup.py         # Package setup script
```

## Development Workflow

### LIME Development Process

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Make Code Changes"]
    C --> D["Run Tests"]
    D --> E{"Tests Pass?"}
    E -->|"No"| C
    E -->|"Yes"| F["Run Flake8"]
    F --> G{"Style Checks Pass?"}
    G -->|"No"| C
    G -->|"Yes"| H["Create Pull Request"]
    H --> I["Code Review"]
    I --> J{"Changes Requested?"}
    J -->|"Yes"| C
    J -->|"No"| K["Merge PR"]
```

Sources: [.travis.yml:12-15](), [CONTRIBUTING.md:1-6]()

### Key Development Components and their Relationships

```mermaid
classDiagram
    class LimeBase {
        "explain_instance_with_data()"
        "feature_selection()"
    }
    
    class LimeTabularExplainer {
        "explain_instance()"
        "discretize_continuous_features()"
    }
    
    class LimeTextExplainer {
        "explain_instance()"
        "IndexedString"
    }
    
    class LimeImageExplainer {
        "explain_instance()"
        "ImageExplanation"
    }
    
    class Explanation {
        "as_list()"
        "as_map()"
        "as_html()"
        "show_in_notebook()"
    }
    
    class TestSuite {
        "test_lime_base"
        "test_lime_tabular"
        "test_lime_text"
        "test_lime_image"
    }
    
    class CI {
        "pytest lime"
        "flake8 lime"
    }
    
    LimeBase <|-- LimeTabularExplainer
    LimeBase <|-- LimeTextExplainer
    LimeBase <|-- LimeImageExplainer
    
    LimeTabularExplainer --> Explanation
    LimeTextExplainer --> Explanation
    LimeImageExplainer --> Explanation
    
    LimeBase <-- TestSuite
    LimeTabularExplainer <-- TestSuite
    LimeTextExplainer <-- TestSuite
    LimeImageExplainer <-- TestSuite
    
    TestSuite <-- CI
```

Sources: [.travis.yml:9-15](), [setup.py:10-24]()

## Testing

LIME uses pytest for testing. To run the tests:

```bash
pytest lime
```

### Code Quality

The project enforces code style using flake8:

```bash
flake8 lime
```

The continuous integration pipeline (Travis CI) runs both test commands automatically when pull requests are created.

Sources: [.travis.yml:12-15]()

### Development and Testing Relationship

```mermaid
flowchart LR
    subgraph FileSystem["Project File System"]
        source["lime_*.py Files"]
        tests["test_*.py Files"]
    end
    
    subgraph Process["Testing Process"]
        test1["Run pytest"]
        test2["Run flake8"]
        test3["Fix Issues"]
    end
    
    subgraph CI["Continuous Integration"]
        travis[".travis.yml Configuration"]
        ci1["Automated Tests"]
        ci2["Style Checking"]
    end
    
    source -- "modify" --> test1
    tests -- "run" --> test1
    test1 -- "issues" --> test3
    test3 -- "update" --> source
    test3 -- "update" --> tests
    
    source -- "check style" --> test2
    test2 -- "style issues" --> test3
    
    travis -- "configures" --> ci1
    travis -- "configures" --> ci2
    ci1 -- "runs" --> test1
    ci2 -- "runs" --> test2
```

Sources: [.travis.yml:9-15]()

## Documentation

LIME's documentation consists of:

1. API reference (hosted on ReadTheDocs)
2. Tutorial notebooks in the `doc/notebooks/` directory

When contributing new features, consider updating or adding documentation to showcase them.

## Contributing Guidelines

### Best Practices

When contributing to LIME, please follow these guidelines:

1. Ensure your code passes flake8 style checks
2. Avoid changing external interfaces unnecessarily to prevent breaking existing code
3. When adding features, explain the use case and implementation rationale
4. Add tests for new functionality

Sources: [CONTRIBUTING.md:1-6]()

### Pull Request Process

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Create Feature Branch"]
    B --> C["Make Changes"]
    C --> D["Run Tests"]
    D --> E["Submit PR"]
    E --> F["Review Process"]
    F --> G["Merge to Main"]
```

Sources: [CONTRIBUTING.md:1-6](), [README.md:100-101]()

## Development Roadmap

According to the project's roadmap, future development focuses on:

1. Creating meaningful tests to run before merging
2. Developing a dataset explanation wrapper that suggests instances to examine
3. Improving LIME's performance with image explanations
4. Supporting regression problems better
5. Finding alternatives to data discretization for tabular data
6. Developing better sampling methods for tabular data

Sources: [CONTRIBUTING.md:9-18]()

## Development Environment Configuration

### Package Configuration

The package configuration in `setup.py` defines the project metadata and dependencies:

```python
setup(name='lime',
      version='0.2.0.1',
      description='Local Interpretable Model-Agnostic Explanations for machine learning classifiers',
      url='http://github.com/marcotcr/lime',
      author='Marco Tulio Ribeiro',
      author_email='marcotcr@gmail.com',
      license='BSD',
      packages=find_packages(exclude=['js', 'node_modules', 'tests']),
      python_requires='>=3.5',
      install_requires=[
          'matplotlib',
          'numpy',
          'scipy',
          'tqdm >= 4.29.1',
          'scikit-learn>=0.18',
          'scikit-image>=0.12',
          'pyDOE2==1.3.0'
      ],
      extras_require={
          'dev': ['pytest', 'flake8'],
      },
      include_package_data=True,
      zip_safe=False)
```

Sources: [setup.py:1-25]()

### Continuous Integration

The Travis CI configuration ensures tests run on different Python versions:

```yaml
dist: xenial
sudo: false
language: python
cache: pip
python:
  - "3.6"
  - "3.7"
# command to install dependencies
install:
  - python -m pip install -U pip
  - python -m pip install -e .[dev]
# command to run tests
script:
  - pytest lime
  - flake8 lime
```

Sources: [.travis.yml:1-16]()

### Development Files to Ignore

The `.gitignore` file specifies which files should not be tracked by version control:

- Compiled Python files (*.pyc)
- Distribution folders (/dist/)
- Node modules (/lime/node_modules)
- Egg metadata (/*.egg-info)
- Unit test/coverage reports (.cache)
- IDE-specific files (.idea/)

Sources: [.gitignore:1-15]()

## Relationship Between Development Activities and Code

```mermaid
flowchart TD
    dev1["Setup Environment"] --> code1["setup.py"]
    dev2["Implement Features"] --> code3["lime_base.py"]
    dev2 --> code4["lime_tabular.py"]
    dev2 --> code5["lime_text.py"]
    dev2 --> code6["lime_image.py"]
    dev3["Write Tests"] --> code8["test_*.py"]
    dev4["Check Style"] --> code2[".travis.yml"]
    dev5["Update Docs"] --> code9["doc/notebooks/*.ipynb"]
    dev6["Citation"] --> code10["citation.bib"]
```

Sources: [setup.py](), [.travis.yml](), [.gitignore](), [CONTRIBUTING.md](), [citation.bib]()

---

