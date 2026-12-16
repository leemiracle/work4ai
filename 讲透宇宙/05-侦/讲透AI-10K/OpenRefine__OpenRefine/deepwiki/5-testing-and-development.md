<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRefine/OpenRefine · page 5 Testing and Development · fetched 2026-11-19 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql_java.yml](.github/workflows/codeql_java.yml)
- [.github/workflows/codeql_javascript.yml](.github/workflows/codeql_javascript.yml)
- [.github/workflows/label_transfer.yml](.github/workflows/label_transfer.yml)
- [.github/workflows/label_transfer/requirements.txt](.github/workflows/label_transfer/requirements.txt)
- [.github/workflows/label_transfer/script.py](.github/workflows/label_transfer/script.py)
- [.github/workflows/pull_request_e2e.yml](.github/workflows/pull_request_e2e.yml)
- [.github/workflows/pull_request_server.yml](.github/workflows/pull_request_server.yml)
- [.github/workflows/snapshot_release.yml](.github/workflows/snapshot_release.yml)
- [.github/workflows/unassign_issues.yml](.github/workflows/unassign_issues.yml)
- [main/tests/cypress/cypress/e2e/project/grid/column/edit-column/add_columns_based_on_this_column.cy.js](main/tests/cypress/cypress/e2e/project/grid/column/edit-column/add_columns_based_on_this_column.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/column/facet/facets.cy.js](main/tests/cypress/cypress/e2e/project/grid/column/facet/facets.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/misc/expressions.cy.js](main/tests/cypress/cypress/e2e/project/grid/misc/expressions.cy.js)
- [main/tests/cypress/cypress/support/commands.js](main/tests/cypress/cypress/support/commands.js)
- [main/tests/cypress/package.json](main/tests/cypress/package.json)
- [main/tests/cypress/yarn.lock](main/tests/cypress/yarn.lock)
- [main/webapp/modules/core/scripts/dialogs/expression-preview-dialog.js](main/webapp/modules/core/scripts/dialogs/expression-preview-dialog.js)
- [main/webapp/modules/core/scripts/util/dialog.js](main/webapp/modules/core/scripts/util/dialog.js)

</details>



This page provides a high-level overview of OpenRefine's testing infrastructure, continuous integration workflows, package management, and development processes. OpenRefine employs a comprehensive multi-layered validation strategy encompassing backend server unit tests, frontend end-to-end (E2E) suites, static analysis, and automated CI/CD pipelines.

For detailed technical documentation on specific sub-topics, refer to the respective child pages:
- End-to-End testing: [End-to-End Testing with Cypress](#5.1)
- CI/CD automation and packaging: [Build and CI/CD Pipeline](#5.2)
- Frontend package management and linting: [Frontend Dependencies and Package Management](#5.3)
- Java unit testing and benchmarking: [Java Unit Tests and Benchmarks](#5.4)

## Testing and Development Architecture Overview

The development and testing lifecycle integrates Java backend compilation, Node.js/Yarn frontend tooling, containerized database services, and automated GitHub Actions workflows [.github/workflows/pull_request_e2e.yml:1-220] [.github/workflows/pull_request_server.yml:1-208].

```mermaid
graph TD
    subgraph "Development & Build"
        Maven["Apache Maven Build"]
        Yarn["Yarn Package Manager"]
        RefineScript["./refine Shell Script"]
    end
    
    subgraph "Testing Layers"
        JavaTests["Java Server Unit/Integration Tests"]
        CypressTests["Cypress E2E UI Tests"]
        Linting["ESLint, Prettier & Java Linter"]
    end
    
    subgraph "CI/CD & Quality Gates"
        GHActions["GitHub Actions Workflows"]
        CodeQL["CodeQL Static Analysis"]
        Coveralls["Coveralls Coverage Reporting"]
    end
    
    Maven --> JavaTests
    Yarn --> CypressTests
    RefineScript --> CypressTests
    
    JavaTests --> GHActions
    CypressTests --> GHActions
    Linting --> GHActions
    
    GHActions --> CodeQL
    GHActions --> Coveralls
```

Sources:
- [.github/workflows/pull_request_e2e.yml:1-220]()
- [.github/workflows/pull_request_server.yml:1-207]()
- [.github/workflows/codeql_java.yml:1-46]()
- [.github/workflows/codeql_javascript.yml:1-46]()

---

## 5.1 End-to-End Testing with Cypress

OpenRefine utilizes [Cypress](https://www.cypress.io/) to execute automated end-to-end tests across its web user interface. Tests are structured around functional areas such as project creation, data grids, column operations, facets, and reconciliation. The test suite uses custom Cypress commands defined in `main/tests/cypress/cypress/support/commands.js` to streamline user interactions, cell assertions, and data grid validations [main/tests/cypress/cypress/support/commands.js:14-184].

For detailed information on custom commands, API helpers, test fixtures, test matrix generation, and spec organization, see [End-to-End Testing with Cypress](#5.1).

Sources:
- [main/tests/cypress/package.json:1-31]()
- [main/tests/cypress/cypress/support/commands.js:14-184]()
- [.github/workflows/pull_request_e2e.yml:1-162]()

---

## 5.2 Build and CI/CD Pipeline

OpenRefine relies on GitHub Actions workflows to automate builds, execution of test matrices, security analysis, and artifact packaging [.github/workflows/pull_request_e2e.yml:1-220] [.github/workflows/pull_request_server.yml:1-208]. Workflows handle Linux and Windows server test suites, parallelized Cypress test shards, CodeQL static analysis for Java and JavaScript, and snapshot releases [.github/workflows/snapshot_release.yml:1-219] [.github/workflows/codeql_java.yml:1-47] [.github/workflows/codeql_javascript.yml:1-47].

For detailed documentation on GitHub Actions workflows, test parallelization matrices, code quality gates, and platform-specific packaging, see [Build and CI/CD Pipeline](#5.2).

Sources:
- [.github/workflows/snapshot_release.yml:1-219]()
- [.github/workflows/pull_request_e2e.yml:1-220]()
- [.github/workflows/pull_request_server.yml:1-207]()

---

## 5.3 Frontend Dependencies and Package Management

Frontend dependencies for the Cypress test framework and web application assets are managed via `yarn` and `npm` [main/tests/cypress/package.json:1-31]. Strict versioning is enforced through `yarn.lock` [main/tests/cypress/yarn.lock:1-189]. Code style, formatting, and linting are maintained using `eslint`, `eslint-config-google`, `eslint-config-prettier`, and `prettier` [main/tests/cypress/package.json:13-30].

For detailed information on dependency management configurations, linting rules, and formatting setup, see [Frontend Dependencies and Package Management](#5.3).

Sources:
- [main/tests/cypress/package.json:1-31]()
- [main/tests/cypress/yarn.lock:1-189]()

---

## 5.4 Java Unit Tests and Benchmarks

Server-side business logic, importers, commands, and data extensions are tested in Java using TestNG/JUnit test suites located under `main/tests/server/` and module-specific directories [root/pom.xml, main/tests/server/]. These suites execute against embedded services and containerized databases (such as PostgreSQL and MySQL) configured within GitHub Actions CI pipelines [.github/workflows/pull_request_server.yml:47-72]. Additionally, performance-critical components are evaluated using the JMH benchmark module.

For detailed documentation on server test suites, test utilities, logging configurations, database setup, and JMH benchmarks, see [Java Unit Tests and Benchmarks](#5.4).

Sources:
- [.github/workflows/pull_request_server.yml:40-103]()
- [main/tests/server/]().

---

