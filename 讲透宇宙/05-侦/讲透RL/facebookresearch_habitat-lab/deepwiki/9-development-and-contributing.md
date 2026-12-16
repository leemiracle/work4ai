<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/habitat-lab · page 9 Development and Contributing · fetched 2026-11-13 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [habitat-baselines/habitat_baselines/config/rearrange/rl_hierarchical.yaml](habitat-baselines/habitat_baselines/config/rearrange/rl_hierarchical.yaml)
- [habitat-baselines/habitat_baselines/rl/hrl/hrl_rollout_storage.py](habitat-baselines/habitat_baselines/rl/hrl/hrl_rollout_storage.py)
- [habitat-baselines/habitat_baselines/rl/hrl/skills/oracle_nav.py](habitat-baselines/habitat_baselines/rl/hrl/skills/oracle_nav.py)
- [habitat-lab/habitat/tasks/rearrange/actions/pddl_actions.py](habitat-lab/habitat/tasks/rearrange/actions/pddl_actions.py)

</details>



This page outlines the development workflow, tooling, testing procedures, and documentation generation for the Habitat codebase. It serves as a high-level guide for contributors, with detailed information provided in linked child pages.

## Development Workflow

The development workflow for Habitat-Lab emphasizes clear communication, code quality, and thorough testing. Contributions are typically made via Pull Requests (PRs) to the `main` branch.

### Pull Request Types

Contributions are categorized into different types to streamline the review process [CONTRIBUTING.md:19-33]():
- **Docs change**: Updates or additions to documentation.
- **Refactoring**: Code changes to improve functionality or performance without altering external behavior.
- **Dependency Upgrade**: Updates to project dependencies.
- **Bug Fix**: Non-breaking changes that resolve an issue.
- **Development Pull Requests**: New features for the `habitat-lab` task and environment codebase. These should be small, well-tested, and extensively documented.
- **Experiments Pull Requests**: New features for the `habitat-baselines` training codebase. These can be larger but must include smoke/integration tests and be isolated. Contributors are expected to maintain this code.

### General PR Guidelines

When submitting a PR, ensure the following [CONTRIBUTING.md:7-17]():
1. Fork the repository and create your branch from `main`.
2. Add tests for any new or changed code.
3. Update documentation if APIs have changed.
4. Ensure the test suite passes.
5. Make sure your code adheres to linting standards.
6. Complete the Contributor License Agreement (CLA) [CONTRIBUTING.md:36-40]().
7. Smaller, self-contained PRs are preferred for easier review.

### Pull Request Template

A template is provided to guide PR submissions, ensuring all necessary information is included, such as motivation, testing details, type of changes, and a checklist [.github/PULL_REQUEST_TEMPLATE.md:1-29]().

Sources: [CONTRIBUTING.md:7-33](), [.github/PULL_REQUEST_TEMPLATE.md:1-29]()

## Code Quality and Continuous Integration

Maintaining high code quality is crucial for the Habitat project. This is enforced through various tools and CI workflows.

### Pre-commit Hooks

Pre-commit hooks are used to automatically check and format code before commits, ensuring consistency and adherence to style guidelines [CONTRIBUTING.md:62-62](). These hooks typically include `black` for code formatting and `mypy` for type checking.

### Linting and Formatting

- **PEP8**: The project follows PEP8 style guidelines [CONTRIBUTING.md:59-59]().
- **Black**: `black` is used for automatic code formatting and style enforcement [CONTRIBUTING.md:60-60]().
- **Mypy**: `mypy` is used for static type checking to guard API consistency [CONTRIBUTING.md:52-53]().

### GitHub Actions

GitHub Actions are configured to run automated checks on every pull request, including linting, type checking, and running tests. This ensures that changes integrate smoothly and do not introduce regressions.

For detailed information on pre-commit hooks, `mypy`/`flake8`/`black` configuration, Dockerfile, GitHub Actions workflows, and issue templates, see [Code Quality and CI](#9.1).

Sources: [CONTRIBUTING.md:52-62]()

## Testing

Robust testing is a cornerstone of the Habitat development process. The project uses `pytest` as its testing framework [CONTRIBUTING.md:47-47]().

### Test Suite Structure

The `pytest` suite is organized to cover different aspects of the codebase, including unit tests, integration tests, and smoke tests. Testing data needs to be downloaded separately to run the tests [CONTRIBUTING.md:47-48]().

### Running Tests

To run the test suite, execute the following command from the root directory [CONTRIBUTING.md:49-50]():
```bash
python -m pytest
```

For a detailed breakdown of the `pytest` suite layout, test configurations, and what each major test module covers, see [Testing](#9.2).

Sources: [CONTRIBUTING.md:47-50]()

## Documentation

Comprehensive documentation is vital for users and contributors alike. The Habitat project maintains extensive documentation.

### Documentation Style and Build System

The documentation style is based on Magnum/Corrade and uses a similar build system [CONTRIBUTING.md:64-65](). Documentation is required for all Pull Requests [CONTRIBUTING.md:66-66]().

### Documentation Structure

The `docs/` directory contains the source files for the documentation. This includes reStructuredText (`.rst`) files, configuration for Sphinx, and other assets.

For a detailed explanation of the `docs/` structure, `conf.py` configuration, build scripts, and the process for publishing the public documentation site, see [Documentation Build](#9.3).

Sources: [CONTRIBUTING.md:64-66]()

## Code of Conduct

All participants in the Habitat project are expected to adhere to the Code of Conduct [CODE_OF_CONDUCT.md:1-5](). This ensures a welcoming and inclusive environment for everyone.

Sources: [CODE_OF_CONDUCT.md:1-5]()

## License

By contributing to `habitat-lab`, you agree that your contributions will be licensed under the MIT License, as specified in the `LICENSE` file in the root directory [CONTRIBUTING.md:69-70]().

Sources: [CONTRIBUTING.md:69-70](), [LICENSE:1-21]()

---

