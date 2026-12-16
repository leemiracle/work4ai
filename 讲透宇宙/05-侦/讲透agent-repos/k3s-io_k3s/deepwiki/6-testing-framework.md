<!-- source: DeepWiki mcp.deepwiki.com · repo k3s-io/k3s · page 6 Testing Framework · fetched 2026-11-19 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/TESTING.md](tests/TESTING.md)
- [tests/e2e/dualstack/dualstack_test.go](tests/e2e/dualstack/dualstack_test.go)
- [tests/e2e/secretsencryption/secretsencryption_test.go](tests/e2e/secretsencryption/secretsencryption_test.go)
- [tests/e2e/secretsencryption_old/secretsencryption_test.go](tests/e2e/secretsencryption_old/secretsencryption_test.go)
- [tests/e2e/splitserver/splitserver_test.go](tests/e2e/splitserver/splitserver_test.go)
- [tests/e2e/testutils.go](tests/e2e/testutils.go)
- [tests/e2e/validatecluster/validatecluster_test.go](tests/e2e/validatecluster/validatecluster_test.go)
- [tests/install/alma-10/Vagrantfile](tests/install/alma-10/Vagrantfile)
- [tests/install/centos-9/Vagrantfile](tests/install/centos-9/Vagrantfile)
- [tests/install/fedora/Vagrantfile](tests/install/fedora/Vagrantfile)
- [tests/install/install_util.rb](tests/install/install_util.rb)
- [tests/install/opensuse-leap/Vagrantfile](tests/install/opensuse-leap/Vagrantfile)
- [tests/install/opensuse-microos/Vagrantfile](tests/install/opensuse-microos/Vagrantfile)
- [tests/install/rocky-8/Vagrantfile](tests/install/rocky-8/Vagrantfile)
- [tests/install/rocky-9/Vagrantfile](tests/install/rocky-9/Vagrantfile)
- [tests/integration/certrotation/certrotation_int_test.go](tests/integration/certrotation/certrotation_int_test.go)
- [tests/integration/custometcdargs/custometcdargs_int_test.go](tests/integration/custometcdargs/custometcdargs_int_test.go)
- [tests/integration/dualstack/dualstack_int_test.go](tests/integration/dualstack/dualstack_int_test.go)
- [tests/integration/etcdrestore/etcd_restore_int_test.go](tests/integration/etcdrestore/etcd_restore_int_test.go)
- [tests/integration/etcdsnapshot/etcdsnapshot_int_test.go](tests/integration/etcdsnapshot/etcdsnapshot_int_test.go)
- [tests/integration/integration.go](tests/integration/integration.go)
- [tests/integration/localstorage/localstorage_int_test.go](tests/integration/localstorage/localstorage_int_test.go)
- [tests/integration/secretsencryption/secretsencryption_int_test.go](tests/integration/secretsencryption/secretsencryption_int_test.go)
- [tests/integration/startup/startup_int_test.go](tests/integration/startup/startup_int_test.go)

</details>



This page provides a high-level overview of K3s's testing infrastructure, strategy, test types, and coverage reporting mechanisms. K3s employs a comprehensive testing framework spanning unit tests, integration tests, Docker-based tests, installation tests, and multi-node End-to-End (E2E) validations [tests/TESTING.md:1-10]().

For build processes and CI/CD orchestration, see [CI/CD Pipeline](#5.4).

## Testing Pyramid and Code Architecture

The following diagram illustrates how K3s's testing strategy maps across the codebase:

### Testing Pyramid and Code Architecture
```mermaid
graph TB
    subgraph "Testing Pyramid"
        UNIT["Unit Tests<br/>(pkg/.../*_test.go)"]
        INTEG["Integration Tests<br/>(tests/integration/*)"]
        DOCKER["Docker Tests<br/>(tests/docker/*)"]
        INSTALL["Install Tests<br/>(tests/install/*)"]
        E2E["E2E Tests<br/>(tests/e2e/*)"]
    end
    
    subgraph "Code Entity Space"
        GOTESTS["gotests / Table Driven"]
        K3SSERVER["testutil.K3sStartServer()"]
        VAGRANT_NODE["e2e.VagrantNode"]
        TEST_CONFIG["e2e.TestConfig"]
    end
    
    UNIT --> GOTESTS
    INTEG --> K3SSERVER
    E2E --> VAGRANT_NODE
    E2E --> TEST_CONFIG
```
Sources: [tests/TESTING.md:1-10](), [tests/e2e/testutils.go:21-61](), [tests/integration/integration.go:34-37]()

---

## 6.1 Testing Strategy Overview

K3s follows a structured testing pyramid, progressing from fast, localized unit tests up to rigorous multi-node conformance and E2E test suites [tests/TESTING.md:1-10](). Each layer is designed to catch specific categories of defects, ranging from internal package logic errors to cross-node network and lifecycle issues.

For details, see [Testing Strategy Overview](#6.1).

Sources: [tests/TESTING.md:1-10]()

---

## 6.2 Unit & Integration Tests

Unit tests perform white-box validation of individual packages utilizing Go table-driven test conventions [tests/TESTING.md:18-50](). Integration tests perform black-box validation across multiple packages or via CLI commands, leveraging helpers like `K3sStartServer()` and `K3sCmd()` to spin up transient server instances [tests/integration/integration.go:83-206]().

For details, see [Unit & Integration Tests](#6.2).

### Test Orchestration and Execution Flow
```mermaid
graph LR
    subgraph "Code Entity Space"
        TEST_SCRIPT["scripts/test"]
        K3S_CMD["integration.K3sCmd()"]
        START_SERVER["testutil.K3sStartServer()"]
    end
    
    subgraph "Test Suites"
        STARTUP_TEST["startup/startup_int_test.go"]
        ETCD_TEST["etcdsnapshot/etcdsnapshot_int_test.go"]
    end
    
    TEST_SCRIPT --> K3S_CMD
    TEST_SCRIPT --> START_SERVER
    START_SERVER --> STARTUP_TEST
    K3S_CMD --> ETCD_TEST
```
Sources: [tests/integration/integration.go:83-206](), [tests/integration/startup/startup_int_test.go:32-72]()

Sources: [tests/TESTING.md:18-59](), [tests/integration/integration.go:83-206]()

---

## 6.3 E2E Testing Infrastructure

End-to-end testing relies heavily on Vagrant-managed virtual machines, orchestrating multi-node topologies via the `VagrantNode` abstraction and `TestConfig` structures [tests/e2e/testutils.go:21-61](). These tests validate cluster lifecycle scenarios such as cluster creation, node addition, upgrades, and split-server deployments [tests/e2e/validatecluster/validatecluster_test.go:44-72]().

For details, see [E2E Testing Infrastructure](#6.3).

Sources: [tests/e2e/testutils.go:21-61](), [tests/e2e/validatecluster/validatecluster_test.go:44-72]()

---

## 6.4 Docker-based Testing

Docker-based tests run clusters of K3s nodes as containers, facilitating rapid testing of basic cluster features, custom certificate authorities, version skew, and upgrades within CI environments without the overhead of full virtual machines [tests/TESTING.md:63-66]().

For details, see [Docker-based Testing](#6.4).

Sources: [tests/TESTING.md:63-66]()

---

## 6.5 Conformance & Sonobuoy Testing

To guarantee upstream Kubernetes compatibility, K3s integrates Sonobuoy conformance testing harnesses. These suites execute both serial and parallel Kubernetes API conformance tests, validating that core primitives, networking policies, and storage drivers comply strictly with upstream specifications.

For details, see [Conformance & Sonobuoy Testing](#6.5).

Sources: [tests/TESTING.md:8-10]()

---

## 6.6 Test Coverage & Reporting

The testing framework incorporates coverage collection mechanisms (such as `E2E_GOCOVER` data generation) and integrates with Codecov and internal reporting tools to monitor code coverage trends across releases [tests/e2e/testutils.go:30-32]().

For details, see [Test Coverage & Reporting](#6.6).

Sources: [tests/e2e/testutils.go:30-32]()

---

