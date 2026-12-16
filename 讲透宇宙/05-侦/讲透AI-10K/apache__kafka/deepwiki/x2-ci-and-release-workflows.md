<!-- source: DeepWiki mcp.deepwiki.com · repo apache/kafka · extra page CI and Release Workflows · fetched 2026-11-19 -->

# CI and Release Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.asf.yaml](.asf.yaml)
- [.github/actions/gh-api-approve-run/action.yml](.github/actions/gh-api-approve-run/action.yml)
- [.github/actions/gh-api-update-status/action.yml](.github/actions/gh-api-update-status/action.yml)
- [.github/actions/run-gradle/action.yml](.github/actions/run-gradle/action.yml)
- [.github/actions/setup-gradle/action.yml](.github/actions/setup-gradle/action.yml)
- [.github/actions/setup-python/action.yml](.github/actions/setup-python/action.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/scripts/checkstyle.py](.github/scripts/checkstyle.py)
- [.github/scripts/develocity_reports.py](.github/scripts/develocity_reports.py)
- [.github/scripts/format-test-catalog.py](.github/scripts/format-test-catalog.py)
- [.github/scripts/junit.py](.github/scripts/junit.py)
- [.github/scripts/pr-format.py](.github/scripts/pr-format.py)
- [.github/scripts/pr-reviewers-trailer.py](.github/scripts/pr-reviewers-trailer.py)
- [.github/scripts/rat.py](.github/scripts/rat.py)
- [.github/scripts/requirements.txt](.github/scripts/requirements.txt)
- [.github/scripts/thread-dump.sh](.github/scripts/thread-dump.sh)
- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/ci-complete.yml](.github/workflows/ci-complete.yml)
- [.github/workflows/deflake.yml](.github/workflows/deflake.yml)
- [.github/workflows/docker_build_and_test.yml](.github/workflows/docker_build_and_test.yml)
- [.github/workflows/docker_official_image_build_and_test.yml](.github/workflows/docker_official_image_build_and_test.yml)
- [.github/workflows/docker_promote.yml](.github/workflows/docker_promote.yml)
- [.github/workflows/docker_rc_release.yml](.github/workflows/docker_rc_release.yml)
- [.github/workflows/docker_scan.yml](.github/workflows/docker_scan.yml)
- [.github/workflows/generate-reports.yml](.github/workflows/generate-reports.yml)
- [.github/workflows/pr-labeled.yml](.github/workflows/pr-labeled.yml)
- [.github/workflows/pr-labels-cron.yml](.github/workflows/pr-labels-cron.yml)
- [.github/workflows/pr-linter.yml](.github/workflows/pr-linter.yml)
- [.github/workflows/pr-reviewed.yml](.github/workflows/pr-reviewed.yml)
- [.github/workflows/pr-reviewers-trailer-on-comment.yml](.github/workflows/pr-reviewers-trailer-on-comment.yml)
- [.github/workflows/pr-reviewers-trailer-on-review.yml](.github/workflows/pr-reviewers-trailer-on-review.yml)
- [.github/workflows/pr-update.yml](.github/workflows/pr-update.yml)
- [.github/workflows/prepare_docker_official_image_source.yml](.github/workflows/prepare_docker_official_image_source.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/workflow-requested.yml](.github/workflows/workflow-requested.yml)
- [committer-tools/README.md](committer-tools/README.md)
- [committer-tools/find-unfinished-test.py](committer-tools/find-unfinished-test.py)
- [committer-tools/refresh_collaborators.py](committer-tools/refresh_collaborators.py)
- [committer-tools/requirements.txt](committer-tools/requirements.txt)
- [committer-tools/reviewers.py](committer-tools/reviewers.py)
- [test-common/test-common-util/src/main/java/org/apache/kafka/common/test/api/Flaky.java](test-common/test-common-util/src/main/java/org/apache/kafka/common/test/api/Flaky.java)
- [test-common/test-common-util/src/main/java/org/apache/kafka/common/test/junit/CatalogTestFilter.java](test-common/test-common-util/src/main/java/org/apache/kafka/common/test/junit/CatalogTestFilter.java)

</details>



## Purpose and Scope

This page covers the continuous integration (CI), pull request linting, security scanning, build infrastructure, release tooling, and committer utilities used in the Apache Kafka repository. Apache Kafka leverages GitHub Actions workflows, composite actions, custom Python scripts, and Gradle build integrations to automate code validation, test execution, dependency and container CVE scanning, pull request triage, and release candidate promotion.

Sources: [.github/workflows/README.md:1-191](), [.github/workflows/build.yml:1-179]()

---

## GitHub Actions Workflow Architecture

The primary CI entry point is structured around decoupled workflows that segregate unprivileged PR execution from privileged secret-access execution. The core workflow hierarchy involves `ci.yml` (triggering on pull requests and pushes), which calls `build.yml` for compilation and testing, followed by `ci-complete.yml` to publish build scans using repository secrets.

```mermaid
graph TD
    subgraph "Event Triggers"
        A["Pull Request / Push"/.github/workflows/ci.yml]
    end
    subgraph "Unprivileged Context"
        B["Check and Test"/.github/workflows/build.yml] --> C["Compile & Gradle Check"/.github/workflows/build.yml:137-146]
        C --> D["Archive Build Scan Artifacts"/.github/workflows/build.yml:147-154]
    end
    subgraph "Privileged Context (Trunk/Complete)"
        E["CI Complete"/.github/workflows/ci-complete.yml] --> F["Download Scan Artifacts"/.github/workflows/ci-complete.yml:97-105]
        F --> G["Publish to Develocity"/.github/workflows/ci-complete.yml:117-133]
        G --> H["Update Commit Status"/.github/workflows/ci-complete.yml:145-155]
    end
    A --> B
    D -.->|"Artifacts"| E
```
*Figure 1: GitHub Actions CI execution pipeline bridging unprivileged PR runs to privileged build scan publishing.*

Sources: [.github/workflows/README.md:1-15](), [.github/workflows/build.yml:16-179](), [.github/workflows/ci-complete.yml:16-155]()

---

## Pull Request Linter and Triage Automation

To ensure consistent commit quality and streamline reviews, Kafka enforces strict PR formatting and automates lifecycle management through dedicated workflows and scripts.

```mermaid
graph TD
    subgraph "Trigger Events"
        EV1["Pull Request Synchronized/Reviewed"/.github/workflows/pr-reviewed.yml]
    end
    subgraph "Linter Execution"
        EV1 --> L1["Capture PR Number"/.github/workflows/README.md:116-117]
        L1 --> L2["PR Linter Workflow"/.github/workflows/pr-linter.yml]
        L2 --> L3["Execute Lint Script"/.github/scripts/pr-format.py]
    end
    subgraph "Validation Rules in pr-format.py"
        L3 --> R1["Title Length & Prefix Check (KAFKA-/MINOR/HOTFIX)"/.github/scripts/pr-format.py:114-121]
        L3 --> R2["Body Not Empty & Template Cleanup"/.github/scripts/pr-format.py:153-156]
        L3 --> R3["Reviewers Trailer Enforcement"/.github/scripts/pr-format.py:122]
    end
    subgraph "Stale Automation"
        ST["Nightly Cron Schedule"/.github/workflows/stale.yml] --> ST1["actions/stale@v10"/.github/workflows/stale.yml:41-48]
    end
```
*Figure 2: Pull request linting and validation workflow architecture.*

The `pr-format.py` script executes checks via the GitHub CLI (`gh`), verifying that:
* PR titles are between 15 and 120 characters, are not truncated (`...`), and start with `KAFKA-`, `MINOR`, or `HOTFIX` [.github/scripts/pr-format.py:114-121]().
* PR bodies are non-empty, remove template text, and contain a `Reviewers:` trailer if the PR has been approved [.github/scripts/pr-format.py:122-156]().

Sources: [.github/workflows/README.md:109-139](), [.github/workflows/pr-reviewed.yml](), [.github/workflows/pr-linter.yml](), [.github/scripts/pr-format.py:1-218](), [.github/workflows/stale.yml:1-63]()

---

## Gradle Setup and Develocity Build Scans

Gradle caching and build monitoring are encapsulated in composite actions and automation scripts. The setup-gradle action configures the JDK version, Gradle user home cache exclusions/inclusions, and Develocity access tokens [.github/actions/setup-gradle/action.yml:19-59]().

```mermaid
graph TD
    subgraph "Composite Action (.github/actions/setup-gradle/action.yml)"
        GA1["Setup Java Temurin"/.github/actions/setup-gradle/action.yml:39-43] --> GA2["Setup Gradle Action v5"/.github/actions/setup-gradle/action.yml:44-50]
        GA2 --> GA3["Configure Cache Read/Write"/.github/actions/setup-gradle/action.yml:51-53]
        GA3 --> GA4["Cache Gradle Caches & JDKs"/.github/actions/setup-gradle/action.yml:55-58]
    end
    subgraph "Build Scan Publishing (ci-complete.yml)"
        CS1["Extract Build Scan Archive"/.github/workflows/ci-complete.yml:97-105] --> CS2["Run buildScanPublishPrevious"/.github/workflows/ci-complete.yml:121-123]
        CS2 --> CS3["Update GitHub Commit Status via API"/.github/workflows/ci-complete.yml:145-155]
    end
```
*Figure 3: Gradle environment configuration and build scan data flow.*

Sources: [.github/actions/setup-gradle/action.yml:1-59](), [.github/workflows/ci-complete.yml:97-155]()

---

## Docker Image Building, Testing, and CVE Scanning

Apache Kafka provides workflows for building JVM and native container images, running integration tests via Docker Compose, and executing Trivy CVE vulnerability scans [.github/workflows/docker_scan.yml:1-46](), [.github/workflows/docker_build_and_test.yml:1-76]().

```mermaid
graph TD
    subgraph "Scheduled / Manual Triggers"
        DS["Daily Cron / Workflow Dispatch"/.github/workflows/docker_scan.yml:17-21]
    end
    subgraph "CVE Scanning Engine"
        DS --> T1["Matrix Strategy: Supported Tags"/.github/workflows/docker_scan.yml:26-30]
        T1 --> T2["Sandboxed Trivy Action"/.github/workflows/docker_scan.yml:32-40]
        T2 --> T3["Severity Filter (CRITICAL, HIGH)"/.github/workflows/docker_scan.yml:38]
        T3 --> T4["Upload Artifact Report"/.github/workflows/docker_scan.yml:41-46]
    end
    subgraph "Image Promotion Workflow"
        PR["docker_promote.yml"/.github/workflows/docker_promote.yml:16-27] --> P1["Setup Docker Buildx & QEMU"/.github/workflows/docker_promote.yml:33-36]
        P1 --> P2["Login to DockerHub"/.github/workflows/docker_promote.yml:37-41]
        P2 --> P3["docker buildx imagetools create"/.github/workflows/docker_promote.yml:42-47]
    end
```
*Figure 4: Container image CVE scanning and promotion workflow pipeline.*

Sources: [.github/workflows/docker_scan.yml:1-46](), [.github/workflows/docker_build_and_test.yml:1-76](), [.github/workflows/docker_promote.yml:1-47]()

---

## Release Tooling and Committer Utilities

Release and maintenance tooling resides in the `committer-tools/` and `.github/scripts/` directories. These directories contain scripts for:
* **Test Catalog Management**: Parsing JUnit XML reports (`.github/scripts/junit.py:1-185]`) and formatting test catalogs (`.github/scripts/format-test-catalog.py`).
* **Collaborator Refresh**: Managing and syncing ASF GitHub organization collaborators (`committer-tools/refresh_collaborators.py`).
* **License Verification**: Verifying rat checks and license compliance (`committer-tools/verify_license.py`).
* **Reviewer Tracking**: Automating review trailers and committer review validation (`committer-tools/reviewers.py`).

Sources: [.github/scripts/junit.py:1-185](), [.asf.yaml:37-50]()

---

