<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/open-webui · page 17 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.yaml](.github/ISSUE_TEMPLATE/feature_request.yaml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTOR_LICENSE_AGREEMENT](CONTRIBUTOR_LICENSE_AGREEMENT)
- [docs/SECURITY.md](docs/SECURITY.md)
- [src/routes/+layout.js](src/routes/+layout.js)
- [svelte.config.js](svelte.config.js)

</details>



## Purpose and scope

This page summarizes the contributor workflow at a high level: report a reproducible problem or proposal, follow the project’s contribution process, and consult the focused child pages for development setup, testing, code quality, and release details. The repository’s guidance asks contributors to search existing issues and discussions and, for bug reports, check the latest release and current `dev` branch before submitting [.github/ISSUE_TEMPLATE/bug_report.yaml:11-17](). Code pull requests are generally reserved for changes explicitly requested by a maintainer, with an exception for i18n/localization changes [.github/pull_request_template.md:10-12](), [CODE_OF_CONDUCT.md:37-46]().

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:11-17](), [.github/pull_request_template.md:10-12](), [CODE_OF_CONDUCT.md:37-46]()

## Development Environment Setup

The supplied configuration identifies the frontend as a SvelteKit application: `svelte.config.js` configures `vitePreprocess()` and `@sveltejs/adapter-static`, while `src/routes/+layout.js` configures routing parameters for the app layout [svelte.config.js:1-19](), [src/routes/+layout.js:1-5](). Local setup procedures, including `dev.sh`, npm development commands, and environment files, are covered in [Development Environment Setup](#17.1).

**Diagram: Frontend configuration and build entity mapping**

```mermaid
flowchart LR
    FrontendApp["SvelteKitFrontend"] --> SvelteConfig["svelte.config.js"]
    SvelteConfig --> Preprocess["vitePreprocess()"]
    SvelteConfig --> Adapter["adapter-static"]
    FrontendApp --> LayoutRoute["src/routes/+layout.js"]
    LayoutRoute --> TrailingSlash["trailingSlash"]
```

Sources: [svelte.config.js:1-19](), [src/routes/+layout.js:1-5]()

## Testing Infrastructure

For a useful bug report, include the affected workflow, expected and actual behavior, exact reproduction steps, and relevant logs, screenshots, or configuration [.github/ISSUE_TEMPLATE/bug_report.yaml:84-128](). The pull-request checklist asks for manual verification of the changed workflow and nearby behavior, and cautions against adding or rewriting automated tests without maintainer approval [.github/pull_request_template.md:18-30](). For test runners, test utilities, and CI details, see [Testing Infrastructure](#17.2).

**Diagram: Workflow issue reporting to code entity mapping**

```mermaid
flowchart TD
    BugReport["UserBugReport"] --> BugYaml[".github/ISSUE_TEMPLATE/bug_report.yaml"]
    FeatureReq["FeatureProposal"] --> FeatYaml[".github/ISSUE_TEMPLATE/feature_request.yaml"]
    PullRequest["CodeContribution"] --> PRTemplate[".github/pull_request_template.md"]
    PRTemplate --> ContribAgree["CONTRIBUTOR_LICENSE_AGREEMENT"]
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:84-128](), [.github/pull_request_template.md:18-30](), [CONTRIBUTOR_LICENSE_AGREEMENT:1-7]()

## Code Quality Tools

The available contributor checklist emphasizes keeping a change to one logical unit, matching nearby code patterns, manually testing relevant behavior, and updating documentation when needed [.github/pull_request_template.md:18-30](). The specific frontend and backend linting, formatting, and type-checking tools are documented in [Code Quality Tools](#17.3).

Sources: [.github/pull_request_template.md:18-30]()

## Versioning and Changelog

The pull-request template includes a changelog entry organized into categories such as Added, Changed, Fixed, Removed, Security, and Breaking Changes [.github/pull_request_template.md:58-82](). Detailed versioning, changelog, `ChangelogModal`, and release-process guidance is on [Versioning and Changelog](#17.4).

Sources: [.github/pull_request_template.md:58-82]()

## Contributor workflow and child pages

The contribution process favors clear reports and proposals before implementation: contributors are asked to search existing issues and discussions, and unsolicited code pull requests are generally closed without review [.github/pull_request_template.md:10-12](), [.github/ISSUE_TEMPLATE/feature_request.yaml:11-17](). When a pull request is appropriate, its checklist covers branch targeting, issue or discussion context, verification, documentation, and the project’s contribution policy [.github/pull_request_template.md:18-30]().

- [Development Environment Setup](#17.1) — Local setup, `dev.sh`, npm development server, and environment files.
- [Testing Infrastructure](#17.2) — Cypress, pytest, GitHub Actions CI, and test utilities.
- [Code Quality Tools](#17.3) — Frontend and backend linting, formatting, and type checking.
- [Versioning and Changelog](#17.4) — Versioning strategy, changelog, `ChangelogModal`, and release process.

Sources: [.github/pull_request_template.md:10-30](), [.github/ISSUE_TEMPLATE/feature_request.yaml:11-17]()

---

