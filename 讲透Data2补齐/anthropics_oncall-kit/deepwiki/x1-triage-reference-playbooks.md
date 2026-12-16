<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/oncall-kit · extra page Triage Reference Playbooks · fetched 2026-11-22 -->

# Triage Reference Playbooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/triage/references/deploy-rollout.md](skills/triage/references/deploy-rollout.md)
- [skills/triage/references/merge-queue.md](skills/triage/references/merge-queue.md)
- [skills/triage/references/runner-infra.md](skills/triage/references/runner-infra.md)
- [skills/triage/references/test-failures.md](skills/triage/references/test-failures.md)

</details>



## Purpose and scope

This page describes the four reference files under `skills/triage/references/`: `test-failures.md`, `merge-queue.md`, `runner-infra.md`, and `deploy-rollout.md`. They are worked examples, not team-specific incident evidence: the first three describe fictional webshop-CI scenarios, and `deploy-rollout.md` explicitly says its example content should be replaced. The references show a structure for symptom-led investigation and for carrying incident-derived knowledge forward. [skills/triage/references/test-failures.md:4-11]() [skills/triage/references/merge-queue.md:4-10]() [skills/triage/references/runner-infra.md:4-10]() [skills/triage/references/deploy-rollout.md:4-13]()

The files connect failure-class names used by responders—such as “test failures” and “runner infrastructure”—to investigation steps, evidence sources, correlations, and escalation guidance. The files also point readers to `lessons.md` for class-tagged history and to `ONCALL.md` for page-severity criteria. [skills/triage/references/test-failures.md:20-34]() [skills/triage/references/test-failures.md:48-59]() [skills/triage/references/merge-queue.md:44-54]() [skills/triage/references/runner-infra.md:46-58]()

Sources: [skills/triage/references/test-failures.md:4-11]() [skills/triage/references/merge-queue.md:4-10]() [skills/triage/references/runner-infra.md:4-10]() [skills/triage/references/deploy-rollout.md:4-13]()

## Playbook lifecycle: examples, incident history, and replacement

The references are intended as replaceable scaffolds. `test-failures.md` says Mine drafts real references from the team’s incident history in the same structure; `merge-queue.md` and `runner-infra.md` describe that structure as Symptoms, First checks, Correlation table with provenance, Known causes, and Escalation. Both also say to delete a reference if the team does not have that failure class. [skills/triage/references/test-failures.md:6-11]() [skills/triage/references/merge-queue.md:6-10]() [skills/triage/references/runner-infra.md:6-10]()

`deploy-rollout.md` illustrates a later growth stage: it describes itself as what a reference can look like after a quarter of incidents and says lessons graduate from `lessons.md` into the reference by PR. Its extracted-rules section is identified as the part of the structure where hard-won class lessons accumulate. [skills/triage/references/deploy-rollout.md:6-13]()

### Diagram: from failure-class language to reference files

Sources: [skills/triage/references/test-failures.md:4-11]() [skills/triage/references/merge-queue.md:4-10]() [skills/triage/references/runner-infra.md:4-10]() [skills/triage/references/deploy-rollout.md:4-13]()

```mermaid
flowchart LR
    A["Test failures"] --> B["test-failures.md"]
    C["Merge queue stalled"] --> D["merge-queue.md"]
    E["Runner infrastructure"] --> F["runner-infra.md"]
    G["Deploy rollout"] --> H["deploy-rollout.md"]
    I["Incident history"] --> J["Mine phase drafts real references"]
    J --> B
    J --> D
    J --> F
    K["lessons.md entries"] --> L["PR-grown extracted rules"]
    L --> H
```

## Shared playbook structure

The three medium-shape examples use a common investigation layout. Symptoms describe observable signals; First checks are ordered and tell the responder when to stop once the timeline explains the symptom; Correlation tables associate combined observations with likely explanations and next steps; Known causes point to class-tagged `lessons.md` entries; Escalation gives severity or routing guidance. [skills/triage/references/test-failures.md:13-20]() [skills/triage/references/test-failures.md:36-59]() [skills/triage/references/merge-queue.md:12-19]() [skills/triage/references/merge-queue.md:35-54]() [skills/triage/references/runner-infra.md:12-19]() [skills/triage/references/runner-infra.md:36-58]()

| Section | Role in the references |
|---|---|
| Symptoms | Names the failure-class signals that should trigger investigation. [skills/triage/references/test-failures.md:13-18]() [skills/triage/references/merge-queue.md:12-17]() [skills/triage/references/runner-infra.md:12-17]() |
| First checks | Orders initial scope, timeline, and log checks; each reference says to stop when the timeline explains the symptom. [skills/triage/references/test-failures.md:20-34]() [skills/triage/references/merge-queue.md:19-33]() [skills/triage/references/runner-infra.md:19-34]() |
| Correlation table | Turns a combination of observations into an interpretation and recommended next step; example rows include incident provenance and, in some cases, an unverified marker. [skills/triage/references/test-failures.md:36-46]() [skills/triage/references/merge-queue.md:35-42]() [skills/triage/references/runner-infra.md:36-44]() |
| Known causes | Directs the responder to check `lessons.md` for entries tagged with the failure class. [skills/triage/references/test-failures.md:48-51]() [skills/triage/references/merge-queue.md:44-46]() [skills/triage/references/runner-infra.md:46-48]() |
| Escalation | Distinguishes page-level cases from business-hours communication and gives an expected resolution window for selected hypotheses. [skills/triage/references/test-failures.md:53-59]() [skills/triage/references/merge-queue.md:48-54]() [skills/triage/references/runner-infra.md:50-58]() |

Sources: [skills/triage/references/test-failures.md:13-59]() [skills/triage/references/merge-queue.md:12-54]() [skills/triage/references/runner-infra.md:12-58]()

## First checks and evidence discipline

The first-check lists emphasize scoping and timeline reconstruction before settling on a cause. For test failures, the reference scopes failure rate by pipeline, compares the preceding two hours of changes, checks whether tests were silently skipped, and asks for a full representative failure log rather than only a summary. It warns that infrastructure failures can resemble test failures. [skills/triage/references/test-failures.md:20-34]()

For merge-queue symptoms, the checks distinguish increasing queue depth with normal throughput from a true throughput stall, inspect the head PR, review changes in the relevant window, and check whether an apparent slowdown is simply a merge wave. The reference cautions that an unfinished trunk build does not establish that the build is healthy. [skills/triage/references/merge-queue.md:19-33]()

For runner infrastructure, the checks first separate a single unhealthy runner class from a fleet-wide issue, then inspect provider provisioning errors, relevant runner-image or pool changes, and a full log from a dead job. The reference notes that OOM and disk-full failures can be mistaken for test failures or runner flakiness. [skills/triage/references/runner-infra.md:19-34]()

The deploy reference starts with the change timeline and the symptom’s onset minute, then distinguishes service regressions from deploy-system health, checks receiver-side access logs for communication failures, investigates whether automation overwrote a manual fix, and reads a full failed-deploy log. [skills/triage/references/deploy-rollout.md:25-54]()

Sources: [skills/triage/references/test-failures.md:20-34]() [skills/triage/references/merge-queue.md:19-33]() [skills/triage/references/runner-infra.md:19-34]() [skills/triage/references/deploy-rollout.md:25-54]()

## Class-specific reference content

### `test-failures.md`

The symptom set covers failures across unrelated PRs, tests that silently stop running, elevated flakiness in a single test, and disagreement between local and pipeline results. Its correlation examples include a changed skip/filter configuration associated with falling executed-test counts, shared runner-image or dependency updates associated with simultaneous failures, and wall-clock or network dependence associated with CI-only failures. The example file marks one runner-class correlation as unverified. [skills/triage/references/test-failures.md:13-18]() [skills/triage/references/test-failures.md:41-46]()

Escalation guidance distinguishes broad failures that block merges from a single-test flake: the former is described as page-severity per `ONCALL.md`, while the latter is a business-hours owner ping. The reference gives about 30 minutes as the expected recovery window for filter/config reverts and says to return to first checks if the executed count does not recover. [skills/triage/references/test-failures.md:53-59]()

Sources: [skills/triage/references/test-failures.md:13-18]() [skills/triage/references/test-failures.md:41-46]() [skills/triage/references/test-failures.md:53-59]()

### `merge-queue.md`

The symptoms include growing queue depth, elevated wait time, an empty queue with no target-branch progress, and a repeatedly evicted PR. Correlation rows distinguish a stuck head PR from runner-capacity issues, downstream post-merge pipeline failures, and rebase churn. The runner-capacity row explicitly directs the responder to `runner-infra.md` rather than tuning the queue. [skills/triage/references/merge-queue.md:12-17]() [skills/triage/references/merge-queue.md:35-42]()

Escalation guidance treats a fully stalled, growing queue as page-severity per `ONCALL.md`, but describes elevated wait during a visible merge wave as a morning-log item rather than a page. It gives approximately one queue cycle, or 15 minutes, to see the queue drain after evicting a stuck head. [skills/triage/references/merge-queue.md:48-54]()

Sources: [skills/triage/references/merge-queue.md:12-17]() [skills/triage/references/merge-queue.md:35-42]() [skills/triage/references/merge-queue.md:48-54]()

### `runner-infra.md`

The symptom set includes jobs that do not start, jobs that die mid-run, a single unhealthy runner class, and provider capacity errors. Its correlations distinguish scheduler assignment problems from unavailable machine types, image-related OOMs, and jobs terminated around a recurring cron schedule. [skills/triage/references/runner-infra.md:12-17]() [skills/triage/references/runner-infra.md:36-44]()

Escalation guidance describes all runner classes being down, or queue age blocking every merge, as page-severity per `ONCALL.md`. A provider stockout is described as a business-hours ping with status communication; the reference notes that paging will not create unavailable machines. It gives approximately one pool recycle, or 20 minutes, to assess an image-pin hypothesis. [skills/triage/references/runner-infra.md:50-58]()

Sources: [skills/triage/references/runner-infra.md:12-17]() [skills/triage/references/runner-infra.md:36-44]() [skills/triage/references/runner-infra.md:50-58]()

### `deploy-rollout.md`

The visible symptom list covers stuck deploys, post-rollout error-rate or latency regressions, deploy-notification silence, manual fixes that disappear, and rollout ramps that stall or behave differently between canary and full rollout. Its first checks include reading the `deploys` feed and `flags` history together, checking deploy-system health and queue state, examining receiver logs, and checking whether automation reapplied a template over a manual change. [skills/triage/references/deploy-rollout.md:15-23]() [skills/triage/references/deploy-rollout.md:25-54]()

The visible portion of its correlation table records examples involving an untested sender path, a receiver seeing an unexpected proxy or impersonation identity, template automation undoing a manual fix, stale or incomplete reads, a consumer reading one dead-pod metric series, a flag ramp overlapping a regression, missing rollout-gate data, policy rejection, retries that do not constitute a fix, and incorrectly dated onset. Rows include incident provenance and some identify observations as unverified. [skills/triage/references/deploy-rollout.md:56-69]()

Sources: [skills/triage/references/deploy-rollout.md:15-23]() [skills/triage/references/deploy-rollout.md:25-54]() [skills/triage/references/deploy-rollout.md:56-69]()

## Correlation tables: interpretation and provenance

The correlation tables encode conditional guidance: a row pairs “If you see” evidence with another observation, states what the combination usually means, and recommends a next step. The test, merge-queue, and runner-infra references explicitly describe their rows as mined, while the test reference specifically says rows marked unverified are hypotheses rather than conclusions. [skills/triage/references/test-failures.md:36-46]() [skills/triage/references/merge-queue.md:35-42]() [skills/triage/references/runner-infra.md:36-44]()

The examples attach incident identifiers and recurrence counts to rows, and some rows carry an `unverified` marker. In the deploy reference, the table similarly records counts and incident identifiers, with an additional note for an unverified observation. These are example provenance annotations, not evidence about another team’s systems. [skills/triage/references/test-failures.md:41-46]() [skills/triage/references/merge-queue.md:39-42]() [skills/triage/references/runner-infra.md:40-44]() [skills/triage/references/deploy-rollout.md:60-69]()

Sources: [skills/triage/references/test-failures.md:36-46]() [skills/triage/references/merge-queue.md:35-42]() [skills/triage/references/runner-infra.md:36-44]() [skills/triage/references/deploy-rollout.md:56-69]()

## Class routing and the boundary between related failures

The references show that the class names are investigation routes, not necessarily isolated root causes. A test-flakiness correlation can route to the runner-infra owner; a merge-queue wait-time correlation can route to `runner-infra.md`; and a deploy regression requires considering a simultaneous flag ramp rather than attributing the change to the deploy alone. [skills/triage/references/test-failures.md:43-46]() [skills/triage/references/merge-queue.md:39-42]() [skills/triage/references/deploy-rollout.md:56-69]()

### Diagram: symptoms and cross-reference routes to code entities

Sources: [skills/triage/references/test-failures.md:41-46]() [skills/triage/references/merge-queue.md:35-42]() [skills/triage/references/runner-infra.md:46-58]() [skills/triage/references/deploy-rollout.md:56-69]()

```mermaid
flowchart LR
    A["One test flaking >10%"] --> B["test-failures.md"]
    B --> C["runner-infra owner"]
    D["Wait time elevated across the board"] --> E["merge-queue.md"]
    E --> F["runner-infra.md"]
    G["Post-deploy regression"] --> H["deploy-rollout.md"]
    H --> I["flags history"]
    H --> J["deploys feed"]
    K["Class-tagged known causes"] --> L["lessons.md"]
    B --> L
    E --> L
    F --> L
```

Sources: [skills/triage/references/test-failures.md:41-51]() [skills/triage/references/merge-queue.md:35-46]() [skills/triage/references/deploy-rollout.md:25-32]() [skills/triage/references/deploy-rollout.md:56-69]()

## Replacing the examples with mined playbooks

The references describe Mine as the phase that drafts team-specific playbooks from incident history. The documented target structure for `merge-queue.md` and `runner-infra.md` is Symptoms, First checks, a Correlation table with provenance on every row, Known causes, and Escalation. The test-failures reference says the Mine phase drafts real references in the same structure. [skills/triage/references/merge-queue.md:6-10]() [skills/triage/references/runner-infra.md:6-10]() [skills/triage/references/test-failures.md:6-11]()

The practical replacement boundary is explicit: the example content is fictional and should be replaced, and a reference should be deleted if the team does not have that failure class. The deploy reference adds a progression model in which lessons accumulate into class rules by PR; it says the reusable part is the structure of the extracted-rules section, not the fictional incidents themselves. [skills/triage/references/test-failures.md:6-11]() [skills/triage/references/merge-queue.md:6-10]() [skills/triage/references/runner-infra.md:6-10]() [skills/triage/references/deploy-rollout.md:6-13]()

Sources: [skills/triage/references/test-failures.md:6-11]() [skills/triage/references/merge-queue.md:6-10]() [skills/triage/references/runner-infra.md:6-10]() [skills/triage/references/deploy-rollout.md:6-13]()

---

