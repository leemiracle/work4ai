<!-- source: DeepWiki mcp.deepwiki.com · repo apache/flink · page 11 Testing and Quality Assurance · fetched 2026-11-19 -->

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/job_init/action.yml](.github/actions/job_init/action.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/community-review.sh](.github/workflows/community-review.sh)
- [.github/workflows/community-review.yml](.github/workflows/community-review.yml)
- [.github/workflows/docs-legacy.yml](.github/workflows/docs-legacy.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/template.flink-ci.yml](.github/workflows/template.flink-ci.yml)
- [.github/workflows/template.pre-compile-checks.yml](.github/workflows/template.pre-compile-checks.yml)
- [.gitignore](.gitignore)
- [.idea/icon.png](.idea/icon.png)
- [.mvn/wrapper/maven-wrapper.properties](.mvn/wrapper/maven-wrapper.properties)
- [README.md](README.md)
- [azure-pipelines.yml](azure-pipelines.yml)
- [docs/layouts/shortcodes/generated/rocksdb_configurable_configuration.html](docs/layouts/shortcodes/generated/rocksdb_configurable_configuration.html)
- [flink-connectors/pom.xml](flink-connectors/pom.xml)
- [flink-core/src/main/java/org/apache/flink/util/concurrent/FutureUtils.java](flink-core/src/main/java/org/apache/flink/util/concurrent/FutureUtils.java)
- [flink-core/src/test/java/org/apache/flink/util/concurrent/ConjunctFutureTest.java](flink-core/src/test/java/org/apache/flink/util/concurrent/ConjunctFutureTest.java)
- [flink-core/src/test/java/org/apache/flink/util/concurrent/ExponentialBackoffRetryStrategyTest.java](flink-core/src/test/java/org/apache/flink/util/concurrent/ExponentialBackoffRetryStrategyTest.java)
- [flink-core/src/test/java/org/apache/flink/util/concurrent/FixedRetryStrategyTest.java](flink-core/src/test/java/org/apache/flink/util/concurrent/FixedRetryStrategyTest.java)
- [flink-core/src/test/java/org/apache/flink/util/concurrent/FutureUtilsTest.java](flink-core/src/test/java/org/apache/flink/util/concurrent/FutureUtilsTest.java)
- [flink-dist-scala/pom.xml](flink-dist-scala/pom.xml)
- [flink-dist-scala/src/main/resources/META-INF/NOTICE](flink-dist-scala/src/main/resources/META-INF/NOTICE)
- [flink-dist-scala/src/main/resources/META-INF/licenses/LICENSE.scala](flink-dist-scala/src/main/resources/META-INF/licenses/LICENSE.scala)
- [flink-dist/src/main/resources/META-INF/NOTICE](flink-dist/src/main/resources/META-INF/NOTICE)
- [flink-end-to-end-tests/run-nightly-tests.sh](flink-end-to-end-tests/run-nightly-tests.sh)
- [flink-end-to-end-tests/test-scripts/common.sh](flink-end-to-end-tests/test-scripts/common.sh)
- [flink-end-to-end-tests/test-scripts/common_docker.sh](flink-end-to-end-tests/test-scripts/common_docker.sh)
- [flink-end-to-end-tests/test-scripts/test-runner-common.sh](flink-end-to-end-tests/test-scripts/test-runner-common.sh)
- [flink-end-to-end-tests/test-scripts/test_tpcds.sh](flink-end-to-end-tests/test-scripts/test_tpcds.sh)
- [flink-runtime-web/src/test/java/org/apache/flink/runtime/webmonitor/LeaderRetrievalHandlerTest.java](flink-runtime-web/src/test/java/org/apache/flink/runtime/webmonitor/LeaderRetrievalHandlerTest.java)
- [flink-runtime-web/src/test/java/org/apache/flink/runtime/webmonitor/WebMonitorUtilsTest.java](flink-runtime-web/src/test/java/org/apache/flink/runtime/webmonitor/WebMonitorUtilsTest.java)
- [flink-runtime-web/src/test/java/org/apache/flink/runtime/webmonitor/handlers/AllowNonRestoredStateQueryParameterTest.java](flink-runtime-web/src/test/java/org/apache/flink/runtime/webmonitor/handlers/AllowNonRestoredStateQueryParameterTest.java)
- [flink-runtime-web/src/test/java/org/apache/flink/runtime/webmonitor/handlers/JarDeleteHeadersTest.java](flink-runtime-web/src/test/java/org/apache/flink/runtime/webmonitor/handlers/JarDeleteHeadersTest.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/stopwithsavepoint/StopWithSavepointStoppingException.java](flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/stopwithsavepoint/StopWithSavepointStoppingException.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/stopwithsavepoint/StopWithSavepointTerminationHandlerImpl.java](flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/stopwithsavepoint/StopWithSavepointTerminationHandlerImpl.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/state/InternalPriorityQueue.java](flink-runtime/src/main/java/org/apache/flink/runtime/state/InternalPriorityQueue.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/scheduler/stopwithsavepoint/StopWithSavepointTerminationHandlerImplTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/scheduler/stopwithsavepoint/StopWithSavepointTerminationHandlerImplTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/testutils/CommonTestUtils.java](flink-runtime/src/test/java/org/apache/flink/runtime/testutils/CommonTestUtils.java)
- [flink-state-backends/flink-statebackend-forst/pom.xml](flink-state-backends/flink-statebackend-forst/pom.xml)
- [flink-state-backends/flink-statebackend-forst/src/test/resources/log4j2-test.properties](flink-state-backends/flink-statebackend-forst/src/test/resources/log4j2-test.properties)
- [flink-state-backends/flink-statebackend-rocksdb/pom.xml](flink-state-backends/flink-statebackend-rocksdb/pom.xml)
- [flink-state-backends/flink-statebackend-rocksdb/src/main/java/org/apache/flink/contrib/streaming/state/EmbeddedRocksDBStateBackend.java](flink-state-backends/flink-statebackend-rocksdb/src/main/java/org/apache/flink/contrib/streaming/state/EmbeddedRocksDBStateBackend.java)
- [flink-state-backends/flink-statebackend-rocksdb/src/main/java/org/apache/flink/contrib/streaming/state/RocksDBConfigurableOptions.java](flink-state-backends/flink-statebackend-rocksdb/src/main/java/org/apache/flink/contrib/streaming/state/RocksDBConfigurableOptions.java)
- [flink-state-backends/pom.xml](flink-state-backends/pom.xml)
- [flink-table/flink-table-planner-loader-bundle/src/main/resources/META-INF/NOTICE](flink-table/flink-table-planner-loader-bundle/src/main/resources/META-INF/NOTICE)
- [flink-test-utils-parent/flink-test-utils/src/main/java/org/apache/flink/streaming/util/TestStreamEnvironment.java](flink-test-utils-parent/flink-test-utils/src/main/java/org/apache/flink/streaming/util/TestStreamEnvironment.java)
- [flink-tests/src/test/java/org/apache/flink/runtime/jobmaster/JobMasterITCase.java](flink-tests/src/test/java/org/apache/flink/runtime/jobmaster/JobMasterITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/checkpointing/AutoRescalingITCase.java](flink-tests/src/test/java/org/apache/flink/test/checkpointing/AutoRescalingITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/checkpointing/CoStreamCheckpointingITCase.java](flink-tests/src/test/java/org/apache/flink/test/checkpointing/CoStreamCheckpointingITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/checkpointing/EventTimeWindowCheckpointingITCase.java](flink-tests/src/test/java/org/apache/flink/test/checkpointing/EventTimeWindowCheckpointingITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/checkpointing/KeyedStateCheckpointingITCase.java](flink-tests/src/test/java/org/apache/flink/test/checkpointing/KeyedStateCheckpointingITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/checkpointing/RecoveredStateFilteringLargeRecordITCase.java](flink-tests/src/test/java/org/apache/flink/test/checkpointing/RecoveredStateFilteringLargeRecordITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/checkpointing/RescaleCheckpointManuallyITCase.java](flink-tests/src/test/java/org/apache/flink/test/checkpointing/RescaleCheckpointManuallyITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/checkpointing/RescalingITCase.java](flink-tests/src/test/java/org/apache/flink/test/checkpointing/RescalingITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/checkpointing/SavepointFormatITCase.java](flink-tests/src/test/java/org/apache/flink/test/checkpointing/SavepointFormatITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/checkpointing/SavepointITCase.java](flink-tests/src/test/java/org/apache/flink/test/checkpointing/SavepointITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/checkpointing/TimersSavepointITCase.java](flink-tests/src/test/java/org/apache/flink/test/checkpointing/TimersSavepointITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/recovery/UpdateJobResourceRequirementsRecoveryITCase.java](flink-tests/src/test/java/org/apache/flink/test/recovery/UpdateJobResourceRequirementsRecoveryITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/scheduling/AdaptiveSchedulerITCase.java](flink-tests/src/test/java/org/apache/flink/test/scheduling/AdaptiveSchedulerITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/scheduling/UpdateJobResourceRequirementsITCase.java](flink-tests/src/test/java/org/apache/flink/test/scheduling/UpdateJobResourceRequirementsITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/state/ChangelogCompatibilityITCase.java](flink-tests/src/test/java/org/apache/flink/test/state/ChangelogCompatibilityITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/state/ChangelogRecoveryCachingITCase.java](flink-tests/src/test/java/org/apache/flink/test/state/ChangelogRecoveryCachingITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/state/ChangelogRescalingITCase.java](flink-tests/src/test/java/org/apache/flink/test/state/ChangelogRescalingITCase.java)
- [mvnw](mvnw)
- [mvnw.cmd](mvnw.cmd)
- [tools/azure-pipelines/build-apache-repo.yml](tools/azure-pipelines/build-apache-repo.yml)
- [tools/azure-pipelines/build-nightly-dist.yml](tools/azure-pipelines/build-nightly-dist.yml)
- [tools/azure-pipelines/build-python-wheels.yml](tools/azure-pipelines/build-python-wheels.yml)
- [tools/azure-pipelines/e2e-template.yml](tools/azure-pipelines/e2e-template.yml)
- [tools/azure-pipelines/jobs-template.yml](tools/azure-pipelines/jobs-template.yml)
- [tools/ci/alibaba-mirror-settings.xml](tools/ci/alibaba-mirror-settings.xml)
- [tools/ci/compile.sh](tools/ci/compile.sh)
- [tools/ci/compile_ci.sh](tools/ci/compile_ci.sh)
- [tools/ci/flink-ci-tools/src/main/java/org/apache/flink/tools/ci/optional/ShadeOptionalChecker.java](tools/ci/flink-ci-tools/src/main/java/org/apache/flink/tools/ci/optional/ShadeOptionalChecker.java)
- [tools/ci/flink-ci-tools/src/main/java/org/apache/flink/tools/ci/utils/shared/DependencyTree.java](tools/ci/flink-ci-tools/src/main/java/org/apache/flink/tools/ci/utils/shared/DependencyTree.java)
- [tools/ci/flink-ci-tools/src/test/java/org/apache/flink/tools/ci/optional/ShadeOptionalCheckerTest.java](tools/ci/flink-ci-tools/src/test/java/org/apache/flink/tools/ci/optional/ShadeOptionalCheckerTest.java)
- [tools/ci/flink-ci-tools/src/test/java/org/apache/flink/tools/ci/utils/shared/DependencyTreeTest.java](tools/ci/flink-ci-tools/src/test/java/org/apache/flink/tools/ci/utils/shared/DependencyTreeTest.java)
- [tools/ci/google-mirror-settings.xml](tools/ci/google-mirror-settings.xml)
- [tools/ci/license_check.sh](tools/ci/license_check.sh)
- [tools/ci/maven-utils.sh](tools/ci/maven-utils.sh)
- [tools/ci/shade.sh](tools/ci/shade.sh)
- [tools/ci/stage.sh](tools/ci/stage.sh)
- [tools/ci/test_controller.sh](tools/ci/test_controller.sh)
- [tools/ci/ubuntu-mirror-list.txt](tools/ci/ubuntu-mirror-list.txt)
- [tools/ci/verify_bundled_optional.sh](tools/ci/verify_bundled_optional.sh)
- [tools/ci/verify_scala_suffixes.sh](tools/ci/verify_scala_suffixes.sh)

</details>



## Purpose and Scope

This page documents Flink's comprehensive testing and quality assurance infrastructure, covering unit tests, integration tests, end-to-end tests, and automated quality checks. For information about the build system configuration, see [Maven Build Configuration](#2.1). For CI/CD pipeline details specific to deployment, see [Packaging and Distribution](#10.2).

The testing infrastructure ensures code quality through multiple layers of validation:
- Compilation and static analysis checks.
- Unit and integration tests organized by functional modules.
- End-to-end tests simulating real-world scenarios.
- API compatibility testing with snapshot-based verification.
- License and dependency compliance validation.

---

## Testing Infrastructure Overview

Flink's testing infrastructure is organized into multiple stages that run in parallel across different hardware pools. The system uses Maven for test execution and Azure Pipelines as the primary CI platform.

```mermaid
graph TB
    subgraph "Test Stages"
        Compile["Compile Stage<br/>compile.sh"]
        CoreTests["Core Module Tests<br/>core"]
        PythonTests["Python Module Tests<br/>python"]
        TableTests["Table Module Tests<br/>table"]
        ConnectTests["Connectors Tests<br/>connect"]
        SystemTests["System Tests<br/>tests"]
        MiscTests["Misc Tests<br/>misc"]
        E2ETests["End-to-End Tests<br/>Groups 1 & 2"]
    end
    
    subgraph "Quality Checks"
        License["License Check<br/>license_check.sh"]
        ScalaSuffix["Scala Suffix Check<br/>verify_scala_suffixes.sh"]
        BundledOpt["Bundled Optional Check<br/>verify_bundled_optional.sh"]
        ShadedDeps["Shaded Dependencies<br/>shade.sh"]
        Javadoc["Javadoc Generation"]
    end
    
    subgraph "Output Artifacts"
        TestResults["JUnit Test Results"]
        Logs["Debug Logs & Artifacts"]
        Coverage["Coverage Reports"]
    end
    
    Compile --> CoreTests
    Compile --> PythonTests
    Compile --> TableTests
    Compile --> ConnectTests
    Compile --> SystemTests
    Compile --> MiscTests
    
    Compile --> License
    Compile --> ScalaSuffix
    Compile --> BundledOpt
    Compile --> ShadedDeps
    Compile --> Javadoc
    
    CoreTests --> E2ETests
    PythonTests --> E2ETests
    TableTests --> E2ETests
    ConnectTests --> E2ETests
    SystemTests --> E2ETests
    MiscTests --> E2ETests
    
    CoreTests --> TestResults
    PythonTests --> TestResults
    TableTests --> TestResults
    ConnectTests --> TestResults
    SystemTests --> TestResults
    MiscTests --> TestResults
    E2ETests --> TestResults
    
    CoreTests --> Logs
    E2ETests --> Logs
    TestResults --> Coverage
```

**Sources:** `tools/ci/compile.sh`, `tools/ci/stage.sh`, `tools/azure-pipelines/jobs-template.yml`

---

## CI/CD Pipeline Architecture

### Pipeline Orchestration

Flink utilizes both **GitHub Actions** and **Azure Pipelines** for its CI/CD requirements. GitHub Actions handles documentation builds [ .github/workflows/docs.yml:16-23]() and nightly extended tests [ .github/workflows/nightly.yml:19-26](), while Azure Pipelines manages the primary PR and nightly build flows [ tools/azure-pipelines/build-apache-repo.yml:18-23]().

```mermaid
graph TB
    subgraph "Pipeline Triggers"
        PR["Pull Request"]
        Push["Branch Push"]
        Schedule["Nightly Cron<br/>0 0 * * *"]
        Manual["Manual Trigger"]
    end
    
    subgraph "Build Stages"
        CI["CI Stage<br/>ci_build"]
        Cron["Cron Stage<br/>cron_build"]
    end
    
    subgraph "CI Build Jobs"
        CICompile["compile_ci<br/>compile_ci.sh"]
        CITest["test_ci<br/>test_controller.sh"]
        CIE2E["e2e_ci<br/>run-nightly-tests.sh"]
        DocsCheck["docs_404_check<br/>docs.sh"]
    end
    
    subgraph "Nightly Build Jobs"
        SnapshotDeploy["Snapshot Deployment<br/>build-nightly-dist.yml"]
        AzureTests["Azure Provider Tests"]
        Hadoop313["Hadoop 3.1.3 Tests"]
        JDK11["JDK 11 Tests"]
        JDK21["JDK 21 Tests"]
        AdaptiveSched["Adaptive Scheduler Tests"]
        PyWheels["Python Wheels<br/>build-python-wheels.yml"]
    end
    
    PR --> CI
    Push --> CI
    Schedule --> Cron
    Manual --> Cron
    
    CI --> CICompile
    CICompile --> CITest
    CICompile --> CIE2E
    CI --> DocsCheck
    
    Cron --> SnapshotDeploy
    Cron --> AzureTests
    Cron --> Hadoop313
    Cron --> JDK11
    Cron --> JDK21
    Cron --> AdaptiveSched
    Cron --> PyWheels
```

**Sources:** `tools/azure-pipelines/build-apache-repo.yml`, `azure-pipelines.yml`, `.github/workflows/nightly.yml`, `tools/ci/test_controller.sh`

---

## Integration and Unit Testing

Flink employs extensive integration testing (IT) and unit testing. For DataStream programs, `TestStreamEnvironment` is used to execute jobs on a `MiniCluster` [flink-test-utils-parent/flink-test-utils/src/main/java/org/apache/flink/streaming/util/TestStreamEnvironment.java:48-48]().

### Checkpointing and Rescaling ITCases
A significant portion of the test suite validates fault tolerance and rescaling:
- **Randomization:** The `TestStreamEnvironment` can randomize configurations like unaligned checkpoints and changelog state to increase test coverage [flink-test-utils-parent/flink-test-utils/src/main/java/org/apache/flink/streaming/util/TestStreamEnvironment.java:145-165]().
- **State Backends:** Tests specifically target different state backends, such as `EmbeddedRocksDBStateBackend` [flink-state-backends/flink-statebackend-rocksdb/src/main/java/org/apache/flink/contrib/streaming/state/EmbeddedRocksDBStateBackend.java:73-73]().
- **Changelog State Backend:** `ChangelogCompatibilityITCase` ensures that jobs can transition between standard and changelog-enabled state backends during recovery.

### Common Test Utilities
The `CommonTestUtils` class in `flink-runtime` provides helper methods for operational checks and resource management during tests. Additionally, the `maven-utils.sh` script provides `collect_coredumps` to gather failure artifacts from the CI environment [tools/ci/maven-utils.sh:47-55]().

**Sources:** `flink-test-utils-parent/flink-test-utils/src/main/java/org/apache/flink/streaming/util/TestStreamEnvironment.java`, `tools/ci/maven-utils.sh`, `flink-state-backends/flink-statebackend-rocksdb/src/main/java/org/apache/flink/contrib/streaming/state/EmbeddedRocksDBStateBackend.java`

---

## End-to-End Testing Framework

End-to-end (E2E) tests validate Flink's behavior in full distributed environments. These tests are defined in the `flink-end-to-end-tests` module.

### E2E Test Execution
The `run-nightly-tests.sh` script serves as the main driver for bash-based E2E tests [flink-end-to-end-tests/run-nightly-tests.sh:1-21](). It categorizes tests into groups:
- **Group 1:** Focuses on stateful operations, including resuming from savepoints and externalized checkpoints [flink-end-to-end-tests/run-nightly-tests.sh:86-115]().
- **Group 2:** Covers functional integrations like SQL, CLI, and PyFlink.

### E2E Shell Utilities
Tests utilize `common.sh` for cluster lifecycle management and configuration manipulation [flink-end-to-end-tests/test-scripts/common.sh:1-18]().
- `set_config_key`: Dynamically modifies `config.yaml` for test scenarios [flink-end-to-end-tests/test-scripts/common.sh:161-166]().
- `create_ha_config`: Configures ZooKeeper-based High Availability for the test environment [flink-end-to-end-tests/test-scripts/common.sh:168-190]().
- `add_optional_lib`: Moves optional jars from `opt/` to `lib/` to enable features like S3 or specific state backends [flink-end-to-end-tests/test-scripts/common.sh:129-132]().

For details, see [End-to-End Testing](#11.1).

**Sources:** `flink-end-to-end-tests/run-nightly-tests.sh`, `flink-end-to-end-tests/test-scripts/common.sh`

---

## API Compatibility Testing

Flink enforces strict backward compatibility for its public APIs. This includes REST API stability and Java/Scala API architecture checks.

### REST API Stability
Stability is verified by comparing the current REST endpoint definitions against JSON snapshots. The `OpenApiSpecGenerator` extracts metadata from `MessageHeaders` to generate these specifications.

### Architecture Tests
ArchUnit-based tests enforce architectural constraints, such as ensuring that internal classes are not exposed in public APIs and verifying that dependencies are correctly shaded.

For details, see [API Compatibility Testing](#11.2).

---

## Quality Checks and Validation

### Compilation and Static Analysis
The `compile.sh` script performs comprehensive validation beyond basic compilation [tools/ci/compile.sh:21-23]():
- **Apache RAT:** Checks for required license headers [tools/ci/compile.sh:72-77]().
- **Scala Suffixes:** `verify_scala_suffixes.sh` ensures that Scala dependencies match the project's Scala version [tools/ci/compile.sh:101-103]().
- **Shading Validation:** `shade.sh` verifies that internal dependencies (e.g., `jsr305`, `commons-io`) are correctly relocated to avoid classpath conflicts [tools/ci/compile.sh:105-112]().
- **Bundled Optional Check:** `verify_bundled_optional.sh` ensures that dependencies intended to be optional are not accidentally bundled as mandatory [tools/ci/compile.sh:97-99]().

### Performance and SQL Validation
- **TPC-DS:** Standardized benchmarks are integrated into the E2E suite via `test_tpcds.sh` [flink-end-to-end-tests/test-scripts/test_tpcds.sh:27-27]().
- **Adaptive Scheduler:** Nightly builds include specific profiles for testing the `AdaptiveScheduler` [tools/azure-pipelines/build-apache-repo.yml:157-165]().

**Sources:** `tools/ci/compile.sh`, `tools/azure-pipelines/build-apache-repo.yml`, `flink-end-to-end-tests/test-scripts/test_tpcds.sh`

---

