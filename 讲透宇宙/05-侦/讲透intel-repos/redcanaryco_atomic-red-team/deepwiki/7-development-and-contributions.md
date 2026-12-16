<!-- source: DeepWiki mcp.deepwiki.com · repo redcanaryco/atomic-red-team · page 7 Development and Contributions · fetched 2026-11-19 -->

# Development and Contributions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/assign-labels.yml](.github/workflows/assign-labels.yml)
- [.github/workflows/generate-docs.yml](.github/workflows/generate-docs.yml)
- [.github/workflows/validate-atomics.yml](.github/workflows/validate-atomics.yml)
- [Gemfile](Gemfile)
- [atomic-red-team.gemspec](atomic-red-team.gemspec)
- [atomic_red_team/guid.py](atomic_red_team/guid.py)
- [atomics/T1020/T1020.yaml](atomics/T1020/T1020.yaml)
- [atomics/T1033/T1033.yaml](atomics/T1033/T1033.yaml)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document provides comprehensive guidelines for developing and contributing to the Atomic Red Team project. It covers the entire contribution process from environment setup to test creation, validation, and submission. For specific information about test execution and usage, see [Core Concepts](#1.1), and for details about test structure, see [Atomic Test Structure](#3).

## Table of Contents

- [Development Environment Setup](#development-environment-setup)
- [Contribution Workflow](#contribution-workflow)
- [Creating New Atomic Tests](#creating-new-atomic-tests)
- [Test Validation](#test-validation)
- [Documentation Generation](#documentation-generation)
- [GUID Management](#guid-management)
- [Contribution Best Practices](#contribution-best-practices)

## Development Environment Setup

To contribute to Atomic Red Team, you'll need to set up a local development environment with the following dependencies:

1. **Python 3.11+**: Required for validation and documentation tools
2. **Poetry**: Used for Python dependency management
3. **Ruby**: Required for documentation generation

### Setting Up Your Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/redcanaryco/atomic-red-team.git
   cd atomic-red-team
   ```

2. Install Poetry:
   ```bash
   pip install poetry
   ```

3. Install Python dependencies:
   ```bash
   poetry install
   ```

4. Install Ruby dependencies:
   ```bash
   bundle install
   ```

Sources: [pyproject.toml](), [Gemfile](), [atomic-red-team.gemspec]()

## Contribution Workflow

The diagram below illustrates the standard workflow for contributing to Atomic Red Team:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Set Up Environment"]
    B --> C["Create/Modify Atomic Test"]
    C --> D["Local Validation"]
    D -->|"Issues Found"| C
    D -->|"No Issues"| E["Create Pull Request"]
    E --> F["Automated CI Validation"]
    F -->|"Issues Found"| C
    F -->|"Pass"| G["Maintainer Review"]
    G -->|"Feedback"| C
    G -->|"Approved"| H["Merged to Master"]
    H --> I["Automated Documentation Generation"]
```

The contribution process includes several automated steps that help maintain quality and standardization:

1. **Automated Validation**: GitHub Actions automatically validate your atomic tests against the schema.
2. **Label Assignment**: Based on the tests you modify, labels and reviewers are automatically assigned to your PR.
3. **Documentation Generation**: Once merged, documentation is automatically updated.

Sources: [.github/workflows/validate-atomics.yml](), [.github/workflows/assign-labels.yml](), [.github/workflows/generate-docs.yml]()

## Creating New Atomic Tests

Atomic tests are defined in YAML files organized by ATT&CK technique IDs. Each technique has a corresponding YAML file located in the `atomics/[TECHNIQUE_ID]/` directory.

### Atomic Test Structure

```mermaid
classDiagram
    class "Technique YAML File" {
        attack_technique: string
        display_name: string
        atomic_tests: array
    }
    
    class "Atomic Test" {
        name: string
        auto_generated_guid: string
        description: string
        supported_platforms: array
        input_arguments: object
        dependencies: array
        executor: object
    }
    
    class "Input Argument" {
        description: string
        type: string
        default: value
    }
    
    class "Executor" {
        name: string
        command: string
        cleanup_command: string
        elevation_required: boolean
    }
    
    "Technique YAML File" --> "Atomic Test" : contains
    "Atomic Test" --> "Input Argument" : has
    "Atomic Test" --> "Executor" : has
```

### Creating a New Test

To create a new atomic test:

1. **Identify the appropriate ATT&CK technique** for your test
2. **Locate or create the technique YAML file** in the `atomics/[TECHNIQUE_ID]/` directory
3. **Add your test** to the `atomic_tests` array in the YAML file

Example minimal test structure:

```yaml
- name: My New Atomic Test
  description: |
    Description of what the test does and its purpose
  supported_platforms:
    - windows  # Supported platforms: windows, macos, linux, etc.
  input_arguments:
    my_argument:
      description: Description of the argument
      type: string
      default: default_value
  executor:
    name: command_prompt  # Executor type: command_prompt, powershell, sh, etc.
    command: |
      # Command to execute the test
      echo Hello World
    cleanup_command: |
      # Optional cleanup command
      del created_file.txt
```

Notes:
- The `auto_generated_guid` will be automatically added during the PR process
- Each test must have a unique name within its technique
- Ensure commands are properly escaped and formatted for the chosen executor

Sources: [atomics/T1033/T1033.yaml](), [atomics/T1020/T1020.yaml]()

## Test Validation

Before submitting a pull request, validate your tests locally to ensure they meet the project's requirements.

### Local Validation

Run validation using Poetry:

```bash
cd atomic-red-team
poetry run python runner.py validate
```

This will check your atomic tests against the schema and flag any issues.

### Automated CI Validation

When you create a pull request, GitHub Actions will automatically:

1. Validate all atomic tests
2. Generate appropriate labels for your PR
3. Assign relevant maintainers for review

The validation checks for:
- Proper YAML formatting
- Required fields
- Correct data types
- Conformance to the test schema

Sources: [.github/workflows/validate-atomics.yml]()

## Documentation Generation

Documentation for atomic tests is automatically generated when changes are merged to the master branch.

### Documentation Workflow

```mermaid
flowchart LR
    A["YAML Test Files"] --> B["GUID Generation"]
    B --> C["Documentation Generator"]
    C --> D["Markdown Docs"]
    C --> E["CSV Indexes"]
    C --> F["ATT&CK Navigator Layers"]
    C --> G["ATT&CK Matrices"]
```

The documentation system generates:
- Markdown documentation for each technique
- CSV indexes for easy searching and filtering
- ATT&CK Navigator layers for visualization
- Technique matrices organized by tactic

Sources: [.github/workflows/generate-docs.yml]()

## GUID Management

Each atomic test requires a unique GUID for tracking and reference. GUIDs are automatically generated during the PR process.

### How GUIDs Are Generated

```mermaid
flowchart TD
    A["New Atomic Test Added"] --> B["PR Created"]
    B --> C["GitHub Action"]
    C --> D["GUID Generation Script"]
    D --> E["Check Against used_guids.txt"]
    E --> F["Assign New UUID4"]
    F --> G["Update YAML File"]
    G --> H["Update used_guids.txt"]
```

The GUID generation script:
1. Checks for atomic tests without GUIDs
2. Generates a UUID4 for each test
3. Verifies it doesn't already exist in the used_guids.txt file
4. Updates the YAML file with the new GUID
5. Adds the GUID to the used_guids.txt file

Sources: [atomic_red_team/guid.py]()

## Contribution Best Practices

Follow these best practices to ensure your contributions are effective and easily accepted:

### Test Development

1. **Focus on real-world techniques**: Create tests that simulate actual adversary behaviors
2. **Keep tests simple**: Each test should focus on a single aspect of a technique
3. **Provide cleanup commands**: Ensure tests can be safely reversed
4. **Minimize dependencies**: Make tests as self-contained as possible
5. **Document thoroughly**: Provide clear descriptions of what the test does and why

### Technical Guidelines

1. **Use parameterization**: Leverage input arguments to make tests flexible
2. **Platform compatibility**: Clearly specify supported platforms
3. **Avoid hardcoding**: Use variables for paths, domains, and other environment-specific values
4. **Ensure idempotency**: Tests should be repeatable without side effects
5. **Test locally**: Verify your test works before submitting

### PR Submission

1. **Small, focused PRs**: Keep changes focused on a specific set of techniques
2. **Descriptive PR titles**: Clearly state what your PR is adding or modifying
3. **Link to references**: If applicable, link to ATT&CK technique pages or relevant research
4. **Respond to feedback**: Be prepared to iterate based on maintainer feedback

By following these guidelines, you'll help ensure that Atomic Red Team continues to grow as a high-quality resource for the security community.

---

