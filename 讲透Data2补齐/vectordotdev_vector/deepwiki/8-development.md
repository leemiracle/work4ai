<!-- source: DeepWiki mcp.deepwiki.com · repo vectordotdev/vector · page 8 Development · fetched 2026-11-22 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [changelog.d/README.md](changelog.d/README.md)
- [vdev/src/commands/build/component_docs/schema_enum.rs](vdev/src/commands/build/component_docs/schema_enum.rs)
- [vdev/src/commands/build/debian_maintainer_scripts.rs](vdev/src/commands/build/debian_maintainer_scripts.rs)
- [vdev/src/commands/build/manifests.rs](vdev/src/commands/build/manifests.rs)
- [vdev/src/commands/changelog/mod.rs](vdev/src/commands/changelog/mod.rs)
- [vdev/src/commands/check/changelog_fragments.rs](vdev/src/commands/check/changelog_fragments.rs)
- [vdev/src/commands/check/events.rs](vdev/src/commands/check/events.rs)
- [vdev/src/commands/style.rs](vdev/src/commands/style.rs)
- [vdev/tests/changelog_fragments.rs](vdev/tests/changelog_fragments.rs)

</details>



This page summarizes Vector’s development workflow and how local checks, tests, CI, release preparation, and contribution conventions fit together. It is a parent page; follow the linked child pages for detailed procedures.

## Development workflow

Contributors make changes on a branch and submit them as pull requests. The contribution guide recommends small, focused commits and asks contributors proposing large or breaking changes to discuss them in an issue first. Pull requests describe the change, testing performed, and whether it affects users; user-facing changes generally need a changelog fragment or a deprecation notice. [CONTRIBUTING.md:44-56](), [CONTRIBUTING.md:102-118](), [.github/PULL_REQUEST_TEMPLATE.md:1-21](), [changelog.d/README.md:45-54]()

**Development workflow: contribution guidance and validation**

```mermaid
flowchart LR
    Issue["Issue for large or breaking changes"] --> Branch["Branch and focused commits"]
    Branch --> Changes["Implement and test changes"]
    Changes --> PR["Pull request"]
    PR --> Review["Review and CI"]
    PR --> Notes["Changelog fragment or deprecation notice"]
    Notes --> Validate["vdev check changelog-fragments"]
    Validate --> Review
```

Sources: [CONTRIBUTING.md:44-56](), [CONTRIBUTING.md:102-118](), [.github/PULL_REQUEST_TEMPLATE.md:1-21](), [changelog.d/README.md:25-37](), [vdev/src/commands/check/changelog_fragments.rs:32-89]()

For an overview of the local environment and developer tools, see [Environment Setup](#8.1).

## Testing and validation

Testing and validation span local checks, automated CI, and component-specific tests. The contributor guide requires tests for new sources, sinks, and transforms, with integration tests especially important when an integration talks to an external service. It also calls for instrumentation and documentation for new components. [CONTRIBUTING.md:58-92]()

The repository includes `vdev check changelog-fragments`, which checks for an appropriate new changelog fragment or deprecation announcement and validates touched fragments. `vdev check events` provides another validation path: it inspects internal-event and tracing definitions against instrumentation rules. [vdev/src/commands/check/changelog_fragments.rs:19-30](), [vdev/src/commands/check/changelog_fragments.rs:43-89](), [vdev/src/commands/check/events.rs:1-5]()

**Validation paths: contributor changes to repository checks**

```mermaid
flowchart LR
    ComponentChange["New source, sink, or transform"] --> ComponentTests["Tests and integration tests"]
    ComponentChange --> Instrumentation["Instrumentation"]
    ComponentChange --> ComponentDocs["Component documentation"]
    PRChange["Pull request changes"] --> ChangelogCheck["vdev check changelog-fragments"]
    PRChange --> EventCheck["vdev check events"]
    ComponentTests --> PRReview["Pull request review"]
    Instrumentation --> EventCheck
    ComponentDocs --> PRReview
    ChangelogCheck --> PRReview
    EventCheck --> PRReview
```

Sources: [CONTRIBUTING.md:58-92](), [vdev/src/commands/check/changelog_fragments.rs:19-30](), [vdev/src/commands/check/events.rs:1-5]()

For test types and infrastructure, see [Testing Infrastructure](#8.2).

## CI/CD pipeline

CI participates in contribution validation. The contribution guide notes that adding integration tests can require updating integration workflow matrices and change-detection filters. Changelog requirements are also enforced: a pull request needs a new changelog fragment or a qualifying deprecation announcement, unless the change is marked as not requiring a user-facing entry. [CONTRIBUTING.md:93-99](), [changelog.d/README.md:64-74]()

For workflow details, including CI checks and security scanning, see [CI/CD Pipeline](#8.3).

## Build and release

Changelog fragments provide release input: during a release, fragments are organized into release data, and the repository provides `vdev` commands to scaffold and validate them. This page does not detail the project’s platform build or artifact-publishing process. [changelog.d/README.md:25-37](), [changelog.d/README.md:56-62](), [vdev/src/commands/changelog/mod.rs:17-20]()

For build targets, packaging, distribution, and release procedures, see [Build and Release](#8.4).

## Dependency management

Dependency and license policies are part of the development workflow, but the details of dependency updates, license checks, and schema management are covered separately.

For details, see [Dependency Management](#8.5).

Sources: [CONTRIBUTING.md:27-28]()

## Contributing and RFC process

The contribution guide describes the branch and pull-request workflow. For a new source, sink, or transform, it asks contributors to discuss the proposal when needed and consider whether existing components can meet the use case, the integration’s demand and maintenance burden, and how it will be tested. New components should include tests, instrumentation, and documentation. [CONTRIBUTING.md:44-56](), [CONTRIBUTING.md:58-92]()

The pull-request template asks for a summary, references, testing details, and an assessment of user-facing changes. Changelog fragments are used for user-observable changes; deprecation announcements use `deprecation.d/`. [`.github/PULL_REQUEST_TEMPLATE.md:1-21`](), [changelog.d/README.md:45-54]()

For contribution conventions, changelog and deprecation fragments, code style, and the RFC process, see [Contributing and RFC Process](#8.6).

Sources: [CONTRIBUTING.md:44-92](), [.github/PULL_REQUEST_TEMPLATE.md:1-21](), [changelog.d/README.md:45-54]()

---

