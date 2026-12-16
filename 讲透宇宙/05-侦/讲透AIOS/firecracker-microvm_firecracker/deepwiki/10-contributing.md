<!-- source: DeepWiki mcp.deepwiki.com · repo firecracker-microvm/firecracker · page 10 Contributing · fetched 2026-11-16 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.mailmap](.mailmap)
- [.python-version](.python-version)
- [CHARTER.md](CHARTER.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CREDITS.md](CREDITS.md)
- [MAINTAINERS.md](MAINTAINERS.md)
- [docs/RELEASE_POLICY.md](docs/RELEASE_POLICY.md)
- [docs/api-change-runbook.md](docs/api-change-runbook.md)
- [docs/dev-machine-setup.md](docs/dev-machine-setup.md)
- [docs/images/api_change_flowchart.png](docs/images/api_change_flowchart.png)
- [tools/update-credits.sh](tools/update-credits.sh)

</details>



This document provides guidelines and instructions for contributing to the Firecracker project. It covers development environment setup, code style guidelines, testing requirements, release policies, and the pull request process to help new contributors get started effectively.

## Contribution Workflow

Firecracker uses the “fork-and-pull” development model. To contribute, follow these steps:

1.  **Fork and Branch**: Create a fork of the repository and create a branch with a meaningful name for your contribution [CONTRIBUTING.md:26-28]().
2.  **Implementation**: Develop your changes ensuring they meet all quality standards, including documentation for all public functions [CONTRIBUTING.md:29-30](), [CONTRIBUTING.md:89-90]().
3.  **Pull Request**: Create a PR against the `main` branch. Prefix the title with `[RFC]` if you are seeking high-level feedback before final implementation [CONTRIBUTING.md:31-32](), [CONTRIBUTING.md:43-52]().
4.  **Review**: Obtain at least two approvals from [maintainers](MAINTAINERS.md) [CONTRIBUTING.md:33-35](). The maintainers are a dedicated team within Amazon [MAINTAINERS.md:3-14]().
5.  **Merge**: Once approved and all CI checks pass, a maintainer will merge the PR [CONTRIBUTING.md:39-40]().

### Contribution Quality Standards

| Standard | Requirement | Reference |
| :--- | :--- | :--- |
| **Logical Changes** | Separate each logical change into its own commit. | [CONTRIBUTING.md:79-79]() |
| **Testing** | Must pass all unit, style, and integration tests. | [CONTRIBUTING.md:80-83]() |
| **Coverage** | Unit test coverage must increase the overall project code coverage. | [CONTRIBUTING.md:85-85]() |
| **Unsafe Code** | Discouraged. Requires `JUSTIFICATION` and `SAFETY` comments. | [CONTRIBUTING.md:105-116]() |
| **Error Handling** | Avoid `unwrap()`. Prefer propagating errors or using `expect()`. | [CONTRIBUTING.md:131-134]() |
| **DCO** | All commits must be signed off (`git commit -s`). | [CONTRIBUTING.md:160-165]() |
| **Commit Messages** | Max 72 characters for title and body lines. | [CONTRIBUTING.md:91-103]() |

Sources: [CONTRIBUTING.md:21-173](), [MAINTAINERS.md:1-14](), [.github/pull_request_template.md:16-34]()

## Development Environment Setup

### Using devtool

Firecracker provides a `devtool` script that creates a consistent development environment using Docker containers. This tool abstracts the complexity of managing cross-compilation toolchains and testing dependencies.

**devtool Container Architecture**

```mermaid
flowchart TB
    subgraph "Host_System"
        DevtoolBash["tools/devtool<br/>Bash orchestrator"]
        FCRootDir["FC_ROOT_DIR<br/>Repository root"]
    end
    
    subgraph "Docker_Image_DEVCTR_IMAGE"
        ImageName["public.ecr.aws/firecracker/fcuvm"]
        
        subgraph "Installed_Tools"
            RustVersion["Rust Toolchain<br/>rust-toolchain.toml"]
            Targets["x86_64/aarch64-unknown-linux-musl"]
            PyTest["pytest<br/>Integration Framework"]
        end
    end
    
    subgraph "Key_Actions"
        CheckBuild["checkbuild --all<br/>Verify all architectures"]
        CheckStyle["checkstyle<br/>Run linters"]
        Fmt["fmt<br/>Auto-format code"]
    end
    
    DevtoolBash -->|"orchestrates"| CheckBuild
    DevtoolBash -->|"orchestrates"| CheckStyle
    CheckBuild -->|"docker run"| ImageName
    CheckStyle -->|"docker run"| ImageName
    Fmt -->|"docker run"| ImageName
```

Sources: [CONTRIBUTING.md:64-75](), [docs/dev-machine-setup.md:1-10]()

### Hardware Requirements

Firecracker requires KVM for resource virtualization. Development environments must be:
*   **Bare-metal**: Such as AWS `.metal` instances (e.g., `c5.metal`) [docs/dev-machine-setup.md:64-82]().
*   **Nested Virtualization**: VMs that support nested KVM, such as GCP N1/N2 instances with nested virtualization enabled or VMware Fusion on macOS [docs/dev-machine-setup.md:18-53](), [docs/dev-machine-setup.md:113-171]().

Sources: [docs/dev-machine-setup.md:3-9](), [docs/dev-machine-setup.md:64-109]()

## Code Style and Automated Checks

Quality and style standards are enforced automatically. You can set up a git pre-commit hook to run these locally to avoid CI failures [CONTRIBUTING.md:59-68]().

### Style Enforcement and Quality Mapping

```mermaid
flowchart LR
    subgraph "Natural_Language_Policy"
        P1["Alphabetical Dependencies"]
        P2["Rust Formatting"]
        P3["License Acceptance"]
        P4["Sign-off (DCO)"]
        P5["Commit Message Format"]
    end

    subgraph "Code_Entity_Space"
        S1["devtool checkstyle"]
        S2["devtool fmt"]
        S3["PR Template Checklist"]
        S4["DCO Sign-off"]
        S5["Commit Message Rules"]
    end

    P1 -.-> S1
    P2 -.-> S2
    P3 -.-> S3
    P4 -.-> S4
    P5 -.-> S5
    
    S1 -->|"runs"| CargoSort["cargo-sort"]
    S1 -->|"runs"| Clippy["cargo clippy"]
    S2 -->|"runs"| CargoFmt["cargo fmt"]
    S4 -->|"checked by"| GitS["git commit -s"]
    S5 -->|"enforced by"| GitLint["72 char limit"]
```

### Key Style Rules
*   **Rust Formatting**: Code must be formatted using the project's rustfmt configuration [CONTRIBUTING.md:72-75]().
*   **Unsafe Usage**: Usage of `unsafe` is heavily discouraged and requires quantifiable justification (e.g., benchmarks) and a safety comment explaining why Undefined Behavior (UB) is impossible [CONTRIBUTING.md:105-116]().
*   **Panic Prevention**: Avoid `Option::unwrap` and `Result::unwrap`. Prefer propagating errors using the `?` operator or providing context with `expect()` [CONTRIBUTING.md:131-134]().
*   **Commit Signatures**: Each commit must be signed off to acknowledge the Apache 2.0 license and Developer Certificate of Origin [CONTRIBUTING.md:160-173]().

Sources: [CONTRIBUTING.md:57-173](), [.github/pull_request_template.md:21-22]()

## Release and API Policy

Firecracker follows [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html) [docs/RELEASE_POLICY.md:9-12]().

### Release Lifecycle
The maintainers provide patch releases for critical bugs and security issues for [docs/RELEASE_POLICY.md:45-53]():
*   The last two `vMAJOR.MINOR` releases for up to 1 year from release date.
*   Any `vMAJOR.MINOR` release for at least 6 months from release date.
*   The latest `MINOR` for each `vMAJOR` for 1 year since release date.

### API Versioning and Deprecation
The API version is equivalent to the binary version [docs/RELEASE_POLICY.md:11-12]().

| Change Category | Version Increment | Policy |
| :--- | :--- | :--- |
| **Breaking Change** | `MAJOR` | Required for removing API elements or changing existing functionality [docs/RELEASE_POLICY.md:30-37](). |
| **New Feature** | `MINOR` | Adding new APIs or functionality in a backwards-compatible way [docs/RELEASE_POLICY.md:23-29](). |
| **Bug Fix** | `PATCH` | Backwards-compatible fixes that do not change behavior [docs/RELEASE_POLICY.md:20-22](). |
| **Deprecation** | N/A | Elements remain supported until the next `MAJOR` version [docs/RELEASE_POLICY.md:126-132](). |

### API Change Triaging
Changes are categorized as *breaking* or *non-breaking* to maintain compatibility for user-generated clients [docs/api-change-runbook.md:24-25]().

**Breaking Changes (MAJOR)**:
*   Adding a new mandatory endpoint or HTTP method [docs/api-change-runbook.md:36-36]().
*   Removing an endpoint/method [docs/api-change-runbook.md:37-37]().
*   Adding mandatory request fields/headers [docs/api-change-runbook.md:38-38]().

**Non-Breaking Changes (MINOR)**:
*   Deprecating an endpoint/field [docs/api-change-runbook.md:51-51]().
*   Adding optional request headers/fields [docs/api-change-runbook.md:53-53]().
*   Changing metrics output format [docs/api-change-runbook.md:59-59]().

### Deprecation Strategy
When changing an endpoint, Firecracker typically creates a versioned clone (e.g., appending `/v2` to the URI) and marks the old one as deprecated [docs/api-change-runbook.md:131-138](). Deprecated elements are supported until the next major version release [docs/api-change-runbook.md:74-75]().

### Developer Preview
A feature is in developer preview if marked in the roadmap or release notes [docs/RELEASE_POLICY.md:137-141](). These features should not be used in production [docs/RELEASE_POLICY.md:142-142]().

Sources: [docs/RELEASE_POLICY.md:1-142](), [docs/api-change-runbook.md:1-157](), [.github/pull_request_template.md:29-30]()

## Testing and Code Ownership

Every PR must include testing that validates the changes.

*   **Unit Tests**: Must increase overall project code coverage [CONTRIBUTING.md:85-85]().
*   **Integration Tests**: Required for any new functionality [CONTRIBUTING.md:87-87]().
*   **Architecture Support**: PRs must pass build checks on all supported architectures (x86_64 and aarch64) using `tools/devtool checkbuild --all` [ .github/pull_request_template.md:19-20]().

### Code Owners
Specific areas of the repository have designated owners for review [ .github/CODEOWNERS:1-17]():
*   **Policy and Legal Documents**: `**/*policy*.md`, `LICENSE`, `NOTICE` are owned by `@Manciukic`, `@micz010`, and `@marco-marangoni`.
*   **Security**: `SECURITY.md` and `.cargo/audit.toml` are also covered by the same owners.

Sources: [CONTRIBUTING.md:77-90](), [MAINTAINERS.md:1-14](), [.github/CODEOWNERS:1-16]()

---

