<!-- source: DeepWiki mcp.deepwiki.com · repo topfreegames/pitaya · page 8 Building and Testing · fetched 2026-11-12 -->

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/tests.yaml
- .readthedocs.yaml
- Makefile
- README.md
- examples/demo/chat/README.md
- go.work
- pkg/agent/agent.go
- pkg/agent/agent_test.go
- pkg/cluster/nats_rpc_server_test.go
- pkg/metrics/constants.go
- pkg/metrics/prometheus_reporter.go
- pkg/service/handler.go
- pkg/service/handler_test.go

</details>



This document covers the comprehensive build system, testing infrastructure, and development workflow for the Pitaya distributed game server framework. It explains how to build the framework components, run various types of tests, and set up development environments. For information about load testing specifically, see [Load Testing with xk6-pitaya](#8.1). For monitoring and observability setup, see [Monitoring and Tracing](#8.2).

## Build System Overview

The Pitaya build system is centralized around a comprehensive Makefile that provides targets for building, testing, and running the framework components. The system supports cross-platform builds for Windows, macOS, and Linux.

```mermaid
graph TB
    subgraph "Build Targets"
        BUILD["build"]
        BUILD_K6["build-k6-extension"]
        SETUP["setup"]
        SETUP_CI["setup-ci"]
    end
    
    subgraph "Output Artifacts"
        CLI["build/pitaya-cli"]
        K6_EXT["build/k6"]
        MOCKS["pkg/*/mocks/*.go"]
    end
    
    subgraph "Source Dependencies"
        GO_MOD["go.mod"]
        XK6_DIR["xk6-pitaya/"]
        PKG_DIR["pkg/"]
        PROTO_FILES["pitaya-protos/*.proto"]
    end
    
    BUILD --> CLI
    BUILD_K6 --> K6_EXT
    SETUP --> GO_MOD
    SETUP_CI --> MOCKS
    
    BUILD --> GO_MOD
    BUILD_K6 --> XK6_DIR
    BUILD_K6 --> PKG_DIR
    
    style BUILD fill:#f9f
    style BUILD_K6 fill:#f9f
```

**Build System Architecture**

Sources: [Makefile:1-26](), [go.work:1-8]()

### Core Build Targets

| Target | Purpose | Output |
|--------|---------|---------|
| `build` | Compiles main Pitaya CLI tool | `build/pitaya-cli(.exe)` |
| `build-k6-extension` | Builds custom k6 binary with Pitaya extension | `build/k6(.exe)` |
| `setup` | Downloads Go dependencies | Updated `go.mod` |
| `setup-ci` | Installs CI-specific tools | `goveralls`, `gocovmerge` |

The build system automatically detects the operating system and adjusts binary names and commands accordingly using conditional logic in [Makefile:1-11]().

Sources: [Makefile:18-34]()

### Protocol Buffer Compilation

The framework includes automated Protocol Buffer compilation for both demo applications and core RPC definitions:

```bash
# Demo protobuf compilation
make protos-compile-demo

# Core protobuf compilation  
make protos-compile
```

Sources: [Makefile:85-91]()

## Testing Infrastructure

Pitaya implements a multi-layered testing strategy with unit tests, integration tests, end-to-end tests, and benchmark tests.

```mermaid
graph TD
    subgraph "Test Types"
        UNIT["Unit Tests"]
        E2E_NATS["E2E NATS Tests"]
        E2E_GRPC["E2E gRPC Tests"]
        BENCH["Benchmark Tests"]
        LOAD["Load Tests"]
    end
    
    subgraph "Test Commands"
        UNIT_CMD["unit-test-coverage"]
        E2E_NATS_CMD["e2e-test-nats"]
        E2E_GRPC_CMD["e2e-test-grpc"]
        BENCH_NATS_CMD["benchmark-test-nats"]
        BENCH_GRPC_CMD["benchmark-test-grpc"]
    end
    
    subgraph "Infrastructure"
        DOCKER["Docker Compose"]
        ETCD["etcd"]
        NATS["NATS"]
        TEST_SERVER["examples/testing/server"]
    end
    
    UNIT --> UNIT_CMD
    E2E_NATS --> E2E_NATS_CMD
    E2E_GRPC --> E2E_GRPC_CMD
    BENCH --> BENCH_NATS_CMD
    BENCH --> BENCH_GRPC_CMD
    
    E2E_NATS_CMD --> DOCKER
    E2E_GRPC_CMD --> DOCKER
    BENCH_NATS_CMD --> TEST_SERVER
    BENCH_GRPC_CMD --> TEST_SERVER
    
    DOCKER --> ETCD
    DOCKER --> NATS
    
    style UNIT fill:#e1f5fe
    style E2E_NATS fill:#f3e5f5
    style E2E_GRPC fill:#f3e5f5
    style BENCH fill:#fff3e0
```

**Testing Architecture Overview**

Sources: [Makefile:112-178](), [.github/workflows/tests.yaml:13-72]()

### Unit Testing

Unit tests cover individual components and use extensive mocking to isolate functionality. The system excludes certain packages from coverage analysis:

```bash
# Excluded packages: examples, constants, mocks, helpers, interfaces, protos, e2e, benchmark
TESTABLE_PACKAGES = `go list ./... | $(GREP_CMD) examples | $(GREP_CMD) constants...`
```

Key test files include:
- Agent tests: [pkg/agent/agent_test.go:1-1000+]()
- Handler service tests: [pkg/service/handler_test.go:1-453]()
- Cluster tests: [pkg/cluster/nats_rpc_server_test.go:1-511]()

Sources: [Makefile:13](), [Makefile:152-155]()

### End-to-End Testing

E2E tests validate complete system functionality using real infrastructure components:

```mermaid
graph LR
    subgraph "E2E Test Setup"
        DEPS["ensure-testing-deps"]
        BIN["ensure-testing-bin"]
        SERVER["examples/testing/server"]
    end
    
    subgraph "Test Execution"
        NATS_TEST["e2e/e2e_test.go -update"]
        GRPC_TEST["e2e/e2e_test.go -update -grpc"]
    end
    
    subgraph "Infrastructure"
        DOCKER["docker compose up -d"]
        ETCD_SVC["etcd service"]
        NATS_SVC["nats service"]
    end
    
    DEPS --> DOCKER
    DOCKER --> ETCD_SVC
    DOCKER --> NATS_SVC
    
    BIN --> SERVER
    
    DEPS --> NATS_TEST
    BIN --> NATS_TEST
    DEPS --> GRPC_TEST
    BIN --> GRPC_TEST
    
    style NATS_TEST fill:#e8f5e8
    style GRPC_TEST fill:#e8f5e8
```

**E2E Test Workflow**

Sources: [Makefile:97-121]()

### Benchmark Testing

Performance benchmarks test both NATS and gRPC communication patterns by spinning up test servers and measuring throughput:

| Test Type | Frontend Port | Backend Port | Protocol |
|-----------|---------------|--------------|----------|
| NATS | 9099 | 9098 | NATS |
| gRPC | 3436 | 3435 | gRPC |

Sources: [Makefile:122-151]()

## Development Workflow

```mermaid
graph TB
    subgraph "Developer Actions"
        DEV_START["Developer starts work"]
        MAKE_SETUP["make setup"]
        DEPS_UP["make ensure-testing-deps"]
        RUN_TESTS["make test"]
    end
    
    subgraph "Infrastructure Setup"
        DOCKER_UP["docker compose up -d"]
        ETCD_START["etcd container"]
        NATS_START["nats container"] 
        REDIS_START["redis container"]
    end
    
    subgraph "Test Execution Flow"
        KILL_DEPS["kill-testing-deps"]
        UNIT_TESTS["unit-test-coverage"]
        CLEANUP["rm-test-temp-files"]
        E2E_SETUP["ensure-testing-deps"]
        E2E_TESTS["e2e-test"]
    end
    
    DEV_START --> MAKE_SETUP
    MAKE_SETUP --> DEPS_UP
    DEPS_UP --> DOCKER_UP
    DOCKER_UP --> ETCD_START
    DOCKER_UP --> NATS_START
    DOCKER_UP --> REDIS_START
    
    DEPS_UP --> RUN_TESTS
    RUN_TESTS --> KILL_DEPS
    KILL_DEPS --> UNIT_TESTS
    UNIT_TESTS --> CLEANUP
    CLEANUP --> E2E_SETUP
    E2E_SETUP --> E2E_TESTS
    
    style MAKE_SETUP fill:#fff2cc
    style RUN_TESTS fill:#e1f5fe
```

**Development Workflow Process**

### Quick Start Commands

```bash
# Initial setup
make setup

# Run complete test suite
make test

# Run specific test types
make unit-test-coverage
make e2e-test-nats
make e2e-test-grpc
make benchmark-test-nats
```

### Example Applications

The framework provides multiple example applications for different use cases:

| Example | Command | Purpose |
|---------|---------|---------|
| Chat | `make run-chat-example` | Basic real-time chat |
| Cluster | `make run-cluster-example-frontend` | Distributed frontend |
| Worker | `make run-cluster-worker-example-room` | Background job processing |
| Rate Limiting | `make run-rate-limiting-example` | Request throttling demo |

Sources: [Makefile:43-84]()

## CI/CD Pipeline

The continuous integration pipeline runs on GitHub Actions with parallel job execution:

```mermaid
graph TB
    subgraph "GitHub Actions Workflow"
        TRIGGER["Push/PR to main/v2"]
        DEPS_JOB["Dependencies Job"]
        UNIT_JOB["Unit Test Job"]
        E2E_NATS_JOB["E2E NATS Job"]
        E2E_GRPC_JOB["E2E gRPC Job"]
    end
    
    subgraph "Job Dependencies"
        GO_SETUP["Set up Go 1.23"]
        GO_DOWNLOAD["go mod download"]
        SETUP_CI["make setup-ci"]
    end
    
    subgraph "Test Execution"
        COVERAGE["make test-coverage"]
        COVERALLS["goveralls"]
        E2E_NATS_RUN["make e2e-test-nats"]
        E2E_GRPC_RUN["make e2e-test-grpc"]
    end
    
    TRIGGER --> DEPS_JOB
    DEPS_JOB --> UNIT_JOB
    DEPS_JOB --> E2E_NATS_JOB  
    DEPS_JOB --> E2E_GRPC_JOB
    
    DEPS_JOB --> GO_SETUP
    DEPS_JOB --> GO_DOWNLOAD
    
    UNIT_JOB --> SETUP_CI
    UNIT_JOB --> COVERAGE
    COVERAGE --> COVERALLS
    
    E2E_NATS_JOB --> E2E_NATS_RUN
    E2E_GRPC_JOB --> E2E_GRPC_RUN
    
    style UNIT_JOB fill:#e8f5e8
    style E2E_NATS_JOB fill:#fff3e0
    style E2E_GRPC_JOB fill:#fff3e0
```

**CI/CD Pipeline Architecture**

### Pipeline Configuration

The pipeline uses Go 1.23 and includes coverage reporting to Coveralls. All jobs run on `ubuntu-latest` with dependency caching for performance.

Sources: [.github/workflows/tests.yaml:1-72]()

## Mock Generation

The framework provides automated mock generation for testing interfaces:

```bash
# Generate all mocks
make mocks

# Generate specific mocks
make agent-mock
make session-mock
make metrics-mock
```

Mock targets generate test doubles for core interfaces:
- `Agent` and `AgentFactory` interfaces
- `Session` and `SessionPool` interfaces  
- `NetworkEntity` interface
- `Reporter` and metrics interfaces

Sources: [Makefile:179-204]()

## Coverage Analysis

The system provides detailed coverage analysis with multiple output formats:

```bash
# Generate coverage report
make test-coverage

# View HTML coverage report
make test-coverage-html

# Show uncovered functions
make test-coverage-func
```

Coverage analysis excludes test files, examples, and generated code to focus on production code coverage.

Sources: [Makefile:162-178]()

---

