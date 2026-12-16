<!-- source: DeepWiki mcp.deepwiki.com · repo OpenVoiceOS/OVOS-workshop · page 8 Distribution and CI/CD · fetched 2026-11-25 -->

# Distribution and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/conventional-label.yaml](.github/workflows/conventional-label.yaml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/license_tests.yml](.github/workflows/license_tests.yml)
- [requirements/test.txt](requirements/test.txt)

</details>



This document covers the continuous integration, testing, and distribution infrastructure for the ovos-workshop framework. It provides an overview of the automated workflows that ensure code quality, run comprehensive test suites, and manage the release process for the package.

For detailed information about the CI workflows and testing pipelines, see [Continuous Integration](#8.1). For specifics about the release process and PyPI distribution, see [Release Process](#8.2).

## Overview

The ovos-workshop project employs a comprehensive CI/CD pipeline built on GitHub Actions to maintain code quality, run automated tests, and handle package distribution. The system includes multiple specialized workflows for different aspects of quality assurance and release management.

### CI/CD Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request"]
        PUSH["Push to dev/master"]
        WD["Workflow Dispatch"]
        TAG["Tag Creation"]
    end
    
    subgraph "Quality Assurance Workflows"
        COV["coverage.yml"]
        LT["license_tests.yml"] 
        CL["conventional-label.yaml"]
        UT["Unit Tests"]
    end
    
    subgraph "Testing Infrastructure"
        PYT["pytest"]
        PYTCOV["pytest-cov"]
        E2E["End-to-End Tests"]
        COV_REP["Coverage Report"]
    end
    
    subgraph "Distribution Pipeline"
        BUILD["Build Process"]
        WHEEL["Wheel Generation"]
        PYPI["PyPI Publication"]
        REL["Release Creation"]
    end
    
    subgraph "External Services"
        CODECOV["CodeCov Integration"]
        NGC["NeonGecko Workflows"]
    end
    
    PR --> CL
    PUSH --> COV
    PUSH --> LT
    WD --> COV
    
    COV --> PYT
    COV --> PYTCOV
    COV --> E2E
    COV --> COV_REP
    
    LT --> NGC
    
    COV_REP --> CODECOV
    
    TAG --> BUILD
    BUILD --> WHEEL
    WHEEL --> PYPI
    PYPI --> REL
```

Sources: [.github/workflows/coverage.yml:1-48](), [.github/workflows/license_tests.yml:1-11](), [.github/workflows/conventional-label.yaml:1-10]()

## Testing Workflows

The project implements multiple testing strategies to ensure code quality and functionality across different scenarios.

### Coverage Testing Workflow

The `coverage.yml` workflow provides comprehensive test coverage reporting through CodeCov integration. This workflow runs on pushes to the `dev` branch and can be manually triggered.

| Component | Purpose | Trigger |
|-----------|---------|---------|
| `coverage.yml` | Code coverage analysis | Push to dev, manual dispatch |
| `pytest` | Unit test execution | Part of coverage workflow |
| `pytest-cov` | Coverage data collection | Part of coverage workflow |
| CodeCov upload | External coverage reporting | After test completion |

The workflow installs system dependencies, test requirements, and example skills for comprehensive testing:

```mermaid
graph LR
    subgraph "System Setup"
        APT["apt-get update"]
        DEV["python3-dev install"]
        PIP["pip install build wheel"]
    end
    
    subgraph "Test Dependencies"
        SSL["libssl-dev"]
        FANN["libfann-dev"] 
        PORT["portaudio19-dev"]
        PULSE["libpulse-dev"]
        TREQ["test.txt requirements"]
    end
    
    subgraph "Example Skills"
        HELLO["skill-ovos-hello-world"]
        FALLBACK["skill-ovos-fallback-unknown"]
        FALLBACKV1["skill-ovos-fallback-unknownv1"]
        CONVERSE["skill-converse_test"]
    end
    
    subgraph "Test Execution"
        UNIT["pytest unittests"]
        E2E["pytest end2end"]
        COV["Coverage Generation"]
        UPLOAD["CodeCov Upload"]
    end
    
    APT --> DEV
    DEV --> PIP
    PIP --> SSL
    SSL --> FANN
    FANN --> PORT
    PORT --> PULSE
    PULSE --> TREQ
    
    TREQ --> HELLO
    HELLO --> FALLBACK
    FALLBACK --> FALLBACKV1
    FALLBACKV1 --> CONVERSE
    
    CONVERSE --> UNIT
    UNIT --> E2E
    E2E --> COV
    COV --> UPLOAD
```

Sources: [.github/workflows/coverage.yml:19-48](), [requirements/test.txt:1-4]()

### License Testing

The license testing workflow ensures compliance with licensing requirements using shared workflows from the NeonGecko organization.

```mermaid
graph TB
    subgraph "License Test Triggers"
        PUSH_LT["Push Events"]
        WD_LT["Manual Dispatch"]
        PR_LT["Pull Requests to master"]
    end
    
    subgraph "License Workflow"
        SHARED["neongeckocom/.github"]
        LIC_TEST["license_tests.yml"]
        COMPLIANCE["License Compliance Check"]
    end
    
    PUSH_LT --> SHARED
    WD_LT --> SHARED
    PR_LT --> SHARED
    
    SHARED --> LIC_TEST
    LIC_TEST --> COMPLIANCE
```

Sources: [.github/workflows/license_tests.yml:1-11]()

## Quality Assurance Automation

### Conventional Label Management

The project uses automated PR labeling based on conventional commit standards to streamline release management and categorization.

| Workflow | Trigger | Purpose |
|----------|---------|---------|
| `conventional-label.yaml` | PR opened/edited | Auto-label PRs based on conventional commits |
| `bcoe/conventional-release-labels@v1` | PR target events | Apply standardized labels |

## Test Dependencies and Environment

The testing environment requires specific dependencies to support the full feature set of ovos-workshop:

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| Core Testing | `pytest`, `pytest-cov` | Test execution and coverage |
| OVOS Core | `ovos-core>=0.0.8a50` | Core framework dependency |
| Translation | `ovos-translate-server-plugin` | Multi-language testing |
| System Libraries | `libssl-dev`, `libfann-dev`, `portaudio19-dev`, `libpulse-dev` | Audio and ML support |

### Test Skill Integration

The CI pipeline installs several test skills to validate the framework's functionality:

```mermaid
graph TB
    subgraph "Test Skills Directory"
        TEST_DIR["test/end2end/session/"]
    end
    
    subgraph "Example Skills"
        HELLO_SKILL["skill-ovos-hello-world"]
        FALLBACK_SKILL["skill-ovos-fallback-unknown"] 
        FALLBACKV1_SKILL["skill-ovos-fallback-unknownv1"]
        CONVERSE_SKILL["skill-converse_test"]
    end
    
    subgraph "Test Coverage Areas"
        BASIC["Basic Skill Functionality"]
        FALLBACK_NEW["Modern Fallback Skills"]
        FALLBACK_OLD["Legacy Fallback Skills"]
        CONVERSATION["Conversational Skills"]
    end
    
    TEST_DIR --> HELLO_SKILL
    TEST_DIR --> FALLBACK_SKILL
    TEST_DIR --> FALLBACKV1_SKILL
    TEST_DIR --> CONVERSE_SKILL
    
    HELLO_SKILL --> BASIC
    FALLBACK_SKILL --> FALLBACK_NEW
    FALLBACKV1_SKILL --> FALLBACK_OLD
    CONVERSE_SKILL --> CONVERSATION
```

Sources: [.github/workflows/coverage.yml:31-34]()

## Coverage Reporting Integration

The project integrates with CodeCov for comprehensive coverage analysis and reporting. The coverage workflow generates XML reports for both unit tests and end-to-end tests, then uploads the combined results to CodeCov with specific configuration parameters.

### Coverage Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `token` | `CODECOV_TOKEN` | Authentication for uploads |
| `directory` | `./coverage/reports/` | Coverage report location |
| `files` | `./coverage.xml` | Specific coverage files |
| `flags` | `unittests` | Test categorization |
| `fail_ci_if_error` | `true` | Strict error handling |

Sources: [.github/workflows/coverage.yml:35-48]()

---

