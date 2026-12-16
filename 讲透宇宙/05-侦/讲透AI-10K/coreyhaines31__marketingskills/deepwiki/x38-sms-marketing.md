<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page SMS Marketing · fetched 2026-11-19 -->

# SMS Marketing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/marketing-plan/references/market-sizing.md](skills/marketing-plan/references/market-sizing.md)
- [skills/sms/SKILL.md](skills/sms/SKILL.md)
- [skills/sms/evals/evals.json](skills/sms/evals/evals.json)
- [skills/sms/references/whatsapp.md](skills/sms/references/whatsapp.md)
- [skills/video/references/product-demo-recording.md](skills/video/references/product-demo-recording.md)

</details>



The `sms` skill (v1.1.0) is a technical knowledge module for planning, building, and optimizing SMS, MMS, and WhatsApp marketing programs [skills/sms/SKILL.md:1-6](). It covers the strategic decision-making process for when to use SMS over email, compliance requirements (TCPA, A2P 10DLC, GDPR, CASL), infrastructure selection (phone number types, short codes, toll-free, 10DLC), WhatsApp platform integration, and implementation of automated sequences [skills/sms/SKILL.md:1-111]().

## Purpose and Scope

SMS marketing is documented here as a high-urgency, high-engagement channel distinct from email. While email is used for long-form content and educational nurtures, SMS is reserved for time-sensitive actions like cart recovery, flash sales, and transactional updates [skills/sms/SKILL.md:41-57](). 

**Distinctions:**
*   **vs. Email Sequences:** SMS achieves ~98% open rate within 3 minutes compared to ~20% for email over 24 hours, making it the primary channel for high-urgency triggers [skills/sms/SKILL.md:41-57]().
*   **vs. Popups:** Popups serve as the capture and opt-in mechanism, whereas SMS is the delivery and engagement channel [skills/sms/SKILL.md:1-6]().

Sources: [skills/sms/SKILL.md:1-57]()

---

## Technical Architecture & Data Flow

SMS marketing operations flow from a trigger event (e-commerce action or API call) through an orchestration layer (the platform) to the carrier networks, subject to strict compliance and throughput filtering.

### SMS Event Pipeline

The following diagram illustrates the flow from a user action to a delivered SMS message, including compliance checks and platform-specific routing.

**SMS Message Lifecycle**
```mermaid
graph TD
    subgraph "Trigger_Space"
        A["User Action (e.g., Abandoned Cart)"] --> B["Event Webhook / API Call"]
    end

    subgraph "Platform_Layer"
        B --> C["Subscriber Profile Lookup"]
        C --> D{"Consent Check"}
        D -- "No Consent" --> E["Drop Event"]
        D -- "Express Written Consent" --> F["Flow Logic / Delay"]
        F --> G["Quiet Hours Filter"]
        G -- "Inside Quiet Hours" --> H["Queue for Later"]
        G -- "Active Hours" --> I["Message Generation"]
    end

    subgraph "Carrier_&_Infrastructure"
        I --> J{"A2P 10DLC Registry"}
        J -- "Unregistered" --> K["Carrier Filter / Block"]
        J -- "Registered" --> L["MNO Delivery (Verizon/AT&T/T-Mobile)"]
        L --> M["Handset Delivery"]
    end

    M --> N["Status Callback (Delivered/Failed)"]
    N --> B
```
Sources: [skills/sms/SKILL.md:61-98](), [skills/sms/evals/evals.json:70-81]()

---

## Compliance Requirements

Compliance is the technical foundation of SMS. Failure to adhere to these standards results in immediate carrier filtering or severe legal liability under the TCPA ($500–$1,500 per message, with class-action exposure reaching 7 to 8 figures) [skills/sms/SKILL.md:75-87](), [skills/sms/evals/evals.json:38-52]().

### US & International Compliance Standards

| Requirement | Technical Implementation | Code/Policy Reference |
|:---|:---|:---|
| **Express Written Consent** | Required for marketing SMS; implied consent at checkout does not satisfy marketing rules. | [skills/sms/SKILL.md:79-86](), [skills/sms/evals/evals.json:38-52]() |
| **A2P 10DLC** | Application-to-Person 10-digit long code registration via The Campaign Registry (TCR). | [skills/sms/SKILL.md:88-96]() |
| **Quiet Hours** | Default to 9am–8pm recipient-local time to satisfy federal, state, and carrier rules. | [skills/sms/SKILL.md:79-87]() |
| **Opt-out (STOP)** | Immediate suppression on all keyword variants (STOP, END, CANCEL, UNSUBSCRIBE, QUIT). | [skills/sms/SKILL.md:79-87]() |
| **GDPR / CASL** | Explicit opt-in, right to withdraw, and sender identification for EU/UK and Canada. | [skills/sms/SKILL.md:97-109]() |

Sources: [skills/sms/SKILL.md:75-109](), [skills/sms/evals/evals.json:38-52]()

---

## Platform Selection & API Integration

The codebase supports multiple integration patterns and platforms depending on business scale and geography.

### Natural Language to Code Entity Mapping

This diagram maps common marketing requests to the specific API entities and tools used in the system.

**Marketing Intent to API Entity Mapping**
```mermaid
graph LR
    subgraph "Natural_Language_Intent"
        Intent1["'Recover my abandoned carts'"]
        Intent2["'Send an OTP auth code'"]
        Intent3["'Automate Klaviyo SMS'"]
    end

    subgraph "Code_Entity_Space"
        Postscript["POST /v1/subscriptions (Postscript)"]
        Twilio["POST /2010-04-01/Accounts/{SID}/Messages.json (Twilio)"]
        Klaviyo["POST /client/events (Klaviyo SMS)"]
    end

    Intent1 --> Postscript
    Intent2 --> Twilio
    Intent3 --> Klaviyo

    subgraph "Function_Patterns"
        F1["POST /v1/subscriptions"]
        F2["POST /2010-04-01/Accounts/{SID}/Messages.json"]
        F3["POST /client/events"]
    end

    Postscript --> F1
    Twilio --> F2
    Klaviyo --> F3
```
Sources: [skills/sms/SKILL.md:1-6](), [skills/sms/evals/evals.json:1-19]()

### US Phone Number Types & Throughput

| Type | Throughput | Cost | Use Case | Trust Level |
|:---|:---|:---|:---|:---|
| **Short Code (5-6 digit)** | 100+ msg/sec | $500–$1,000/mo + setup | High-volume marketing | Highest (carrier-vetted) [skills/sms/SKILL.md:116-118]() |
| **Toll-Free (1-8XX)** | ~3 msg/sec | $10–$30/mo | Mid-volume, B2C support | Medium-high (carrier-verified) [skills/sms/SKILL.md:119]() |
| **Long Code (10DLC)** | 4 to 100+ msg/sec | Carrier fees | Standard business messaging | Dependent on TCR Trust Score |

Sources: [skills/sms/SKILL.md:114-119](), [skills/sms/evals/evals.json:69-81]()

---

## WhatsApp Reference

When target audiences reside outside the US (LATAM, Europe, Africa, Middle East, India, Southeast Asia), WhatsApp often replaces or complements SMS [skills/sms/references/whatsapp.md:1-24]().

*   **24-Hour Customer Service Window:** Free-form messages are permitted only within 24 hours of the customer's last message; outside this window, pre-approved Meta templates are required [skills/sms/references/whatsapp.md:36-44]().
*   **Template Categories:** Classified into Marketing, Utility, and Authentication [skills/sms/references/whatsapp.md:46-65](). Note that cart recovery reminders are classified as marketing [skills/sms/references/whatsapp.md:56-59]().
*   **US Restriction:** Meta currently does not deliver marketing templates to US (+1) numbers [skills/sms/references/whatsapp.md:16-23]().

Sources: [skills/sms/references/whatsapp.md:1-112]()

---

## Performance Optimization

Healthy programs maintain strict adherence to benchmark metrics and continuous list hygiene.

*   **Opt-out Rate:** Target `<2%` per send, and `<0.5%` for promotional broadcasts [skills/sms/evals/evals.json:54-67](). An opt-out rate of `4%` signals severe audience fatigue and list erosion [skills/sms/evals/evals.json:54-67]().
*   **Segmented Sends:** Avoid unsegmented blasts to large lists; target subscribers based on engagement recency and purchase history [skills/sms/evals/evals.json:54-67]().

Sources: [skills/sms/evals/evals.json:54-67]()

---

