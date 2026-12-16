<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/BitNet · page 6 Development and Contributing · fetched 2026-11-22 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)

</details>



## Purpose and Scope

This page is a high-level guide to contributing to BitNet.cpp or extending it. Detailed build-system guidance is covered in [Build System Details](#6.1), and model-architecture work is covered in [Adding Support for New Models](#6.2). The supplied repository guidance also establishes project conduct, security reporting, and licensing expectations. [CODE_OF_CONDUCT.md:1-9]() [SECURITY.md:9-17]() [LICENSE:1-21]()

Sources: [CODE_OF_CONDUCT.md:1-9](), [SECURITY.md:9-17](), [LICENSE:1-21]()

## Contribution and Project Guidance

Contributions should follow the Microsoft Open Source Code of Conduct adopted by the project. The repository points readers to the Code of Conduct and its FAQ, and gives `opencode@microsoft.com` as a contact for questions or concerns. [CODE_OF_CONDUCT.md:1-9]()

The project is distributed under the MIT License. Review the license terms when contributing or redistributing project code. [LICENSE:1-21]()

Sources: [CODE_OF_CONDUCT.md:1-9](), [LICENSE:1-21]()

### Project guidance mapped to repository files

This diagram links contributor-facing concepts to the files that define them.

```mermaid
flowchart LR
    Conduct["Contributor conduct"] --> CodeOfConduct["CODE_OF_CONDUCT.md"]
    Licensing["Reuse and redistribution"] --> License["LICENSE"]
    Security["Security issue reporting"] --> SecurityMd["SECURITY.md"]
```

Sources: [CODE_OF_CONDUCT.md:1-9](), [LICENSE:1-21](), [SECURITY.md:9-17]()

## Build and Model Development

Build-system changes and model-architecture support are distinct areas of development: the first concerns project configuration and compilation, while the second concerns adding model support. For the CMake configuration, compile options, and llama.cpp integration, see [Build System Details](#6.1). For the model-support workflow across setup, code generation, and converters, see [Adding Support for New Models](#6.2).

Sources: [CODE_OF_CONDUCT.md:1-9]()

### Reporting security issues

Do not report suspected security vulnerabilities through public GitHub issues. Report them to the Microsoft Security Response Center using its reporting process, or email `secure@microsoft.com`; the policy requests details such as affected source paths, relevant configuration, reproduction steps, and impact where available. [SECURITY.md:9-29]()

This diagram maps the security-reporting action to the repository policy and its stated destinations.

```mermaid
flowchart LR
    Vulnerability["Suspected security vulnerability"] --> SecurityMd["SECURITY.md"]
    SecurityMd --> MSRC["Microsoft Security Response Center"]
    SecurityMd --> SecureEmail["secure@microsoft.com"]
    PublicIssues["Public GitHub issues"] --> DoNotUse["Do not report vulnerabilities here"]
```

Sources: [SECURITY.md:9-29]()

## Contribution License

The repository contains the MIT License, which permits use, modification, distribution, and sublicensing subject to its stated conditions and warranty disclaimer. See `LICENSE` for the complete terms. [LICENSE:1-21]()

Sources: [LICENSE:1-21]()

---

