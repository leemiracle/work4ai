<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/transformers · page 13 CI/CD, Testing & Infrastructure · fetched 2026-11-22 -->

# CI/CD, Testing & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/TROUBLESHOOT.md](.circleci/TROUBLESHOOT.md)
- [.circleci/config.yml](.circleci/config.yml)

</details>



## Purpose and scope

This page maps the repository’s CI/CD, testing, Docker, benchmarking, and metadata topics. CircleCI’s setup configuration includes test preparation, generated configuration, and quality and consistency checks. For details on each area, see the child pages linked below. [.circleci/config.yml:1-18]()

Sources: [.circleci/config.yml:1-18]()

## System Architecture Overview

CircleCI’s setup workflow can prepare a test run by invoking `utils/tests_fetcher.py`, generating a configuration with `.circleci/create_circleci_config.py`, and continuing with that generated configuration. The setup configuration also defines separate code-quality and repository-consistency jobs. [.circleci/config.yml:59-99]() [.circleci/config.yml:100-160]()

### CI Setup: From Pipeline Configuration to Generated Jobs

```mermaid
flowchart TD
    Config[".circleci/config.yml"] --> Fetch["utils/tests_fetcher.py"]
    Fetch --> Generate[".circleci/create_circleci_config.py"]
    Generate --> Generated["test_preparation/generated_config.yml"]
    Generated --> Continue["continuation/continue"]
```

Sources: [.circleci/config.yml:59-99]()

### Quality and Repository Checks

```mermaid
flowchart TD
    Config[".circleci/config.yml"] --> Quality["check_code_quality"]
    Config --> Consistency["check_repository_consistency"]
    Quality --> MakeQuality["make check-code-quality"]
    Consistency --> MakeConsistency["make check-repository-consistency"]
    Consistency --> ImportChecks["transformers import checks"]
```

Sources: [.circleci/config.yml:100-160]()

## CI/CD and Testing Topics

### 13.1 CircleCI Pipeline & Test Selection

The CircleCI setup configuration includes a `fetch_tests` job that runs `utils/tests_fetcher.py` and `.circleci/create_circleci_config.py`, then passes the generated configuration to CircleCI’s continuation mechanism. It also defines code-quality and repository-consistency checks. For details, see [CircleCI Pipeline & Test Selection](#13.1). [.circleci/config.yml:59-99]() [.circleci/config.yml:100-160]()

Sources: [.circleci/config.yml:59-99]() [.circleci/config.yml:100-160]()

### 13.2 GitHub Actions Workflows

For an overview of GitHub Actions workflows—including scheduled and PR workflows, reporting, publishing, and security scans—see [GitHub Actions Workflows](#13.2).

Sources: [.circleci/config.yml:36-43]()

### 13.3 Docker Images

The CircleCI setup configuration names `huggingface/transformers-quality` and `huggingface/transformers-consistency` as job images. For the repository’s Docker definitions and image-building workflows, see [Docker Images](#13.3). [.circleci/config.yml:59-65]() [.circleci/config.yml:100-124]()

Sources: [.circleci/config.yml:59-65]() [.circleci/config.yml:100-124]()

### 13.4 Benchmarking Framework

For the benchmarking framework, its configuration and runner, hardware metrics, and benchmarking workflows, see [Benchmarking Framework](#13.4).

Sources: [.circleci/config.yml:1-18]()

### 13.5 Test Suite Organization & Common Test Mixins

For the organization of `tests/`, shared test mixins, fixtures, and testing utilities, see [Test Suite Organization & Common Test Mixins](#13.5). The CircleCI setup invokes `utils/tests_fetcher.py` as part of test preparation. [.circleci/config.yml:59-78]()

Sources: [.circleci/config.yml:59-78]()

### 13.6 Repository Metadata & Git Configuration

For repository metadata and Git configuration files, see [Repository Metadata & Git Configuration](#13.6).

Sources: [.circleci/config.yml:1-18]()

## Operational Troubleshooting

The CircleCI troubleshooting guide covers issues encountered in CircleCI and points readers to relevant issue discussions. For details, see [CircleCI Pipeline & Test Selection](#13.1). [.circleci/TROUBLESHOOT.md:1-7]()

Sources: [.circleci/TROUBLESHOOT.md:1-7]()

---

