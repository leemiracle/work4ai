<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/byt5 · page 8 Contributing and License · fetched 2026-11-24 -->

# Contributing and License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



## Purpose and Scope

This document describes the process for contributing code, documentation, or other improvements to the ByT5 repository, as well as the licensing terms under which the project is distributed. For information about setting up the development environment and running the code, see [Getting Started](#2). For information about the testing infrastructure used to validate contributions, see [Task Testing and Validation](#3.3) and [Metrics Testing](#6.2).

---

## Contribution Process

The ByT5 project accepts contributions from the community following Google's standard open source contribution workflow. All contributions must comply with specific legal and technical requirements.

### Contributor License Agreement

All contributions require a signed Contributor License Agreement (CLA). This agreement grants the project permission to use and redistribute your contributions while you retain copyright ownership. The CLA process is managed through Google's centralized system.

| **Aspect** | **Details** |
|------------|-------------|
| **CLA Platform** | https://cla.developers.google.com/ |
| **Frequency** | One-time submission (applies across Google projects) |
| **Scope** | Individual or employer-authorized contributions |
| **Copyright** | Contributor retains copyright ownership |

The CLA is required for all contribution types, including code, documentation, bug reports with patches, and configuration files. If you have previously submitted a CLA for any Google open source project, it typically applies to ByT5 as well.

**Sources:** [CONTRIBUTING.md:1-16]()

### Contribution Workflow

```mermaid
flowchart TD
    Contributor["Contributor"]
    Fork["Fork Repository<br/>github.com/google-research/byt5"]
    CLA["Sign CLA<br/>cla.developers.google.com"]
    Changes["Make Changes<br/>• Code modifications<br/>• Add tests<br/>• Update documentation"]
    Tests["Run Tests<br/>tasks_test.py<br/>metrics_test.py"]
    PR["Create Pull Request<br/>GitHub PR"]
    Review["Code Review<br/>Project maintainers"]
    Guidelines["Follow Guidelines<br/>Google Open Source<br/>Community Guidelines"]
    Merge["Merge to Main"]
    
    Contributor --> Fork
    Contributor --> CLA
    Fork --> Changes
    Changes --> Tests
    Tests --> PR
    CLA --> PR
    Guidelines --> PR
    PR --> Review
    Review -->|Approved| Merge
    Review -->|Changes Requested| Changes
```

**Diagram: Contribution Workflow from Initial Fork to Merge**

**Sources:** [CONTRIBUTING.md:1-29]()

### Code Review Process

All submissions, including those from project members, undergo mandatory code review via GitHub pull requests. The review process ensures code quality, adherence to project standards, and compatibility with existing systems.

| **Review Stage** | **Requirements** |
|------------------|------------------|
| **Automated Testing** | All tests in [tasks_test.py]() and [metrics_test.py]() must pass |
| **Manual Review** | At least one project maintainer approval required |
| **Documentation** | Changes affecting user-facing functionality require documentation updates |
| **Style Compliance** | Code must follow existing patterns (e.g., task registration in [byt5/tasks.py]()) |

The project uses GitHub's pull request system for code reviews. Contributors should consult [GitHub's pull request documentation](https://help.github.com/articles/about-pull-requests/) for technical guidance on the PR workflow.

**Sources:** [CONTRIBUTING.md:18-23]()

### Community Guidelines

The ByT5 project adheres to [Google's Open Source Community Guidelines](https://opensource.google/conduct/), which establish standards for respectful and productive collaboration. Key principles include:

- **Respectful Communication**: Treat all community members with respect
- **Constructive Feedback**: Provide actionable, helpful code review comments
- **Inclusive Environment**: Welcome contributors of all backgrounds and experience levels
- **Focus on Technical Merit**: Evaluate contributions based on technical quality

**Sources:** [CONTRIBUTING.md:25-28]()

---

## License Terms

The ByT5 repository is distributed under the Apache License 2.0, a permissive open source license that allows broad usage rights with minimal restrictions.

### License Overview

```mermaid
graph TB
    subgraph "Apache 2.0 License Structure"
        License["Apache License 2.0"]
        Copyright["Copyright License<br/>Section 2"]
        Patent["Patent License<br/>Section 3"]
        Redistribution["Redistribution Terms<br/>Section 4"]
        Submission["Contribution Submission<br/>Section 5"]
    end
    
    subgraph "Key Permissions"
        Use["Use"]
        Modify["Modify"]
        Distribute["Distribute"]
        Sublicense["Sublicense"]
        Commercial["Commercial Use"]
    end
    
    subgraph "Key Requirements"
        Notice["Include License Notice"]
        Changes["State Changes"]
        Attribution["Preserve Attribution"]
    end
    
    License --> Copyright
    License --> Patent
    License --> Redistribution
    License --> Submission
    
    Copyright --> Use
    Copyright --> Modify
    Copyright --> Distribute
    Copyright --> Sublicense
    Copyright --> Commercial
    
    Redistribution --> Notice
    Redistribution --> Changes
    Redistribution --> Attribution
```

**Diagram: Apache 2.0 License Structure and Key Terms**

**Sources:** [LICENSE:1-203]()

### Grant of Rights

The Apache License 2.0 grants the following rights to users:

| **Right Type** | **Scope** | **Reference** |
|----------------|-----------|---------------|
| **Copyright License** | Reproduce, prepare derivative works, display, perform, sublicense, distribute | [LICENSE:67-72]() |
| **Patent License** | Make, use, offer to sell, sell, import, transfer | [LICENSE:74-88]() |
| **Geographic Scope** | Worldwide | [LICENSE:68]() |
| **Duration** | Perpetual | [LICENSE:68]() |
| **Cost** | No charge, royalty-free | [LICENSE:69]() |

### Redistribution Requirements

When redistributing ByT5 or derivative works, the following requirements apply:

1. **Include License Copy**: Provide a copy of the Apache License 2.0 to recipients ([LICENSE:95-96]())
2. **State Modifications**: Mark modified files with prominent notices indicating changes ([LICENSE:98-99]())
3. **Preserve Notices**: Retain copyright, patent, trademark, and attribution notices from the original work ([LICENSE:101-105]())
4. **No Trademark Use**: The license does not grant rights to use Google's trademarks ([LICENSE:139-142]())

**Sources:** [LICENSE:90-130]()

### Contribution Terms

Any contribution submitted to the ByT5 project is automatically governed by the Apache License 2.0 terms unless explicitly stated otherwise. This means:

- Contributors grant the same broad usage rights they receive
- No additional terms or conditions apply by default
- The contribution becomes part of the larger work under Apache 2.0

This automatic licensing simplifies the contribution process by establishing clear, uniform terms for all contributions.

**Sources:** [LICENSE:131-137]()

### Patent Grant and Termination

The license includes a patent grant with a defensive termination clause. If you initiate patent litigation alleging that ByT5 or any contribution infringes patents, your patent license terminates automatically as of the litigation filing date. This clause protects the project from patent trolling while preserving patent rights for good-faith users.

**Sources:** [LICENSE:74-88]()

### Disclaimer of Warranty

The ByT5 project is provided "AS IS" without warranties of any kind, including warranties of merchantability, fitness for a particular purpose, or non-infringement. Users assume all risks associated with using or redistributing the work.

**Sources:** [LICENSE:144-152]()

### Limitation of Liability

Contributors are not liable for damages arising from the use or inability to use ByT5, including:

- Loss of goodwill
- Work stoppage
- Computer failure or malfunction
- Commercial damages or losses

This limitation applies unless required by applicable law or agreed to in writing.

**Sources:** [LICENSE:154-164]()

---

## File References

The contribution and license information for ByT5 is documented in two primary files:

```mermaid
graph LR
    subgraph "Repository Root"
        CONTRIBUTING["CONTRIBUTING.md<br/>Contribution Guidelines"]
        LICENSE["LICENSE<br/>Apache 2.0 Full Text"]
    end
    
    subgraph "External Systems"
        CLA["CLA System<br/>cla.developers.google.com"]
        GitHub["GitHub Pull Requests<br/>Code Review Platform"]
        Guidelines["Community Guidelines<br/>opensource.google/conduct/"]
    end
    
    subgraph "Testing Infrastructure"
        TasksTest["tasks_test.py<br/>Validates task registry"]
        MetricsTest["metrics_test.py<br/>Validates metrics"]
    end
    
    CONTRIBUTING -->|References| CLA
    CONTRIBUTING -->|References| GitHub
    CONTRIBUTING -->|References| Guidelines
    CONTRIBUTING -.->|Requires passing| TasksTest
    CONTRIBUTING -.->|Requires passing| MetricsTest
    LICENSE -->|Governs| CONTRIBUTING
```

**Diagram: Relationship Between Contribution and License Documentation**

**Sources:** [CONTRIBUTING.md:1-29](), [LICENSE:1-203]()

---

## Practical Guidance for Contributors

### Making Your First Contribution

For first-time contributors to the ByT5 project, follow this checklist:

1. **Sign the CLA** at https://cla.developers.google.com/ before submitting any code
2. **Fork the repository** at https://github.com/google-research/byt5
3. **Choose a contribution area**:
   - Add new task definitions to [byt5/tasks.py]()
   - Improve evaluation metrics in [byt5/metrics.py]()
   - Add test coverage in [byt5/tasks_test.py]() or [byt5/metrics_test.py]()
   - Update documentation or configuration files
4. **Run existing tests** to ensure your environment is configured correctly:
   ```bash
   python -m byt5.tasks_test
   python -m byt5.metrics_test
   ```
5. **Add tests for new functionality** following patterns in [byt5/tasks_test.py:1-236]()
6. **Submit a pull request** with a clear description of your changes

### Common Contribution Types

| **Contribution Type** | **Files to Modify** | **Required Tests** |
|-----------------------|---------------------|-------------------|
| **New Task Definition** | [byt5/tasks.py]() | Add test to [tasks_test.py]() following pattern at [tasks_test.py:60-77]() |
| **New Metric** | [byt5/metrics.py]() | Add test to [metrics_test.py]() following pattern at [metrics_test.py:26-33]() |
| **SIGMORPHON Task** | [byt5/sigmorphon.py]() | Add test to [tasks_test.py]() following pattern at [tasks_test.py:191-197]() |
| **Configuration Update** | `byt5/models/*.gin` or `byt5/tasks/*.gin` | Validate with existing training/fine-tuning workflow |
| **Documentation** | `*.md` files or docstrings | N/A |

**Sources:** [byt5/tasks.py](), [byt5/tasks_test.py](), [byt5/metrics.py](), [byt5/metrics_test.py]()

---

## Summary

The ByT5 project operates under clear contribution and licensing terms:

- **Contributions**: All submissions require a signed CLA and undergo GitHub pull request review
- **License**: Apache 2.0 provides broad usage rights with minimal requirements
- **Community**: Google's Open Source Community Guidelines govern interactions
- **Testing**: All code changes must pass [tasks_test.py]() and [metrics_test.py]() validation

These frameworks ensure the project remains open, collaborative, and legally compliant while maintaining high code quality standards.

**Sources:** [CONTRIBUTING.md:1-29](), [LICENSE:1-203]()