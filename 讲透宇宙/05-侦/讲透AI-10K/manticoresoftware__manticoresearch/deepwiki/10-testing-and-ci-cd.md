<!-- source: DeepWiki mcp.deepwiki.com · repo manticoresoftware/manticoresearch · page 10 Testing and CI/CD · fetched 2026-11-19 -->

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_template.yml](.github/workflows/build_template.yml)
- [.github/workflows/check_docs.yml](.github/workflows/check_docs.yml)
- [.github/workflows/clt_nightly.yml](.github/workflows/clt_nightly.yml)
- [.github/workflows/clt_tests.yml](.github/workflows/clt_tests.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/deploy_docs.yml](.github/workflows/deploy_docs.yml)
- [.github/workflows/mcl_embeddings_core.yml](.github/workflows/mcl_embeddings_core.yml)
- [.github/workflows/mcl_pack_publish.yml](.github/workflows/mcl_pack_publish.yml)
- [.github/workflows/mcl_package_build.yml](.github/workflows/mcl_package_build.yml)
- [.github/workflows/mcl_runtime_build.yml](.github/workflows/mcl_runtime_build.yml)
- [.github/workflows/nightly_dumps.yml](.github/workflows/nightly_dumps.yml)
- [.github/workflows/nightly_fuzzer.yml](.github/workflows/nightly_fuzzer.yml)
- [.github/workflows/nightly_integration.yml](.github/workflows/nightly_integration.yml)
- [.github/workflows/nightly_memleaks.yml](.github/workflows/nightly_memleaks.yml)
- [.github/workflows/pack_publish.yml](.github/workflows/pack_publish.yml)
- [.github/workflows/pack_publish_galera.yml](.github/workflows/pack_publish_galera.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/test_template.yml](.github/workflows/test_template.yml)
- [.github/workflows/win_test_template.yml](.github/workflows/win_test_template.yml)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [actions/update-deps/action.yml](actions/update-deps/action.yml)
- [dist/gitlab-release.yml](dist/gitlab-release.yml)
- [misc/ctest/gltest.cmake](misc/ctest/gltest.cmake)
- [misc/ctest/justbuild.cmake](misc/ctest/justbuild.cmake)
- [misc/ctest/ubertests/Dockerfile](misc/ctest/ubertests/Dockerfile)
- [misc/ctest/ubertests/aot.sh](misc/ctest/ubertests/aot.sh)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/clean.cmd](test/clean.cmd)
- [test/clean.sh](test/clean.sh)
- [test/helpers.inc](test/helpers.inc)
- [test/settings.inc](test/settings.inc)
- [test/test_028/test.inc](test/test_028/test.inc)
- [test/ubertest.php](test/ubertest.php)
- [test/ubertest.php.in](test/ubertest.php.in)

</details>



This page provides a high-level overview of the testing infrastructure and continuous integration/deployment (CI/CD) pipelines used in Manticore Search. The system ensures code quality and reliability across multiple platforms (Linux, Windows, macOS) and architectures (x86_64, ARM64).

## Testing Architecture Overview

The Manticore Search testing system is orchestrated primarily through PHP-based frameworks and CTest, integrated into GitLab CI and GitHub Actions.

Title: Test Orchestration and Execution Flow
```mermaid
graph TB
    subgraph "Test Orchestration"
        UT["ubertest.php"]
        CT["CTest (CMake)"]
        GTests["gmanticoretest (GTest)"]
        CLT["CLT (Command Line Tester)"]
    end
    
    subgraph "Code Entities"
        SD["searchd"]
        IDX["indexer"]
        ITL["indextool"]
        MCL["manticore-columnar-lib"]
    end
    
    subgraph "Infrastructure"
        MySQL["MySQL/MariaDB (Source Data)"]
        Docker["ubertests_public (Container)"]
        VCPKG["vcpkg (Dependencies)"]
    end

    CT --> UT
    CT --> GTests
    UT --> SD
    UT --> IDX
    UT --> MySQL
    CLT --> SD
    CLT --> ITL
    GTests --> SD
```

The core of the functional testing is `ubertest.php`, which manages the lifecycle of the search daemon and indexer while comparing outputs against reference models.

Sources: [test/ubertest.php:1-66](), [test/CMakeLists.txt:76-111](), [.gitlab-ci.yml:93-124]()

## Test Framework Architecture

The primary functional testing framework relies on `ubertest.php`. It handles environment detection, configuration generation, and result validation.

*   **Orchestration**: `ubertest.php` acts as the main entry point, parsing arguments to run in "gen" (generate reference) or "test" (validate) modes [test/ubertest.php:95-98]().
*   **Configuration**: It uses `settings.inc` to define network ports, database credentials, and binary paths [test/settings.inc:31-69]().
*   **Utilities**: `helpers.inc` provides wrappers for MySQL interactions (`mysqli_wr`), result table formatting (`WriteSphinxqlTable`), and searchd process management [test/helpers.inc:41-46](), [test/helpers.inc:73-108]().
*   **Feature Detection**: The framework "guesses" available engine features (RE2, ICU, Columnar, etc.) by checking indexer/searchd banners [test/settings.inc:137-159]().

For details, see [Test Framework Architecture](#10.1).

Sources: [test/ubertest.php](), [test/settings.inc](), [test/helpers.inc]()

## Writing and Running Tests

Tests are typically organized into numbered directories (e.g., `test_001/`).

*   **Test Definition**: Most tests use a `test.xml` file to define the index schema, source data, and expected SphinxQL queries [test/CMakeLists.txt:131-162]().
*   **Custom Logic**: Tests can include a `test.inc` PHP script for complex scenarios that require manual data manipulation or multi-step interactions [test/test_028/test.inc:1-5]().
*   **RT Mode**: The framework can automatically convert plain index tests into Real-Time (RT) index tests using the `--rt` flag [test/ubertest.php:109]().
*   **CLT Tests**: Command Line Tests (using `.rec` files) validate the behavior of interactive sessions and utility outputs across various categories like `buddy`, `sharding`, and `vector-knn` [.github/workflows/clt_tests.yml:67-94]().

For details, see [Writing and Running Tests](#10.2).

Sources: [test/ubertest.php:109-112](), [test/CMakeLists.txt:104-111](), [.github/workflows/clt_tests.yml:101-106]()

## CI/CD Pipeline

The Manticore CI/CD pipeline is hosted on GitLab for internal development and mirrored to GitHub for public visibility and Actions-based testing.

Title: CI/CD Pipeline Stages and Code Integration
```mermaid
graph LR
    Mirror["Mirroring (job_mirror)"] --> Build["Routines (.build)"]
    Build --> Test["Ubertests (.tests)"]
    Test --> CLT["CLT Tests (clt_tests.yml)"]
    CLT --> Publish["Publish (pack_publish.yml)"]
    Publish --> Release["Release (gitlab-release.yml)"]
```

*   **Build Environment**: Uses custom Docker images like `manticoresearch/external_toolchain` which include `vcpkg` and specific toolchains [.gitlab-ci.yml:52-62]().
*   **Testing Stages**: Parallel execution is managed via CTest and resource groups (`CTEST_RESOURCE_GROUP`) to prevent port conflicts between concurrent `searchd` instances [test/settings.inc:4-14]().
*   **Platform Coverage**: Includes specific jobs for Windows (MSVC), ARM64, and various Linux distributions (Jammy, RHEL, Debian) [.gitlab-ci.yml:164-182](), [.gitlab-ci.yml:220-231]().

For details, see [CI/CD Pipeline](#10.3).

Sources: [.gitlab-ci.yml:16-21](), [.github/workflows/test.yml:1-34](), [test/settings.inc:1-28]()

## Release Process

The release process is automated via `dist/gitlab-release.yml` and GitHub workflows. It handles the creation of production-ready packages.

*   **Package Building**: Uses `cmake -DPACK=1` and `cpack` targets to generate `.deb`, `.rpm`, `.tar.gz`, and Windows `.exe` installers [dist/gitlab-release.yml:33-36](), [dist/gitlab-release.yml:42-46]().
*   **Repository Upload**: Automated scripts (`upload_repo_deb`, `upload_repo_rpm`) push artifacts to the official Manticore repositories [dist/gitlab-release.yml:85-94]().
*   **Versioning**: The `semver-tagger-action` manages version increments based on conventional commits [.github/workflows/pack_publish.yml:150-155]().

For details, see [Release Process](#10.4).

Sources: [dist/gitlab-release.yml:1-49](), [.github/workflows/pack_publish.yml:95-140]()

---

