<!-- source: DeepWiki mcp.deepwiki.com · repo sashabaranov/go-openai · page 7 Testing and Development · fetched 2026-11-19 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/close-inactive-issues.yml](.github/workflows/close-inactive-issues.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.golangci.yml](.golangci.yml)
- [chat_test.go](chat_test.go)
- [client_test.go](client_test.go)
- [completion_test.go](completion_test.go)
- [reasoning_validator.go](reasoning_validator.go)

</details>



This document covers the testing infrastructure, development practices, and continuous integration/continuous deployment (CI/CD) pipeline for the go-openai library. It provides guidance for contributors on writing tests, using test utilities, and understanding the automated quality checks that run on every pull request.

For detailed information about specific test patterns and utilities, see [Testing Infrastructure](#7.1). For CI/CD pipeline configuration and automated checks, see [CI/CD Pipeline](#7.2).

---

## Overview

The go-openai library employs a comprehensive testing strategy with the following key characteristics:

- **Mock HTTP Server Architecture**: All API tests run against mock servers that simulate OpenAI, Azure, and Anthropic endpoints
- **Race Condition Detection**: Tests run with Go's race detector enabled (`-race` flag)
- **Code Coverage Tracking**: Coverage reports are automatically generated and uploaded to Codecov
- **Strict Linting**: Over 40 linters configured via golangci-lint ensure code quality
- **Multi-Provider Testing**: Tests validate behavior across different API providers (OpenAI, Azure, Anthropic)

Sources: [.github/workflows/pr.yml:1-30](), [client_test.go:1-589](), [chat_test.go:1-1149]()

---

## Test File Organization

Tests are organized in parallel with the main implementation files, following Go's standard `_test.go` naming convention:

| Test File | Purpose | Key Test Areas |
|-----------|---------|----------------|
| `client_test.go` | Core client functionality | Request building, error handling, HTTP transport, provider configuration |
| `chat_test.go` | Chat completion API | Model validation, streaming, function calling, multipart content |
| `completion_test.go` | Legacy completion API | Model compatibility, prompt types, error cases |
| `stream_test.go` | Streaming infrastructure | SSE parsing, error handling, stream lifecycle |
| `reasoning_validator.go` | Reasoning model validation | O1/O3/O4/GPT-5 constraint enforcement |

Sources: [client_test.go:1-15](), [chat_test.go:1-18](), [completion_test.go:1-17]()

---

## Mock Server Infrastructure

### Test Server Architecture

```mermaid
graph TB
    subgraph "Test Setup Functions"
        setupOpenAI["setupOpenAITestServer()<br/>Returns: client, server, teardown"]
        setupAzure["setupAzureTestServer()<br/>Returns: client, server, teardown"]
    end
    
    subgraph "Mock HTTP Server"
        server["test.Server<br/>HTTP handler registry"]
        registerHandler["RegisterHandler(path, handler)<br/>Maps endpoints to handlers"]
    end
    
    subgraph "Mock Handlers"
        chatHandler["handleChatCompletionEndpoint<br/>/v1/chat/completions"]
        completionHandler["handleCompletionEndpoint<br/>/v1/completions"]
        deepseekHandler["handleDeepseekR1ChatCompletionEndpoint<br/>Special reasoning content"]
    end
    
    subgraph "Test Execution"
        testCase["Test Function"]
        apiCall["client.CreateChatCompletion()"]
        validation["checks.NoError()<br/>checks.ErrorIs()<br/>Response validation"]
    end
    
    setupOpenAI --> server
    setupAzure --> server
    server --> registerHandler
    
    registerHandler --> chatHandler
    registerHandler --> completionHandler
    registerHandler --> deepseekHandler
    
    testCase --> apiCall
    apiCall --> server
    server --> chatHandler
    chatHandler --> validation
    
    style server fill:#f9f9f9
    style testCase fill:#f9f9f9
```

**Mock Server Pattern**: Tests use the `setupOpenAITestServer()` and `setupAzureTestServer()` functions which return a configured client, a mock HTTP server, and a teardown function. The mock server allows registration of custom handlers for specific endpoints.

Sources: [chat_test.go:482-497](), [chat_test.go:879-960]()

### Handler Implementation Pattern

The mock handlers follow a consistent pattern:

1. **Request Validation**: Parse and validate the incoming request
2. **Response Construction**: Build appropriate response objects based on request parameters
3. **Header Injection**: Add custom headers for testing (e.g., rate limits, custom headers)
4. **JSON Serialization**: Marshal and return the response

Sources: [chat_test.go:879-1022](), [completion_test.go:131-204]()

---

## Test Coverage Areas

### Client Configuration and Initialization

```mermaid
graph LR
    subgraph "Client Initialization Tests"
        testClient["TestClient<br/>Validates token and org storage"]
        testHeaders["TestSetCommonHeadersAnthropic<br/>Validates provider-specific headers"]
        testAzureURL["TestClient_baseURLWithAzureDeployment<br/>Validates Azure URL construction"]
        testAPIVersion["TestClient_suffixWithAPIVersion<br/>Validates API version injection"]
    end
    
    subgraph "Request Builder Tests"
        testReqBuilder["TestClientReturnsRequestBuilderErrors<br/>Validates error propagation"]
        failingBuilder["failingRequestBuilder<br/>Mock that always fails"]
    end
    
    subgraph "Response Handling Tests"
        testDecode["TestDecodeResponse<br/>Various response types"]
        testError["TestHandleErrorResp<br/>HTTP error parsing"]
    end
    
    testClient --> testHeaders
    testHeaders --> testAzureURL
    testAzureURL --> testAPIVersion
    
    testReqBuilder --> failingBuilder
    
    testDecode --> testError
    
    style testReqBuilder fill:#f9f9f9
    style testDecode fill:#f9f9f9
```

**Coverage**: Tests validate that client configuration correctly sets authentication tokens, organization IDs, base URLs, API versions, and provider-specific headers. The `failingRequestBuilder` mock is used to test error propagation across all API methods.

Sources: [client_test.go:25-40](), [client_test.go:42-55](), [client_test.go:266-471]()

### Model Validation Tests

The library enforces strict model compatibility rules that are validated through extensive test coverage:

| Test Function | Model Series | Validation | Expected Error |
|--------------|--------------|------------|----------------|
| `TestChatCompletionsWrongModel` | `ada` | Chat API model check | `ErrChatCompletionInvalidModel` |
| `TestO1ModelsChatCompletionsDeprecatedFields` | O1 series | `MaxTokens` deprecation | `ErrReasoningModelMaxTokensDeprecated` |
| `TestO1ModelsChatCompletionsBetaLimitations` | O1 series | Beta constraints | `ErrReasoningModelLimitations*` |
| `TestO3ModelsChatCompletionsBetaLimitations` | O3 series | Beta constraints | `ErrReasoningModelLimitations*` |
| `TestGPT5ModelsChatCompletionsBetaLimitations` | GPT-5 series | Beta constraints | `ErrReasoningModelLimitations*` |
| `TestCompletionsWrongModel` | GPT-3.5-turbo | Completion API model check | `ErrCompletionUnsupportedModel` |

**Reasoning Model Constraints**: Tests validate that reasoning models (O1, O3, O4, GPT-5) enforce fixed parameters:
- `Temperature = 1` (not configurable)
- `TopP = 1` (not configurable)
- `N = 1` (single completion only)
- `PresencePenalty = 0` (not configurable)
- `FrequencyPenalty = 0` (not configurable)
- `LogProbs = false` (unsupported)
- `MaxCompletionTokens` instead of deprecated `MaxTokens`

Sources: [chat_test.go:34-53](), [chat_test.go:55-92](), [chat_test.go:94-212](), [chat_test.go:214-332](), [chat_test.go:334-452](), [completion_test.go:19-34]()

### Request/Response Serialization

```mermaid
graph TB
    subgraph "Serialization Tests"
        testOmitEmpty["TestChatRequestOmitEmpty<br/>Validates JSON omitempty behavior"]
        testMultipart["TestMultipartChatMessageSerialization<br/>Vision API content serialization"]
        testFinishReason["TestFinishReason<br/>Null vs quoted string handling"]
        testJSONSchema["TestChatCompletionResponseFormatJSONSchema_UnmarshalJSON<br/>Structured output parsing"]
    end
    
    subgraph "Edge Cases"
        emptyFields["Empty fields<br/>Should produce minimal JSON"]
        multiContent["MultiContent + Content<br/>Should error with ErrContentFieldsMisused"]
        nullFinish["FinishReason null<br/>Should serialize without quotes"]
        invalidJSON["Invalid JSON input<br/>Should return parse errors"]
    end
    
    testOmitEmpty --> emptyFields
    testMultipart --> multiContent
    testFinishReason --> nullFinish
    testJSONSchema --> invalidJSON
    
    style testOmitEmpty fill:#f9f9f9
    style testMultipart fill:#f9f9f9
```

**Key Test Cases**:
- **Empty Field Handling**: Validates that requests with only required fields produce minimal JSON [chat_test.go:454-466]()
- **Multipart Content**: Tests vision API message serialization with text and image parts [chat_test.go:807-877]()
- **Null Values**: Ensures `FinishReason` null values serialize correctly without quotes [chat_test.go:1039-1068]()
- **Structured Outputs**: Validates JSON schema unmarshaling for structured outputs [chat_test.go:1070-1148]()

Sources: [chat_test.go:454-466](), [chat_test.go:807-877](), [chat_test.go:1039-1068]()

### Function Calling and Tools

Tests validate the complete function calling workflow including both deprecated and current approaches:

**Test Coverage**:
- Raw JSON bytes as parameters (`json.RawMessage`)
- Go structs as parameters (automatic schema generation)
- `jsonschema.Definition` objects
- Deprecated `FunctionDefine` compatibility
- Structured outputs with `Strict: true`

Sources: [chat_test.go:609-757]()

### Streaming Tests

The streaming infrastructure includes tests for:
- SSE (Server-Sent Events) parsing
- Empty message handling (300-message limit)
- Stream completion markers (`[DONE]`)
- Error responses within streams
- Context cancellation

Sources: [chat_test.go:468-479](), [completion_test.go:72-82]()

---

## Test Utilities and Helpers

### Check Functions

The library uses standardized assertion helpers from `internal/test/checks`:

```go
// Error validation
checks.NoError(t, err, "CreateChatCompletion error")
checks.HasError(t, err)
checks.ErrorIs(t, err, openai.ErrChatCompletionInvalidModel, msg)
```

These helpers provide consistent error checking across all tests.

Sources: [client_test.go:13-15](), [chat_test.go:16-17]()

### Mock Request Builder

The `failingRequestBuilder` is a test utility that always returns an error, used to validate error propagation:

```mermaid
graph LR
    testCase["Test Case<br/>Any API method"]
    client["Client<br/>client.requestBuilder = &failingRequestBuilder{}"]
    apiCall["API Method Call<br/>CreateChatCompletion, etc."]
    validation["Validation<br/>errors.Is(err, errTestRequestBuilderFailed)"]
    
    testCase --> client
    client --> apiCall
    apiCall --> validation
    
    style client fill:#f9f9f9
```

This pattern validates that all 60+ API methods properly handle and propagate request builder errors.

Sources: [client_test.go:17-23](), [client_test.go:266-471]()

### Test Data Factories

Tests use factory functions to create test responses with realistic data:

- **Token Counting**: `numTokens()` simulates token counting for usage metrics
- **Response Construction**: Mock handlers build complete response objects including IDs, timestamps, and usage statistics
- **Rate Limit Headers**: Predefined `rateLimitHeaders` map for consistent header testing

Sources: [chat_test.go:25-32](), [chat_test.go:879-960]()

---

## Running Tests Locally

### Basic Test Execution

```bash
# Run all tests
go test ./...

# Run with verbose output
go test -v ./...

# Run specific test file
go test -v ./chat_test.go

# Run specific test function
go test -v -run TestChatCompletions
```

### Race Detection

```bash
# Run with race detector (matches CI configuration)
go test -race ./...
```

The CI pipeline runs all tests with race detection enabled to catch concurrent access issues.

### Coverage Reports

```bash
# Generate coverage report (matches CI configuration)
go test -race -covermode=atomic -coverprofile=coverage.out ./...

# View coverage in browser
go tool cover -html=coverage.out
```

Sources: [.github/workflows/pr.yml:24-25]()

### Linting

```bash
# Run all configured linters
golangci-lint run

# Run with auto-fix where possible
golangci-lint run --fix
```

Sources: [.github/workflows/pr.yml:20-23]()

---

## CI/CD Pipeline Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        push["Push to any branch"]
        pr["Pull Request"]
    end
    
    subgraph "CI Job: Sanity Check"
        checkout["Checkout Code<br/>actions/checkout@v4"]
        setupGo["Setup Go 1.24<br/>actions/setup-go@v5"]
        vet["Run go vet -stdversion<br/>Static analysis"]
        lint["Run golangci-lint v2.1.5<br/>40+ linters enabled"]
        test["Run Tests<br/>go test -race -covermode=atomic"]
        coverage["Upload Coverage<br/>codecov/codecov-action@v5"]
    end
    
    push --> checkout
    pr --> checkout
    
    checkout --> setupGo
    setupGo --> vet
    vet --> lint
    lint --> test
    test --> coverage
    
    style vet fill:#f9f9f9
    style lint fill:#f9f9f9
    style test fill:#f9f9f9
```

### Pipeline Stages

| Stage | Tool | Purpose | Failure Impact |
|-------|------|---------|----------------|
| **Checkout** | `actions/checkout@v4` | Clone repository | Pipeline stops |
| **Setup Go** | `actions/setup-go@v5` | Install Go 1.24 | Pipeline stops |
| **Vet** | `go vet -stdversion` | Go static analysis | Blocks merge |
| **Lint** | `golangci-lint v2.1.5` | Code quality checks | Blocks merge |
| **Test** | `go test -race` | Run all tests with race detection | Blocks merge |
| **Coverage** | `codecov/codecov-action@v5` | Upload coverage report | Non-blocking |

Sources: [.github/workflows/pr.yml:1-30]()

### Linter Configuration

The project uses 40+ enabled linters configured in `.golangci.yml`:

**Critical Linters**:
- `errcheck`: Ensure all errors are checked
- `govet`: Go's official vet checks
- `staticcheck`: Advanced static analysis
- `gosec`: Security vulnerability scanning
- `revive`: Comprehensive style checker
- `cyclop`: Cyclomatic complexity (max 30)
- `funlen`: Function length limits (100 lines, 50 statements)
- `gocognit`: Cognitive complexity (min 20)

**Test Exemptions**: Test files (`_test.go`) are exempt from certain linters including `dupl`, `funlen`, `gosec`, and `staticcheck` to allow for test-specific patterns.

Sources: [.golangci.yml:1-169]()

---

## Contributing Test Guidelines

### Adding New Tests

When adding new functionality, include tests that cover:

1. **Happy Path**: Normal operation with valid inputs
2. **Error Cases**: Invalid models, wrong parameters, malformed requests
3. **Edge Cases**: Empty inputs, null values, boundary conditions
4. **Provider Compatibility**: Test Azure and Anthropic configurations if applicable
5. **Race Conditions**: Ensure thread-safe operation if using concurrency

### Test Naming Conventions

Follow these patterns for test function names:

```go
// API method tests
func TestChatCompletions(t *testing.T)
func TestChatCompletionsWithHeaders(t *testing.T)

// Error case tests
func TestChatCompletionsWrongModel(t *testing.T)
func TestO1ModelsChatCompletionsDeprecatedFields(t *testing.T)

// Provider-specific tests
func TestAzureChatCompletions(t *testing.T)
func TestSetCommonHeadersAnthropic(t *testing.T)
```

Sources: [chat_test.go:34-53](), [chat_test.go:482-497](), [chat_test.go:759-775](), [client_test.go:42-55]()

### Mock Handler Pattern

When adding new endpoint tests, follow the established handler pattern:

```go
func handleNewEndpoint(w http.ResponseWriter, r *http.Request) {
    // 1. Validate HTTP method
    if r.Method != "POST" {
        http.Error(w, "Method not allowed", http.StatusMethodNotAllowed)
        return
    }
    
    // 2. Parse request body
    var req openai.NewRequest
    reqBody, err := io.ReadAll(r.Body)
    if err != nil {
        http.Error(w, "could not read request", http.StatusInternalServerError)
        return
    }
    json.Unmarshal(reqBody, &req)
    
    // 3. Build response
    res := openai.NewResponse{
        ID:      strconv.Itoa(int(time.Now().Unix())),
        Object:  "test-object",
        Created: time.Now().Unix(),
    }
    
    // 4. Add headers
    w.Header().Set("custom-header", "value")
    
    // 5. Return JSON
    resBytes, _ := json.Marshal(res)
    fmt.Fprintln(w, string(resBytes))
}
```

Sources: [chat_test.go:879-960](), [completion_test.go:131-204]()

### Test Isolation

Each test should:
- Use `setupOpenAITestServer()` or `setupAzureTestServer()` for isolation
- Call the `teardown()` function with `defer` to clean up resources
- Not depend on execution order or shared state
- Use unique identifiers to avoid conflicts

Sources: [chat_test.go:482-497](), [chat_test.go:759-775]()

---

## Validation Testing Strategy

The `ReasoningValidator` is extensively tested through dedicated test suites:

```mermaid
graph TB
    subgraph "Validation Test Categories"
        deprecated["Deprecated Field Tests<br/>TestO1ModelsChatCompletionsDeprecatedFields<br/>Validates MaxTokens rejection"]
        
        betaLimits["Beta Limitation Tests<br/>TestO1ModelsChatCompletionsBetaLimitations<br/>TestO3ModelsChatCompletionsBetaLimitations<br/>TestGPT5ModelsChatCompletionsBetaLimitations"]
        
        supported["Supported Model Tests<br/>TestO1ModelChatCompletions<br/>TestO3ModelChatCompletions<br/>Validates correct usage"]
    end
    
    subgraph "Validator Implementation"
        validator["ReasoningValidator.Validate()<br/>reasoning_validator.go:40-55"]
        paramCheck["validateReasoningModelParams()<br/>reasoning_validator.go:58-82"]
    end
    
    deprecated --> validator
    betaLimits --> validator
    supported --> validator
    
    validator --> paramCheck
    
    style validator fill:#f9f9f9
    style paramCheck fill:#f9f9f9
```

**Test Coverage**:
- `MaxTokens` deprecation for O1/O3/O4/GPT-5 models [chat_test.go:55-92]()
- `LogProbs` unsupported [chat_test.go:100-108](), [chat_test.go:220-228]()
- Fixed parameters (Temperature, TopP, N, penalties) [chat_test.go:110-196]()
- Successful requests with correct parameters [chat_test.go:500-515](), [chat_test.go:517-532]()

Sources: [chat_test.go:55-92](), [chat_test.go:94-212](), [chat_test.go:214-332](), [chat_test.go:334-452](), [reasoning_validator.go:1-83]()

---

## Continuous Monitoring

### Stale Issue Management

The repository includes automated issue management:

- **Stale Detection**: Issues inactive for 30 days are marked as stale
- **Auto-Close**: Stale issues are closed after 14 additional days of inactivity
- **Exemptions**: Issues labeled `bug` or `enhancement` are exempt from auto-closure

This workflow runs daily at 1:30 AM UTC.

Sources: [.github/workflows/close-inactive-issues.yml:1-23]()

### Code Coverage Tracking

Coverage reports are automatically uploaded to Codecov on every push and pull request, providing:
- Line coverage metrics
- Branch coverage analysis
- Coverage trend tracking
- Pull request coverage impact analysis

Sources: [.github/workflows/pr.yml:26-29]()

---

