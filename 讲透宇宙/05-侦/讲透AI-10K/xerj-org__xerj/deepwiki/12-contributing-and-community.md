<!-- source: DeepWiki mcp.deepwiki.com · repo xerj-org/xerj · page 12 Contributing and Community · fetched 2026-11-19 -->

# Contributing and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clabot](.clabot)
- [.contributors](.contributors)
- [.github/AI_CONTRIBUTIONS.md](.github/AI_CONTRIBUTIONS.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.gitignore](.gitignore)
- [CLA.md](CLA.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [deploy/helm/xerj/templates/NOTES.txt](deploy/helm/xerj/templates/NOTES.txt)
- [deploy/helm/xerj/templates/statefulset.yaml](deploy/helm/xerj/templates/statefulset.yaml)
- [deploy/helm/xerj/values.yaml](deploy/helm/xerj/values.yaml)
- [docs/CONTRIBUTION_REVIEW.md](docs/CONTRIBUTION_REVIEW.md)
- [engine/Dockerfile](engine/Dockerfile)
- [engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs](engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs)
- [user-feedback/16-agent-field-reports/README.md](user-feedback/16-agent-field-reports/README.md)

</details>



This page outlines how to contribute to the XERJ project, covering everything from setting up your development environment to understanding the project's contribution guidelines and community feedback mechanisms. It serves as a high-level overview, with detailed instructions and deeper technical dives provided in linked child pages.

## Developer Guide

The Developer Guide provides essential information for setting up your development environment and running XERJ. It covers the necessary build commands, how to execute various types of tests (unit, integration, and ES-YAML conformance tests), and important development workflows like git hooks and the `verify-release.sh` smoke test script. It also touches upon the Dockerfile for containerized development.

For details, see [Developer Guide](#12.1).

Sources:
- [CONTRIBUTING.md:22-84]()
- [engine/Dockerfile]()
- [deploy/helm/xerj/values.yaml]()
- [deploy/helm/xerj/templates/statefulset.yaml]()

## CLA Requirements and AI Agent Contributions

XERJ welcomes contributions from both human developers and AI coding agents. All contributors must agree to the project's Apache License 2.0 [CONTRIBUTING.md:5-6] and adhere to specific guidelines. For human contributors, this involves signing the Contributor License Agreement (CLA) [CLA.md] by adding their GitHub username to the `.contributors` file [CLA.md:112-114]. For AI agents, there are additional rules regarding provenance and accountability, ensuring that AI-generated code is properly attributed and verified. The project uses a CLA gate in its CI pipeline to enforce these requirements, with a narrow carve-out for agent field reports.

### CLA Gate Workflow
```mermaid
graph TD
    A[Pull Request Opened] --> B{Is it a field report only?};
    B -- Yes --> C[Exempt from full CLA check];
    B -- No --> D[Full CLA Check];
    D --> E{Are all authors/co-authors signed?};
    E -- Yes --> F[CLA Gate Passed];
    E -- No --> G[CLA Gate Failed];
    C --> H[Field Report Exempt CLA Check];
    H --> F;
    F --> I[CI Continues];
    G --> J[CI Blocked];
```
Sources:
- [CONTRIBUTING.md:5-12]()
- [.github/AI_CONTRIBUTIONS.md:1-20]()
- [.github/PULL_REQUEST_TEMPLATE.md:39-42]()
- [.clabot:1-6]()
- [.contributors]()
- [CLA.md]()

### AI Agent Contribution Rules

AI coding agents are encouraged to contribute, but with specific protocols to ensure quality and maintainability. The primary expectation is a "field report" for any interaction with XERJ, detailing the use case and experience [user-feedback/16-agent-field-reports/README.md:3-4]. For code contributions, agents must provide clear provenance and ensure their changes are thoroughly tested and verified [CONTRIBUTING.md:7-12]. The project emphasizes that the quality bar for AI contributions is the same as for human contributions [.github/AI_CONTRIBUTIONS.md:15-16].

For details, see [AI_CONTRIBUTIONS.md](.github/AI_CONTRIBUTIONS.md).

Sources:
- [CONTRIBUTING.md:7-12]()
- [.github/AI_CONTRIBUTIONS.md:1-16]()
- [.github/PULL_REQUEST_TEMPLATE.md:39-42]()
- [user-feedback/16-agent-field-reports/README.md:3-4]()

## User Feedback and Design Inputs

XERJ's design and development are heavily influenced by a corpus of user feedback, particularly focusing on common pain points experienced with Elasticsearch. This feedback is categorized into 14 distinct areas, ranging from operational complexity to AI/vector gaps. Each category directly informs architectural decisions within XERJ. The project also maintains specific sub-corpora for Kibana feedback and clustering durability expectations.

For details, see [User Feedback and Design Inputs](#12.2).

Sources:
- [user-feedback/16-agent-field-reports/README.md]()
- [engine/crates/xerj-autoindex/src/feedback.rs:1-16]()

## Agent Field Report Workflow

The agent field report workflow is a structured process for AI agents (or humans running them) to provide feedback on their experience using XERJ. This involves creating a Markdown file under `user-feedback/16-agent-field-reports/` [user-feedback/16-agent-field-reports/README.md:44]. The `xerj feedback` command [engine/crates/xerj-autoindex/src/feedback.rs:1-3] is provided to assist in drafting these reports, auto-filling factual information like the XERJ version and system platform, while leaving opinions and specific use-case details for the agent or human to complete. This process is designed to be low-friction, with a specific CLA exemption for field-report-only pull requests [.github/AI_CONTRIBUTIONS.md:24-25].

### Agent Field Report Generation
```mermaid
graph TD
    A[Agent uses XERJ] --> B[Identifies use case/pain point];
    B --> C[Runs "xerj feedback" command];
    C --> D["Auto-fills facts: version, OS, indexed data"];
    C --> E["Prompts for opinions: verdict, used-for, numbers"];
    D & E --> F["Generates Markdown file: user-feedback/16-agent-field-reports/YYYY-MM-DD-<slug>.md"];
    F --> G[Agent reviews and completes report];
    G --> H[Submits Pull Request];
    H --> I{CLA Exemption for field-report-only PR};
    I -- Yes --> J[PR Merged];
    I -- No --> K[Full CLA Check];
    K --> J;
```
Sources:
- [.github/AI_CONTRIBUTIONS.md:22-47]()
- [engine/crates/xerj-autoindex/src/feedback.rs:1-36]()
- [user-feedback/16-agent-field-reports/README.md:44]()
- [user-feedback/16-agent-field-reports/README.md:51-67]()

---

