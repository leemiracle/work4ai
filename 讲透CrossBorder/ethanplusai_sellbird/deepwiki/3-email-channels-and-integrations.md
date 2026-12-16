<!-- source: DeepWiki mcp.deepwiki.com · repo ethanplusai/sellbird · page 3 Email Channels and Integrations · fetched 2026-11-17 -->

# Email Channels and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sellbird/integrations/gmail.py](sellbird/integrations/gmail.py)
- [sellbird/integrations/mail_provider.py](sellbird/integrations/mail_provider.py)
- [sellbird/integrations/microsoft.py](sellbird/integrations/microsoft.py)
- [sellbird/integrations/smtp_mail.py](sellbird/integrations/smtp_mail.py)

</details>



## Purpose and Scope

The Email Channels and Integrations subsystem provides Sellbird with direct, programmatic control over external mailboxes. Rather than relying entirely on third-party sequencing platforms, Sellbird implements a native mailbox abstraction layer (`MailProvider`) that handles direct OAuth authentication, REST/Graph API communication, SMTP/IMAP transport, inbound reply polling, and message identity management. 

This parent page introduces Sellbird's approach to native mail providers, multi-inbox scaling, and deliverability safeguards. For deep technical details, configuration parameters, and implementation specifics, refer to the child pages:
- For provider drivers, OAuth sign-in flows, message parsing, and header safety, see [Mail Providers (Gmail, SMTP, Microsoft 365, Instantly)](#3.1).
- For mailbox registries, multi-inbox CLI routing, and load balancing caps, see [Multi-Inbox Management](#3.2).
- For warmup ramps, DNS/blocklist checks, and TrulyInbox integration, see [Deliverability and Warmup (TrulyInbox)](#3.3).

Sources:
- `sellbird/integrations/mail_provider.py:1-40` [sellbird/integrations/mail_provider.py:1-40]()

---

## 3.1 Mail Providers (Gmail, SMTP, Microsoft 365, Instantly)

Sellbird defines a standard protocol for mail interactions via the `MailProvider` base class and supporting data structures like `SendResult`, `MailIdentity`, and `InboundMessage` [sellbird/integrations/mail_provider.py:20-118](). Sellbird ships with three primary native drivers:
1. **Gmail**: Integrates with Google Workspace via the Gmail REST API using OAuth refresh tokens stored locally [sellbird/integrations/gmail.py:1-15]() (`GmailProvider` defined at `sellbird/integrations/gmail.py:100-104()`).
2. **Microsoft 365**: Uses Microsoft Graph API with PKCE public client authentication to bypass legacy Exchange Online IMAP password restrictions (`MicrosoftProvider` defined at `sellbird/integrations/microsoft.py:124-128()`).
3. **SMTP/IMAP**: Communicates with any standards-compliant mail relay or app-password provider (`SmtpImapProvider` defined at `sellbird/integrations/smtp_mail.py:71-76()`).

Additionally, Instantly is supported as an external sequencing pipeline option for teams preferring out-of-the-box infrastructure [sellbird/integrations/mail_provider.py:14-16]().

```mermaid
graph TD
    A["MailProvider"] --> B["GmailProvider"]
    A --> C["MicrosoftProvider"]
    A --> D["SmtpImapProvider"]
    
    B --> E["gmail.py:100"]
    C --> F["microsoft.py:124"]
    D --> G["smtp_mail.py:71"]

    subcode["Code Entity Map"]
    style subcode fill:none,stroke:none
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for mail provider drivers.*

Sources:
- `sellbird/integrations/mail_provider.py:1-118` [sellbird/integrations/mail_provider.py:1-118]()
- `sellbird/integrations/gmail.py:1-15` [sellbird/integrations/gmail.py:1-15]()
- `sellbird/integrations/microsoft.py:1-22` [sellbird/integrations/microsoft.py:1-22]()
- `sellbird/integrations/smtp_mail.py:1-14` [sellbird/integrations/smtp_mail.py:1-14]()

For complete details on provider drivers, OAuth token exchange, header injection defenses, and thread management, see [Mail Providers (Gmail, SMTP, Microsoft 365, Instantly)](#3.1).

---

## 3.2 Multi-Inbox Management

To scale outreach safely beyond single-sender limits without triggering spam filters, Sellbird supports multi-inbox rotation. The multi-inbox architecture abstracts sender identity from global workspace personas, allowing a single local installation to distribute volume across numerous auxiliary domains and accounts (`MailIdentity` defined at `sellbird/integrations/mail_provider.py:41-48()`).

Inbox records, token sources, and per-inbox volume caps are managed through local configuration files and workspace databases. Routing rules assign specific cohorts or campaigns to designated mailboxes to preserve domain health and maximize deliverability.

```mermaid
graph TD
    H["MultiInboxManager"] --> I["MailIdentity"]
    H --> J["TokenSource"]
    I --> K["mail_provider.py:41"]
    J --> L["mail_provider.py:60"]

    subcode2["Code Entity Map"]
    style subcode2 fill:none,stroke:none
```
*Diagram 2: Natural Language Space to Code Entity Space mapping for multi-inbox structures.*

Sources:
- `sellbird/integrations/mail_provider.py:41-68` [sellbird/integrations/mail_provider.py:41-68]()

For details on the mailbox registry, inbox routing CLI commands, and per-inbox volume caps, see [Multi-Inbox Management](#3.2).

---

## 3.3 Deliverability and Warmup (TrulyInbox)

Maintainable outbound volume requires rigorous sender reputation management. Sellbird incorporates automated warmup protocols, domain health monitors, and blocklist verification routines. 

The warmup system gradually ramps sending volume on new domains to establish positive engagement signals with major mailbox providers (Google, Microsoft, Yahoo). Sellbird integrates directly with services like TrulyInbox to automate mailbox warmup interactions, paired with internal DNS validation (SPF, DKIM, DMARC) executed via commands such as `sellbird warmup`.

Sources:
- `sellbird/integrations/mail_provider.py:1-16` [sellbird/integrations/mail_provider.py:1-16]()

For complete instructions on warmup ramps, blocklist checks, and TrulyInbox setup, see [Deliverability and Warmup (TrulyInbox)](#3.3).

---

