<!-- source: DeepWiki mcp.deepwiki.com · repo onekey-sec/unblob · page 6 Legal and Security · fetched 2026-11-16 -->

# Legal and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [SECURITY.md](SECURITY.md)

</details>



This page outlines the legal and security frameworks governing the unblob project. It covers licensing terms, security reporting protocols, and the contributor code of conduct.

## License Information

Unblob is released under the MIT License, providing a permissive framework for use, modification, and distribution.

### Main Project License
The core of unblob is licensed under the MIT License, which requires only that the copyright notice and permission notice be included in all copies or substantial portions of the software [LICENSE:1-21]().

### Third-Party Attribution
Specific components within the codebase are derived from third-party projects and carry additional attribution requirements:

| Component | File Path | Origin | License/Notice |
| :--- | :--- | :--- | :--- |
| **Unix Compress Logic** | `unblob/handlers/compression/compress.py` | [unlzw](https://github.com/umeat/unlzw/) | Ported from Brandon Owen's work (based on Mark Adler's work). Requires preservation of original copyright notice [NOTICE:5-17](). |

```mermaid
graph TD
    subgraph "unblob_Legal_Structure"
        LICENSE["LICENSE (MIT)"]
        NOTICE["NOTICE (Third-party)"]
    end

    subgraph "Code_Entities"
        UNBLOB_CORE["Core Logic"]
        COMPRESS_PY["unblob/handlers/compression/compress.py"]
    end

    LICENSE -->|"Governs"| UNBLOB_CORE
    NOTICE -->|"Applies to"| COMPRESS_PY
    COMPRESS_PY -.->|"Ported from"| UNLZW["unlzw project"]
```
Sources: [LICENSE:1-21](), [NOTICE:1-17]()

## Security Policy

ONEKEY commits to sound and secure implementations. This section details how vulnerabilities are handled and disclosed.

### Reporting Vulnerabilities
Security bugs must **not** be reported through public GitHub issues [SECURITY.md:7-7](). Reports should be sent via email to `security@onekey.com`, ideally encrypted with the project's PGP public key [SECURITY.md:4-6]().

### Disclosure Process
The project follows a 5-step disclosure process in accordance with RFPolicy v2.0 [SECURITY.md:8-11]():

1.  **Assignment**: A primary handler is assigned to coordinate the fix [SECURITY.md:13-13]().
2.  **Confirmation**: Verification of the problem and affected versions [SECURITY.md:15-15]().
3.  **Audit**: Searching for similar patterns across the codebase [SECURITY.md:17-17]().
4.  **Preparation**: Fixes are developed locally and kept out of the public repository until the embargo date [SECURITY.md:19-19]().
5.  **Release**: On the embargo date, the advisory is published, code is pushed, and new builds are deployed [SECURITY.md:21-21]().

ONEKEY guarantees that security fixes will never be "silent"; commit messages will explicitly describe the issue and reference a CVE if applicable [SECURITY.md:25-25]().

### Security Reporting Data Flow
```mermaid
sequenceDiagram
    participant R as Researcher
    participant H as Primary Handler (ONEKEY)
    participant Repo as GitHub Public Repository

    R->>H: Email report to security@onekey.com (PGP Encrypted)
    Note over H: Step 1-3: Assign, Confirm, Audit
    H-->>R: Acknowledgment (within 5 days)
    Note over H: Step 4: Local Fix (Embargo)
    H->>Repo: Step 5: Push explicit commit + CVE reference
    H->>Repo: Publish Advisory to Wiki / Release Notes
    Note over R,Repo: Full Disclosure
```
Sources: [SECURITY.md:1-26](), [CONTRIBUTING.md:58-61]()

## Code of Conduct

To foster an open and welcoming community, unblob adopts the Contributor Covenant (v1.3.0) [CODE_OF_CONDUCT.md:47-49]().

### Standards of Behavior
Contributors and maintainers pledge to make participation a harassment-free experience regardless of identity or experience level [CODE_OF_CONDUCT.md:8-11]().

**Unacceptable behaviors include:**
*   Sexualized language or imagery [CODE_OF_CONDUCT.md:15-15]().
*   Personal attacks or derogatory comments [CODE_OF_CONDUCT.md:16-17]().
*   Public or private harassment [CODE_OF_CONDUCT.md:18-18]().
*   Publishing private information (doxing) [CODE_OF_CONDUCT.md:19-20]().

### Enforcement and Reporting
Project maintainers have the authority to remove or reject contributions not aligned with this code [CODE_OF_CONDUCT.md:23-27](). 

*   **Standard Reports**: Contact `research@onekey.com` [CODE_OF_CONDUCT.md:37-38]().
*   **Committer Issues**: Contact `florian.lukavsky@onekey.com` directly [CODE_OF_CONDUCT.md:39-40]().

Sources: [CODE_OF_CONDUCT.md:1-53]()

## Contributing Guidelines

The project encourages various forms of contribution, from bug reports to new format handlers [CONTRIBUTING.md:19-25]().

### Submission Requirements
*   **Bugs**: Use the GitHub bug report template and include environment details from `unblob --show-external-dependencies` [CONTRIBUTING.md:29-39]().
*   **New Formats**: Provide sample files, hex dumps, or specifications [CONTRIBUTING.md:47-50]().
*   **Pull Requests**: Must pass all `pre-commit` checks (including `ruff` and `pyright`) and include integration tests for new handlers [CONTRIBUTING.md:144-160](), [CONTRIBUTING.md:182-202]().

Sources: [CONTRIBUTING.md:1-202]()

---

