<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · page 7 Repository Operations & Contributing · fetched 2026-11-19 -->

# Repository Operations & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/skill-request.yml](.github/ISSUE_TEMPLATE/skill-request.yml)
- [.github/PULL_REQUEST_TEMPLATE/documentation.md](.github/PULL_REQUEST_TEMPLATE/documentation.md)
- [.github/PULL_REQUEST_TEMPLATE/new-skill.md](.github/PULL_REQUEST_TEMPLATE/new-skill.md)
- [.github/PULL_REQUEST_TEMPLATE/skill-update.md](.github/PULL_REQUEST_TEMPLATE/skill-update.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This page outlines the processes and guidelines for maintaining the `marketingskills` repository, covering contribution workflows, validation, testing, and release automation. It serves as a high-level overview, with detailed information provided in linked child pages.

## Contributing Guide

The repository welcomes contributions for new skills, updates to existing ones, and documentation improvements. The `CONTRIBUTING.md` file provides a comprehensive guide for contributors, detailing the process from creating a skill directory to submitting a pull request [CONTRIBUTING.md:1-103](). It also outlines specific conventions for skill structure, naming, and content quality [CONTRIBUTING.md:34-60]().

Key aspects of contributing include:
*   **Skill Creation**: Steps for setting up a new skill directory and `SKILL.md` file, including required YAML frontmatter fields like `name` and `description` [CONTRIBUTING.md:11-32]().
*   **Skill Structure**: Guidelines for organizing skill content into `SKILL.md`, `references/`, `scripts/`, and `assets/` subdirectories [CONTRIBUTING.md:42-51]().
*   **Content Quality**: Best practices for writing effective skill instructions, keeping `SKILL.md` concise (under 500 lines), and moving detailed information to `references/` [CONTRIBUTING.md:53-60]().
*   **Tool Mentions**: An "integrity rubric" for mentioning tools within skills, emphasizing neutrality, factual accuracy, and disclosure of self-interest [CONTRIBUTING.md:68-79]().
*   **Submission Workflow**: Instructions for forking the repository, creating feature branches, testing locally, and submitting pull requests using specific templates for new skills, skill updates, or documentation [CONTRIBUTING.md:81-90]().
*   **Issue Templates**: Contributors can request new skills using a dedicated `skill-request.yml` issue template [CONTRIBUTING.md:7](), which prompts for details like skill name, description, trigger phrases, and category [.github/ISSUE_TEMPLATE/skill-request.yml:1-74]().

For detailed contribution guidelines, see [Contributing Guide](#7.1).

Sources: [CONTRIBUTING.md:1-103](), [.github/ISSUE_TEMPLATE/skill-request.yml:1-74]()

## Validation & Versioning

The repository employs automated checks to ensure the consistency and validity of skills and their versions. This includes frontmatter validation, synchronization of version numbers across various files, and checks for proper linking of reference materials.

### Skill Validation

Skills undergo validation to ensure they adhere to the Agent Skills specification and repository-specific rules. This includes checks for:
*   **Frontmatter**: Validation of `name`, `description`, and other fields in `SKILL.md` YAML frontmatter, including length constraints and naming conventions [CLAUDE.md:88-101]().
*   **File Structure**: Ensuring `SKILL.md` exists and that optional directories like `references/` are correctly structured [CLAUDE.md:106-113]().
*   **Content Length**: `SKILL.md` files are checked to be under 500 lines [CLAUDE.md:109]().

### Versioning Strategy

The repository utilizes a two-layer versioning system [CLAUDE.md:50-51]():
1.  **Repo Release Version**: A single `x.y.z` version number for the entire repository, managed in `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, and `VERSIONS.md` changelog headings [CLAUDE.md:53-54]().
    *   `x`: Major changes (restructures, spec changes).
    *   `y`: New skills added.
    *   `z`: Updates to existing skills.
2.  **Per-Skill Version**: Each skill has its own `metadata.version` within its `SKILL.md` frontmatter, mirrored in the `VERSIONS.md` table [CLAUDE.md:60-61](). This version is bumped for any shipped change to the skill, ensuring updates are visible to installed users [CLAUDE.md:61-62]().

A `scripts/check-versions.mjs` script is used to enforce these versioning rules, failing if a changed skill's version isn't bumped, if `VERSIONS.md` is out of sync, or if the repo version isn't updated appropriately [CLAUDE.md:67-71]().

For details on validation scripts and version synchronization, see [Validation & Versioning](#7.2).

Sources: [CLAUDE.md:50-71](), [CLAUDE.md:88-113]()

## Test Suite

The repository includes a comprehensive test suite to ensure the reliability and correctness of its components, particularly the CLI tools.

The `tests/` directory contains various types of tests:
*   **CLI Contract Tests**: Located in `tests/clis/`, these are Node.js contract tests for the zero-dependency CLI tools. They cover aspects like pagination, authentication, `--dry-run` mode behavior, and expected JSON output shapes [CLAUDE.md:46](). These tests use mocked `fetch` to avoid live API calls [CLAUDE.md:46]().
*   **Asset Tests**: Tests related to static assets used by skills.
*   **Invalid Frontmatter Fixtures**: These fixtures are used to test the skill validation logic, ensuring that malformed `SKILL.md` frontmatter is correctly identified.
*   **Regression Tests**: A `regression-tests` workflow likely ensures that new changes do not break existing functionality.

For a detailed breakdown of the test suite, see [Test Suite](#7.3).

Sources: [CLAUDE.md:46]()

## Release & Packaging Pipeline

The repository automates the release and packaging of skills for various distribution platforms, including Claude web, Perplexity, and other plugin marketplaces.

The release pipeline involves several key components:
*   **Skill Packaging Script**: `scripts/package_skills.py` is responsible for preparing skills for distribution. This script likely aggregates skill content, metadata, and assets into formats suitable for different platforms.
*   **Documentation**: `docs/skill-release-packaging.md` provides detailed instructions and context for the skill release process.
*   **GitHub Workflows**:
    *   `release.yml`: This workflow likely handles the overall release process, including version bumping, tag creation, and triggering other packaging steps.
    *   `skill-packaging.yml`: This workflow specifically manages the packaging of skills into distributable formats.
*   **Platform-Specific Packaging**: The pipeline generates ZIP files for Claude web and Perplexity, adhering to specific constraints such as those defined in `claude-web-descriptions.json`.
*   **Skill Synchronization**: `.github/scripts/sync-skills.js` plays a role in keeping various manifests and documentation (like `README.md` and `.claude-plugin/marketplace.json`) synchronized with the current set of skills in the repository.

For an in-depth look at the release and packaging automation, see [Release & Packaging Pipeline](#7.4).

Sources: No direct file citations were provided for `scripts/package_skills.py`, `docs/skill-release-packaging.md`, `release.yml`, `skill-packaging.yml`, `claude-web-descriptions.json`, or `.github/scripts/sync-skills.js` in the provided content. The description is based on the expected functionality of a repository with these components.

---

