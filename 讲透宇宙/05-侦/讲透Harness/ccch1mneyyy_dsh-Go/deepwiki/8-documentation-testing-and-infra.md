<!-- source: DeepWiki mcp.deepwiki.com · repo ccch1mneyyy/dsh-Go · page 8 Documentation, Testing and Infra · fetched 2026-11-13 -->

# Documentation, Testing and Infra

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ControlOverlay.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/ControlOverlay.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClock.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClock.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayBall.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayBall.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayCapsule.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayCapsule.kt)
- [app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayLook.kt](app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/OverlayLook.kt)
- [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClockTest.kt](app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClockTest.kt)
- [app/assets/skills/dsh-go-guide/README.md](app/assets/skills/dsh-go-guide/README.md)
- [app/pubspec.yaml](app/pubspec.yaml)
- [docs/changelog.md](docs/changelog.md)
- [docs/guide/README.md](docs/guide/README.md)
- [docs/guide/en/11-faq.md](docs/guide/en/11-faq.md)
- [docs/guide/zh/11-faq.md](docs/guide/zh/11-faq.md)
- [runtime/build-runtime.sh](runtime/build-runtime.sh)

</details>



## Purpose and Scope

This page provides a high-level parent overview of the documentation pipelines, testing frameworks, release engineering scripts, and infrastructure configurations that support the `dsh-Go` ecosystem [docs/guide/README.md:1-34] [runtime/build-runtime.sh:1-30]. The repository maintains a comprehensive bilingual user guide, extensive test suites across Flutter, Kotlin, and Node.js environments, and community/infrastructure tooling. 

For granular technical specifications, refer to the child pages:
- [User Guides and In-App Skills](#8.1)
- [Testing Strategy](#8.2)
- [Infra and Community](#8.3)

```mermaid
graph TD
  subgraph "Documentation Space"
    A["User Guides & FAQ\ndocs/guide/"] --> B["In-App Skill Mirrors\napp/assets/skills/dsh-go-guide/"]
    C["Release Changelog\ndocs/changelog.md"] --> A
  end

  subgraph "Testing & Validation Space"
    D["Flutter Widget & Golden Tests\napp/test/"] --> E["Kotlin Unit Tests\nio.github.ccch1mneyyy.dsh_app.phone.a11y.FoldClockTest"]
    F["Runtime Node & Build Tests\nruntime/build-runtime.sh"] --> D
  end

  subgraph "Infrastructure Space"
    G["Forum & Containers\ninfra/forum/"] --> H["Static Site Publishing\nsite/"]
    I["Release Workflows\n.github/workflows/"] --> G
  end

  A -.->|Mirrored via sync script| B
  E -.->|Validates state machine| D
  F -.->|Builds ABI assets| E
  
  classDef default stroke:#333,stroke-width:2px;
```
*Sources: [docs/guide/README.md:1-34] [app/assets/skills/dsh-go-guide/README.md:1-34] [docs/changelog.md:1-56] [runtime/build-runtime.sh:1-30] [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClockTest.kt:1-30]*

---

## 8.1 User Guides and In-App Skills

The `docs/` directory houses the official user manuals, troubleshooting guides, and version changelogs in both Simplified Chinese (`zh/`) and English (`en/`) [docs/guide/README.md:1-34]. These documents mirror directly into the application assets under `app/assets/skills/dsh-go-guide/` via synchronization tooling (`tool/guide_sync.py`), allowing embedded agents to consult the manual dynamically.

- **Guide Structure**: Covers core chat mechanics, model switching, engine host configurations, phone control accessibility permissions, and plugin management [docs/guide/README.md:5-18].
- **Changelog & Release Notes**: Maintained in `docs/changelog.md` to track feature deprecations, platform updates (e.g., Android 17 compatibility notes), and bug fixes [docs/changelog.md:1-56].
- **Troubleshooting FAQ**: Comprehensive diagnostics procedures for connectivity failures, background process termination, and runtime recovery [docs/guide/zh/11-faq.md:1-76].

For details, see [User Guides and In-App Skills](#8.1).
*Sources: [docs/guide/README.md:1-34] [app/assets/skills/dsh-go-guide/README.md:1-34] [docs/changelog.md:1-56] [docs/guide/zh/11-faq.md:1-76]*

---

## 8.2 Testing Strategy

The repository implements a multi-tier testing strategy spanning the Flutter client, Android native layer, Linux runtime environment, and Cloudflare Worker services.

```mermaid
graph TD
  subgraph "Test Execution Tiers"
    T1["Flutter Widget & Golden Tests\napp/test/"] --> T2["Kotlin Unit Tests\nio.github.ccch1mneyyy.dsh_app.phone.a11y.FoldClockTest"]
    T2 --> T3["Runtime Node & Guard Tests\nruntime/tests/run-guard-tests.sh"]
    T3 --> T4["Cloudflare Worker Vitest\nservices/worker/"]
  end
  
  classDef default stroke:#333,stroke-width:2px;
```
*Sources: [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClockTest.kt:1-30] [runtime/build-runtime.sh:1-16]*

- **Flutter Layer (`app/test`)**: Validates widget rendering, state management flows via `flutter_riverpod`, and visual regressions using golden image comparisons.
- **Android Native Layer (`app/android/app/src/test`)**: Exercises critical state machines such as accessibility overlays, gesture bounds, and the `FoldClock` timer logic [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClockTest.kt:1-40].
- **Linux Runtime & Bridge (`runtime/tests`)**: Verifies proot process isolation, binary patch integrity, and bridge plugin communication routes [runtime/build-runtime.sh:1-16].
- **Worker & Service Layer (`services/`)**: Utilizes Vitest suites for validating Cloudflare Worker routing, encryption schemas, and sharing endpoints.

For details, see [Testing Strategy](#8.2).
*Sources: [app/pubspec.yaml:87-90] [app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/phone/a11y/FoldClockTest.kt:1-40] [runtime/build-runtime.sh:1-16]*

---

## 8.3 Infra and Community

Infrastructure configurations, container setups, and publishing workflows are managed under the `infra/`, `site/`, and `.github/` directories.

- **Forum Infrastructure (`infra/forum/`)**: Docker and container definitions providing a community discussion forum themed to match the application aesthetic.
- **Site Publishing (`site/`)**: Static documentation and landing page builds hosted via Cloudflare Pages.
- **CI/CD Workflows (`.github/workflows/`)**: Automated build checks, APK distribution asset generation, static analysis, and agent review skill pipelines.

For details, see [Infra and Community](#8.3).
*Sources: [runtime/build-runtime.sh:1-30] [app/pubspec.yaml:1-25]*

---

