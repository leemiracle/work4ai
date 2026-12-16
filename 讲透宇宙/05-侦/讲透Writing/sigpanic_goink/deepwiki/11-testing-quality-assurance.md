<!-- source: DeepWiki mcp.deepwiki.com · repo sigpanic/goink · page 11 Testing & Quality Assurance · fetched 2026-11-12 -->

# Testing & Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .githooks/commit-msg
- .githooks/pre-commit
- .github/workflows/checks.yml
- .github/workflows/e2e-ci.yml
- .github/workflows/test.yml
- .gitleaks.toml
- Makefile
- app/timeline_view_test.go
- docs/feat/v1.2.0/v1.2.0-code-review.md
- frontend/src/components/search/SearchPanel.test.tsx
- internal/character/store_test.go
- internal/e2e/app_lifecycle_test.go
- internal/e2e/chinese_content_test.go
- internal/e2e/e2e_test.go
- internal/e2e/edge_cases_test.go
- internal/e2e/git_operations_test.go
- internal/e2e/git_resolve_test.go
- internal/e2e/helpers_test.go
- internal/e2e/onnx_concurrent_test.go
- internal/e2e/onnx_embed_test.go
- internal/e2e/refresh_queue_test.go
- internal/e2e/vector_store_test.go
- internal/location/store_test.go
- internal/mcp_tools/search_replace_test.go
- internal/reader/store_test.go
- internal/storyarc/store_test.go
- internal/timeline/store_test.go

</details>



Goink employs a multi-layered testing strategy to ensure the reliability of its AI-driven writing environment. This spans from low-level Go unit tests for data persistence to complex end-to-end (E2E) tests involving the ONNX Runtime and Git subsystems.

## 1. Backend Testing Strategy

The Go backend follows a standard testing pattern using the `testing` package, supplemented by GORM's in-memory SQLite driver for store-level validation.

### 1.1 Unit & Integration Tests
Backend tests are categorized into two main types:
*   **Store Tests**: Validate CRUD operations, pagination, and complex SQL filtering (e.g., `internal/timeline/store_test.go`). These use `sqlite.Open(":memory:")` to ensure a clean state for every test case [internal/timeline/store_test.go:17-20]().
*   **Logic Tests**: Validate internal algorithms like search-replace logic or tool schema generation [internal/mcp_tools/search_replace_test.go]().

### 1.2 End-to-End (E2E) Tests
Located in `internal/e2e`, these tests verify the integration of bundled binary dependencies (Git, ONNX Runtime) and the RAG pipeline.

**Key Requirements for E2E:**
*   `GOINK_TESTING=1` environment variable must be set to bypass system-wide path resolution [internal/e2e/e2e_test.go:25-29]().
*   `CGO_ENABLED=1` is required for `sqlite-vec` and ONNX bindings [internal/e2e/e2e_test.go:1]().

**Data Flow in E2E Setup:**
The `TestMain` function orchestrates a shared environment for all E2E tests:
1.  **Dependency Resolution**: Calls `platform.ResolveGit()` and `platform.ResolveOnnxLib()` to ensure bundled binaries are used [internal/e2e/e2e_test.go:32-60]().
2.  **Model Loading**: Verifies `model.onnx` and `vocab.txt` exist in the expected directory [internal/e2e/e2e_test.go:71-83]().
3.  **Service Initialization**: Initializes the global `rag.Embedder` and `rag.VectorStore` using a shared SQLite database [internal/e2e/e2e_test.go:92-114]().

**E2E Entity Interaction Map:**
```mermaid
graph TD
    subgraph "E2E Test Environment"
        "TestMain" --> "platform.ResolveGit()"
        "TestMain" --> "platform.ResolveOnnxLib()"
        "TestMain" --> "rag.InitEmbedder()"
        "TestMain" --> "storage.Open(e2e-shared.db)"
    end

    subgraph "Validation Logic"
        "TestOnnxEdge_EmptyText" --> "rag.GetEmbedder()"
        "TestOnnxEdge_VeryLongText" --> "Truncation Logic"
        "verifyEmbedding" --> "L2 Norm Check"
    end

    "TestMain" -- "m.Run()" --> "Validation Logic"
```
*Sources: [internal/e2e/e2e_test.go:23-125](), [internal/e2e/edge_cases_test.go:18-87]()*

## 2. Frontend Testing & Mocking

Frontend quality is maintained via **Vitest** and **React Testing Library**. A critical component of the frontend test suite is the ability to mock Wails-generated Go bindings.

### 2.1 Wails Mocking Pattern
Since frontend components call Go methods via `@/lib/wailsjs/go/app/App`, tests use `vi.mock` to intercept these calls and return predictable data.

**Example: SearchPanel Test**
*   **Wails Mocking**: `SearchAll` is mocked to return specific search results or simulate network failures [frontend/src/components/search/SearchPanel.test.tsx:25-28]().
*   **Middleware Integration**: The `installQueryErrorToast` middleware is manually installed in the test `QueryClient` to verify that backend errors correctly trigger UI notifications [frontend/src/components/search/SearchPanel.test.tsx:37-45]().

### 2.2 Component Validation Lifecycle
1.  **Setup**: Clear mocks and reset Zustand stores (e.g., `useSearchStore`) [frontend/src/components/search/SearchPanel.test.tsx:61-65]().
2.  **Action**: Trigger UI events like `fireEvent.change` for search inputs [frontend/src/components/search/SearchPanel.test.tsx:85-85]().
3.  **Assertion**: Use `await screen.findByText` to wait for async state updates and DOM renders [frontend/src/components/search/SearchPanel.test.tsx:89-89]().

*Sources: [frontend/src/components/search/SearchPanel.test.tsx:1-160]()*

## 3. CI/CD & Quality Checks

Goink uses GitHub Actions to enforce code quality across all supported platforms (Windows, macOS, Linux).

### 3.1 Automated Workflows
*   **Test Workflow**: Runs `go test` across all OS matrices with CGO enabled [ .github/workflows/test.yml:10-33](). On Windows, it dynamically downloads `sqlite-amalgamation` to provide necessary headers for CGO [ .github/workflows/test.yml:24-30]().
*   **Checks Workflow**: Performs linting (`golangci-lint`, `eslint`), formatting (`gofmt`, `prettier`), and secret scanning (`gitleaks`) [ .github/workflows/checks.yml:1-93]().
*   **MCP Validation**: A specialized script `check_mcp_args` ensures that all Model Context Protocol tools use the correct naming conventions for entity identifiers [ .github/workflows/checks.yml:91-93]().

### 3.2 Git Hooks
Local development is guarded by pre-commit and commit-msg hooks:
*   **`pre-commit`**: Detects staged files and runs the relevant toolchain (Go build/test/lint for `.go` files; npm build/lint/test for `frontend/` files) [ .githooks/pre-commit:1-62]().
*   **`commit-msg`**: Enforces **Conventional Commits** (e.g., `feat:`, `fix:`) and requires a blank line between the subject and the body [ .githooks/commit-msg:1-94]().

## 4. Benchmarking & RAG Quality

The system includes specific checks for the embedding model's performance and RAG accuracy.

| Test Category | Entity/Function | Purpose |
| :--- | :--- | :--- |
| **ONNX Edge Cases** | `TestOnnxEdge_EmptyText` | Ensures empty inputs yield valid L2-normalized vectors [internal/e2e/edge_cases_test.go:38-64]() |
| **Context Length** | `TestOnnxEdge_VeryLongText` | Validates BERT truncation for text exceeding 512 tokens [internal/e2e/edge_cases_test.go:68-87]() |
| **Multilingual** | `TestOnnxEdge_MixedLanguage` | Verifies CJK and English mixed embedding stability [internal/e2e/edge_cases_test.go:111-125]() |
| **Concurrency** | `onnx_concurrent_test.go` | Tests thread-safety of the singleton ONNX session |

**RAG Data Flow & Quality Verification:**
```mermaid
graph LR
    "Input Text" -- "rag.Embed()" --> "ONNX Session"
    "ONNX Session" -- "float32[512]" --> "L2 Normalization"
    "L2 Normalization" -- "Vector" --> "verifyEmbedding()"
    "verifyEmbedding()" -- "Pass/Fail" --> "Test Result"
    
    subgraph "Quality Constraints"
        "dim == 512"
        "norm ≈ 1.0"
    end
    "verifyEmbedding()" -.-> "Quality Constraints"
```
*Sources: [internal/e2e/edge_cases_test.go:18-33](), [internal/e2e/e2e_test.go:92-94]()*

## 5. Code Review Process

For major releases (e.g., v1.2.0), the team utilizes a tiered AI-assisted code review process:
1.  **Parallel Domain Review**: Multiple sub-agents review specific areas (AI Core, Business Tools, Frontend CI) [docs/feat/v1.2.0/v1.2.0-code-review.md:7-7]().
2.  **Consistency Audit**: Manual/AI verification of field renames across the MCP tool layer and database entities to prevent `Unmarshal` failures [docs/feat/v1.2.0/v1.2.0-code-review.md:53-64]().
3.  **Severity Tracking**: Issues are categorized into "Critical" (e.g., SlashMenu index mismatch), "Warning" (e.g., network retry logic), and "Hint" [docs/feat/v1.2.0/v1.2.0-code-review.md:13-32]().

*Sources: [docs/feat/v1.2.0/v1.2.0-code-review.md:1-136]()*

---

