<!-- source: DeepWiki mcp.deepwiki.com · repo Hmbown/CodeWhale · page 12 Contributing Guide · fetched 2026-11-19 -->

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/APPROVED_CONTRIBUTORS](.github/APPROVED_CONTRIBUTORS)
- [.github/AUTHOR_MAP](.github/AUTHOR_MAP)
- [.github/workflows/approve-contributor.yml](.github/workflows/approve-contributor.yml)
- [.github/workflows/auto-close-harvested.yml](.github/workflows/auto-close-harvested.yml)
- [.github/workflows/issue-gate.yml](.github/workflows/issue-gate.yml)
- [.github/workflows/pr-gate.yml](.github/workflows/pr-gate.yml)
- [.github/workflows/spam-lockdown.yml](.github/workflows/spam-lockdown.yml)
- [.github/workflows/triage.yml](.github/workflows/triage.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/CONTRIBUTORS.md](docs/CONTRIBUTORS.md)
- [docs/DOGFOOD_v0.8.67_CURSOR_RESULTS.md](docs/DOGFOOD_v0.8.67_CURSOR_RESULTS.md)

</details>



This guide outlines the technical requirements and community workflows for contributing to CodeWhale. The project maintains high standards for code quality and security while employing a "harvest" model to ensure contributor efforts are credited even when manual intervention is required for landing.

## Prerequisites

To develop CodeWhale, the following toolchain is required:

*   **Rust 1.88+**: The project utilizes features from the **Edition 2024** release [CONTRIBUTING.md:7-9]().
*   **Cargo**: Standard Rust package manager [CONTRIBUTING.md:10]().
*   **Git**: Version control [CONTRIBUTING.md:11]().

Sources: [CONTRIBUTING.md:7-11]()

## Development Workflow

### Standard Commands
Contributors should follow this sequence for local development:

| Action | Command | Source |
| :--- | :--- | :--- |
| **Build** | `cargo build` | [CONTRIBUTING.md:23]() |
| **Test** | `cargo test --workspace --all-features` | [CONTRIBUTING.md:28]() |
| **Run** | `cargo run --bin codewhale` | [CONTRIBUTING.md:33]() |
| **Format** | `cargo fmt` | [CONTRIBUTING.md:40]() |
| **Lint** | `cargo clippy` | [CONTRIBUTING.md:41]() |

Sources: [CONTRIBUTING.md:23-41]()

### Code Style & Conventions
*   **Naming**: Follow standard Rust conventions (snake_case for functions/variables, CamelCase for types) [CONTRIBUTING.md:42]().
*   **Documentation**: Public APIs must include documentation comments [CONTRIBUTING.md:43]().
*   **Testing**: Unit tests should be colocated in `#[cfg(test)]` modules within the source files. Integration tests reside in the `tests/` directory of the *owning crate* (e.g., `crates/tui/tests/` or `crates/state/tests/`). The repository root `tests/` directory is not used [CONTRIBUTING.md:49-52]().

Sources: [CONTRIBUTING.md:42-52]()

### Commit Messages
CodeWhale follows the Conventional Commits specification [CONTRIBUTING.md:56-63]():
*   `feat:` New features.
*   `fix:` Bug fixes.
*   `docs:` Documentation updates.
*   `refactor:` Code refactoring.
*   `test:` Adding or updating tests.
*   `chore:` Maintenance tasks.

Example: `feat: add doctor subcommand for system diagnostics` [CONTRIBUTING.md:65]().

Sources: [CONTRIBUTING.md:56-65]()

## The Harvest Model

CodeWhale uses a "land what's useful" approach. While well-scoped PRs are merged directly, maintainers may "harvest" code from larger or conflicting PRs to speed up the integration process [CONTRIBUTING.md:75-85]().

### Harvest Logic and Attribution
When a maintainer harvests code, they create a new commit on `main` that adapts the contributor's work.
1.  **Credit**: The commit body includes `Harvested from PR #N by @author` [CONTRIBUTING.md:67-69]().
2.  **Authorship**: Maintainers preserve original author identity via cherry-picks or `Co-authored-by` trailers [CONTRIBUTING.md:98-101]().
3.  **Automation**: The `auto-close-harvested.yml` workflow watches for the harvest pattern in `push` events to `main` and closes the PR with a link to the commit [.github/workflows/auto-close-harvested.yml:1-14]().

### Identity Mapping Architecture
The system bridges GitHub identities to local git commit data using `AUTHOR_MAP`.

**Identity Mapping Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["Contributor @idling11"]
        PR["Pull Request #3235"]
    end

    subgraph "Code Entity Space"
        MapFile[".github/AUTHOR_MAP"]
        AutoClose["auto-close-harvested.yml"]
        Identity["AUTHOR_MAP Entry"]
    end

    User -->|Looked up in| MapFile
    MapFile -->|Identifies| Identity
    Identity -->|Maps to| GH_NOREPLY["8055620+idling11@users.noreply.github.com"]
    PR -->|Closed by| AutoClose
    AutoClose -->|Uses| GH_NOREPLY
```
Sources: [.github/AUTHOR_MAP:33-35](), [.github/workflows/auto-close-harvested.yml:83-92]()

## Contribution Gates

To manage community contributions securely, CodeWhale employs a maintainer-managed gate system for PRs and Issues.

### Gate Modes
The gate behavior is controlled by the `CONTRIBUTION_GATE_MODE` environment variable in workflow files [.github/workflows/pr-gate.yml:12-15]():
*   **dry-run**: Unapproved PRs receive a welcome message but remain open [.github/workflows/pr-gate.yml:77]().
*   **enforce**: PRs from users not in the approved list are automatically closed [.github/workflows/pr-gate.yml:105-110]().

Sources: [.github/workflows/pr-gate.yml:12-15](), [.github/workflows/pr-gate.yml:105-110]()

### Approved Contributors
Approvals are stored in `.github/APPROVED_CONTRIBUTORS` [.github/APPROVED_CONTRIBUTORS:1-11]().
*   **Scope**: Entries can be `pr:username`, `issue:username`, or `all:username` [.github/APPROVED_CONTRIBUTORS:8-10]().
*   **Bypass**: Repository Owners, Members, and Collaborators bypass the gate automatically [.github/workflows/pr-gate.yml:28-36]().

Sources: [.github/APPROVED_CONTRIBUTORS:1-11](), [.github/workflows/pr-gate.yml:28-36]()

### Approval Commands
Maintainers grant access using slash commands in GitHub comments, which trigger the `approve-contributor.yml` workflow [.github/workflows/approve-contributor.yml:1-5]():
*   `/lgtm`: Grants PR access (adds `pr:username`) [.github/workflows/approve-contributor.yml:31]().
*   `/lgtmi`: Grants issue access (adds `issue:username`) [.github/workflows/approve-contributor.yml:33]().

**PR Intake & Approval Workflow**
```mermaid
flowchart TD
    subgraph "GitHub Interface"
        PR["pull_request_target"]
        Comment["issue_comment (/lgtm)"]
    end

    subgraph "Workflow Logic"
        PRGate["pr-gate.yml"]
        ApproveWork["approve-contributor.yml"]
        AllowList[".github/APPROVED_CONTRIBUTORS"]
    end

    PR --> PRGate
    PRGate -->|Check| AllowList
    Comment --> ApproveWork
    ApproveWork -->|Update| AllowList
    AllowList -->|Result| Decision{"Approved?"}
    Decision -- No --> Close["github.rest.pulls.update(state: 'closed')"]
    Decision -- Yes --> Proceed["Allow CI/Review"]
```
Sources: [.github/workflows/pr-gate.yml:105-110](), [.github/workflows/approve-contributor.yml:157-192]()

## Layered and EPIC Work

For large-scale architectural changes, CodeWhale requires a "layered" approach to prevent PR bloat [CONTRIBUTING.md:143-144]().

1.  **Tracking Issue**: Start with a tracking issue or EPIC when work spans multiple PRs [CONTRIBUTING.md:148-149]().
2.  **Slice Isolation**: Keep each implementation PR focused on one behavior boundary [CONTRIBUTING.md:150]().
3.  **Dependency Marking**: Stacked PRs should be marked as `Draft / depends on #NNNN` [CONTRIBUTING.md:152-153]().
4.  **PR Description**: Use `Closes #...` only when a slice fully satisfies an issue [CONTRIBUTING.md:160-162]().

Sources: [CONTRIBUTING.md:143-162]()

## Critical Boundaries
Certain areas of the codebase are subject to stricter scrutiny and are unlikely to be merged via Direct Merge without prior maintainer sign-off [CONTRIBUTING.md:137-141]():
*   **Auth/Credential Flows**: Changes to API key storage or OS keyring logic.
*   **Sandbox Policy**: Modifications to macOS Seatbelt or Linux Landlock profiles.
*   **Release Plumbing**: Changes to `.github/workflows/` or npm publishing scripts.
*   **Prompts**: Content in the core constitution or system prompts.

Sources: [CONTRIBUTING.md:137-141]()

## Triage and Spam Control
The repository uses automated scripts to manage incoming reports and keep the workspace clean.

### Auto-Labeling
The `triage.yml` workflow automatically labels issues based on title and body keywords [.github/workflows/triage.yml:15-44]():
*   **Type**: `bug`, `enhancement`, `documentation`, `question`.
*   **Locale**: Title containing CJK characters adds `lang:zh` [.github/workflows/triage.yml:32]().
*   **Area**: Maps keywords like `crates/tui` to `area:tui` or `mcp` to `area:mcp` [.github/workflows/triage.yml:35-40]().

### Spam Lockdown
To protect maintainer bandwidth, the `spam-lockdown.yml` workflow monitors new accounts (less than 30 days old) [.github/workflows/spam-lockdown.yml:23-25](). If an issue title or body matches patterns for crypto spam, SEO services, or unrelated promotions, the issue is auto-closed and labeled as `spam` [.github/workflows/spam-lockdown.yml:28-74]().

Sources: [.github/workflows/triage.yml:1-64](), [.github/workflows/spam-lockdown.yml:1-75]()

---

