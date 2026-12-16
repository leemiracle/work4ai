<!-- source: DeepWiki mcp.deepwiki.com · repo UFund-Me/Qbot · page 7 Community & Contribution · fetched 2026-11-12 -->

# Community & Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/ci-release.yml](.github/workflows/ci-release.yml)
- [.github/workflows/qbot-release.yml](.github/workflows/qbot-release.yml)
- [.vscode/settings.json](.vscode/settings.json)
- [COMMUNITY.md](COMMUNITY.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [LICENSE](LICENSE)
- [docs/FQA.md](docs/FQA.md)
- [docs/Install_guide.md](docs/Install_guide.md)
- [docs/_navbar.md](docs/_navbar.md)
- [docs/_sidebar.md](docs/_sidebar.md)
- [docs/statics/imgs/config_setting.jpg](docs/statics/imgs/config_setting.jpg)
- [docs/statics/imgs/email_config.jpg](docs/statics/imgs/email_config.jpg)
- [docs/statics/imgs/win_powershell.png](docs/statics/imgs/win_powershell.png)
- [monitoring.py](monitoring.py)
- [tests/test_trade.py](tests/test_trade.py)

</details>



This page covers community resources, contribution workflow, issue and PR templates, the `CONTRIBUTING.md` and `DEVELOPMENT.md` guidelines, and the project license.

## Overview

Qbot is an open-source AI quantitative investment platform under the [UFund-Me](https://github.com/UFund-Me) GitHub organization. Contributions are accepted as code PRs, strategy additions, documentation improvements, and bug/feature reports via GitHub Issues.

**Diagram: Contribution Channels and Files**

```mermaid
flowchart TB
    subgraph "GitHub Repository"
        CONTRIBUTING[".github/CONTRIBUTING.md"]
        DEVELOPMENT["DEVELOPMENT.md"]
        BUG_TPL[".github/ISSUE_TEMPLATE/bug-report.md"]
        FEAT_TPL[".github/ISSUE_TEMPLATE/feature-request.md"]
        PR_TPL[".github/PULL_REQUEST_TEMPLATE.md"]
    end

    subgraph "Contribution Types"
        CodePR["Code Pull Requests"]
        IssuesBugs["Bug Reports"]
        IssuesFeat["Feature Requests"]
        DocPR["Documentation PRs"]
    end

    subgraph "Community Channels"
        GH["GitHub UFund-Me/Qbot"]
        WeChat["WeChat Group (Yida_Zhang2)"]
        Sponsors["GitHub Sponsors (Charmve)"]
        Docs["Docsify Docs Site"]
    end

    CodePR --> PR_TPL
    IssuesBugs --> BUG_TPL
    IssuesFeat --> FEAT_TPL
    DocPR --> CONTRIBUTING

    PR_TPL --> GH
    BUG_TPL --> GH
    FEAT_TPL --> GH
    CONTRIBUTING --> GH
    DEVELOPMENT --> GH

    GH --> WeChat
    GH --> Sponsors
    GH --> Docs
```

Sources: [CONTRIBUTING.md:1-26](), [DEVELOPMENT.md:1-36](), [docs/_navbar.md:1-6](), [.github/ISSUE_TEMPLATE/bug-report.md:1-35](), [.github/ISSUE_TEMPLATE/feature-request.md:1-25](), [.github/PULL_REQUEST_TEMPLATE.md:1-26]()

## How to Contribute

`CONTRIBUTING.md` describes three contribution tracks:

| Track | Description |
|---|---|
| **Developer** | Code PRs targeting issues, TODOs, or new features |
| **Product Design** | Competitor analysis and UX proposals |
| **Promotion** | WeChat group operations and cross-platform outreach |

Sources: [CONTRIBUTING.md:1-26]()

### Developer Contribution Workflow

**Diagram: Developer Contribution Workflow and CI Checks**

```mermaid
flowchart LR
    subgraph "Local Development"
        A["Fork & Clone"]
        B["Create Branch"]
        C["Make Changes"]
        D["Run format.sh --git"]
        E["Write/Run Tests (pytest)"]
        F["Commit & Push"]
    end

    subgraph "GitHub"
        PR["Pull Request\n(.github/PULL_REQUEST_TEMPLATE.md)"]
        subgraph "CI Workflows"
            PYLINT["pylint.yml\nformat_check.sh"]
            PYAPP["python-app.yml\nflake8 + mypy + pytest"]
            SONAR["sonarqube-scan.yml"]
            COV["coverage.yml\ncobertura"]
        end
        MERGE["Merge to main"]
    end

    A --> B --> C --> D --> E --> F --> PR
    PR --> PYLINT
    PR --> PYAPP
    PR --> SONAR
    PR --> COV
    PYLINT --> MERGE
    PYAPP --> MERGE
    SONAR --> MERGE
    COV --> MERGE
```

Key steps from `CONTRIBUTING.md`:

1. **Before coding**: Read `DEVELOPMENT.md` for the design overview.
2. **During development**: Follow the code style enforced by `./scripts/format.sh --git`.
3. **After development**: Run regression, unit, and functional tests before submitting an MR.
4. Unit test submissions are especially appreciated.

Sources: [CONTRIBUTING.md:1-26](), [DEVELOPMENT.md:1-36]()

### DEVELOPMENT.md Quick-Start

`DEVELOPMENT.md` documents the layered architecture and languages used:

**Diagram: Layered Architecture from DEVELOPMENT.md**

```mermaid
flowchart TD
    EXT["Extension Layer\nqbot/extension/\nQInvestool, fund-strategies, web-extension"]
    ANA["Analysis Layer\nqbot/analyser/\nindicators, algo, evaluation"]
    NOT["Notification Layer\nqbot/notify/\nemail, SMS, WeChat, DingTalk"]
    ENG["Engine Layer\nqbot/engine/\nbacktest, simulation, live trading"]
    INT["Interface Layer\nqbot/engine/trading/\nmulti-platform broker adapters"]
    STR["Strategy Layer\nqbot/strategy/\nmulti-factor, ML, RL, DL"]
    DAT["Data Layer\nqbot/data/\ndata acquisition abstraction"]

    EXT --> ANA
    ANA --> NOT
    NOT --> ENG
    ENG --> INT
    INT --> STR
    STR --> DAT
```

**Development languages:**

| Component | Language |
|---|---|
| Main application, strategies, engine | Python (wxPython GUI) |
| `investool` analysis tool | Go |
| `fund-strategies` web app | JavaScript (React/npm) |
| Browser extension | JavaScript |

References:
- wxPython docs: `https://wizardforcel.gitbooks.io/wxpy-in-action/content/6.html`
- Frontend/backend separation is documented in `DEVELOPMENT.md`

Sources: [DEVELOPMENT.md:1-36]()

## Community Resources

### Communication Channels

| Channel | Purpose | Reference |
|---|---|---|
| **GitHub Issues** | Bug reports, feature requests | `.github/ISSUE_TEMPLATE/` |
| **GitHub Sponsors** | Financial support (`Charmve`) | `docs/_sidebar.md` |
| **WeChat Group** | Real-time community support | `docs/_navbar.md` |
| **Docsify Docs** | Documentation and tutorials | `docs/` (served at ufund-me.github.io/Qbot) |
| **FAQ** | Common issues and workarounds | `docs/FQA.md` |

The WeChat group link is exposed in the documentation navbar at [docs/_navbar.md:4]() and the account handle `Yida_Zhang2` is referenced in `docs/Install_guide.md` for trading account setup assistance.

Sources: [docs/_navbar.md:1-6](), [docs/_sidebar.md:23](), [docs/FQA.md:1-10]()

## GitHub Issue and PR Templates

### Bug Report Template

Located at [.github/ISSUE_TEMPLATE/bug-report.md:1-35](), the bug report template prompts for:

| Field | Notes |
|---|---|
| Bug Description | Clear description of the bug |
| To Reproduce | Step-by-step reproduction steps |
| Expected Behavior | What should have happened |
| Screenshot | Error messages or unexpected output |
| Environment | Qbot version, Python version, OS, commit number |
| Additional Notes | Any other relevant context |

To collect environment info automatically, run:
```
cd scripts && python collect_info.py all
```

Sources: [.github/ISSUE_TEMPLATE/bug-report.md:1-35]()

### Feature Request Template

Located at [.github/ISSUE_TEMPLATE/feature-request.md:1-25](), the feature request template asks for:

| Field | Notes |
|---|---|
| Feature Description | Concise description of the proposed feature |
| Motivation | Application scenario, related papers or repos, other relevant info |
| Alternatives | Alternative approaches considered |
| Additional Notes | Context or screenshots |

Sources: [.github/ISSUE_TEMPLATE/feature-request.md:1-25]()

### Pull Request Template

Located at [.github/PULL_REQUEST_TEMPLATE.md:1-26](), the PR template includes:

| Field | Notes |
|---|---|
| Description | Detailed description of changes |
| Motivation and Context | Related issues, problem being solved |
| How Has This Been Tested | Checklist: pipeline test and/or custom tests |
| Screenshots of Test Results | Pipeline test + custom test results |
| Types of Changes | Fix bugs / Add new feature / Update documentation |

The PR checklist references:
```
pytest Qbot/tests/test_all_pipeline.py
```
New features must include tests. Custom test scripts go under the `tests/` folder.

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-26]()

## Sponsorship

The `docs/_sidebar.md` includes a direct link to GitHub Sponsors (`github.com/sponsors/Charmve`). The `COMMUNITY.md` file notes the project's presence on Trendshift.

Sources: [docs/_sidebar.md:23](), [COMMUNITY.md:1-4]()

## License

Qbot is released under the **MIT License**, Copyright (c) 2022 UFund-Me.

The license grants permission to use, copy, modify, merge, publish, distribute, sublicense, and sell copies of the software, with no restrictions other than preserving the copyright and license notice in all copies.

See [LICENSE:1-21]() for the full text.

Sources: [LICENSE:1-21]()

## Contributing to Documentation

Documentation is a crucial part of the Qbot project. You can contribute to:

1. **User Guides**: Helping new users get started with Qbot
2. **Strategy Documentation**: Explaining trading strategies and their implementation
3. **Tutorials**: Creating step-by-step guides for specific tasks
4. **Translations**: Making documentation available in different languages

Sources: [README.md:662-664](), [README.md:716]()

## Community Code of Conduct

While contributing to Qbot, all community members are expected to:

1. **Be Respectful**: Treat others with respect and consideration
2. **Be Collaborative**: Work together to improve the project
3. **Be Mindful**: Consider the impact of your contributions and communications
4. **Focus on Value**: Prioritize contributions that add value to the project

Sources: [README.md:732-734]()

## Disclaimer for Community Contributions

It's important to note that trading strategies and automated tools provided by the community are for convenience only and do not represent actual trading returns. No content in the project constitutes investment advice. The market involves risks, and investment should be approached with caution.

Sources: [README.md:816-818]()