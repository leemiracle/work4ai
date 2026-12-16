<!-- source: DeepWiki mcp.deepwiki.com · repo dagger/dagger · page 9 Testing Infrastructure · fetched 2026-11-13 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/engine/cache_volumes.go](cmd/engine/cache_volumes.go)
- [core/backing_snapshot.go](core/backing_snapshot.go)
- [core/backing_snapshot_test.go](core/backing_snapshot_test.go)
- [core/cache.go](core/cache.go)
- [core/cache_dir.go](core/cache_dir.go)
- [core/container_exec.go](core/container_exec.go)
- [core/integration/cache_test.go](core/integration/cache_test.go)
- [core/integration/cache_volume_mount_test.go](core/integration/cache_volume_mount_test.go)
- [core/integration/engine_events_test.go](core/integration/engine_events_test.go)
- [core/integration/platform_test.go](core/integration/platform_test.go)
- [core/integration/services_test.go](core/integration/services_test.go)
- [core/integration/suite_test.go](core/integration/suite_test.go)
- [core/schema/cache.go](core/schema/cache.go)
- [core/service.go](core/service.go)
- [core/services.go](core/services.go)
- [core/services_stop_test.go](core/services_stop_test.go)
- [core/services_test.go](core/services_test.go)

</details>



This page provides an overview of Dagger's testing infrastructure, including integration test suites, SDK provisioning and end-to-end (E2E) tests, and golden/snapshot tests. These systems ensure that the Dagger Engine, API objects, CLI, and multi-language SDKs operate correctly across diverse platforms and execution environments.

For information about Dagger's CI/CD pipeline and release validation, see [Build and Release Process](#8).

## Test Framework Architecture

Dagger's test suites rely on a custom test harness built on top of Go's standard testing package, coordinated via `testctx` [core/integration/suite_test.go:30-56](). Tests are grouped into suites and execute against a running Dagger Engine instance.

```mermaid
graph TB
    TestRunner["Go Test Runner go test"]
    TestCtx["testctx.New Test Context Factory"]
    Middleware["Middleware Engine Setup"]
    Suite["Test Suite Struct ContainerSuite, ServiceSuite, etc."]
    TestMethod["Test Methods func TestName ctx, t"]
    
    TestRunner --> TestCtx
    TestCtx --> Middleware
    TestCtx --> Suite
    Suite --> TestMethod
    Middleware --> EngineSetup["Engine Session Buildkit Connection"]
    TestMethod --> Helpers["Test Helpers connect, testutil.Query"]
    Helpers --> Client["dagger.Client SDK Client"]
    Helpers --> GraphQL["GraphQL Queries testutil.Query"]
    Client --> Engine["Dagger Engine Buildkit Worker"]
    GraphQL --> Engine
```

**Sources:** [core/integration/container_test.go:53-55](), [core/integration/suite_test.go:47-56]()

## Integration Tests

Integration tests form the core of Dagger's verification strategy, exercising core objects (`Container`, `Directory`, `Service`, `GitRepository`) and module systems through API calls and CLI invocations. 

For details on core test suites like `container_test.go`, `module_test.go`, `git_test.go`, and `services_test.go`, see [Integration Tests](#9.1).

### Core Test Suites

| Test Suite | File | Purpose |
|------------|------|---------|
| `ContainerSuite` | [core/integration/container_test.go:51-51]() | Container operations, image selection, execs, and filesystems. |
| `ServiceSuite` | [core/integration/services_test.go:57-61]() | Service lifecycle, port bindings, tunnels, and network routing. |
| `DirectorySuite` | [core/integration/directory_test.go:30-30]() | Directory creation, manipulation, filtering, and globbing. |
| `CacheSuite` | [core/integration/cache_test.go:26-30]() | Cache volume semantics, namespacing, and sharing modes. |

**Sources:** [core/integration/container_test.go:51-55](), [core/integration/services_test.go:57-61](), [core/integration/cache_test.go:26-30]()

## SDK Provisioning and E2E Tests

SDK provisioning tests validate that multi-language SDKs (Go, Python, TypeScript, Java, and others) can initialize, compile, and interact with the Dagger Engine correctly across Linux and macOS environments. These tests verify the test matrix and use internal environment flags like `_INTERNAL_DAGGER_TEST_*` to drive behavior.

For details on platform matrices, installer scripts, and Helm chart integration tests, see [SDK Provisioning and E2E Tests](#9.2).

**Sources:** [core/integration/platform_test.go:28-32]()

## Golden and Snapshot Testing

To prevent regressions in terminal output, developer UX, and complex query serialization, Dagger uses golden files and snapshot comparison tests. TUI golden tests validate interactive terminal rendering using `dagql/idtui/testdata` and `viztest`, while test-split mechanics ensure parallel test distribution in CI.

For details on TUI golden testing and snapshot validation, see [Golden and Snapshot Testing](#9.3).

**Sources:** [core/schema/cache.go:20-36]()

---

