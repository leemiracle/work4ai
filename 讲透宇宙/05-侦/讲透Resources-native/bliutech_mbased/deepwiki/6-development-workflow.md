<!-- source: DeepWiki mcp.deepwiki.com · repo bliutech/mbased · page 6 Development Workflow · fetched 2026-11-16 -->

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [tests/test_lex.py](tests/test_lex.py)

</details>



## Purpose and Scope
This page provides an overview of the development workflow for MBASED, covering testing strategies, continuous integration (CI) and code health enforcement, and sample binaries used to test deobfuscation within Binary Ninja. 

As a parent page, this section offers a high-level summary. For comprehensive details, refer to the following child pages:
- [Test Suite](#6.1) — Detailed coverage of `unittest`-based tests in `tests/` [tests/test_lex.py:1-37]() covering lexer, parser, coding, and metrics.
- [CI and Code Health](#6.2) — GitHub Actions workflow configuration in `.github/workflows/ci.yml` [.github/workflows/ci.yml:1-27](), code formatting checks via `ruff`, and pull request guidelines.
- [Example Binaries](#6.3) — Overview of sample C programs (`examples/fib.c` and `examples/fact.c`) used for evaluating deobfuscation performance inside Binary Ninja.

```
+-------------------------------------------------------+
|               Development Workflow                    |
+-------------------------------------------------------+
  |                   |                   |
  v                   v                   v
+---------------+   +---------------+   +---------------+
|  Test Suite   |   |CI & Code Health|  |Example Binaries|
|  (tests/*)    |   |(.github/ci.yml)|  | (examples/*)  |
+---------------+   +---------------+   +---------------+
```

Sources: [.github/workflows/ci.yml:1-27](), [tests/test_lex.py:1-37]()

---

## 6.1 Test Suite
The MBASED test suite relies on Python's built-in `unittest` framework to validate core engine components, including lexing, parsing, coding utilities, and metric evaluations [tests/test_lex.py:1-37](). Tests are located in the `tests/` directory and ensure that boolean transformations, tokenization, and AST traversals remain stable across code changes.

For detailed instructions on running tests, assertions, and adding new test cases, see the child page [Test Suite](#6.1).

Sources: [tests/test_lex.py:1-37]()

---

## 6.2 CI and Code Health
Code quality and formatting are automatically enforced via GitHub Actions [.github/workflows/ci.yml:1-27](). The CI pipeline runs on push and pull request events for Python 3.13, installing dependencies and checking code formatting using `ruff` [.github/workflows/ci.yml:1-27](). Additionally, contributions follow the standard pull request template [.github/PULL_REQUEST_TEMPLATE.md:1-19]() to ensure clear summaries and test plans.

```
+-------------------------------------------------------------+
|                  GitHub Actions Workflow                    |
|                (.github/workflows/ci.yml)                   |
+-------------------------------------------------------------+
                              |
                              v
                   +---------------------+
                   |   lint (job)        |
                   |   - setup python    |
                   |   - install ruff    |
                   |   - ruff format     |
                   +---------------------+
```

For more information on linting rules and contribution guidelines, see [CI and Code Health](#6.2).

Sources: [.github/workflows/ci.yml:1-27](), [.github/PULL_REQUEST_TEMPLATE.md:1-19]()

---

## 6.3 Example Binaries
To validate real-world deobfuscation performance, MBASED includes sample C programs (`examples/fib.c` and `examples/fact.c`) compiled with mixed boolean-arithmetic obfuscations. These binaries serve as manual testing targets inside Binary Ninja, allowing the plugin background task to parse Medium-Level Intermediate Language (MLIL) instructions and apply simplification passes.

For information on compiling and testing against these binaries, see [Example Binaries](#6.3).

Sources: [tests/test_lex.py:1-37]()

---

