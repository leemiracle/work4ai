<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/instagram-agent-skill · page 5 Engagement Skills · fetched 2026-12-01 -->

# Engagement Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ig-comment/SKILL.md](skills/ig-comment/SKILL.md)

</details>



The engagement skills subsystem governs audience interaction on Instagram, providing structured workflows for outbound commentary, inbound thread management, and direct messaging funnels. Designed around the principle that human touch drives conversion while automation triggers algorithm penalties, these skills draft high-leverage responses without utilizing prohibited auto-posting APIs or browser automation tools (`skills/ig-comment/SKILL.md:91-95`).

For detailed implementation and execution mechanics, see the child pages:
- [ig-comment and ig-reply](#5.1)
- [ig-dm: Keyword Delivery and Outreach](#5.2)

```mermaid
graph TD
    A["User Input: Post / Reel / Thread"] --> B["ig-comment SKILL.md"]
    B --> C["Nine Comment Types Table"]
    C --> D["Humanizer Decontamination (/ig-human)"]
    D --> E["Manual Copy-Paste Output"]

    subgraph "Natural Language Space"
    A
    end

    subgraph "Code Entity Space"
    B
    C
    D
    E
    end
```
*Sources: `skills/ig-comment/SKILL.md:1-95`*

---

## 5.1 ig-comment and ig-reply

The `ig-comment` skill targets outbound engagement on other creators' posts and reels, which serves as high-visibility real estate for profile discovery (`skills/ig-comment/SKILL.md:12-15`). Rather than relying on generic platitudes, the skill enforces a taxonomy of nine distinct comment archetypes—such as adding a datum, introducing a missing case, presenting a receipt, or offering a respectful disagreement—to ensure the output reads as an authentic peer rather than a bot (`skills/ig-comment/SKILL.md:27-42`). 

In parallel, inbound thread management is handled via structured analysis to categorize and draft responses to comments on the user's own content. All generated comments pass through the humanization pipeline to strip out AI fingerprints before the user manually publishes them (`skills/ig-comment/SKILL.md:61-66`).

For complete details on comment categorisation, drafting rules, batch mode processing, and reply workflows, see [ig-comment and ig-reply](#5.1).

*Sources: `skills/ig-comment/SKILL.md:10-95`*

---

## 5.2 ig-dm: Keyword Delivery and Outreach

Direct messaging workflows manage automated keyword fulfillment, high-value collaboration pitches, and systematic follow-up sequences. When followers trigger a keyword in comments or DMs, the system structures the delivery sequence to move interactions cleanly from public threads to private conversations without tripping spam flags or violating platform terms.

For details on keyword delivery triggers, pitch structures, and multi-step outreach sequences, see [ig-dm: Keyword Delivery and Outreach](#5.2).

*Sources: `skills/ig-comment/SKILL.md:91-95`*

---

