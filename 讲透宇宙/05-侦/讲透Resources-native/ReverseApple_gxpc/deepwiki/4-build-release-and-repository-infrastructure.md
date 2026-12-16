<!-- source: DeepWiki mcp.deepwiki.com · repo ReverseApple/gxpc · page 4 Build, Release and Repository Infrastructure · fetched 2026-11-16 -->

# Build, Release and Repository Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.goreleaser.yaml](.goreleaser.yaml)

</details>



## Purpose and Scope

This page provides a high-level overview of the build pipelines, release automation, dependency management, and repository metadata for the `gxpc` codebase. Because `gxpc` combines a Go host application with Frida's C bindings and native libraries (`libfrida-core`), building and releasing require cross-compilation infrastructure capable of integrating native Frida development kits (`devkits`) via CGO.

For detailed technical breakdowns of individual infrastructure components, see the following child pages:
- [Release Workflow and GoReleaser](#4.1) — Detailed breakdown of the tag-triggered GitHub Actions workflow and GoReleaser configuration.
- [Frida Devkit Install Action](#4.2) — Implementation of the composite action that downloads and unpacks architecture-specific Frida devkits.
- [Dependencies and Repo Meta](#4.3) — Overview of `go.mod`, npm manifests, Dependabot configuration, and repository metadata files.

```
Title: "Build and Release Pipeline Architecture"
graph TD
    Tag[".github/workflows/release.yml:3-5"] -->|Triggers| GH[GitHubActionsWorkflow]
    GH -->|Downloads amd64 Devkit| IDA1[./.github/actions/install-frida-devkit]
    GH -->|Downloads arm64 Devkit| IDA2[./.github/actions/install-frida-devkit]
    IDA1 -->|Populates /tmp/data/macos_amd64| GR[.goreleaser.yaml]
    IDA2 -->|Populates /tmp/data/macos_arm64| GR
    GR -->|Builds darwin/amd64| Bin1["bin/gxpc (amd64)"]
    GR -->|Builds darwin/arm64| Bin2["bin/gxpc (arm64)"]
```
Sources: [.github/workflows/release.yml:1-5](), [.github/workflows/release.yml:29-44](), [.goreleaser.yaml:5-30]()

---

## 4.1 Release Workflow and GoReleaser

The automated release process is driven by GitHub Actions when a version tag (`v*.*.*`) is pushed to the repository [.github/workflows/release.yml:1-5](). The workflow executes on a macOS runner (`macos-latest`) to ensure native compatibility with macOS target environments [.github/workflows/release.yml:12](). 

After setting up the Go environment and fetching repository tags [.github/workflows/release.yml:20-27](), the workflow invokes GoReleaser [.github/workflows/release.yml:45-50](). GoReleaser compiles multi-architecture macOS binaries (`darwin/amd64` and `darwin/arm64`) with CGO enabled, linking against the pre-extracted Frida devkits [.goreleaser.yaml:5-30]().

For detailed configuration steps, environment variables, and artifact publishing details, see [Release Workflow and GoReleaser](#4.1).

Sources: [.github/workflows/release.yml:1-52](), [.goreleaser.yaml:1-40]()

---

## 4.2 Frida Devkit Install Action

Because `gxpc` links directly against Frida's core C libraries via CGO, the build pipeline requires architecture-specific Frida development headers and static/dynamic libraries. These assets are fetched and provisioned using a custom composite GitHub Actions workflow located in the repository [.github/workflows/release.yml:29-44]().

The install action downloads the requested Frida version's devkit for target architectures (`x86_64` and `arm64`) and unpacks them into designated staging directories (such as `/tmp/data/macos_amd64` and `/tmp/data/macos_arm64`), making them accessible to GoReleaser's CGO compiler flags [.github/workflows/release.yml:29-44](), [.goreleaser.yaml:7-24]().

For implementation details of the composite action, see [Frida Devkit Install Action](#4.2).

Sources: [.github/workflows/release.yml:29-44](), [.goreleaser.yaml:7-24]()

---

## 4.3 Dependencies and Repo Meta

Repository maintenance is supported by dependency tracking and repository metadata configurations. Go dependencies are governed by standard module files (`go.mod` and `go.sum`), while the TypeScript Frida agent manages its dependencies via npm manifests. 

Additionally, repository hygiene is enforced through automated update bots (Dependabot), code owners files (`CODEOWNERS`), ignore patterns (`.gitignore`), and licensing information (`LICENSE`).

For a comprehensive review of these dependency manifests and repository meta files, see [Dependencies and Repo Meta](#4.3).

Sources: [.goreleaser.yaml:1-3]()

---

