<!-- source: DeepWiki mcp.deepwiki.com · repo ethanplusai/sellbird · page 4 Compliance and Safety · fetched 2026-11-17 -->

# Compliance and Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/deliverability.md](docs/deliverability.md)
- [docs/skills-and-agents.md](docs/skills-and-agents.md)
- [sellbird/config.py](sellbird/config.py)
- [tests/test_compliance_footer.py](tests/test_compliance_footer.py)
- [tests/test_security_defaults.py](tests/test_security_defaults.py)

</details>



Sellbird automates outreach, but emphasizes that the user is the sender [docs/deliverability.md:1-5](). Cold email carries strict legal obligations (such as CAN-SPAM penalties, GDPR, and PECR), so Sellbird ships with rigorous, compliance-first security defaults [docs/deliverability.md:1-14](). This page provides a high-level overview of pre-send verification, opt-out handling, send gates, and safety controls.

```mermaid
graph TD
  sub5["Natural Language Space"]
  sub6["Code Entity Space"]
  
  sub5 --> sub6
  
  sub5_1[""Opt-Out / Stop Request""] --> sub6_1[""gate.py: pre_send_check()""]
  sub5_2[""Compliance Policy Rules""] --> sub6_2[""config.py: ComplianceConfig""]
  sub5_3[""Third-Party Verification""] --> sub6_3[""precleared.py: PreclearedClient""]

  style sub5 fill:none,stroke:none
  style sub6 fill:none,stroke:none
```
Sources: [docs/deliverability.md:1-14](), [tests/test_compliance_footer.py:1-42](), [sellbird/config.py:1-40]()

---

## 4.1 Precleared Compliance Checks

To satisfy regional nuances—such as strict consent rules for sole traders in the UK or prior consent requirements in Germany—Sellbird integrates with verification systems like Precleared [docs/deliverability.md:11-14](). When enabled via `compliance.precleared.enabled`, Sellbird verifies recipients before the first cold email goes out, caching verdicts for 30 days [docs/deliverability.md:13]().

For deep technical details on verdicts, fingerprint caching, hold states, and free key flows, see [Precleared Compliance Checks](#4.1).

Sources: [docs/deliverability.md:11-14]()

---

## 4.2 Opt-Outs, Do-Not-Contact and Send Gates

Sellbird enforces strict rules to prevent sending to opt-outs or restricted domains. Every cold email automatically appends a CAN-SPAM compliant postal address and opt-out line (`compliance.opt_out_line`) [docs/deliverability.md:7](). Inbound replies are processed to detect multi-lingual stop requests (English, Hebrew, Spanish, and French) [docs/deliverability.md:7](). Furthermore, a Do-Not-Contact (`compliance.do_not_contact`) list ensures competitors and blocked addresses are completely excluded [docs/deliverability.md:9]().

```mermaid
graph TD
  sub3["Natural Language Space"]
  sub4["Code Entity Space"]
  
  sub3 --> sub4
  
  sub3_1[""Outgoing Cold Email Draft""] --> sub4_1[""agents/sender.py: Sender._drain_due()""]
  sub3_2[""Pre-Send Validation Gate""] --> sub4_2[""gate.py: pre_send_check()""]
  sub3_3[""Inbound Reply Analysis""] --> sub4_3[""integrations/mail_provider.py: strip_quoted_reply()""]

  style sub3 fill:none,stroke:none
  style sub4 fill:none,stroke:none
```
Sources: [docs/deliverability.md:5-10](), [tests/test_compliance_footer.py:1-170](), [sellbird/agents/sender.py:1-50]()

For complete details on footer rules, regex patterns, DNC lists, and send hooks, see [Opt-Outs, Do-Not-Contact and Send Gates](#4.2).

Sources: [docs/deliverability.md:5-10](), [tests/test_compliance_footer.py:1-170]()

---

## 4.3 Agent Policy, Secrets and Log Safety

Security defaults extend to how agents execute, how secrets are managed, and how logs are scrubbed. Sellbird uses middleware controls (`AgentPolicy`) to restrict autonomous actions, stores sensitive credentials safely using system keyrings, sanitizes logs to prevent token or PII leakage, and fences untrusted content (such as scraped web pages or inbound messages) from code execution paths [tests/test_security_defaults.py:1-87]().

For details on policy enforcement, keyring storage, redaction mechanisms, and prompt-injection defenses, see [Agent Policy, Secrets and Log Safety](#4.3).

Sources: [tests/test_security_defaults.py:1-87]()

---

