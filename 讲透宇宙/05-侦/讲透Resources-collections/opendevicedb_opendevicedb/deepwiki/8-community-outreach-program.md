<!-- source: DeepWiki mcp.deepwiki.com · repo opendevicedb/opendevicedb · page 8 Community Outreach Program · fetched 2026-11-16 -->

# Community Outreach Program

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/outreach/README.md](docs/outreach/README.md)
- [docs/outreach/log.json](docs/outreach/log.json)
- [docs/outreach/manual-posting.md](docs/outreach/manual-posting.md)
- [docs/outreach/messages/2026-11-04/awesome-embedded-iot-security-fkie-pr.md](docs/outreach/messages/2026-11-04/awesome-embedded-iot-security-fkie-pr.md)
- [docs/outreach/messages/2026-11-04/colmap.md](docs/outreach/messages/2026-11-04/colmap.md)
- [docs/outreach/messages/2026-11-04/flashrom-developers.md](docs/outreach/messages/2026-11-04/flashrom-developers.md)
- [docs/outreach/messages/2026-11-04/hydrabus.md](docs/outreach/messages/2026-11-04/hydrabus.md)
- [docs/outreach/messages/2026-11-04/inav-source-followup.md](docs/outreach/messages/2026-11-04/inav-source-followup.md)
- [docs/outreach/messages/2026-11-04/openmvs.md](docs/outreach/messages/2026-11-04/openmvs.md)
- [docs/outreach/messages/2026-11-04/printalyzer-derek-konigsberg.md](docs/outreach/messages/2026-11-04/printalyzer-derek-konigsberg.md)
- [docs/outreach/messages/2026-11-04/pslab-fossasia.md](docs/outreach/messages/2026-11-04/pslab-fossasia.md)
- [docs/outreach/messages/2026-11-04/qmk.md](docs/outreach/messages/2026-11-04/qmk.md)
- [docs/outreach/messages/2026-11-04/sensor-watch.md](docs/outreach/messages/2026-11-04/sensor-watch.md)
- [docs/outreach/messages/2026-11-10/qcodes.md](docs/outreach/messages/2026-11-10/qcodes.md)
- [docs/outreach/research.md](docs/outreach/research.md)

</details>



The Community Outreach Program (`docs/outreach`) serves as the persistent operational journal for OpenDeviceDB adoption work, upstream communication, and community research [docs/outreach/README.md:1-3]. Its primary purpose is to prevent duplicate efforts, maintain transparent records of project contact, enforce strict data-privacy filters, and establish unambiguous status semantics for every outreach action [docs/outreach/README.md:3-10, docs/outreach/log.json:6-20]. 

This page provides a high-level overview of the outreach architecture, privacy enforcement policies, and status models. For granular details on tracking logs and historical messages, see the child pages below:
- For ledger lifecycles, research notes, and manual posting guidelines, see [Outreach Ledger and Research Process](#8.1).
- For historical message archives by date and upstream integrations (such as fwupd, QMK, and liquidctl), see [Message Archive and Upstream Contributions](#8.2).

## Outreach Architecture and Privacy Rules

The outreach subsystem is organized around a core journal [`docs/outreach/README.md`](), a structured machine-readable contact log [`docs/outreach/log.json`](), research candidate summaries [`docs/outreach/research.md`](), manual posting guides [`docs/outreach/manual-posting.md`](), and a date-partitioned message archive [`docs/outreach/messages/`](). 

To protect personal privacy and comply with strict AI-policy and data-minimization standards, the outreach framework enforces a rigorous boundary: only public project contacts and outgoing professional messages are tracked [docs/outreach/log.json:6-6]. All mailbox identifiers, mail headers, confirmation tokens, physical addresses, phone numbers, and private correspondence are strictly excluded from the repository [docs/outreach/log.json:6-6].

```mermaid
graph TD
    A["OutreachRoot"] --> B["README.md"]
    A --> C["log.json"]
    A --> D["research.md"]
    A --> E["manual-posting.md"]
    A --> F["messages/"]
    
    B --> G["PersistentJournal"]
    C --> H["ContactRegister"]
    D --> I["CommunityAnalysis"]
    E --> J["ManualChannels"]
    F --> K["ArchiveByDate"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [docs/outreach/README.md:1-9](), [docs/outreach/log.json:1-33]()

## Status Semantics and Lifecycle Management

To avoid exaggerating community engagement or conflating an automated notification with human adoption, `docs/outreach/log.json` defines rigid status semantics for every entry [docs/outreach/log.json:7-20]. A sent message is never assumed to be read, a moderation hold is not a publication, and an automatic acknowledgement is never categorized as a substantive response [docs/outreach/README.md:12-15].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LS1["OutgoingMessageSent"]
        LS2["ModerationQueue"]
        LS3["CommunityResponse"]
    end

    subgraph "CodeEntitySpace"
        CS1["log.json : status=sent"]
        CS2["log.json : status=held_for_moderation"]
        CS3["log.json : status=substantive_response_received"]
        CS4["README.md : ContactRegister"]
    end

    LS1 --> CS1
    LS2 --> CS2
    LS3 --> CS3
    CS1 --> CS4
    CS2 --> CS4
    CS3 --> CS4

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [docs/outreach/log.json:7-20](), [docs/outreach/README.md:12-53]()

The defined statuses distinguish between simple transmission, moderation states, and active human interactions, providing clear guardrails for automated agents and human maintainers alike [docs/outreach/log.json:7-20].

Sources: [docs/outreach/log.json:1-20](), [docs/outreach/README.md:1-15]()

## Child Pages Overview

The documentation for the Community Outreach Program branches into two detailed child topics:

- **[Outreach Ledger and Research Process](#8.1)**: Explains the structure of `log.json`, the lifecycle of outreach statuses, candidate research notes in `research.md`, the persistent journal in `README.md`, manual-posting tracking in `manual-posting.md`, and compliance categories for AI-assisted operations.
- **[Message Archive and Upstream Contributions](#8.2)**: Details the layout of `docs/outreach/messages/` partitioned by date, alongside case studies of representative upstream pull requests and discussions (including fwupd, liquidctl, OpenWrt, QMK, aquacomputer hwmon, Theengs, PyMeasure, and usb-rea).

Sources: [docs/outreach/README.md:1-9](), [docs/outreach/log.json:1-21]()

---

