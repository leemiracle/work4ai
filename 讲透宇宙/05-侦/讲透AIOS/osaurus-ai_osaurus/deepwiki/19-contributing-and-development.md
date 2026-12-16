<!-- source: DeepWiki mcp.deepwiki.com · repo osaurus-ai/osaurus · page 19 Contributing and Development · fetched 2026-11-16 -->

# Contributing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [Packages/OsaurusCore/Resources/Guide/guide-insights.md](Packages/OsaurusCore/Resources/Guide/guide-insights.md)
- [Packages/OsaurusCore/Tests/ComputerUse/ComputerUseEvidencePackTests.swift](Packages/OsaurusCore/Tests/ComputerUse/ComputerUseEvidencePackTests.swift)
- [Packages/OsaurusCore/Tests/Provider/OpenCodeSessionHeaderTests.swift](Packages/OsaurusCore/Tests/Provider/OpenCodeSessionHeaderTests.swift)
- [Packages/OsaurusEvals/Sources/OsaurusEvalsCLI/ComputerUseScorecardCLI.swift](Packages/OsaurusEvals/Sources/OsaurusEvalsCLI/ComputerUseScorecardCLI.swift)
- [Packages/OsaurusEvals/Sources/OsaurusEvalsKit/ComputerUseScorecard.swift](Packages/OsaurusEvals/Sources/OsaurusEvalsKit/ComputerUseScorecard.swift)
- [Packages/OsaurusEvals/Suites/ComputerUse/README.md](Packages/OsaurusEvals/Suites/ComputerUse/README.md)
- [Packages/OsaurusEvals/Tests/OsaurusEvalsKitTests/ComputerUseScorecardTests.swift](Packages/OsaurusEvals/Tests/OsaurusEvalsKitTests/ComputerUseScorecardTests.swift)
- [Packages/OsaurusEvals/Tests/OsaurusEvalsKitTests/Fixtures/ComputerUseScorecard/mixed-report.json](Packages/OsaurusEvals/Tests/OsaurusEvalsKitTests/Fixtures/ComputerUseScorecard/mixed-report.json)
- [README.md](README.md)
- [docs/ACTIVITY_LOG.md](docs/ACTIVITY_LOG.md)
- [docs/COMPUTER_USE_EVIDENCE.md](docs/COMPUTER_USE_EVIDENCE.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/DEVELOPER_TOOLS.md](docs/DEVELOPER_TOOLS.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/OpenAI_API_GUIDE.md](docs/OpenAI_API_GUIDE.md)
- [docs/REMOTE_PROVIDERS.md](docs/REMOTE_PROVIDERS.md)
- [scripts/evals/computer-use-evidence.sh](scripts/evals/computer-use-evidence.sh)
- [scripts/live-proof/assert-eval-floors-makefile-sync.sh](scripts/live-proof/assert-eval-floors-makefile-sync.sh)

</details>



This page provides a high-level overview of the contributor workflow for the Osaurus macOS application, covering repository structure, build and test procedures, continuous integration, release processes, localization, and auxiliary development tools.

---

## Prerequisites

| Requirement | Minimum Version |
|---|---|
| macOS | 15.5+ |
| Apple Silicon | M1 or newer |
| Xcode | 16.4+ |

The project is **ARM64-only**. Intel Macs are not supported. The `macos-26` runner is required for CI because containerization and virtualization features need the macOS 26 SDK [ .github/workflows/build-and-release.yml:85-87]().

Sources: [docs/CONTRIBUTING.md:17-21](), [.github/workflows/build-and-release.yml:84-87]()

---

## Repository Layout and Layering

Osaurus follows a strict layered architecture within `Packages/OsaurusCore/` to maintain separation of concerns [docs/CONTRIBUTING.md:34-36]().

| Layer | Type | Role | Rules |
| :--- | :--- | :--- | :--- |
| **Models** | `struct`/`enum` | Pure data, DTOs | No logic, no singletons, no side effects [docs/CONTRIBUTING.md:38-42](). |
| **Services** | `actor`/`struct` | Business logic | Not observable, not UI-aware, suffix with `Service` or `Engine` [docs/CONTRIBUTING.md:44-51](). |
| **Managers** | `@MainActor` class | UI state | Observable, suffix with `Manager`, coordinates Services [docs/CONTRIBUTING.md:53-60](). |
| **Views** | SwiftUI | Feature-based UI | Organized by feature folder (e.g., `Chat/`, `Agent/`) [docs/CONTRIBUTING.md:62-67](). |

Sources: [docs/CONTRIBUTING.md:32-76]()

---

## Local Development Build

To run locally:
1. Open `osaurus.xcworkspace` in Xcode 16.4+ [docs/CONTRIBUTING.md:25]().
2. Select the `osaurus` target and press **Run** [docs/CONTRIBUTING.md:26]().
3. In the app UI, choose a port (default `1337`), then click **Start** [docs/CONTRIBUTING.md:27]().
4. Use the Model Manager to download a local model [docs/CONTRIBUTING.md:28]().

The `osaurusApp` entry point includes a `OSAURUS_SPAWN_CHECK` environment check used by CI to verify that a signed binary can actually spawn before it is released [App/osaurus/osaurusApp.swift:13-26](). It also ignores `SIGPIPE` to prevent crashes when local HTTP clients or plugin processes disconnect unexpectedly [App/osaurus/osaurusApp.swift:27-32]().

Sources: [docs/CONTRIBUTING.md:23-29](), [App/osaurus/osaurusApp.swift:13-35]()

---

## Build Script: `build_arm64.sh`

The release pipeline uses `scripts/build/build_arm64.sh` to produce a notarizable app bundle.

**Build pipeline diagram**

```mermaid
flowchart TD
    A["scripts/build/build_arm64.sh"] --> B["xcodebuild -resolvePackageDependencies\n(disableAutomaticPackageResolution)"]
    B --> C["xcodebuild -scheme osaurus-cli\n(Release, arm64)"]
    C --> D["xcodebuild -scheme osaurus\n(archive, arm64)"]
    D --> K["fetch_sandbox_kernel.sh\n(Bundle SandboxRuntime)"]
    K --> E["Embed CLI binary\ninto .xcarchive/Products/Applications/\nOsaurus.app/Contents/Helpers/osaurus"]
    E --> F["codesign --force --deep --options runtime\n(re-sign with osaurus.entitlements)"]
    F --> G["xcodebuild -exportArchive\n(ExportOptions.plist: developer-id)"]
    G --> H["build_output/Osaurus.app"]
```

The script manually embeds the CLI into `Contents/Helpers/osaurus` [scripts/build/build_arm64.sh:77-80]() and bundles the sandbox guest kernel into `Resources/SandboxRuntime` to avoid large downloads on first run [scripts/build/build_arm64.sh:86-87](). It performs a deep re-sign with the hardened runtime option and the app's entitlements [scripts/build/build_arm64.sh:94-95]().

Sources: [scripts/build/build_arm64.sh:1-124](), [App/osaurus/osaurus.entitlements:1-24]()

---

## CI/CD Pipeline

The CI pipeline is split into verification (`ci.yml`) and release (`build-and-release.yml`). For detailed information on build commands, testing, and CI gates, see [Build, Test, and CI Pipeline](#19.1).

### CI Verification (`ci.yml`)
The `test-core` job performs a cold build of the workspace, including the MLX C++ components and SQLCipher [ .github/workflows/ci.yml:35-47](). It uses a `CACHE_SALT` to manage DerivedData and SPM caches [ .github/workflows/ci.yml:29-32](). PR builds always force a cold build of DerivedData to ensure correctness [ .github/workflows/ci.yml:114-116]().

### Release Pipeline (`build-and-release.yml`)
The release workflow is gated by a `verify_ci` job that ensures all required CI checks (tests, linting) are green on the tagged commit before starting the expensive macOS build [ .github/workflows/build-and-release.yml:28-34]().

**CI/CD Release flow**

```mermaid
flowchart TD
    tag["Push Tag *.*.*"] --> gate["verify_ci job\n(Check gh api for green CI)"]
    gate --> build["build job\n(macos-26)"]
    build --> certs["install_certificates.sh"]
    certs --> compile["build_arm64.sh\n(Archive & Export)"]
    compile --> sign_v["verify_signing.sh & verify_launch.sh"]
    sign_v --> dmg["create_dmgs.sh"]
    dmg --> notarize["notarize.sh"]
    notarize --> dsym["package_dsyms.sh &\nupload_dsyms_sentry.sh"]
    dsym --> release["create_release.sh\n(gh release create)"]
```

Sources: [.github/workflows/ci.yml:1-143](), [.github/workflows/build-and-release.yml:1-179]()

---

## Localization and i18n Pipeline

Osaurus uses `String Catalogs` (`.xcstrings`) for localization. The source language is English (`en`) [App/osaurus/InfoPlist.xcstrings:2](). For a comprehensive guide on the internationalization pipeline and translator workflow, see [Localization and Developer Tooling](#19.2).

### Automated Checks
The CI pipeline runs `scripts/i18n/check.sh` to ensure catalog integrity [ .github/workflows/ci.yml:72-73](). This includes:
- `check-swift-catalog-keys.py`: Verifies that all `L()` calls in Swift code have corresponding keys in the catalog.
- `prune-catalog.py`: Removes keys from the catalog that are no longer referenced in the source code.
- `export-untranslated.py`: Generates reports of missing translations.

### Translation Management
Translations for languages like Simplified Chinese (`zh-Hans`), German (`de`), and Korean (`ko`) are managed via localized string units [App/osaurus/InfoPlist.xcstrings:7-37](). Community contributors can use `scripts/i18n/apply-ko.py` and similar utilities to batch-apply translations from external sources.

Sources: [App/osaurus/InfoPlist.xcstrings:1-235](), [scripts/i18n/check.sh:1-10](), [.github/workflows/ci.yml:72-73]()

---

## Release Workflow and Sparkle

### Release Drafting
The `release-drafter` bot categorizes merged PRs into Features, Bug Fixes, Maintenance, or Documentation based on labels [ .github/release-drafter.yml:4-21]().

### Sparkle Appcast and DMG Creation
The `generate_and_deploy_appcast.sh` script automates the update feed [docs/appcast.xml:1-13](). It:
1. Downloads the released DMG from GitHub [scripts/release/generate_and_deploy_appcast.sh:27-28]().
2. Signs the update with an EdDSA signature (`sparkle:edSignature`) using the `sign_update` tool [scripts/release/generate_and_deploy_appcast.sh:41-45]().
3. Injects release notes from `RELEASE_NOTES.md` into the `<description>` tag using CDATA blocks [scripts/release/generate_and_deploy_appcast.sh:110-116]().
4. Merges the new item into the existing `docs/appcast.xml` and pushes to the `main` branch [scripts/release/generate_and_deploy_appcast.sh:163-169]().

**Appcast Data Flow**

```mermaid
flowchart LR
    DMG["Osaurus-0.22.12.dmg"] --> Sign["sparkle_tools/bin/sign_update"]
    Sign --> XML["updates/appcast-arm64.xml"]
    Notes["RELEASE_NOTES.md"] --> XML
    XML --> Merge["Merge with docs/appcast.xml"]
    Merge --> Push["git push origin main"]
```

Sources: [docs/appcast.xml:1-175](), [scripts/release/generate_and_deploy_appcast.sh:1-171](), [.github/release-drafter.yml:1-53]()

---

## Telemetry and Analytics

Osaurus uses **Aptabase** for privacy-preserving telemetry and **Sentry** for crash reporting.
- **Aptabase**: Initialized with `APTABASE_APP_KEY` during the build process [scripts/build/build_arm64.sh:59](). Events are tracked via `FeatureTelemetry` [Packages/OsaurusCore/Services/FeatureTelemetry.swift:1-10]().
- **Sentry**: Configured via `SENTRY_DSN`. Debug symbols (`dSYMs`) are automatically uploaded during the release workflow to allow for symbolication of production crashes [ .github/workflows/build-and-release.yml:152-158]().

Sources: [scripts/build/build_arm64.sh:59-60](), [.github/workflows/build-and-release.yml:124-125](), [.github/workflows/build-and-release.yml:152-158](), [Packages/OsaurusCore/Services/FeatureTelemetry.swift:1-35]()

---

## Code Style and Conventions

- **Commits**: Prefer Conventional Commits [docs/CONTRIBUTING.md:112]().
- **PRs**: Link issues (`Closes #123`) and keep changes focused [docs/CONTRIBUTING.md:113-115]().
- **Naming**: 
    - `Manager`: Observable UI state holder [docs/CONTRIBUTING.md:94]().
    - `Service`/`Engine`: Actor-based business logic [docs/CONTRIBUTING.md:95]().
    - `Store`: JSON persistence [docs/CONTRIBUTING.md:97]().
    - `Database`: SQLite persistence [docs/CONTRIBUTING.md:98]().

### UI Infrastructure
Shared UI components like `ThemedAlertDialog` use a scoped singleton `ThemedAlertCenter` to manage modal dialogs across different windows and overlays (e.g., `chat`, `management`, `notchOverlay`) [Packages/OsaurusCore/Views/Common/ThemedAlertDialog.swift:23-28](). This prevents dialog overlapping and handles graceful dismissal [Packages/OsaurusCore/Views/Common/ThemedAlertDialog.swift:30-42]().

Sources: [docs/CONTRIBUTING.md:90-101](), [docs/CONTRIBUTING.md:110-122](), [Packages/OsaurusCore/Views/Common/ThemedAlertDialog.swift:23-99]()

---

## Testing and Evaluation

Osaurus uses a combination of unit tests, integration tests, and an evaluation framework (`OsaurusEvals`) to ensure correctness and quality.

### Unit and Integration Tests
The `Makefile` provides targets for running various tests:
- `make test`: Runs `swift test` for the `OsaurusCore` package [Makefile:44]().
- `make evals-test`: Runs unit tests for the `OsaurusEvals` harness [Makefile:45]().
- `make ci-test`: Reproduces the CI `test-core` job locally, including `xcodebuild` and `xcbeautify` [Makefile:46]().

### Computer Use Evidence Pack
The `ComputerUseEvidencePackTests` [Packages/OsaurusCore/Tests/ComputerUse/ComputerUseEvidencePackTests.swift:18-19]() provides CI-safe evidence for the `Computer Use` contract, ensuring that desktop automation features behave as expected without requiring Accessibility or Screen Recording permissions [Packages/OsaurusCore/Tests/ComputerUse/ComputerUseEvidencePackTests.swift:5-9]().

The `make computer-use-evidence` command runs a suite of tests and checks, including `git diff --check`, `ComputerUseEvidencePackTests`, and a privacy check over generated command logs [docs/COMPUTER_USE_EVIDENCE.md:11-21]().

**Computer Use Evidence Flow**

```mermaid
graph TD
    A[make computer-use-evidence] --> B{git diff --check};
    B --> C[swift test --filter ComputerUseEvidencePackTests];
    C --> D[swift test --filter ComputerUse];
    D --> E[python3 scripts/evals/assert-computer-use-web-form-evidence-privacy.py];
    E --> F[Generated Evidence Pack];
```

Sources: [Makefile:44-47](), [docs/COMPUTER_USE_EVIDENCE.md:1-146](), [Packages/OsaurusCore/Tests/ComputerUse/ComputerUseEvidencePackTests.swift:1-176]()

---

## Auxiliary Tooling

Osaurus includes several auxiliary tools to aid development and integration. For more details on these tools, see [Localization and Developer Tooling](#19.2).

### WhatsApp Bridge Helper (`osaurus-wa`)
The `osaurus-wa` helper, built with Go, provides a bridge for WhatsApp integration.
- `make wa-helper`: Builds the `osaurus-wa` executable into the `build/` directory [Makefile:94-102]().
- `make wa-helper-release`: Packages the helper into a `zip` archive and prints SHA-256 digests for release pinning [Makefile:108-114]().

### Insights and Activity Log
The **Insights** feature provides a detailed activity log of all interactions Osaurus performs, whether local or remote [docs/DEVELOPER_TOOLS.md:9-16](). This log is persisted to `~/.osaurus/activity/activity.sqlite` and is tamper-evident through SHA-256 chaining [docs/ACTIVITY_LOG.md:41-42]().

**Activity Log Data Flow**

```mermaid
graph TD
    A[Osaurus Interaction] --> B[In-memory Hot Cache];
    B --> C[SQLite Database\n(~/.osaurus/activity/activity.sqlite)];
    C --> D[Activity Log UI\n(Insights)];
    D --> E[Exported JSONL];
    E --> F[Offline Verification];
```

The log records various events, including model requests, web searches, tool calls, and channel deliveries [docs/ACTIVITY_LOG.md:17-20](). It distinguishes between `local` and `remote` interactions to indicate whether data left the Mac [docs/ACTIVITY_LOG.md:26-29]().

Sources: [Makefile:90-116](), [docs/DEVELOPER_TOOLS.md:1-411](), [docs/ACTIVITY_LOG.md:1-434](), [Packages/OsaurusCore/Resources/Guide/guide-insights.md:1-54]()

---

