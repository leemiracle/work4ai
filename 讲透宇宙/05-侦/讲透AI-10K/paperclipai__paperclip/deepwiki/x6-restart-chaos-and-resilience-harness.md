<!-- source: DeepWiki mcp.deepwiki.com · repo paperclipai/paperclip · extra page Restart Chaos and Resilience Harness · fetched 2026-11-19 -->

# Restart Chaos and Resilience Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/plans/2026-11-07-durable-ownership-and-reconciliation.md](doc/plans/2026-11-07-durable-ownership-and-reconciliation.md)
- [doc/plans/2026-11-07-ttft-baseline.md](doc/plans/2026-11-07-ttft-baseline.md)
- [doc/plans/2026-11-11-staging-failures-vs-chaos-coverage.md](doc/plans/2026-11-11-staging-failures-vs-chaos-coverage.md)
- [packages/paperclip-runner/src/live/runnerd-bootstrap-ticket-refresh.test.ts](packages/paperclip-runner/src/live/runnerd-bootstrap-ticket-refresh.test.ts)
- [packages/paperclip-runner/src/live/runnerd-codex-transport-startup-steps.test.ts](packages/paperclip-runner/src/live/runnerd-codex-transport-startup-steps.test.ts)
- [server/src/services/native-runtime/native-run-trace.test.ts](server/src/services/native-runtime/native-run-trace.test.ts)
- [server/src/services/native-runtime/native-run-trace.ts](server/src/services/native-runtime/native-run-trace.ts)
- [server/src/services/native-runtime/native-speed-budgets.test.ts](server/src/services/native-runtime/native-speed-budgets.test.ts)
- [server/src/services/native-runtime/native-speed-budgets.ts](server/src/services/native-runtime/native-speed-budgets.ts)
- [tests/restart-chaos/README.md](tests/restart-chaos/README.md)
- [tests/restart-chaos/class-r.test.ts](tests/restart-chaos/class-r.test.ts)
- [tests/restart-chaos/class-r.ts](tests/restart-chaos/class-r.ts)
- [tests/restart-chaos/config.ts](tests/restart-chaos/config.ts)
- [tests/restart-chaos/daytona-runner-logs.ts](tests/restart-chaos/daytona-runner-logs.ts)
- [tests/restart-chaos/grader.test.ts](tests/restart-chaos/grader.test.ts)
- [tests/restart-chaos/grader.ts](tests/restart-chaos/grader.ts)
- [tests/restart-chaos/journey-matrix.ts](tests/restart-chaos/journey-matrix.ts)
- [tests/restart-chaos/journeys.ts](tests/restart-chaos/journeys.ts)
- [tests/restart-chaos/main.ts](tests/restart-chaos/main.ts)
- [tests/restart-chaos/observer.test.ts](tests/restart-chaos/observer.test.ts)
- [tests/restart-chaos/observer.ts](tests/restart-chaos/observer.ts)
- [tests/restart-chaos/redeploy.ts](tests/restart-chaos/redeploy.ts)
- [tests/restart-chaos/scheduler.test.ts](tests/restart-chaos/scheduler.test.ts)
- [tests/restart-chaos/scheduler.ts](tests/restart-chaos/scheduler.ts)
- [tests/restart-chaos/seed.test.ts](tests/restart-chaos/seed.test.ts)
- [tests/restart-chaos/seed.ts](tests/restart-chaos/seed.ts)
- [tests/restart-chaos/supervisor.ts](tests/restart-chaos/supervisor.ts)
- [tests/restart-chaos/ttft-baseline-stats.test.ts](tests/restart-chaos/ttft-baseline-stats.test.ts)
- [tests/restart-chaos/ttft-baseline-stats.ts](tests/restart-chaos/ttft-baseline-stats.ts)
- [tests/restart-chaos/ttft-baseline.ts](tests/restart-chaos/ttft-baseline.ts)
- [tests/restart-chaos/types.ts](tests/restart-chaos/types.ts)
- [tests/restart-chaos/wave-speed.test.ts](tests/restart-chaos/wave-speed.test.ts)
- [tests/restart-chaos/wave-speed.ts](tests/restart-chaos/wave-speed.ts)
- [tests/restart-chaos/workloads.ts](tests/restart-chaos/workloads.ts)

</details>



The `tests/restart-chaos` harness is an automated control-plane resilience testing system designed to prove that Paperclip can survive sudden process death, network partitions, configuration reloads, and database or storage disruptions without corrupting state, losing durable ownership, or stalling tasks indefinitely [tests/restart-chaos/README.md:1-10](). Unlike mock-heavy unit tests, it spins up an isolated, fully functional Paperclip control plane backed by an embedded Postgres instance, seeds a realistic "Chaos Lab" company, launches real agent tasks via supported adapters (`codex`, `claude`, `opencode`), injects catastrophic faults mid-execution, and grades every task using deterministic T-oracles and rule sets [tests/restart-chaos/README.md:5-10]().

---

## Harness Architecture and Workload Seeding

The chaos harness operates by creating an isolated control-plane instance with its own temporary `PAPERCLIP_HOME`, a dedicated embedded Postgres database, and an assigned loopback port [tests/restart-chaos/README.md:5-10](). 

### Workload Seeding and Task Planning
Workloads represent distinct behavioral profiles for agents, ranging from simple file creation (`A1`) to long-running benchmark tools (`B5`), interactive chat turns (`C1`), governance approvals (`G1`), budget limits (`H1`), and multi-agent contention (`L1`) [tests/restart-chaos/types.ts:33-42]().

The task planning layer (`tests/restart-chaos/scheduler.ts`) combines selected adapters, workloads, triggers, and fault kinds into a deterministic schedule using a seeded pseudo-random number generator [tests/restart-chaos/scheduler.ts:72-118]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
        A["tests/restart-chaos/main.ts"] --> B["tests/restart-chaos/config.ts"]
        B --> C["tests/restart-chaos/scheduler.ts::planTasks"]
        C --> D["tests/restart-chaos/seed.ts::seedChaosLab"]
        D --> E["tests/restart-chaos/supervisor.ts::ChaosSupervisor"]
    end

    subnl ["Natural Language Space"]
        L1["CLI Invocation &

---

