<!-- source: DeepWiki mcp.deepwiki.com · repo HarnessRouter/harnessrouter · page 9 Contributing and Governance · fetched 2026-11-13 -->

# Contributing and Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [protocol/GOVERNANCE.md](protocol/GOVERNANCE.md)
- [protocol/conformance/tests/test_stream_framing.py](protocol/conformance/tests/test_stream_framing.py)
- [protocol/conformance/uhp_conformance/client.py](protocol/conformance/uhp_conformance/client.py)
- [scripts/support-matrix/README.md](scripts/support-matrix/README.md)
- [scripts/support-matrix/environments/column.py](scripts/support-matrix/environments/column.py)

</details>



This page provides a high-level overview of how to contribute to the HarnessRouter project and the governance model surrounding both the HarnessRouter implementation and the Unified Harness Protocol (UHP). It covers the UEP process, the important three-artifact rule for protocol changes, security policies, the code of conduct, and licensing with notice obligations. Detailed practical guidance and protocol governance specifics are available through child pages.

## Governance Principles

HarnessRouter and the UHP evolve under a maintainer-led, proposal-first governance model designed to maintain protocol stability, ensure robust implementation, and preserve compatibility. The four core principles guiding development are:

1. **Prose before Code**: Any non-trivial change starts as a prose proposal describing the problem and why the change is needed, not as a code patch. This clarifies intent and stimulates review before implementation [protocol/GOVERNANCE.md:8-9]().
2. **Three Artifacts Move Together**: Any protocol or specification change must simultaneously update the specification documents, the reference implementation, and the conformance test suite. This ensures all aspects remain in sync and prevents untested or under-specified features [protocol/GOVERNANCE.md:10-12]().
3. **Compatibility is a Feature**: Breaking changes to conformant clients require version increments and well-defined migration paths, rather than merely noting incompatibility in change logs [protocol/GOVERNANCE.md:13-14]().
4. **The Bar is a Working Implementation**: Proposals are accepted based on demonstrated functional implementations and feedback from implementers rather than theoretical elegance [protocol/GOVERNANCE.md:15-16]().

These principles safeguard quality and interoperability as HarnessRouter and UHP evolve.

Sources: [protocol/GOVERNANCE.md:8-16]()

## UHP Enhancement Proposal (UEP) Process

Changes that affect the Unified Harness Protocol follow a formalized UEP process, ensuring consistency and community review. It enforces the three-artifact rule and clarifies roles and expectations at each stage. For an in-depth guide, see the child page [Protocol Governance and UEPs](#9.2).

### UEP Lifecycle Overview

1. **Propose**: 
   - Open a GitHub issue labelled `uep`.
   - Include: 
     - *Problem*: a concrete description of a limitation or gap.
     - *Proposal*: detailed implementation plan or specification changes.
     - *Compatibility*: describe impacts on existing clients.
     - *Alternatives*: other considered options and rationale for rejection.
   
2. **Discuss**: Maintainers review and respond within 10 working days with 
   - *Accepted in principle*, 
   - *Needs work*, or 
   - *Declined with reasons*.

3. **Implement**: When accepted, the UEP is delivered as a single pull request updating:
   - Protocol specification chapters.
   - `schema/` OpenAPI and JSON schemas.
   - Reference implementation code.
   - Conformance test suites.
   - `CHANGELOG.md` with a descriptive entry.

4. **Release**: Compatible changes roll into the current version; breaking changes require a version bump per the versioning policy.

### Illustration: From Natural Language Proposal To Code Changes

```mermaid
graph TD
    subgraph "Natural Language Space"
        UEP_Issue["UEP Issue (GitHub)"]
        Problem["Problem Description"]
        Proposal["Detailed Proposal"]
        Compatibility["Compatibility Impact"]
        Alternatives["Alternatives Considered"]
    end

    subgraph "Code Entity Space"
        Spec["protocol/ Specification Docs"]
        Schema["schema/ OpenAPI + JSON Schema"]
        RefImpl["gateway/, runner/, ui/ Reference Implementation"]
        Tests["conformance/ Test Suite"]
        Changelog["CHANGELOG.md"]
    end

    UEP_Issue --> Problem
    UEP_Issue --> Proposal
    UEP_Issue --> Compatibility
    UEP_Issue --> Alternatives

    UEP_Issue -->|Review & Acceptance| Spec
    UEP_Issue -->|Review & Acceptance| Schema
    UEP_Issue -->|Review & Acceptance| RefImpl
    UEP_Issue -->|Review & Acceptance| Tests
    UEP_Issue -->|Review & Acceptance| Changelog

    style UEP_Issue stroke-dasharray: 5 5
```

This enforces a holistic, tightly-coupled update ensuring usable, testable, and documented changes for the protocol.

Sources: [protocol/GOVERNANCE.md:20-48](), [CONTRIBUTING.md:35-42]()

## Contributing to HarnessRouter

Contributions to HarnessRouter are welcomed, spanning the specification, conformance suite, code implementation, and documentation. Contributors should familiarize themselves with the verification and testing requirements before adding or changing harness support, focusing on measured outcomes rather than just successful executions [CONTRIBUTING.md:10-17]().

### Key Contribution Practices

- **Submit Issues and Proposals via GitHub Issues**.
- **Join discussions on the HarnessRouter Discord server**: https://discord.gg/nPcbwqVPb2.
- **Responsible Disclosure for Security Issues**: Never report vulnerabilities publicly; see [Security Policy](#security-policy).
- **Describe substantial changes before implementation**: open an issue and discuss the approach before coding.
- **Follow Pull Request conventions**:
  - One logical problem per PR.
  - Link to existing issues if any.
  - Add/update tests.
  - Document public-facing changes.
  - Highlight compatibility, security, or licensing implications.
  - Ensure no sensitive/private data is included.

### Development Environment Checks

- For UI: run type checks, tests, and builds in `ui/`.
- For Gateway: run pytest suite `gateway/tests`.
- For container-level changes: build and verify self-hosted flows end-to-end before review.

### Automated Pull Requests

External contributors without direct rights can open PRs via the `open-pr` GitHub Actions workflow:

```bash
gh workflow run open-pr.yml -f branch=<branch> -f title="<title>" -f body="<body>"
git commit --allow-empty -m "ci: start checks" && git push
```

Sources: [CONTRIBUTING.md:2-90]()

## Security Policy

HarnessRouter runs agent CLIs with user-supplied provider keys and executes code commands remotely, so security is crucial. It runs local workspaces with bash, git, and filesystem access and thus should be secured against untrusted networks or anonymous access [SECURITY.md:3-3]().

### Reporting a Vulnerability

- Never report security issues via public GitHub issues.
- Use the private channels:
  - GitHub's "Report a vulnerability" private button in the Security tab.
  - Email: `contact@harnessrouter.ai`.
- Provide reproduction details, environment, impact, and proof of concept.

### Scope

- In-scope: Gateway, Runner, Console, adapters, and protocol implementation in this repository.
- Out-of-scope: Third-party agent CLIs installed at first run, and vulnerabilities requiring already compromised hosts or credentials.

Sources: [SECURITY.md:1-22]()

## Licensing and NOTICE

HarnessRouter is licensed under the Apache License 2.0. By contributing, contributors agree to license their work under the same terms [CONTRIBUTING.md:75-78]().

### Three-Artifact Rule and Trademark

- The Apache-2.0 license covers code and spec artifacts.
- The names "Unified Harness Protocol" and "UHP" are trademarks of HarnessRouter and may only be used by implementations that fully pass the conformance suite found in `conformance/`.
- Partial or modified implementations may not claim UHP compatibility but may state factual interoperability [protocol/GOVERNANCE.md:117-123]().

### Bundled Dependencies vs. Runtime Packages

The repository distinguishes between software redistributed with the project under permissive licenses and software installed at runtime with proprietary or no licenses.

| Category             | License Example               | Examples                                   |
|----------------------|------------------------------|--------------------------------------------|
| Bundled (Redistributed) | MIT, Apache-2.0, BSD          | FastAPI, Next.js, Pydantic, ECharts        |
| Agent Runtimes (First-run) | Proprietary or Unspecified     | Claude Code, Hermes                         |

The `NOTICE` file documents dependencies and their licenses, enforcing compliance and serving as a legal buffer [NOTICE:1-47]().

### Licensing Structure Diagram

```mermaid
graph LR
    subgraph "HarnessRouter Repository"
        License["Apache License 2.0"]
        Notice["NOTICE file with dependencies"]
    end

    subgraph "Bundled Dependencies"
        FastAPI["FastAPI (MIT)"]
        NextJS["Next.js (MIT)"]
        ECharts["Apache-2.0"]
    end

    subgraph "External Agent Runtimes"
        ClaudeCode["Claude Code (Anthropic Terms)"]
        Hermes["Hermes (No License Declared)"]
    end

    License --- Notice
    Notice -.-> FastAPI
    Notice -.-> NextJS
    Notice -.-> ECharts
    Notice -.-> ClaudeCode
    Notice -.-> Hermes
```

Sources: [LICENSE](), [NOTICE:1-47](), [protocol/GOVERNANCE.md:117-123]()

## Code of Conduct

We follow the Contributor Covenant Code of Conduct to maintain a respectful, harassment-free community. All contributors, maintainers, and community participants pledge to:

- Demonstrate empathy and kindness.
- Respect differing opinions and experiences.
- Accept constructive feedback gracefully.
- Take responsibility for mistakes and learn from them.
- Focus on what benefits the community overall.

Unacceptable behaviors include trolling, harassment, sexualized language or imagery, publishing private information without consent, and personal or political attacks.

Instances of abuse or harassment should be reported to `contact@harnessrouter.ai` and will be investigated promptly and fairly, with confidentiality assured [CODE_OF_CONDUCT.md:1-43]().

Sources: [CODE_OF_CONDUCT.md:1-43]()


---

For more detailed procedural instructions, code style, and contribution workflows, see the child page [Contribution Workflow](#9.1).

For comprehensive protocol governance, versioning, and changelog disciplines, see [Protocol Governance and UEPs](#9.2).

---

