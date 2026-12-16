<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT · page 9 Repository Infrastructure · fetched 2026-11-17 -->

# Repository Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [LICENSE](LICENSE)
- [parsers/common/ieee_half.h](parsers/common/ieee_half.h)
- [samples/common/half.h](samples/common/half.h)
- [third_party/ieee/half.h](third_party/ieee/half.h)

</details>



## Purpose and Scope

This page provides a high-level overview of the project governance, CI automation workflows, issue management policies, licensing, and repository administration structures governing the TensorRT open-source codebase. 

For detailed technical specifications, exact workflow step definitions, and deep dives into individual automation scripts, refer to the child pages:
- [CI Workflows and Issue Management](#9.1)
- [Licensing, Third-Party Code and Roadmap](#9.2)

---

## 9.1 CI Workflows and Issue Management

The repository relies on automated GitHub Actions and community management templates to maintain code quality, triage bug reports, and route code reviews to appropriate maintainers. Default code ownership and review responsibilities are enforced globally via configuration rules defined in `[.github/CODEOWNERS:4-4]`.

```mermaid
graph TD
    PR["PullRequestEvent"] --> BlossomCI["blossom-ci Workflow"]
    PR --> LabelIssue["label_issue Workflow"]
    Issue["IssueEvent"] --> BugTemplate["Bug Report Template"]
    PR --> CodeOwners["Code Ownership Routing [.github/CODEOWNERS:4-4]"]

    style PR fill:none,stroke:#000,stroke-width:1px
    style BlossomCI fill:none,stroke:#000,stroke-width:1px
    style LabelIssue fill:none,stroke:#000,stroke-width:1px
    style Issue fill:none,stroke:#000,stroke-width:1px
    style BugTemplate fill:none,stroke:#000,stroke-width:1px
    style CodeOwners fill:none,stroke:#000,stroke-width:1px
```

For complete documentation on pipeline triggers, container image build setups (`docker-image`), and template configurations, see [CI Workflows and Issue Management](#9.1).

Sources: `[.github/CODEOWNERS:4-4]()`

---

## 9.2 Licensing, Third-Party Code and Roadmap

TensorRT is made available under the Apache License Version 2.0, permitting wide commercial and research usage, modification, and redistribution under specific attribution terms (`[LICENSE:1-126]()`). The repository includes select third-party components, such as the IEEE 754-based half-precision floating-point library (`[third_party/ieee/half.h:1-170]()`, `[samples/common/half.h:1-35]()`, `[parsers/common/ieee_half.h:1-170]()`), which manage half-precision conversions across parsers and test samples.

```mermaid
graph TD
    Root["TensorRT OSS Repository"] --> ApacheLicense["Apache License 2.0 [LICENSE:1-126]"]
    Root --> ThirdParty["Third-Party Code"]
    ThirdParty --> IEEEHalf["IEEE Half-Precision Library [third_party/ieee/half.h:1-170]"]
    ThirdParty --> SamplesHalf["Samples Half Header [samples/common/half.h:1-35]"]
    ThirdParty --> ParsersHalf["Parsers Half Header [parsers/common/ieee_half.h:1-170]"]

    style Root fill:none,stroke:#000,stroke-width:1px
    style ApacheLicense fill:none,stroke:#000,stroke-width:1px
    style ThirdParty fill:none,stroke:#000,stroke-width:1px
    style IEEEHalf fill:none,stroke:#000,stroke-width:1px
    style SamplesHalf fill:none,stroke:#000,stroke-width:1px
    style ParsersHalf fill:none,stroke:#000,stroke-width:1px
```

For further details regarding submodule dependencies, copyright notices, third-party attribution policies, and roadmap documentation, see [Licensing, Third-Party Code and Roadmap](#9.2).

Sources: `[LICENSE:1-126]()`, `[third_party/ieee/half.h:1-170]()`, `[samples/common/half.h:1-35]()`, `[parsers/common/ieee_half.h:1-170]()`

---

