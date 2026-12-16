<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/dncil · page 4 Development and Infrastructure · fetched 2026-11-16 -->

# Development and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [setup.cfg](setup.cfg)

</details>



This page provides an overview of the development, testing, continuous integration, code quality enforcement, packaging, and release infrastructure for the `dncil` library. For in-depth technical breakdowns of individual tooling components, refer to the child sections below.

```mermaid
graph TD
    A["DevelopmentAndInfrastructure"] --> B["Testing (#4.1)"]
    A --> C["CIPipelinesAndCodeStyle (#4.2)"]
    A --> D["PackagingAndRelease (#4.3)"]
    C --> E["StyleConfig [setup.cfg:1-3]"]
```
Sources: `setup.cfg:1-3`

---

## 4.1 Testing

The testing infrastructure validates CIL instruction decoding, method body parsing, exception handler extraction, and token resolution against known-good .NET binary fixtures. 

For details, see [Testing](#4.1).

Sources: `setup.cfg:1-3`

---

## 4.2 CI Pipelines and Code Style

Continuous integration ensures that code contributions adhere to strict formatting, typing, and correctness standards across multiple Python versions. Code style enforcement leverages linters and type checkers, with formatting parameters such as maximum line length explicitly defined in `[pycodestyle]` blocks [setup.cfg:1-3].

For details, see [CI Pipelines and Code Style](#4.2).

Sources: `setup.cfg:1-3`

---

## 4.3 Packaging and Release

Packaging and distribution tooling handles build artifact generation, version extraction from source metadata, and secure publishing to PyPI via `twine`.

For details, see [Packaging and Release](#4.3).

Sources: `setup.cfg:1-3`

---

