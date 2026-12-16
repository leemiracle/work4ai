<!-- source: DeepWiki mcp.deepwiki.com · repo gopherjs/gopherjs · page 6 Testing GopherJS · fetched 2026-11-17 -->

# Testing GopherJS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-gopherjs/action.yml](.github/actions/setup-gopherjs/action.yml)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/measure-size.yml](.github/workflows/measure-size.yml)
- [.github/workflows/publish-size.yml](.github/workflows/publish-size.yml)
- [.golangci.toml](.golangci.toml)
- [compiler/internal/typeparams/collect.go](compiler/internal/typeparams/collect.go)
- [compiler/internal/typeparams/collect_test.go](compiler/internal/typeparams/collect_test.go)
- [compiler/internal/typeparams/instance.go](compiler/internal/typeparams/instance.go)
- [compiler/internal/typeparams/instance_test.go](compiler/internal/typeparams/instance_test.go)
- [compiler/internal/typeparams/utils.go](compiler/internal/typeparams/utils.go)
- [compiler/internal/typeparams/utils_test.go](compiler/internal/typeparams/utils_test.go)
- [compiler/typesutil/typesutil.go](compiler/typesutil/typesutil.go)
- [internal/srctesting/srctesting.go](internal/srctesting/srctesting.go)
- [tests/gorepo/gorepo_test.go](tests/gorepo/gorepo_test.go)
- [tests/gorepo/run.go](tests/gorepo/run.go)
- [tests/goroutine_test.go](tests/goroutine_test.go)

</details>



This document explains how to test both the GopherJS compiler itself and Go code that is compiled to JavaScript using GopherJS. It covers the testing framework, available testing commands, and best practices for testing your Go code when using GopherJS as a compiler.

## Testing Framework Overview

GopherJS employs multiple testing approaches to ensure quality and compatibility with the Go language specification. The testing system consists of several components working together to provide comprehensive test coverage.

```mermaid
graph TD
    subgraph "GopherJS Testing Architecture"
        CompilerTests["Compiler Unit Tests"]
        RuntimeTests["Runtime Support Tests"]
        GoRepoTests["Go Repository Tests"]
        UserCodeTests["User-written Tests"]
        
        CompilerTests --> GoTest["go test ./..."]
        RuntimeTests --> GoTest
        
        GoRepoTests --> CustomRunner["Custom Test Runner\n(tests/gorepo/run.go)"]
        CustomRunner --> GopherJSRun["gopherjs run"]
        
        UserCodeTests --> GopherJSTest["gopherjs test"]
        
        GoTest --> VerifyCompiler["Verify Compiler Behavior"]
        GopherJSRun --> VerifyCompatibility["Verify Go Compatibility"]
        GopherJSTest --> VerifyCompiledCode["Verify Compiled Code Behavior"]
    end
```

Sources: 
- [tests/gorepo/run.go]()
- [tests/gorepo/gorepo_test.go]()
- [.github/workflows/ci.yaml]()

## Testing the GopherJS Compiler

The GopherJS compiler is tested using standard Go testing tools. These tests verify that the compiler correctly translates Go code into JavaScript.

### Running Compiler Tests

To run unit tests for the GopherJS compiler:

```
go test ./...
```

This command runs all tests in the GopherJS repository, including tests for the compiler, build system, and runtime support.

For running specific tests, you can specify a package:

```
go test github.com/gopherjs/gopherjs/compiler/...
```

Sources:
- [.github/workflows/ci.yaml:120-136]()
- [compiler/internal/typeparams/collect_test.go]()
- [compiler/internal/typeparams/instance_test.go]()

## Testing Go Code with GopherJS

GopherJS provides a `test` command that works similarly to `go test` but compiles your tests to JavaScript and runs them in a JavaScript environment.

### Using `gopherjs test`

The basic syntax for running tests with GopherJS is:

```
gopherjs test [packages]
```

For example, to test a specific package:

```
gopherjs test ./mypackage
```

You can use the same flags as with `go test`, such as `-v` for verbose output and `-short` to run only short tests:

```
gopherjs test -v -short ./...
```

Sources:
- [.github/workflows/ci.yaml:180-208]()
- [tests/goroutine_test.go]()

### Test Example: Testing Goroutines

The following example shows how to test goroutines in GopherJS:

```go
func TestSelect(t *testing.T) {
    a := make(chan int)
    b := make(chan int)
    c := make(chan int)
    
    go func() {
        select {
        case <-a:
        case <-b:
        }
    }()
    
    go func() {
        a <- 1
        select {
        case b <- 1:
            t.Error("Should not happen")
        default:
            // Expected path
        }
        c <- 1
    }()
    
    <-c // Wait for test to complete
}
```

Sources:
- [tests/goroutine_test.go:150-174]()

## Go Repository Tests

GopherJS includes a custom test runner that executes tests from the Go repository to ensure compatibility with the Go language specification.

### Go Repository Test Runner

The custom test runner is located in `tests/gorepo/run.go`. It runs selected tests from the Go repository and verifies that GopherJS correctly implements Go language features.

```mermaid
flowchart TD
    Start["Start Go Repo Tests"] --> LoadTests["Load Test Files"]
    LoadTests --> FilterTests["Filter Tests by Build Tags & Shards"]
    FilterTests --> ProcessTests["Process Tests"]
    
    ProcessTests --> ParseTestFile["Parse Test File"]
    ParseTestFile --> ExtractActionAndArgs["Extract Action and Args"]
    ExtractActionAndArgs --> DetermineAction["Determine Test Action"]
    
    DetermineAction -->|"run/cmpout"| RunTest["Run Test with GopherJS"]
    DetermineAction -->|"skip"| SkipTest["Skip Test"]
    
    RunTest --> CheckOutput["Check Test Output"]
    CheckOutput -->|"match"| TestPass["Test Passes"]
    CheckOutput -->|"mismatch"| TestFail["Test Fails"]
    
    TestFail -->|"known issue"| KnownFail["Known Failure"]
    TestFail -->|"new issue"| UnexpectedFail["Unexpected Failure"]
    
    TestPass --> LogResult["Log Test Result"]
    KnownFail --> LogResult
    UnexpectedFail --> LogResult
    SkipTest --> LogResult
```

Sources:
- [tests/gorepo/run.go:44-165]()
- [tests/gorepo/run.go:572-622]()
- [tests/gorepo/gorepo_test.go]()

### Running Go Repository Tests

To run the Go repository tests:

```
go test github.com/gopherjs/gopherjs/tests/gorepo
```

This command will execute the tests and report which tests pass and which fail. Tests that are known to fail due to GopherJS limitations are tracked in the `knownFails` map in `tests/gorepo/run.go`.

Sources:
- [tests/gorepo/run.go:48-164]()
- [tests/gorepo/gorepo_test.go:10-31]()
- [.github/workflows/ci.yaml:210-223]()

## Known Limitations and Test Categories

The Go repository test runner categorizes test failures to help track which features are not yet fully supported in GopherJS:

| Category | Description |
|----------|-------------|
| `neverTerminates` | Tests that never terminate when run with GopherJS |
| `usesUnsupportedPackage` | Tests that use packages not supported by GopherJS (e.g., unsafe) |
| `requiresSourceMapSupport` | Tests that require source map support to run correctly |
| `usesUnsupportedGenerics` | Tests that use generics features not fully supported |
| `lowLevelRuntimeDifference` | Tests where JavaScript runtime behavior differs from Go |
| `notApplicable` | Tests that aren't applicable to GopherJS (e.g., GC-specific) |

Sources:
- [tests/gorepo/run.go:167-178]()
- [tests/gorepo/run.go:580-584]()

## Continuous Integration Testing

GopherJS uses GitHub Actions for continuous integration testing across multiple platforms. The CI workflow runs tests on Linux, Windows, and macOS to ensure cross-platform compatibility.

```mermaid
flowchart TD
    PROrPush["PR or Push"] --> CIWorkflow["CI Workflow"]
    
    CIWorkflow --> SetupGo["Setup Go"]
    CIWorkflow --> SetupNode["Setup Node.js"]
    CIWorkflow --> InstallDeps["Install Dependencies"]
    
    SetupGo --> BuildGopherJS["Build GopherJS"]
    SetupNode --> BuildGopherJS
    InstallDeps --> BuildGopherJS
    
    BuildGopherJS --> RunPlatformTests["Run Platform Tests"]
    
    RunPlatformTests --> LinuxTests["Linux Tests"]
    RunPlatformTests --> WindowsTests["Windows Tests"]
    RunPlatformTests --> MacOSTests["macOS Tests"]
    
    LinuxTests --> RunGoTests["Run Go Tests"]
    LinuxTests --> RunGopherJSTests["Run GopherJS Tests"]
    LinuxTests --> RunGoRepoTests["Run Go Repo Tests"]
    
    RunGoTests --> CollectResults["Collect Test Results"]
    RunGopherJSTests --> CollectResults
    RunGoRepoTests --> CollectResults
    
    CollectResults --> ReportResults["Report Test Results"]
```

Sources:
- [.github/workflows/ci.yaml]()
- [.github/actions/setup-gopherjs/action.yml]()
- [.github/workflows/measure-size.yml]()

## Best Practices for Testing with GopherJS

When writing tests for code that will be compiled with GopherJS, keep these best practices in mind:

1. **Test JavaScript Interoperability**: If your code uses the `js` package for JavaScript interoperability, write tests that verify this functionality works correctly.

2. **Test Concurrency Carefully**: Concurrency works differently in JavaScript. Test goroutines, channels, and synchronization primitives thoroughly.

3. **Use Conditional Tests**: Use build tags to conditionally run tests only in specific environments:

   ```go
   // +build js

   package mypackage

   import "testing"

   func TestJSSpecific(t *testing.T) {
       // Test code that only runs when compiled to JS
   }
   ```

4. **Test Both Environments**: For libraries that work in both standard Go and GopherJS, test in both environments to ensure compatibility.

5. **Handle Platform Differences**: Be aware of platform-specific limitations, such as differences in timing, floating-point precision, or environment variables.

Sources:
- [tests/goroutine_test.go:106-148]()
- [tests/goroutine_test.go:279-292]()

## Testing Internal Components

GopherJS includes testing utilities for internal components, particularly for testing the compiler's handling of Go type parameters (generics).

The `srctesting` package provides utilities for parsing and type-checking Go code in tests:

```go
func TestCollector(t *testing.T) {
    src := `package test
    type typ[T any] int
    func (t typ[T]) method(arg T) { var _ typ[int]; fun[int8](0) }
    `
    f := srctesting.New(t)
    file := f.Parse("test.go", src)
    info, pkg := f.Check("pkg/test", file)
    
    // Test code...
}
```

Sources:
- [internal/srctesting/srctesting.go]()
- [compiler/internal/typeparams/collect_test.go:326-378]()
- [compiler/internal/typeparams/instance_test.go:131-215]()

## Conclusion

Testing GopherJS and Go code compiled with GopherJS involves a combination of standard Go testing tools, custom test commands, and specialized test runners. By understanding the testing framework and best practices, you can ensure your Go code works correctly when compiled to JavaScript.

For more information about the GopherJS compiler architecture, see [Compiler Core](#2).