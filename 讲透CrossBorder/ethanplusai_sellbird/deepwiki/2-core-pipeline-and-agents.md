<!-- source: DeepWiki mcp.deepwiki.com · repo ethanplusai/sellbird · page 2 Core Pipeline and Agents · fetched 2026-11-17 -->

# Core Pipeline and Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [harvey/cli.py](harvey/cli.py)
- [sellbird/main.py](sellbird/main.py)
- [tests/test_extensions.py](tests/test_extensions.py)
- [tests/test_pipeline.py](tests/test_pipeline.py)

</details>



## Purpose and scope

Sellbird’s core pipeline connects prospect discovery, personalized writing, email sending, and reply handling. This page describes how those stages fit together at a high level; per-agent pages cover their implementation details. [README.md:34-47]() [CLAUDE.md:41-51]()

Sources: [README.md:34-47]() [CLAUDE.md:41-51]()

## Pipeline at a glance

The heartbeat is the recurring coordinator: it checks what work is pending, runs the appropriate pipeline actions, and sleeps between cycles. The project describes a typical cycle as handling replies, writing for prospects without drafts, and leaving emails in the Outbox for approval. [CLAUDE.md:41-51]() [README.md:49-62]()

| Stage | Role in the pipeline | Details |
|---|---|---|
| Scout | Finds companies, gathers information about them, identifies decision-makers, and checks email addresses. | [Discovery and Profiling (Scout)](#2.1) |
| Writer | Creates personalized email sequences from prospect and company information. | [Writer Agent](#2.2) |
| Sender | Manages sending campaigns through the configured mailbox and approval workflow. | [Sender Agent and Outbox](#2.3) |
| Handler | Reads replies, drafts answers, sets aside auto-replies, honors opt-outs, and hands off conversations that need attention. | [Handler Agent and Replies](#2.4) |
| Brain | Provides the LLM provider used for agent reasoning and writing. | [Brain: LLM Providers](#2.5) |

Sources: [README.md:40-47]() [CLAUDE.md:45-57]()

### From user-facing stages to code entities

This diagram connects the natural-language pipeline names to code symbols visible in the supplied files. It is an orientation map, not a complete call graph. [sellbird/main.py:11-23]() [tests/test_pipeline.py:14-19]() [README.md:40-47]()

**Diagram: Pipeline stages and code entry points**

```mermaid
flowchart LR
    userScout["Scout: find and profile prospects"] --> pipeline["sellbird.pipeline"]
    pipeline --> profileStage["run_profile_stage"]
    userWriter["Writer: draft emails"] --> heartbeat["sellbird.main"]
    userSender["Sender: send campaigns"] --> heartbeat
    userHandler["Handler: handle replies"] --> heartbeat
    heartbeat --> brain["sellbird.brain.Brain"]
    heartbeat --> state["sellbird.state.StateManager"]
```

Sources: [sellbird/main.py:11-23]() [README.md:40-47]()

## Heartbeat and work selection

The heartbeat uses current pipeline state to select work. The available implementation excerpt identifies `decide_next_action` as the decision function and describes deterministic priority rules for sending, writing, prospecting, or idling; reply handling runs alongside those actions rather than being selected as a competing action. [sellbird/main.py:154-169]()

The loop also defines operational boundaries, including a cycle timeout and error backoff, and checks quiet hours. These mechanisms help constrain when work runs and prevent a failed or stalled cycle from blocking the loop indefinitely. [sellbird/main.py:48-67]() [sellbird/main.py:70-83]()

Sources: [sellbird/main.py:48-83]() [sellbird/main.py:154-169]()

### Work flow through the heartbeat

The following diagram pairs the user-facing heartbeat steps with names present in the code. It shows the broad relationship between the coordinator, pipeline state, and Scout’s prospecting stages. [sellbird/main.py:11-23]() [sellbird/main.py:154-169]() [tests/test_pipeline.py:1-5]() [tests/test_pipeline.py:131-143]()

**Diagram: Heartbeat coordination and prospecting path**

```mermaid
flowchart TD
    heartbeat["heartbeat"] --> choose["decide_next_action"]
    choose -->| "prospect" | prospecting["run_prospecting"]
    prospecting --> discover["DISCOVER"]
    discover --> profile["PROFILE"]
    profile --> state["StateManager"]
    choose -->| "write_campaign" | writer["Writer"]
    choose -->| "send_campaign" | sender["Sender"]
    heartbeat --> replies["REPLY_READERS"]
    replies --> handler["Handler"]
```

Sources: [sellbird/main.py:66-67]() [sellbird/main.py:154-169]() [tests/test_pipeline.py:1-5]() [tests/test_pipeline.py:131-143]()

## Agents

### Scout

Scout is responsible for building the prospect pool and collecting the information used by later stages. In the prospecting pipeline, discovery and profiling are joined through stored state rather than relying on a hand-off, allowing later runs to resume unfinished profiling. For details, see [Discovery and Profiling (Scout)](#2.1). [tests/test_pipeline.py:1-5]() [tests/test_pipeline.py:131-165]() [README.md:40-43]()

Sources: [tests/test_pipeline.py:1-5]() [tests/test_pipeline.py:131-165]() [README.md:40-43]()

### Writer

Writer generates personalized email sequences using information collected about a prospect and company. The heartbeat considers writing when prospects are ready but have no drafts; the Writer page covers draft modes, prompts, retries, and related behavior. For details, see [Writer Agent](#2.2). [README.md:44]() [README.md:55-60]() [CLAUDE.md:49-50]()

Sources: [README.md:44]() [README.md:55-60]() [CLAUDE.md:49-50]()

### Sender

Sender handles campaign delivery. Sellbird’s documented flow places emails in an Outbox for approval by default, and the heartbeat’s work-selection rules include sending as a distinct action. For details, see [Sender Agent and Outbox](#2.3). [README.md:13-15]() [README.md:55-61]() [sellbird/main.py:160-165]()

Sources: [README.md:13-15]() [README.md:55-61]() [sellbird/main.py:160-165]()

### Handler

Handler processes incoming replies and supports follow-up actions: it drafts answers, sets auto-replies aside, honors opt-outs, and hands off conversations it should not answer alone. Reply readers are grouped as a phase in the heartbeat module. For details, see [Handler Agent and Replies](#2.4). [README.md:45]() [sellbird/main.py:66-67]()

Sources: [README.md:45]() [sellbird/main.py:66-67]()

### Brain

`Brain` is imported by the heartbeat and passed to `decide_next_action`; the project documentation describes Claude CLI and Codex as supported ways to provide model reasoning. Provider behavior and safeguards are covered in [Brain: LLM Providers](#2.5). [sellbird/main.py:11-12]() [sellbird/main.py:154-159]() [CLAUDE.md:55]()

Sources: [sellbird/main.py:11-12]() [sellbird/main.py:154-159]() [CLAUDE.md:55]()

---

