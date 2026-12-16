<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · extra page Docker & Upgrade-Survivor E2E · fetched 2026-11-19 -->

# Docker & Upgrade-Survivor E2E

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/test-lines-allocations/doctor-service-env-quotes.txt](config/test-lines-allocations/doctor-service-env-quotes.txt)
- [docs/cli/doctor/running.md](docs/cli/doctor/running.md)
- [docs/plugins/bundles.md](docs/plugins/bundles.md)
- [scripts/e2e/lib/mcp-docker-custody/scenario.mjs](scripts/e2e/lib/mcp-docker-custody/scenario.mjs)
- [scripts/e2e/lib/mcp-docker-custody/server.cjs](scripts/e2e/lib/mcp-docker-custody/server.cjs)
- [scripts/e2e/lib/update-first-hop-package-fixtures.mjs](scripts/e2e/lib/update-first-hop-package-fixtures.mjs)
- [scripts/e2e/lib/upgrade-survivor/assertions.mjs](scripts/e2e/lib/upgrade-survivor/assertions.mjs)
- [scripts/e2e/lib/upgrade-survivor/diagnostics.d.mts](scripts/e2e/lib/upgrade-survivor/diagnostics.d.mts)
- [scripts/e2e/lib/upgrade-survivor/diagnostics.mjs](scripts/e2e/lib/upgrade-survivor/diagnostics.mjs)
- [scripts/e2e/lib/upgrade-survivor/installed-recovery-cases.d.mts](scripts/e2e/lib/upgrade-survivor/installed-recovery-cases.d.mts)
- [scripts/e2e/lib/upgrade-survivor/installed-recovery-cases.mjs](scripts/e2e/lib/upgrade-survivor/installed-recovery-cases.mjs)
- [scripts/e2e/lib/upgrade-survivor/installed-recovery-command.d.mts](scripts/e2e/lib/upgrade-survivor/installed-recovery-command.d.mts)
- [scripts/e2e/lib/upgrade-survivor/installed-recovery-command.mjs](scripts/e2e/lib/upgrade-survivor/installed-recovery-command.mjs)
- [scripts/e2e/lib/upgrade-survivor/installed-recovery-fault.mjs](scripts/e2e/lib/upgrade-survivor/installed-recovery-fault.mjs)
- [scripts/e2e/lib/upgrade-survivor/installed-recovery-observations.d.mts](scripts/e2e/lib/upgrade-survivor/installed-recovery-observations.d.mts)
- [scripts/e2e/lib/upgrade-survivor/installed-recovery-observations.mjs](scripts/e2e/lib/upgrade-survivor/installed-recovery-observations.mjs)
- [scripts/e2e/lib/upgrade-survivor/installed-recovery-package.d.mts](scripts/e2e/lib/upgrade-survivor/installed-recovery-package.d.mts)
- [scripts/e2e/lib/upgrade-survivor/legacy-operator-restored-index.mjs](scripts/e2e/lib/upgrade-survivor/legacy-operator-restored-index.mjs)
- [scripts/e2e/lib/upgrade-survivor/plugin-registry-redirect.mjs](scripts/e2e/lib/upgrade-survivor/plugin-registry-redirect.mjs)
- [scripts/e2e/lib/upgrade-survivor/run.sh](scripts/e2e/lib/upgrade-survivor/run.sh)
- [scripts/e2e/lib/upgrade-survivor/schema-expectation.mjs](scripts/e2e/lib/upgrade-survivor/schema-expectation.mjs)
- [scripts/e2e/lib/upgrade-survivor/session-archive-proof.mjs](scripts/e2e/lib/upgrade-survivor/session-archive-proof.mjs)
- [scripts/e2e/mcp-docker-custody-docker.sh](scripts/e2e/mcp-docker-custody-docker.sh)
- [scripts/e2e/sandbox-browser-sidecar-docker.sh](scripts/e2e/sandbox-browser-sidecar-docker.sh)
- [scripts/e2e/upgrade-survivor-docker.sh](scripts/e2e/upgrade-survivor-docker.sh)
- [scripts/lib/ci-docker-seed-plan.mts](scripts/lib/ci-docker-seed-plan.mts)
- [scripts/lib/docker-e2e-scenarios.mts](scripts/lib/docker-e2e-scenarios.mts)
- [scripts/lib/docker-e2e-watchdog.mjs](scripts/lib/docker-e2e-watchdog.mjs)
- [scripts/lib/upgrade-survivor-diagnostics.sh](scripts/lib/upgrade-survivor-diagnostics.sh)
- [scripts/perf/update-doctor-generation-measure.ts](scripts/perf/update-doctor-generation-measure.ts)
- [src/agents/agent-bundle-lsp-runtime.ts](src/agents/agent-bundle-lsp-runtime.ts)
- [src/agents/agent-bundle-lsp-runtime.windows-spawn.test.ts](src/agents/agent-bundle-lsp-runtime.windows-spawn.test.ts)
- [src/agents/mcp-docker-command.test.ts](src/agents/mcp-docker-command.test.ts)
- [src/agents/mcp-docker-command.ts](src/agents/mcp-docker-command.ts)
- [src/agents/mcp-docker-custody.ts](src/agents/mcp-docker-custody.ts)
- [src/agents/mcp-docker-recovery.ts](src/agents/mcp-docker-recovery.ts)
- [src/cli/update-cli.candidate-activation.test.ts](src/cli/update-cli.candidate-activation.test.ts)
- [src/cli/update-cli/update-command-database-backup.ts](src/cli/update-cli/update-command-database-backup.ts)
- [src/cli/update-cli/update-command-database-receipts.ts](src/cli/update-cli/update-command-database-receipts.ts)
- [src/cli/update-cli/update-command-database-retention.test.ts](src/cli/update-cli/update-command-database-retention.test.ts)
- [src/cli/update-cli/update-command-database-rollback.test.ts](src/cli/update-cli/update-command-database-rollback.test.ts)
- [src/commands/doctor-bundle-lsp-env.test.ts](src/commands/doctor-bundle-lsp-env.test.ts)
- [src/commands/doctor-bundle-lsp-env.ts](src/commands/doctor-bundle-lsp-env.ts)
- [src/commands/doctor-config-flow.legacy-scan.test.ts](src/commands/doctor-config-flow.legacy-scan.test.ts)
- [src/commands/doctor-config-flow.ts](src/commands/doctor-config-flow.ts)
- [src/commands/doctor-config-preflight.process.test.ts](src/commands/doctor-config-preflight.process.test.ts)
- [src/commands/doctor-engine-selection.ts](src/commands/doctor-engine-selection.ts)
- [src/commands/doctor-heartbeat-model.test.ts](src/commands/doctor-heartbeat-model.test.ts)
- [src/commands/doctor-lint-output.ts](src/commands/doctor-lint-output.ts)
- [src/commands/doctor-maintenance.worker.test.ts](src/commands/doctor-maintenance.worker.test.ts)
- [src/commands/doctor-model-catalog-credentials.test.ts](src/commands/doctor-model-catalog-credentials.test.ts)
- [src/commands/doctor-model-catalog-credentials.ts](src/commands/doctor-model-catalog-credentials.ts)
- [src/commands/doctor-original-capture-admission.ts](src/commands/doctor-original-capture-admission.ts)
- [src/commands/doctor-platform-notes.launchctl-env-overrides.test.ts](src/commands/doctor-platform-notes.launchctl-env-overrides.test.ts)
- [src/commands/doctor-platform-notes.ts](src/commands/doctor-platform-notes.ts)
- [src/commands/doctor-session-sqlite.retirement-performance.test.ts](src/commands/doctor-session-sqlite.retirement-performance.test.ts)
- [src/commands/doctor-session-sqlite.upgrade-survivor.test.ts](src/commands/doctor-session-sqlite.upgrade-survivor.test.ts)
- [src/commands/doctor.warns-state-directory-is-missing.e2e.test.ts](src/commands/doctor.warns-state-directory-is-missing.e2e.test.ts)
- [src/commands/doctor/shared/config-migration-result.ts](src/commands/doctor/shared/config-migration-result.ts)
- [src/commands/doctor/shared/missing-configured-plugin-install.records.ts](src/commands/doctor/shared/missing-configured-plugin-install.records.ts)
- [src/daemon/launchd-service-files.ts](src/daemon/launchd-service-files.ts)
- [src/flows/doctor-config-validation-findings.ts](src/flows/doctor-config-validation-findings.ts)
- [src/flows/doctor-health-contribution-core.ts](src/flows/doctor-health-contribution-core.ts)
- [src/flows/doctor-health-contribution-runners.config.ts](src/flows/doctor-health-contribution-runners.config.ts)
- [src/flows/doctor-health-contribution-runners.gateway.ts](src/flows/doctor-health-contribution-runners.gateway.ts)
- [src/flows/doctor-health-contribution-runners.state.ts](src/flows/doctor-health-contribution-runners.state.ts)
- [src/flows/doctor-health-contribution-types.ts](src/flows/doctor-health-contribution-types.ts)
- [src/flows/doctor-health-contribution-utils.ts](src/flows/doctor-health-contribution-utils.ts)
- [src/flows/doctor-health-contribution.ts](src/flows/doctor-health-contribution.ts)
- [src/flows/doctor-health-contributions-final.ts](src/flows/doctor-health-contributions-final.ts)
- [src/flows/doctor-health-contributions-initial.ts](src/flows/doctor-health-contributions-initial.ts)
- [src/flows/doctor-health-contributions.test.ts](src/flows/doctor-health-contributions.test.ts)
- [src/flows/doctor-health-contributions.ts](src/flows/doctor-health-contributions.ts)
- [src/flows/doctor-health-startup.ts](src/flows/doctor-health-startup.ts)
- [src/flows/doctor-health.ts](src/flows/doctor-health.ts)
- [src/flows/doctor-health.update-budget.test.ts](src/flows/doctor-health.update-budget.test.ts)
- [src/flows/doctor-node-hosting-rehearsal.test.ts](src/flows/doctor-node-hosting-rehearsal.test.ts)
- [src/infra/package-update-swap-contract.ts](src/infra/package-update-swap-contract.ts)
- [src/infra/sqlite-file-generation.ts](src/infra/sqlite-file-generation.ts)
- [src/infra/storage-process-runtime.test-support.ts](src/infra/storage-process-runtime.test-support.ts)
- [src/infra/update-database-generations.test.ts](src/infra/update-database-generations.test.ts)
- [src/infra/update-database-generations.ts](src/infra/update-database-generations.ts)
- [src/infra/update-database-path.ts](src/infra/update-database-path.ts)
- [src/infra/update-doctor-migration-attribution.test.ts](src/infra/update-doctor-migration-attribution.test.ts)
- [src/infra/update-doctor-migration-attribution.ts](src/infra/update-doctor-migration-attribution.ts)
- [src/infra/update-doctor-result.ts](src/infra/update-doctor-result.ts)
- [src/state/native-process-runtime.test-support.ts](src/state/native-process-runtime.test-support.ts)
- [test/e2e/qa-lab/runtime/docker-e2e-lane.fixture.test.ts](test/e2e/qa-lab/runtime/docker-e2e-lane.fixture.test.ts)
- [test/e2e/qa-lab/runtime/docker-e2e-lane.fixture.ts](test/e2e/qa-lab/runtime/docker-e2e-lane.fixture.ts)
- [test/scripts/docker-build-helper.test.ts](test/scripts/docker-build-helper.test.ts)
- [test/scripts/docker-e2e-plan.test.ts](test/scripts/docker-e2e-plan.test.ts)
- [test/scripts/docker-e2e-watchdog.test.ts](test/scripts/docker-e2e-watchdog.test.ts)
- [test/scripts/docker-setup.test.ts](test/scripts/docker-setup.test.ts)
- [test/scripts/targeted-docker-lane-groups.test.ts](test/scripts/targeted-docker-lane-groups.test.ts)
- [test/scripts/upgrade-survivor-acp-metadata.test.ts](test/scripts/upgrade-survivor-acp-metadata.test.ts)
- [test/scripts/upgrade-survivor-assertions.test.ts](test/scripts/upgrade-survivor-assertions.test.ts)
- [test/scripts/upgrade-survivor-candidate-identity.test.ts](test/scripts/upgrade-survivor-candidate-identity.test.ts)
- [test/scripts/upgrade-survivor-config-parking.test.ts](test/scripts/upgrade-survivor-config-parking.test.ts)
- [test/scripts/upgrade-survivor-cron-history.test.ts](test/scripts/upgrade-survivor-cron-history.test.ts)
- [test/scripts/upgrade-survivor-cron-seed.test.ts](test/scripts/upgrade-survivor-cron-seed.test.ts)
- [test/scripts/upgrade-survivor-installed-recovery-diagnostics.test.ts](test/scripts/upgrade-survivor-installed-recovery-diagnostics.test.ts)
- [test/scripts/upgrade-survivor-installed-recovery.test.ts](test/scripts/upgrade-survivor-installed-recovery.test.ts)
- [test/scripts/upgrade-survivor-membership-compat.test.ts](test/scripts/upgrade-survivor-membership-compat.test.ts)
- [test/scripts/upgrade-survivor-migration-order.test.ts](test/scripts/upgrade-survivor-migration-order.test.ts)
- [test/scripts/upgrade-survivor-pending-delivery.test.ts](test/scripts/upgrade-survivor-pending-delivery.test.ts)
- [test/scripts/upgrade-survivor-plugin-registry.test.ts](test/scripts/upgrade-survivor-plugin-registry.test.ts)
- [test/scripts/upgrade-survivor-recovery-phase.test.ts](test/scripts/upgrade-survivor-recovery-phase.test.ts)
- [test/scripts/upgrade-survivor-registry-identity.test.ts](test/scripts/upgrade-survivor-registry-identity.test.ts)
- [test/scripts/upgrade-survivor-restart-fixture.test.ts](test/scripts/upgrade-survivor-restart-fixture.test.ts)
- [test/scripts/upgrade-survivor-schema-expectation.test.ts](test/scripts/upgrade-survivor-schema-expectation.test.ts)
- [test/scripts/upgrade-survivor-update-noop.test.ts](test/scripts/upgrade-survivor-update-noop.test.ts)
- [test/scripts/upgrade-survivor-update-result.test.ts](test/scripts/upgrade-survivor-update-result.test.ts)

</details>



## Purpose and Scope

The Upgrade-Survivor E2E framework verifies that OpenClaw installations upgrade reliably across versions without data loss, broken configurations, or functional regressions [scripts/e2e/upgrade-survivor-docker.sh:6-9](). It runs containerized simulation scenarios within Docker, exercising baseline installations, candidate tarballs or registries, configuration migrations, and SQLite state generation validations [scripts/e2e/lib/upgrade-survivor/run.sh:86-90]().

The scope covers:
* Provisioning an older stability baseline of OpenClaw and configuring isolated runtime environments [scripts/e2e/lib/upgrade-survivor/run.sh:68-90]().
* Tracking database generation receipts and WAL states via `readUpdateDatabaseGenerations` [src/infra/update-database-generations.ts:32-43]() and `runUpdateSqliteMigration` [src/infra/update-doctor-migration-attribution.ts:150-155]().
* Performing an in-place or managed update to a candidate version [scripts/e2e/upgrade-survivor-docker.sh:135-147]().
* Executing post-update validations, `openclaw doctor` health checks [src/flows/doctor-health.ts:49-54](), and recovery assertions [scripts/e2e/lib/upgrade-survivor/assertions.mjs:1-33]().

Sources:
* [scripts/e2e/upgrade-survivor-docker.sh:6-9]()
* [scripts/e2e/lib/upgrade-survivor/run.sh:68-90]()
* [src/infra/update-database-generations.ts:32-43]()
* [src/infra/update-doctor-migration-attribution.ts:150-155]()
* [src/flows/doctor-health.ts:49-54]()

## Core Components

The framework integrates orchestration shell scripts, database generation inspectors, and doctor health flows to execute upgrade verification lanes.

### Baselines and Candidates

The test runner provisions an older stability baseline specified via `OPENCLAW_UPGRADE_SURVIVOR_BASELINE` and updates it to a release candidate (`OPENCLAW_UPGRADE_SURVIVOR_CANDIDATE_SPEC`) [scripts/e2e/lib/upgrade-survivor/run.sh:88-90](). The orchestration script sets up isolated runtime roots, temporary state directories, and mock API credentials [scripts/e2e/lib/upgrade-survivor/run.sh:68-83]().

Sources:
* [scripts/e2e/lib/upgrade-survivor/run.sh:68-90]()

### Configuration Recipes and Doctor Preflight

Configuration recipes establish specific pre-upgrade states. During upgrades, `runDoctorConfigPreflight` [src/commands/doctor-config-flow.ts:69-90]() and `runUpdateSqliteMigration` [src/infra/update-doctor-migration-attribution.ts:150-155]() ensure that customized routing, channel bindings, and SQLite schemas survive format transitions without risking active data [src/infra/update-doctor-result.ts:63-77]().

Sources:
* [src/commands/doctor-config-flow.ts:69-90]()
* [src/infra/update-doctor-migration-attribution.ts:150-155]()
* [src/infra/update-doctor-result.ts:63-77]()

### Systemctl Shims and Restart Recovery

To simulate Linux service supervision without root systemd daemons inside test containers, the framework installs a `systemctl` shim and a Node.js-based manager fixture [scripts/e2e/lib/upgrade-survivor/update-restart-auth.sh:34-103](). It verifies process shutdown and validates database locks before applying updates [test/scripts/upgrade-survivor-recovery-phase.test.ts:112-146]().

Sources:
* [scripts/e2e/lib/upgrade-survivor/update-restart-auth.sh:34-103]()
* [test/scripts/upgrade-survivor-recovery-phase.test.ts:112-146]()

### Scenario Catalogs

Upgrade scenarios are cataloged in test plan modules [scripts/lib/docker-e2e-scenarios.mts:1-30](). Each scenario defines container resource constraints, execution timeouts, state fixtures, and required environment flags [scripts/lib/docker-e2e-scenarios.mts:14-30](). Content-addressed scenario catalogs ensure historical baselines retain their exact verification rules [scripts/lib/docker-e2e-plan.mts:1-18]().

Sources:
* [scripts/lib/docker-e2e-scenarios.mts:1-30]()
* [scripts/lib/docker-e2e-plan.mts:1-18]()

### Assertions and Database Generation Receipts

Post-upgrade assertions inspect database generations, physical state changes, configuration files, and plugin registries [scripts/e2e/lib/upgrade-survivor/assertions.mjs:1-45](). `readUpdateDatabaseGenerations` captures committed and physical database hashes (`UpdateDatabaseGenerations`) to prove state integrity across the upgrade boundary [src/infra/update-database-generations.ts:32-43]().

Sources:
* [scripts/e2e/lib/upgrade-survivor/assertions.mjs:1-45]()
* [src/infra/update-database-generations.ts:32-43]()

## Data Flow and Execution

The execution flow coordinates planning, baseline setup, candidate upgrades, and diagnostics collection:

Title: "Upgrade-Survivor E2E Execution Flow"
```mermaid
graph TD
    A["StartUpgradeSurvivorE2E"] --> B["resolveDockerE2ePlan"];
    B --> C["docker run openclaw-upgrade-survivor-e2e"];
    C --> D["Install Baseline OpenClaw"];
    D --> E["Apply Config Recipes & Seed Data"];
    E --> F["Start Baseline Gateway via systemd-fixture.mjs"];
    F --> G["Validate Baseline State & readUpdateDatabaseGenerations"];
    G --> H["Execute Upgrade to Candidate Spec"];
    H --> I["Restart Gateway & runUpdateSqliteMigration"];
    I --> J["Run Post-Upgrade Assertions assertions.mjs"];
    J --> K["Cleanup Container & Artifacts"];

    subgraph "Code Modules"
        B -.->|"scripts/lib/docker-e2e-plan.mts"| B
        D -.->|"scripts/e2e/upgrade-survivor-docker.sh"| D
        F -.->|"scripts/e2e/lib/upgrade-survivor/update-restart-auth.sh"| F
        H -.->|"scripts/e2e/lib/upgrade-survivor/run.sh"| H
        I -.->|"src/infra/update-doctor-migration-attribution.ts"| I
        J -.->|"scripts/e2e/lib/upgrade-survivor/assertions.mjs"| J
    end
```

Sources:
* [scripts/lib/docker-e2e-plan.mts:1-18]()
* [scripts/e2e/upgrade-survivor-docker.sh:6-9]()
* [scripts/e2e/lib/upgrade-survivor/run.sh:86-90]()
* [src/infra/update-database-generations.ts:32-43]()
* [src/infra/update-doctor-migration-attribution.ts:150-155]()
* [scripts/e2e/lib/upgrade-survivor/assertions.mjs:1-45]()

## Code Entity to System Name Mapping (Orchestration & Lifecycle)

This section maps conceptual upgrade orchestration elements to their codebase entities.

Title: "Orchestration to Code Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Baseline["Baseline Version Specifier"]
        NL_Candidate["Candidate Package Specifier"]
        NL_UpgradeRunner["Upgrade Execution Script"]
        NL_ScenarioCatalog["Scenario & Lane Definitions"]
    end

    subgraph "Code Entity Space"
        CE_BaselineSpec["OPENCLAW_UPGRADE_SURVIVOR_BASELINE"]
        CE_CandidateSpec["OPENCLAW_UPGRADE_SURVIVOR_CANDIDATE_SPEC"]
        CE_RunSH["scripts/e2e/lib/upgrade-survivor/run.sh"]
        CE_DockerE2EScenariosMTS["scripts/lib/docker-e2e-scenarios.mts"]
    end

    NL_Baseline --> CE_BaselineSpec;
    NL_Candidate --> CE_CandidateSpec;
    NL_UpgradeRunner --> CE_RunSH;
    NL_ScenarioCatalog --> CE_DockerE2EScenariosMTS;
```

Sources:
* [scripts/e2e/lib/upgrade-survivor/run.sh:86-90]()
* [scripts/lib/docker-e2e-scenarios.mts:1-30]()

## Code Entity to System Name Mapping (Supervision & Validation)

This section maps supervisory and assertion concepts to their implementation files.

Title: "Supervision and Assertion Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_SystemctlShim["Systemctl Shim & Supervisor"]
        NL_Assertions["Post-Upgrade Assertions Engine"]
        NL_DatabaseGenerations["Database Generations Tracker"]
        NL_DoctorHealthFlow["Doctor Health Flow Runner"]
    end

    subgraph "Code Entity Space"
        CE_UpdateRestartAuth["scripts/e2e/lib/upgrade-survivor/update-restart-auth.sh"]
        CE_AssertionsMJS["scripts/e2e/lib/upgrade-survivor/assertions.mjs"]
        CE_UpdateDatabaseGenerations["src/infra/update-database-generations.ts"]
        CE_DoctorHealthFlow["src/flows/doctor-health.ts"]
    end

    NL_SystemctlShim --> CE_UpdateRestartAuth;
    NL_Assertions --> CE_AssertionsMJS;
    NL_DatabaseGenerations --> CE_UpdateDatabaseGenerations;
    NL_DoctorHealthFlow --> CE_DoctorHealthFlow;
```

Sources:
* [scripts/e2e/lib/upgrade-survivor/update-restart-auth.sh:34-103]()
* [scripts/e2e/lib/upgrade-survivor/assertions.mjs:1-45]()
* [src/infra/update-database-generations.ts:32-43]()
* [src/flows/doctor-health.ts:49-54]()

---

