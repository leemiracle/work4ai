<!-- source: DeepWiki mcp.deepwiki.com · repo mudler/LocalAI · page 9 CI/CD and Automation · fetched 2026-11-19 -->

# CI/CD and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/ci-bot-pull-requests.md](.agents/ci-bot-pull-requests.md)
- [.agents/ci-caching.md](.agents/ci-caching.md)
- [.github/backend-matrix.yml](.github/backend-matrix.yml)
- [.github/checksum_checker.sh](.github/checksum_checker.sh)
- [.github/ci/galleryedit/edit.go](.github/ci/galleryedit/edit.go)
- [.github/ci/refresh-site-counters.sh](.github/ci/refresh-site-counters.sh)
- [.github/ci/variantproposals/edit.go](.github/ci/variantproposals/edit.go)
- [.github/ci/variantproposals/edit_test.go](.github/ci/variantproposals/edit_test.go)
- [.github/ci/variantproposals/index.go](.github/ci/variantproposals/index.go)
- [.github/ci/variantproposals/main.go](.github/ci/variantproposals/main.go)
- [.github/ci/variantproposals/propose.go](.github/ci/variantproposals/propose.go)
- [.github/ci/variantproposals/propose_test.go](.github/ci/variantproposals/propose_test.go)
- [.github/gallery-agent/gallery.go](.github/gallery-agent/gallery.go)
- [.github/gallery-agent/helpers.go](.github/gallery-agent/helpers.go)
- [.github/gallery-agent/library.go](.github/gallery-agent/library.go)
- [.github/gallery-agent/main.go](.github/gallery-agent/main.go)
- [.github/gallery-agent/testing.go](.github/gallery-agent/testing.go)
- [.github/workflows/backend.yml](.github/workflows/backend.yml)
- [.github/workflows/backend_build.yml](.github/workflows/backend_build.yml)
- [.github/workflows/backend_build_darwin.yml](.github/workflows/backend_build_darwin.yml)
- [.github/workflows/backend_pr.yml](.github/workflows/backend_pr.yml)
- [.github/workflows/base-images.yml](.github/workflows/base-images.yml)
- [.github/workflows/build-test.yaml](.github/workflows/build-test.yaml)
- [.github/workflows/bump-inference-defaults.yml](.github/workflows/bump-inference-defaults.yml)
- [.github/workflows/bump_deps.yaml](.github/workflows/bump_deps.yaml)
- [.github/workflows/bump_docs.yaml](.github/workflows/bump_docs.yaml)
- [.github/workflows/checksum_checker.yaml](.github/workflows/checksum_checker.yaml)
- [.github/workflows/gallery-agent.yaml](.github/workflows/gallery-agent.yaml)
- [.github/workflows/gallery_variant_proposals.yaml](.github/workflows/gallery_variant_proposals.yaml)
- [.github/workflows/image-pr.yml](.github/workflows/image-pr.yml)
- [.github/workflows/image.yml](.github/workflows/image.yml)
- [.github/workflows/image_build.yml](.github/workflows/image_build.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/refresh-site-counters.yml](.github/workflows/refresh-site-counters.yml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/secscan.yaml](.github/workflows/secscan.yaml)
- [.github/workflows/test-extra.yml](.github/workflows/test-extra.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/tests-aio.yml](.github/workflows/tests-aio.yml)
- [.github/workflows/tests-e2e.yml](.github/workflows/tests-e2e.yml)
- [.github/workflows/tests-pii-ner-e2e.yml](.github/workflows/tests-pii-ner-e2e.yml)
- [.github/workflows/tests-ui-e2e.yml](.github/workflows/tests-ui-e2e.yml)
- [.github/workflows/update_swagger.yaml](.github/workflows/update_swagger.yaml)
- [.github/workflows/yaml-check.yml](.github/workflows/yaml-check.yml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [backend/Dockerfile.base-grpc-builder](backend/Dockerfile.base-grpc-builder)
- [backend/index.yaml](backend/index.yaml)
- [core/http/react-ui/e2e/addons-refresh.spec.js](core/http/react-ui/e2e/addons-refresh.spec.js)
- [docs/content/contributing/build-from-source.md](docs/content/contributing/build-from-source.md)
- [scripts/changed-backends.js](scripts/changed-backends.js)
- [scripts/lib/backend-filter.mjs](scripts/lib/backend-filter.mjs)
- [scripts/lib/backend-filter_test.mjs](scripts/lib/backend-filter_test.mjs)
- [website/data/stats.yaml](website/data/stats.yaml)

</details>



This page provides an overview of LocalAI's continuous integration, continuous deployment, and automation infrastructure. It covers the GitHub Actions workflows that build container images, run tests, maintain dependencies, manage backend and model catalogs, and automate releases.

For detailed information on specific aspects, see the child pages:
- [Build Workflows](#9.1) — Image build matrix, backend compilation workflows, caching strategy and registry publishing.
- [Test Workflows](#9.2) — Test suites across Linux, macOS and containers, including e2e, UI unit/e2e and add-on suites.
- [Gallery Automation](#9.3) — Automated model discovery via the gallery agent, apex/variant proposal scripts, checksum verification and version bumps.
- [Release Process](#9.4) — `goreleaser` configuration, platform-specific builds, release notifications and publishing.
- [Documentation Site and Marketing Website](#9.5) — Hugo docs site (`docs/`) and the marketing website (`website/`) with blog, ecosystem data, stats workflows and gh-pages deployment.

## Purpose and Scope

LocalAI's automation system ensures reliable and efficient software delivery by integrating specialized workflows for:

- **Multi-platform container image and backend builds** spanning CPU, CUDA (`cublas`), ROCm (`hipblas`), and single/multi-arch matrices defined in `[.github/workflows/image.yml:68-156]()` and `[.github/workflows/backend.yml:91-140]()`.
- **Continuous testing and validation** on multiple OS targets (Linux Ubuntu and macOS), executing Go tests with strict coverage gates (`[Makefile:122-124]()`), and UI unit/e2e suites (`[.github/workflows/test.yml:151-160]()`).
- **Automated maintenance** of backend dependencies, catalog generation (`[backend/index.yaml:1-6]()`), and security scanning (`[.github/workflows/secscan.yaml:1-13]()`).
- **Release automation** leveraging `goreleaser` and artifact publishing configured in `[.github/workflows/release.yaml:9-37]()`.

This page offers a high-level view of these workflows and how they interconnect across code entities.

Sources: [.github/workflows/image.yml:68-156](), [.github/workflows/backend.yml:91-140](), [Makefile:122-124](), [.github/workflows/test.yml:151-160](), [backend/index.yaml:1-6](), [.github/workflows/secscan.yaml:1-13](), [.github/workflows/release.yaml:9-37]()

## Workflow Architecture

The LocalAI GitHub Actions workflows are triggered by pushes, tags, pull requests, scheduled jobs, and manual dispatches. Core CI jobs coordinate container builds, test suites, and release pipelines.

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        IMG["image.yml"]
        BCK["backend.yml"]
        TST["test.yml"]
        REL["release.yaml"]
        SEC["secscan.yaml"]
    end

    subgraph "NaturalLanguageSpace"
        TriggerPush["Push_to_master"]
        TriggerTag["Tag_push_v"]
        TriggerPR["Pull_Request"]
        TriggerCron["Weekly_Cron"]
    end

    TriggerPush --> IMG
    TriggerPush --> BCK
    TriggerPush --> SEC
    TriggerTag --> REL
    TriggerPR --> TST
    TriggerCron --> BCK
    TriggerCron --> SEC

    IMG --> DockerReg["DockerHub_and_Quay"]
    BCK --> BackendReg["Backend_Container_Registry"]
    REL --> GitHubReleases["GitHub_Releases"]
    TST --> TestGates["Coverage_Gate_Check"]
    SEC --> SarifUpload["CodeQL_SARIF_Upload"]
```

**Workflow Trigger and Event Policy**

- Pull requests trigger validation workflows such as `[.github/workflows/test.yml:11-47]()` and `[.github/workflows/image-pr.yml:5-29]()`.
- Pushes to `master` execute core container builds (`[.github/workflows/image.yml:5-10]()`) and backend image generation (`[.github/workflows/backend.yml:5-10]()`).
- Tag pushes (`v*`) initiate release automation via `[.github/workflows/release.yaml:4-7]()`.

Sources: [.github/workflows/test.yml:11-47](), [.github/workflows/image-pr.yml:5-29](), [.github/workflows/image.yml:5-10](), [.github/workflows/backend.yml:5-10](), [.github/workflows/release.yaml:4-7]()

## Build Workflows

Build workflows handle container image matrices, cross-compilation of gRPC backends, and registry publishing. Core core images are built via `[.github/workflows/image_build.yml:78-181]()` with caching mechanisms targeting `quay.io/go-skynet/ci-cache`. Backend containers leverage `[.github/workflows/backend.yml:91-140]()` to manage single-arch and multi-arch matrices.

For full details on image build matrices, backend compilation, caching strategies, and registry publishing, see [Build Workflows](#9.1).

Sources: [.github/workflows/image_build.yml:78-181](), [.github/workflows/backend.yml:91-140]()

## Test Workflows

Test workflows execute test suites across Linux (`tests-linux` in `[.github/workflows/test.yml:88-92]()`) and macOS, validating core components, gRPC stubs, add-on packaging, and React UI components. Coverage gates enforced by `[Makefile:122-124]()` ensure code coverage does not decrease below `coverage-baseline.txt` (`[.github/workflows/test.yml:44-159]()`).

For comprehensive details on test execution across platforms, container environments, and UI suites, see [Test Workflows](#9.2).

Sources: [.github/workflows/test.yml:44-159](), [Makefile:122-124]()

## Gallery Automation

Model and add-on gallery maintenance is automated via scripts and CI checks. For instance, `backend/index.yaml` is generated automatically from the backend library using catalog tools rather than edited manually (`[backend/index.yaml:1-6]()`). Dependency updates are managed via scheduled workflows like `[.github/workflows/bump_deps.yaml:3-5]()`.

For detailed instructions on automated model discovery, catalog generation scripts, checksum verification, and version bumps, see [Gallery Automation](#9.3).

Sources: [backend/index.yaml:1-6](), [.github/workflows/bump_deps.yaml:3-5]()

## Release Process

Releases combine `goreleaser` binary packaging with platform-specific builds configured in `[.github/workflows/release.yaml:9-43]()`. Tagged builds cut over default model and backend sources to official libraries (`[.github/workflows/release.yaml:24-31]`) before invoking `goreleaser release --clean` (`[.github/workflows/release.yaml:36]()`).

For complete information on `goreleaser` configurations, platform-specific desktop launcher builds, and publishing steps, see [Release Process](#9.4).

Sources: [.github/workflows/release.yaml:9-43]()

## Documentation Site and Marketing Website

Documentation and marketing site deployments run alongside code CI/CD. Hugo generates the documentation site (`docs/`), while ecosystem stats and blog updates are synchronized through dedicated publishing workflows targeting GitHub Pages.

For detailed information on the docs structure, website assets, and deployment pipelines, see [Documentation Site and Marketing Website](#9.5).

Sources: [.github/workflows/release.yaml:9-43]()

---

