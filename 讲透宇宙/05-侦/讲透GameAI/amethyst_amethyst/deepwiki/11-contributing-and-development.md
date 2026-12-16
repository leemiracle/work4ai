<!-- source: DeepWiki mcp.deepwiki.com · repo amethyst/amethyst · page 11 Contributing and Development · fetched 2026-11-12 -->

# Contributing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/pull_request_template.md
- .github/workflows/ci.yml
- .rusty-hook.toml
- bors.toml
- docs-nginx.conf.sigil
- docs/CONTRIBUTING.md
- script/pre-commit

</details>



This document provides comprehensive information for developers who want to contribute to the Amethyst game engine. It covers the contribution process, development workflows, testing procedures, and the continuous integration pipeline. For information about the engine's architecture, see [Core Architecture](#2).

## Overview of the Contribution Process

Amethyst is an open-source project that welcomes contributions from the community. All interactions with the project are subject to the project's Code of Conduct as specified in [docs/CONTRIBUTING.md:1-1]().

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Set Up Development Environment"]
    C --> D["Create Feature Branch"]
    D --> E["Make Code Changes"]
    E --> F["Run Tests & Lints"]
    F --> G{"All Checks Pass?"}
    G -->|"No"| E
    G -->|"Yes"| H["Create Pull Request"]
    H --> I["CI Pipeline Runs"]
    I --> J{"CI Passes?"}
    J -->|"No"| E
    J -->|"Yes"| K["Code Review"]
    K --> L{"Changes Requested?"}
    L -->|"Yes"| E
    L -->|"No"| M["Reviewer: bors r+"]
    M --> N["Bors Runs Final Tests"]
    N --> O{"Tests Pass?"}
    O -->|"No"| E
    O -->|"Yes"| P["Merged into Main Branch"]
```

Sources: [docs/CONTRIBUTING.md:37-181]()

## Setting Up the Development Environment

To start contributing to Amethyst, you need to set up a proper development environment:

1. Install [git lfs](https://git-lfs.github.com/) as it's required for handling large binary assets
2. Fork the Amethyst repository on GitHub
3. Clone your fork locally:
   ```bash
   git clone https://github.com/YOUR-USERNAME/amethyst.git
   cd amethyst
   ```
4. Set up upstream remote for syncing your fork:
   ```bash
   git remote add upstream git@github.com:amethyst/amethyst.git
   ```

Sources: [docs/CONTRIBUTING.md:41-46]()

## Development Workflow

### Branch Management

When you clone the repository, you'll be on the `main` branch, which contains all new work that hasn't been released yet. For adding new features, base your work off this branch. If you're fixing an issue in an older release, check out the appropriate tag using `git checkout TAG` (e.g., `v0.8.0`).

### Making Changes

1. Create a branch for your changes:
   ```bash
   git checkout -b my-feature-branch
   ```
2. Make your changes, following the [Git Style Guide](https://github.com/agis/git-style-guide) and [Commit Message Guidelines](https://gist.github.com/robertpainsi/b632364184e70900af4ab688decf6f53)
3. Keep your branch updated with upstream changes:
   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

Sources: [docs/CONTRIBUTING.md:47-181]()

### Testing Changes

Before submitting your pull request, ensure all these checks pass:

```mermaid
flowchart LR
    A["Your Code Changes"] --> B["Rust Formatting"]
    A --> C["Clippy Lints"]
    A --> D["Unit Tests"]
    A --> E["Run Examples"]
    A --> F["Documentation"]
    
    B --> B1["cargo +nightly fmt --all"]
    C --> C1["cargo +nightly clippy --workspace --all-targets --all-features -Z unstable-options"]
    D --> D1["cargo test --workspace --all-features"]
    E --> E1["cargo run -p $YOUR_EXAMPLE"]
    F --> F1["mdbook test -L ./target/debug/deps book"]
    
    B1 --> G["Ready for PR"]
    C1 --> G
    D1 --> G
    E1 --> G
    F1 --> G
```

The repository includes a pre-commit hook script at [script/pre-commit]() that can help automate some of these checks before committing.

Sources: [docs/CONTRIBUTING.md:53-69](), [.rusty-hook.toml:1-12](), [script/pre-commit:1-18]()

## Pull Request Process

### Submission Requirements

When submitting a pull request, ensure the following:

1. Your PR is rebased on a recent version of the target branch.
2. All linting and testing commands pass:
   - Code formatting with `cargo +nightly fmt --all`
   - Linting with `cargo +nightly clippy`
   - Tests with `cargo test --workspace --all-features`
   - Examples work correctly
   - Documentation is updated if needed
3. You have granted non-exclusive rights to your code under both the MIT License and Apache License 2.0.
4. For new features or changes to existing features, documentation and examples are updated.

Sources: [docs/CONTRIBUTING.md:53-69](), [.github/pull_request_template.md:24-31]()

### Code Review Process

After submitting your PR:

1. Wait for a review from a trusted contributor or member.
2. If no one responds, you can mention a developer or ask for review on Discord.
3. Address any feedback by making additional commits.
4. Once approved, your code will be merged using the Bors merge bot.

### Merge Process with Bors

Amethyst uses [Bors](https://bors.tech/) to manage the merging of pull requests:

```mermaid
flowchart TD
    A["Pull Request with Approvals"] --> B["Reviewer Types 'bors r+'"]
    B --> C["Bors Creates Staging Branch"]
    C --> D["CI Runs on Staging Branch"]
    D --> E{"All Tests Pass?"}
    E -->|"Yes"| F["Bors Merges to Main"]
    E -->|"No"| G["PR Marked as Failed"]
    G --> H["Author Fixes Issues"]
    H --> A
    
    subgraph "Special Cases"
        I["Urgent Fix PR"] --> J["Expedited Review"]
        J --> K["Immediate 'bors r+'"]
        K --> C
        
        L["Architecture Change / RFC"] --> M["3+ Member Approvals Required"]
        M --> N["Extended Review Period"]
        N --> B
    end
```

The merge protocol includes these rules:

1. PRs must be approved by at least one trusted contributor or member
2. Merging is done with `bors r+` or `bors r=@reviewer1, @reviewer2` for multiple reviewers
3. Only block merging if the changes are relevant to a team you've joined

Special cases include:
- Urgent fixes can bypass some review requirements
- Experimental branches have relaxed review requirements
- Architecture changes (labeled `type: RFC`) need at least three approvals from members

Sources: [docs/CONTRIBUTING.md:86-118](), [bors.toml:1-31]()

## Continuous Integration Pipeline

Amethyst uses GitHub Actions for continuous integration testing of all pull requests and pushes to protected branches.

```mermaid
flowchart TD
    A["PR Created/Updated"] --> B["GitHub Actions CI Triggered"]
    
    B --> C1["macOS Tests"]
    B --> C2["Windows Tests"] 
    B --> C3["Ubuntu Tests"]
    
    subgraph "Each Platform Matrix"
        C1 --> D1["Rust Stable"]
        C1 --> D2["Rust Beta"]
        C1 --> D3["Rust Nightly"]
    end
    
    D3 --> E1["Format Check"]
    D3 --> E2["Clippy Lint Check"]
    
    D1 --> F1["Unit Tests"]
    D1 --> F2["Documentation Tests"]
    D1 --> F3["Book Build & Test"]
    
    E1 --> G["CI Results Reported"]
    E2 --> G
    F1 --> G
    F2 --> G
    F3 --> G
    
    G --> H["Bors Merge Decision"]
```

The CI process tests on multiple operating systems (macOS, Windows, Ubuntu) and multiple Rust toolchains (stable, beta, nightly). It performs several checks:

1. Code formatting with `rustfmt`
2. Linting with `clippy`
3. Running tests with `cargo test`
4. Testing documentation examples
5. Building and testing the book with `mdbook`

The `.github/workflows/ci.yml` file defines the complete CI pipeline configuration.

Sources: [.github/workflows/ci.yml:1-86](), [bors.toml:1-31]()

## Profiling the Engine

Amethyst includes built-in profiling capabilities that can help identify performance bottlenecks:

1. Build the engine with the `profiler` feature:
   ```bash
   cargo build --release --features profiler
   ```
   
2. Run your application or example with profiling enabled:
   ```bash
   cargo run -p my_example --release --features profiler
   ```
   
3. After the application shuts down, a `thread_profile.json` file will be generated
   
4. View this file in Chromium's tracing utility:
   - Launch Chromium/Chrome
   - Navigate to `about:tracing`
   - Click "Load" and select the `thread_profile.json` file

This provides detailed timing information about engine performance. Amethyst uses the same profiling method as [webrender](https://github.com/servo/webrender).

Sources: [docs/CONTRIBUTING.md:272-293]()

## Documentation Guidelines

Documentation is a vital part of the Amethyst project. There are two main types of documentation:

1. **API documentation** - Generated from source code comments with Rustdoc
2. **The Amethyst book** - Written in Markdown and built with mdBook

When contributing to documentation, follow these guidelines:

- Lines should not exceed 80 characters in length
- Use reference-style Markdown links for external links
- Rust code snippets should be compilable when possible
- Format code snippets with triple backticks and the `rust` modifier
- Use `#` to hide lines necessary for compilation but irrelevant to the example
- Use `//` for in-code comments

To test documentation:

```bash
# First clean up artifacts and rebuild
rm -rf ./target/debug/deps/libamethyst*
cargo test --workspace --features=empty,tiles --no-run

# Test the book
mdbook test -L ./target/debug/deps book

# Serve the book locally to preview
mdbook serve book
```

Sources: [docs/CONTRIBUTING.md:183-269]()

## Useful Resources

- [Amethyst Discord](https://discord.gg/amethyst) - The project's public chat room
- Design Inspiration resources listed in [docs/CONTRIBUTING.md:298-305]()
- Rust resources:
  - [The Rust Programming Language](https://doc.rust-lang.org/book/)
  - [Rust By Example](http://rustbyexample.com/)
- Git resources:
  - [How to write a Git commit message](https://chris.beams.io/posts/git-commit/)

Sources: [docs/CONTRIBUTING.md:294-334]()

---

