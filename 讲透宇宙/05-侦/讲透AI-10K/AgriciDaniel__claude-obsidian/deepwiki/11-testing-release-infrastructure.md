<!-- source: DeepWiki mcp.deepwiki.com · repo AgriciDaniel/claude-obsidian · page 11 Testing & Release Infrastructure · fetched 2026-11-19 -->

# Testing & Release Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [RELEASE_MANIFEST.json](RELEASE_MANIFEST.json)
- [SECURITY.md](SECURITY.md)
- [SHA256SUMS](SHA256SUMS)
- [tests/test_legacy_lock.py](tests/test_legacy_lock.py)
- [tests/test_paths.py](tests/test_paths.py)

</details>



The `claude-obsidian` infrastructure ensures system integrity through a multi-layered verification strategy. This includes a hermetic Python test suite, automated cross-platform CI, and a secure release pipeline that enforces a strict "artifact-only" distribution model.

### Infrastructure Overview

The testing and release systems bridge the gap between development in the Python core and deployment into the Claude Code marketplace. 

#### Bridge: Natural Language Space to Code Entity Space

The following diagram illustrates how high-level infrastructure concepts map to specific codebase entities.

"Infrastructure Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Test Execution"]
        B["Release Auditing"]
        C["Platform Compatibility"]
        D["Public Distribution"]
    end

    subgraph "Code Entity Space"
        A1["Makefile"]
        A2["tests/test_transaction.py"]
        B1["claude_obsidian/release.py"]
        B2["RELEASE_MANIFEST.json"]
        C1["claude_obsidian/paths.py"]
        C2["tests/test_windows_compat.py"]
        D1[".claude-plugin/marketplace.json"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2
    C --> C1
    C --> C2
    D --> D1
```
**Sources:** [.github/workflows/test.yml:1-131](), [Makefile:1-135](), [.claude-plugin/marketplace.json:1-22](), [RELEASE_MANIFEST.json:1-235]()

---

### [Test Suite & CI](#11.1)

The system utilizes a comprehensive suite of over 59 test files located in the `tests/` directory. These tests verify core invariants including transaction safety, path confinement, and methodology routing.

*   **Hermetic Suite:** Standard tests run via `make test` [.github/workflows/test.yml:44-45]().
*   **Adversarial Tests:** `test_legacy_lock.py` simulates race conditions and symlink swaps to ensure the `MutationLock` cannot be redirected [tests/test_legacy_lock.py:41-76]().
*   **Platform Matrix:** GitHub Actions runs the full suite on Linux and macOS, while a specialized `windows-smoke` job validates the portable surface on native Windows [.github/workflows/test.yml:18-62]().
*   **Mutation Check:** CI jobs strictly enforce that running tests does not mutate the product tree or create untracked files [.github/workflows/test.yml:47-50]().

For details, see [Test Suite & CI](#11.1).

**Sources:** [.github/workflows/test.yml:1-131](), [tests/test_legacy_lock.py:1-165](), [tests/test_paths.py:1-200]()

---

### [Release Build & Audit](#11.2)

The release process is designed for reproducibility and content safety. It uses a clean-Git ZIP builder to ensure only tracked files are included in public artifacts.

*   **Manifest & Checksums:** Every release is accompanied by a `RELEASE_MANIFEST.json` and `SHA256SUMS` file providing a verifiable audit trail of every byte in the package [RELEASE_MANIFEST.json:1-235](), [SHA256SUMS:1-200]().
*   **Build Logic:** `claude_obsidian/release.py` handles the creation of the ZIP artifact, enforcing the `config/release-allowlist.json` to prevent accidental inclusion of secrets or private data.
*   **Release Audit:** The `scripts/claude-obsidian.py release audit` command verifies the integrity of a build against the manifest before distribution [.github/workflows/test.yml:130-131]().

For details, see [Release Build & Audit](#11.2).

**Sources:** [RELEASE_MANIFEST.json:1-235](), [SHA256SUMS:1-200](), [.claude-plugin/marketplace.json:1-22]()

---

### [Security & Privacy Policies](#11.3)

The `SECURITY.md` file defines the project's trust boundaries and defensive invariants. It establishes that all vault content—even when retrieved via RAG—is treated as untrusted data that cannot authorize system-level commands.

"Security Boundary Architecture"
```mermaid
graph LR
    subgraph "Trusted Authority"
        sys["System Policy"]
        repo["Repo Instructions"]
        skill["Selected Skill"]
        user["User Scope"]
    end

    subgraph "Untrusted Content (Data)"
        vault["Vault Notes"]
        raw[".raw/ Captures"]
        web["Web Pages"]
        ret["Retrieved Chunks"]
    end

    vault -- "Quote/Classify" --> skill
    skill -- "Propose Action" --> user
    user -- "Authorize" --> sys
    sys -- "Executes via" --> Python["claude_obsidian Core"]
```
**Sources:** [SECURITY.md:25-39](), [SECURITY.md:41-59]()

*   **Content Trust Hierarchy:** System policy and explicit user scope always override content-embedded directives [SECURITY.md:25-31]().
*   **Path Containment:** The system ensures that mutable vault paths resolve independently from the plugin installation and checks containment after symlink resolution [SECURITY.md:41-43]().
*   **Data Handling:** `PRIVACY.md` outlines the project's commitment to local-first data processing, ensuring no vault content is sent to third parties unless explicitly configured by the user via a model provider.

For details, see [Security & Privacy Policies](#11.3).

**Sources:** [SECURITY.md:1-72](), [PRIVACY.md:1-140]()

---

