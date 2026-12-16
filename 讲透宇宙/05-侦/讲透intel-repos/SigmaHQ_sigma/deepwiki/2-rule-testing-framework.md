<!-- source: DeepWiki mcp.deepwiki.com · repo SigmaHQ/sigma · page 2 Rule Testing Framework · fetched 2026-11-19 -->

# Rule Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/matchgrep.sh](.github/workflows/matchgrep.sh)
- [.github/workflows/sigma-test.yml](.github/workflows/sigma-test.yml)
- [deprecated/windows/proc_creation_win_lolbin_office.yml](deprecated/windows/proc_creation_win_lolbin_office.yml)
- [deprecated/windows/registry_set_disable_microsoft_office_security_features.yml](deprecated/windows/registry_set_disable_microsoft_office_security_features.yml)
- [deprecated/windows/registry_set_office_security.yml](deprecated/windows/registry_set_office_security.yml)
- [rules-threat-hunting/windows/image_load/image_load_office_word_wll_load.yml](rules-threat-hunting/windows/image_load/image_load_office_word_wll_load.yml)
- [rules-threat-hunting/windows/registry/registry_set/registry_set_office_trusted_location.yml](rules-threat-hunting/windows/registry/registry_set/registry_set_office_trusted_location.yml)
- [rules/windows/builtin/security/win_security_disable_event_auditing.yml](rules/windows/builtin/security/win_security_disable_event_auditing.yml)
- [rules/windows/builtin/security/win_security_disable_event_auditing_critical.yml](rules/windows/builtin/security/win_security_disable_event_auditing_critical.yml)
- [rules/windows/file/file_event/file_event_win_office_startup_persistence.yml](rules/windows/file/file_event/file_event_win_office_startup_persistence.yml)
- [rules/windows/process_creation/proc_creation_win_reg_desktop_background_change.yml](rules/windows/process_creation/proc_creation_win_reg_desktop_background_change.yml)
- [rules/windows/registry/registry_set/registry_set_desktop_background_change.yml](rules/windows/registry/registry_set/registry_set_desktop_background_change.yml)
- [rules/windows/registry/registry_set/registry_set_office_trusted_location_uncommon.yml](rules/windows/registry/registry_set/registry_set_office_trusted_location_uncommon.yml)
- [tests/check-baseline-local.sh](tests/check-baseline-local.sh)
- [tests/logsource.json](tests/logsource.json)
- [tests/sigma_cli_conf.yml](tests/sigma_cli_conf.yml)
- [tests/test_logsource.py](tests/test_logsource.py)
- [tests/test_rules.py](tests/test_rules.py)

</details>



The Sigma Rule Testing Framework provides a comprehensive system for validating, testing, and ensuring quality assurance of Sigma detection rules. This framework helps contributors and maintainers identify issues with rule syntax, logical errors, false positives, and other potential problems before they're integrated into the main repository.

For information about rule structure and format, see [Rule Structure and Format](#1.2). For details on specific test procedures, see [Test Rules and Validation](#2.1).

## Overview of the Testing Framework

The Sigma Rule Testing Framework consists of multiple components working together to validate rules through various checks. Tests are run automatically via GitHub Actions when rules are submitted through pull requests and can also be executed locally for rule development.

```mermaid
flowchart TD
    A["Rule Testing Framework"] --> B["Syntax Testing"]
    A --> C["LogSource Validation"]
    A --> D["Reference Management"]
    A --> E["False Positive Management"]
    A --> F["Duplicate Detection"]
    A --> G["Field Name Validation"]
    
    B --> B1["YAML Validation"]
    B --> B2["Rule Structure Checks"]
    B --> B3["File Name Conventions"]
    
    C --> C1["Product/Category Validation"]
    C --> C2["Service Validation"]
    
    D --> D1["Reference Format Checks"]
    
    E --> E1["False Positive Format"]
    E --> E2["Common FP Detection"]
    
    F --> F1["Duplicate Rule Detection"]
    
    G --> G1["Field Name Case Checks"]
    G --> G2["Valid Field Names"]
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: [tests/test_rules.py:25-33](), [tests/test_logsource.py:156-205]()

## Key Components

The testing framework consists of several key files and systems that work together to provide comprehensive rule validation.

### Core Testing Files

```mermaid
flowchart LR
    A["GitHub Actions<br>Workflow"] --> B["test_rules.py"]
    A --> C["test_logsource.py"]
    A --> D["sigma CLI checks"]
    
    B --> B1["Rule Syntax Checks"]
    B --> B2["Duplicate Detection"]
    B --> B3["File Name Validation"]
    
    C --> C1["Log Source Validation"]
    C --> C2["Field Name Validation"]
    
    D --> D1["Sigma Rule Validation"]
    
    E["logsource.json"] --> C
    F["sigma_cli_conf.yml"] --> D
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: [.github/workflows/sigma-test.yml:42-87](), [tests/test_rules.py](), [tests/test_logsource.py]()

### Testing System Architecture

The testing system uses a combination of Python unit tests, shell scripts, and external tools to validate rules against a defined schema and expected behavior.

```mermaid
flowchart TD
    A["Rule Submission<br>(PR or local test)"] --> B["Sigma Test Workflow"]
    
    B --> C["YAML Linting"]
    C --> D["LogSource Testing"]
    D --> E["Rule Testing"]
    
    E --> F["Pass/Fail Result"]
    
    G["sigma_cli_conf.yml"] --> E
    H["logsource.json"] --> D
    
    E --> I["Baseline Testing<br>(Optional)"]
    I --> J["False Positive Detection"]
    
    style B fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: [.github/workflows/sigma-test.yml:42-87](), [tests/check-baseline-local.sh]()

## Testing Process

### Rule Validation Tests

The testing framework runs a series of validation tests on every rule submitted to the repository:

1. **YAML Linting**: Ensures the rule follows proper YAML syntax
2. **LogSource Validation**: Validates that log sources and field names match expected schemas
3. **Rule Structure Testing**: Checks the structure of the rule against the Sigma specification
4. **False Positive Detection**: Identifies common patterns that may cause false positives
5. **Duplicate Detection**: Finds duplicated rule content to avoid overlapping coverage

#### Syntax Testing

Rules are validated for correct YAML syntax and adherence to the Sigma rule format requirements.

| Test Type | Description | Implemented By |
|-----------|-------------|----------------|
| YAML Validation | Ensures valid YAML structure | yamllint in GitHub Actions |
| File Name Conventions | Checks rule file names follow standardized naming conventions | test_file_names() |
| Rule Structure | Validates all required fields are present and correctly formatted | Various test functions |
| Trademark Violations | Checks for potential trademark issues | test_legal_trademark_violations() |

Sources: [tests/test_rules.py:91-108](), [tests/test_rules.py:546-737](), [.github/workflows/sigma-test.yml:43-47]()

#### LogSource and Field Validation

Rules are checked to ensure they reference valid log sources and field names according to the defined schema.

```mermaid
flowchart TD
    A["Rule"] --> B["test_logsource.py"]
    B --> C{"Valid LogSource?"}
    C -->|Yes| D{"Valid Field Names?"}
    C -->|No| E["Validation Error"]
    D -->|Yes| F["Pass Validation"]
    D -->|No| G["Field Name Error"]
    
    H["logsource.json"] --> B
    
    style B fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: [tests/test_logsource.py:160-258](), [tests/logsource.json]()

### Duplicate Detection

One important feature of the testing framework is its ability to detect rules with duplicated detection logic:

```python
# Example of duplicate detection logic
def compare_detections(detection1: dict, detection2: dict) -> bool:
    # Check if logsources are different
    if detection1["logsource"] != detection2["logsource"]:
        return False
    
    # Check condition clause
    if detection1["condition"] != detection2["condition"]:
        return False
    
    # Check named conditions and their values
    # ...
```

Sources: [tests/test_rules.py:218-273]()

### Field Name Validation

The framework validates that field names used in rules match the expected schema for the specified log source:

```mermaid
flowchart LR
    A["Rule Detection"] --> B["Extract Field Names"]
    B --> C["Lookup Valid Fields"]
    C --> D{"Field Valid?"}
    D -->|Yes| E["Pass Validation"]
    D -->|No| F["Field Error"]
    
    G["logsource.json"] --> C
    
    style C fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: [tests/test_logsource.py:228-258](), [tests/logsource.json]()

## CI/CD Integration

The Rule Testing Framework is integrated with GitHub Actions to automatically test rules when they are submitted in pull requests.

### GitHub Actions Workflow

```mermaid
flowchart TD
    A["Pull Request"] --> B["GitHub Actions Workflow"]
    
    B --> C["yamllint"]
    C --> D["test-sigma-logsource"]
    D --> E["test-sigma"]
    
    C -->|Fail| F["Build Failure"]
    D -->|Fail| F
    E -->|Fail| F
    
    E -->|Pass| G["Pull Request Ready for Review"]
    
    style B fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: [.github/workflows/sigma-test.yml:42-87]()

The workflow follows these steps:

1. **yamllint**: Validates YAML syntax
2. **test-sigma-logsource**: Checks log source definitions
3. **test-sigma**: Runs the full suite of rule tests

### Execution Sequence

```mermaid
sequenceDiagram
    participant PR as "Pull Request"
    participant GH as "GitHub Actions"
    participant YL as "YAML Lint"
    participant LS as "LogSource Test"
    participant RT as "Rule Tests"
    
    PR->>GH: Submit PR
    GH->>YL: Run YAML validation
    YL-->>GH: Report results
    GH->>LS: Test log sources
    LS-->>GH: Report results
    GH->>RT: Run rule tests
    RT-->>GH: Report results
    GH-->>PR: Update PR status
```

Sources: [.github/workflows/sigma-test.yml:42-87]()

## Baseline Testing

The framework includes capabilities for testing rules against baseline data to identify false positives and ensure rules don't trigger on normal system activity.

### Baseline Testing Process

```mermaid
flowchart TD
    A["Rule Set"] --> B["check-baseline-local.sh"]
    B --> C["Download Baseline EVTXs"]
    C --> D["Run evtx-sigma-checker"]
    D --> E["Process Results"]
    E --> F["Report False Positives"]
    
    G["matchgrep.sh"] --> E
    H["known-FPs.csv"] --> E
    
    style B fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: [tests/check-baseline-local.sh:59-163](), [.github/workflows/matchgrep.sh]()

Baseline testing uses event log data from clean systems to verify that rules don't trigger false positives on normal activity. The script downloads baseline EVTX files for various Windows versions and runs the rules against them.

## Running Tests Locally

To run the tests locally during rule development:

1. **YAML Linting**:
   - Use a YAML linter to validate syntax

2. **Sigma CLI Validation**:
   - Run `sigma check --fail-on-error --fail-on-issues --validation-config tests/sigma_cli_conf.yml rules*`

3. **Rule Tests**:
   - Run `python tests/test_rules.py`

4. **LogSource Tests**:
   - Run `python tests/test_logsource.py`

5. **Baseline Testing**:
   - Run `./tests/check-baseline-local.sh [rules_directory]`

Sources: [.github/workflows/sigma-test.yml:76-87](), [tests/check-baseline-local.sh]()

## False Positive Management

The framework includes mechanisms to manage and track known false positives:

1. **Filtering Known False Positives**:
   - Known false positives can be documented in a CSV file
   - The `.github/workflows/matchgrep.sh` script filters these known issues

2. **Rule Level Assignment**:
   - Rules with potential false positives can be assigned a lower level (e.g., "low" or "medium")
   - Critical rules with no known false positives can be assigned "high" level

Sources: [.github/workflows/matchgrep.sh:20-28]()

## Rule Validation Requirements

To pass the testing framework, rules must meet the following requirements:

| Requirement | Description |
|-------------|-------------|
| Valid YAML | Rule must be valid YAML format |
| Correct Structure | Must contain required fields (title, id, status, etc.) |
| Valid LogSource | Must specify a valid log source |
| Valid Field Names | Must use correct field names for the specified log source |
| Unique Content | Must not duplicate detection logic of another rule |
| Proper File Name | Must follow naming convention for file names |
| Reference Format | References must be properly formatted |

Sources: [tests/test_rules.py](), [tests/test_logsource.py]()

## Conclusion

The Sigma Rule Testing Framework provides a comprehensive system for validating and testing detection rules. By automating these checks through GitHub Actions and providing tools for local testing, the framework ensures high-quality rules that minimize false positives while maintaining effective detection capabilities.

For details on specific test procedures and rule validation methods, see [Test Rules and Validation](#2.1).

---

