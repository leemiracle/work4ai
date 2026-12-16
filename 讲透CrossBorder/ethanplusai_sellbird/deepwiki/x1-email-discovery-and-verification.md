<!-- source: DeepWiki mcp.deepwiki.com · repo ethanplusai/sellbird · extra page Email Discovery and Verification · fetched 2026-11-17 -->

# Email Discovery and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sellbird/integrations/email_finder.py](sellbird/integrations/email_finder.py)
- [tests/test_email_evidence.py](tests/test_email_evidence.py)
- [tests/test_email_finder.py](tests/test_email_finder.py)
- [tests/test_scout_do_not_contact.py](tests/test_scout_do_not_contact.py)
- [tests/test_verifier_key_logging.py](tests/test_verifier_key_logging.py)

</details>



## Purpose and Scope
This page details the email discovery and verification subsystem (`sellbird/integrations/email_finder.py`), which implements a pattern-first, verify-once prospecting strategy [sellbird/integrations/email_finder.py:1-20](). Because raw SMTP brute-forcing is unreliable against modern B2B hosting providers (such as Google Workspace and Microsoft 365, which tarpit probers or accept all recipients and bounce later), Sellbird derives a single high-confidence email pattern per domain, verifies that single candidate via integrated verification services (Reoon, ZeroBounce, Hunter), and flags catch-all domains as risky rather than falsely marking them valid.

---

## 1. Pipeline Architecture and Data Flow

The email discovery pipeline bypasses exhaustive name permutations by executing a structured sequence: domain classification via MX records, pattern derivation (using cache, Hunter API, or site evidence), and a single-candidate verification step [sellbird/integrations/email_finder.py:1-20]().

```mermaid
graph TD
    Start["StartLookup"] --> CleanDomain["_clean_domain"]
    CleanDomain --> GetMX["get_mx_host"]
    GetMX --> ClassifyMX["classify_mx"]
    ClassifyMX --> DerivePattern["derive_pattern"]
    DerivePattern --> BuildCandidate["build_email"]
    BuildCandidate --> VerifyCandidate["_verify_candidate"]
    VerifyCandidate --> StatusMap["_status_from_verdict"]
    StatusMap --> Result["EmailResult"]

    style Start fill:none
    style Result fill:none
```
*Figure 1: Natural Language Space to Code Entity Space mapping the `find_email` data flow across functions in `sellbird/integrations/email_finder.py`.*

Sources: `sellbird/integrations/email_finder.py:134-186`, `tests/test_email_finder.py:130-198`

---

## 2. Pattern Derivation and Evidence Logic

Rather than trying every possible address variation for every person, Sellbird maps domains to standardized email format templates defined in `PATTERN_BUILDERS` [sellbird/integrations/email_finder.py:44-55](). 

### Key Functions & Data Structures
* `build_email(pattern, first, last, domain)`: Renders a named pattern template (`{f}.{l}`, `{fi}{l}`, etc.) into a concrete email address after cleaning name parts [sellbird/integrations/email_finder.py:105-120]().
* `generate_patterns(first_name, last_name, domain)`: Produces a deduplicated list of candidate addresses ordered by real-world statistical prevalence [sellbird/integrations/email_finder.py:122-130]().
* `infer_pattern_from_email(email, first, last)`: Reverses a known email address to determine which format pattern generated it [sellbird/integrations/email_finder.py:173-186]().
* `site_email_evidence(emails, people, domain)`: Evaluates published site addresses, filtering out role/junk accounts (`info@`, `support@`) to extract structural formatting clues without risking collisions between people with identical surnames [tests/test_email_evidence.py:30-58]().

```mermaid
graph TD
    InputEmails["site_email_evidence"] --> FilterRole["FilterRoleOrJunkAddresses"]
    FilterRole --> MatchPerson["MatchNamedPeople"]
    MatchPerson --> ScoreEvidence["CalculateConfidence"]
    ScoreEvidence --> DerivePatternFn["derive_pattern"]

    style InputEmails fill:none
    style DerivePatternFn fill:none
```
*Figure 2: Natural Language Space to Code Entity Space mapping site-scraped address analysis via `sellbird/integrations/email_finder.py` and `tests/test_email_evidence.py`.*

Sources: `sellbird/integrations/email_finder.py:44-67`, `tests/test_email_evidence.py:11-58`

---

## 3. Verifier Integrations and Deliverability Statuses

Once a single candidate address is derived, it is routed to a verification provider selected by the domain's MX host type [sellbird/integrations/email_finder.py:8-16](). 

### MX Classification and Gateways
* `classify_mx(mx_host)`: Categorizes MX records into `google`, `microsoft`, `gateway`, or `other` [sellbird/integrations/email_finder.py:134-147]().
* `get_mx_host(domain)`: Queries and caches the primary MX record for a given domain using `dns.resolver` [sellbird/integrations/email_finder.py:149-169]().

### Verifiers and Security
Supported third-party verifier integrations include Reoon, ZeroBounce, and Hunter. To protect sensitive credentials from appearing in process logs, `httpx` and `httpcore` loggers are clamped to `WARNING` level or higher, and API keys are passed securely (e.g., Hunter utilizes the `X-API-KEY` header rather than exposing secrets in query parameters) [tests/test_verifier_key_logging.py:1-77]().

### Deliverability Statuses (`EmailResult`)
The `EmailResult` dataclass summarizes verification outcomes into four explicit statuses via `_status_from_verdict` [sellbird/integrations/email_finder.py:74-90, tests/test_email_finder.py:83-90]():
* `verified`: Confirmed deliverable mailbox (`sendable = True`) [sellbird/integrations/email_finder.py:82-89]().
* `risky`: Triggered when domains exhibit catch-all behavior; treats catch-all verdicts as unverified by default to protect sender reputation [sellbird/integrations/email_finder.py:15-16]().
* `guess`: Unverified pattern projection used when verification is disabled or skipped.
* `invalid`: Malformed, missing MX, or rejected by verification providers.

Sources: `sellbird/integrations/email_finder.py:74-169`, `tests/test_verifier_key_logging.py:45-77`

---

## 4. Compliance Integration and Do-Not-Contact Gates

Before the scout agent expends verification credits or triggers mailbox lookups, prospect domains are validated against compliance blacklists [tests/test_scout_do_not_contact.py:1-8](). 

The Scout agent evaluates `compliance.do_not_contact` configurations prior to discovery and backfill operations [tests/test_scout_do_not_contact.py:46-63](). If a company domain matches a suppression rule, it is marked as checked and dropped immediately, preventing unnecessary API calls and preserving verifier credits [tests/test_scout_do_not_contact.py:74-129]().

Sources: `tests/test_scout_do_not_contact.py:1-145`

---

