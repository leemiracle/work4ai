<!-- source: DeepWiki mcp.deepwiki.com · repo ethanplusai/sellbird · page 9 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/deliverability.md](docs/deliverability.md)
- [docs/precleared.md](docs/precleared.md)
- [docs/skills-and-agents.md](docs/skills-and-agents.md)
- [harvey/cli.py](harvey/cli.py)
- [sellbird/agents/sender.py](sellbird/agents/sender.py)
- [sellbird/config.py](sellbird/config.py)
- [sellbird/integrations/precleared.py](sellbird/integrations/precleared.py)
- [sellbird/setup.py](sellbird/setup.py)
- [sellbird/state.py](sellbird/state.py)
- [tests/test_compliance_footer.py](tests/test_compliance_footer.py)
- [tests/test_precleared.py](tests/test_precleared.py)
- [tests/test_precleared_free_key.py](tests/test_precleared_free_key.py)
- [tests/test_setup_manual_product.py](tests/test_setup_manual_product.py)
- [tests/test_setup_precleared.py](tests/test_setup_precleared.py)

</details>



## Purpose and Scope

This page provides precise technical definitions for Sellbird-specific terms, architectural concepts, configuration classes, and operational flags. Each term includes its implementation role, data flow context, and exact code pointers to assist developers and operators in navigating the codebase.

---

## 1. Core Architecture and Execution Engine

### Heartbeat
The recurring background execution loop that periodically wakes up (default interval: 15 minutes) to evaluate pipeline state, check for due outbox items, process new replies, and invoke agents (`Scout`, `Writer`, `Sender`, `Handler`).
* **Implementation Role:** Coordinates asynchronous tasks, handles sleep-wake cycles, and manages database state synchronization.
* **Code Pointers:** `sellbird/agents/sender.py:96-136` [sellbird/agents/sender.py:96-136]()

### Tick Step
An individual evaluation unit or execution iteration within a heartbeat cycle. A single tick determines whether to draft campaigns, drain the outbox, poll mailboxes, or sleep.
* **Implementation Role:** Prevents race conditions and paces background tasks to avoid hitting rate limits or CPU spikes.
* **Code Pointers:** `sellbird/state.py:1-40` [sellbird/state.py:1-40]()

### SELLBIRD_HOME
The local workspace directory root where Sellbird stores its SQLite database (`data/sellbird.db`), configuration files (`sellbird.yaml`), logs, and persistent state.
* **Implementation Role:** Ensures a fully local-first architecture where all user data, campaigns, and memory remain isolated on the operator's machine.
* **Code Pointers:** `sellbird/paths.PROJECT_ROOT` [sellbird/state.py:26-30]()

### Brain
The LLM abstraction layer that connects Sellbird to external AI transports such as the Claude Code CLI or OpenAI Codex CLI. It manages prompt isolation, tool stripping, and quota accounting without requiring API keys.
* **Implementation Role:** Encapsulates prompt dispatch, ensures prompt injection defenses, and executes calls in private text-only catalog copies.
* **Code Pointers:** `sellbird/brain.py:1-50` [sellbird/config.py:1-25]()

### OurText (`read_user_text`)
The text input utility and prompting interface used to read markdown knowledge bases, user prompts, and website content while fencing untrusted input against prompt injection.
* **Implementation Role:** Sanitizes external web crawl data and email replies so that malicious payloads cannot hijack agent execution.
* **Code Pointers:** `sellbird/textio.py:1-30` [sellbird/config.py:15-16]()

```mermaid
graph TD
    A["HeartbeatLoop"] --> B["TickStepExecution"]
    B --> C["BrainTransport"]
    C --> D["OurTextSanitization"]
    D --> E["DatabaseStorage sellbird.db"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```
*Sources: `sellbird/agents/sender.py:96-136` [], `sellbird/state.py:1-40` [], `sellbird/textio.py:1-30` []*

---

## 2. Discovery, Targeting, and Knowledge

### ICP (Ideal Customer Profile)
The target audience specification defined in configuration, containing target industries, company size ranges, titles, geographic coordinates, and hiring signals.
* **Implementation Role:** Directs the `Scout` agent during web searches and local listings queries to discover matching businesses.
* **Code Pointers:** `sellbird/config.py:68-88` [sellbird/config.py:68-88]()

### Signals
Specific, verifiable business facts collected by reading company websites or checking local listings (e.g., presence of online booking widgets, active ad spending, current tech stack, or job openings).
* **Implementation Role:** Forms the objective basis for personalization. **Sellbird proposes; the user confirms** signals before prospecting begins.
* **Code Pointers:** `sellbird/config.py:59-67` [sellbird/config.py:59-67]()

### Cohort
A filtered subset of prospects or companies generated by executing a query over user-confirmed signals and ICP parameters.
* **Implementation Role:** Drives export lists (`sellbird export`) and targeted outreach campaigns without acting as a black-box model.
* **Code Pointers:** `sellbird/state.py:21-25` [sellbird/state.py:21-25]()

### Skills
Markdown-driven behavioral instructions stored in `skills/*.md` that provide agents with domain expertise, sales frameworks, objection-handling strategies, and signal playbooks.
* **Implementation Role:** Injected dynamically into agent prompts to guide copywriting and handling logic.
* **Code Pointers:** `CLAUDE.md:1-20` [CLAUDE.md:1-20]()

```mermaid
graph TD
    A["ICPConfig"] --> B["ScoutDiscovery"]
    B --> C["SignalsCatalog"]
    C --> D["CohortFiltering"]
    D --> E["SkillsInjection"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```
*Sources: `sellbird/config.py:68-88` [], `sellbird/state.py:21-25` [], `CLAUDE.md:1-20` []*

---

## 3. Drafting and Content Logic

### Tip
A concrete, specific finding or observation about a company discovered during research (e.g., a specific line from their homepage or an open engineering role) that the Writer uses as the anchor for the first email.
* **Implementation Role:** Eliminates generic AI-sounding cold emails by anchoring the pitch to verifiable, real-world data points.
* **Code Pointers:** `CHANGELOG.md:12-20` [CHANGELOG.md:12-20]()

### no_tip
A classification marker assigned to prospects who lack sufficient concrete findings or site facts to build a valid tip when `writer.require_tip` is enabled.
* **Implementation Role:** Prevents the writer from drafting empty or fabricated hooks. Instead of looping continuously in `new` status, these prospects are marked `no_tip` and surfaced in the dashboard as "Nothing to write about yet".
* **Code Pointers:** `CHANGELOG.md:12-20` [CHANGELOG.md:12-20]()

```mermaid
graph TD
    A["ProspectWebsiteCrawl"] --> B{"HasFinding?"}
    B -- Yes --> C["TipGenerated"]
    B -- No --> D["MarkedNoTip"]
    C --> E["WriterDraftSequence"]
    D --> F["DashboardNoticeNothingToWrite"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Sources: `CHANGELOG.md:12-20` []*

---

## 4. Outbox, Review, and Operation Modes

### Outbox
The local staging database table (`outbox`) where generated email steps, follow-ups, and draft replies wait prior to transmission.
* **Implementation Role:** Acts as the central transactional buffer enforcing approval workflows, pacing delays, and pre-send validations.
* **Code Pointers:** `sellbird/agents/sender.py:1-12` [sellbird/agents/sender.py:1-12]()

### Desk
The dashboard UI view and backend review queue where operators inspect, edit, approve, or reject staged messages in the Outbox.
* **Implementation Role:** Provides human-in-the-loop governance over automated outreach.
* **Code Pointers:** `README.md:30-45` [README.md:30-45]()

### Autopilot
An operational mode where approved or qualified messages drain automatically without requiring manual human confirmation for each item.
* **Implementation Role:** Streamlines sending while retaining safety tripwires (e.g., holding phone numbers or money requests for review).
* **Code Pointers:** `CHANGELOG.md:71-78` [CHANGELOG.md:71-78]()

### Copilot
The default human-in-the-loop operational mode where generated drafts enter the Outbox with status `pending_review`, requiring explicit operator approval before sending.
* **Implementation Role:** Ensures complete human oversight over initial campaign deployments and custom replies.
* **Code Pointers:** `sellbird/agents/sender.py:1-11` [sellbird/agents/sender.py:1-11]()

### Hold
A transitional state where an outbox item or prospect is temporarily paused due to missing configuration, unknown pre-send verification verdicts, or safety rule triggers.
* **Implementation Role:** Prevents risky emails from sending prematurely while keeping items visible in the Outbox for resolution.
* **Code Pointers:** `sellbird/agents/sender.py:31-42` [sellbird/agents/sender.py:31-42]()

### Kill Switch
A global sending pause flag (`sending_paused`) that immediately halts all outbox draining across all mailboxes.
* **Implementation Role:** Provides an instant emergency stop for outreach operations via the CLI or dashboard.
* **Code Pointers:** `sellbird/agents/sender.py:68-71` [sellbird/agents/sender.py:68-71]()

```mermaid
graph TD
    A["DraftGenerated"] --> B{"Mode?"}
    B -- Copilot --> C["StatusPendingReview DeskQueue"]
    B -- Autopilot --> D["StatusApproved OutboxQueue"]
    C --> E["OperatorReviewApproval"]
    D --> F{"KillSwitchActive?"}
    E --> F
    F -- Yes --> G["HoldStatePaused"]
    F -- No --> H["SenderDrainExecution"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
*Sources: `sellbird/agents/sender.py:1-12` [], `sellbird/agents/sender.py:31-42` [], `CHANGELOG.md:71-78` []*

---

## 5. Channels and Sending Infrastructure

### Native Provider
Direct mail provider drivers implemented within Sellbird for Gmail (OAuth), Microsoft 365 (Graph API OAuth), and standard SMTP/IMAP.
* **Implementation Role:** Handles sending and reading replies natively without relying on third-party orchestrators.
* **Code Pointers:** `sellbird/agents/sender.py:30-31` [sellbird/agents/sender.py:30-31]()

### Instantly
The legacy cold email platform integration supported via `InstantlyClient` using API keys for external campaign synchronization.
* **Implementation Role:** Allows operators using Instantly's infrastructure to push campaigns while maintaining local contact management.
* **Code Pointers:** `sellbird/agents/sender.py:29` [sellbird/agents/sender.py:29]()

### Warmup Ramp
A scheduling configuration (`WarmupConfig`) that restricts cold email volume for a new domain or mailbox by enforcing a minimum number of quiet days followed by a gradual daily increase.
* **Implementation Role:** Protects sending reputation and prevents newly connected mailboxes from being flagged as spam.
* **Code Pointers:** `sellbird/config.py:89-105` [sellbird/config.py:89-105]()

### Send Window
Time-of-day and weekday constraints (`SendWindowConfig`) ensuring cold emails go out only during business hours (e.g., 08:00 to 17:00, weekdays only) in each recipient's local time zone.
* **Implementation Role:** Improves deliverability and recipient response rates by respecting local working hours.
* **Code Pointers:** `sellbird/config.py:159-175` [sellbird/config.py:175-180]()

```mermaid
graph TD
    A["SenderAgent"] --> B{"Provider Type?"}
    B -- Native --> C["Gmail / M365 / SMTP Driver"]
    B -- Legacy --> D["InstantlyClient API"]
    C --> E["WarmupConfig Ramp Check"]
    E --> F["SendWindowConfig Local Time Check"]
    F --> G["OutboxDrainDispatch"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
*Sources: `sellbird/config.py:89-105` [], `sellbird/config.py:159-175` [], `sellbird/agents/sender.py:29-31` []*

---

## 6. Safety and Compliance

### Precleared
An optional per-recipient compliance check integration (`PreclearedClient`) that verifies regional cold-email legality (such as GDPR, PECR, or CASL rules) prior to dispatch.
* **Implementation Role:** Queries external legal rules based on sender and recipient jurisdictions to ensure regulatory compliance.
* **Code Pointers:** `sellbird/agents/sender.py:31-33` [sellbird/agents/sender.py:31-33]()

### Clearance
The verdict returned by pre-send gates and compliance checks (e.g., `ok_to_email`, `consent_needed`) that dictates whether an outbox item is permitted to send.
* **Implementation Role:** Blocks unauthorized or non-compliant emails from leaving the Outbox.
* **Code Pointers:** `tests/test_precleared.py:41-64` [tests/test_precleared.py:41-64]()

### Suppressions
Do-Not-Contact (DNC) lists, global opt-out records, and domain blocklists enforced across all outbound messaging.
* **Implementation Role:** Guarantees that opted-out prospects or competitors are permanently excluded from campaigns and exports.
* **Code Pointers:** `docs/deliverability.md:9-10` [docs/deliverability.md:9-10]()

### Fingerprint
Caching identifiers and checksum metadata used to track pre-send validation verdicts and avoid redundant external API calls for identical recipient-sender pairings.
* **Implementation Role:** Optimizes performance and rate limits during high-volume outbox processing.
* **Code Pointers:** `sellbird/agents/sender.py:116-120` [sellbird/agents/sender.py:116-120]()

```mermaid
graph TD
    A["OutboxItemReady"] --> B["PreclearedClientCheck"]
    B --> C{"Clearance Verdict?"}
    C -- ok_to_email --> D["FingerprintCacheCheck"]
    C -- consent_needed --> E["HoldItemReview"]
    D --> F["SuppressionsDNCValidation"]
    F --> G["FinalSendTransmission"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
*Sources: `sellbird/agents/sender.py:31-33` [], `sellbird/agents/sender.py:116-120` [], `tests/test_precleared.py:41-64` [], `docs/deliverability.md:9-10` []*