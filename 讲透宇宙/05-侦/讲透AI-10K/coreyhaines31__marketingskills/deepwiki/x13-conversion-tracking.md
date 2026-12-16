<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Conversion Tracking · fetched 2026-11-19 -->

# Conversion Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/conversion-tracking/SKILL.md](skills/conversion-tracking/SKILL.md)
- [skills/conversion-tracking/assets/gtm-recipes/README.md](skills/conversion-tracking/assets/gtm-recipes/README.md)
- [skills/conversion-tracking/assets/gtm-recipes/detect/detect-hubspot-forms.json](skills/conversion-tracking/assets/gtm-recipes/detect/detect-hubspot-forms.json)
- [skills/conversion-tracking/assets/gtm-recipes/event-map.json](skills/conversion-tracking/assets/gtm-recipes/event-map.json)
- [skills/conversion-tracking/assets/snippets/README.md](skills/conversion-tracking/assets/snippets/README.md)
- [skills/conversion-tracking/assets/snippets/hubspot-forms.js](skills/conversion-tracking/assets/snippets/hubspot-forms.js)
- [skills/conversion-tracking/evals/evals.json](skills/conversion-tracking/evals/evals.json)
- [skills/conversion-tracking/references/audit-playbook.md](skills/conversion-tracking/references/audit-playbook.md)
- [skills/conversion-tracking/references/browser-side.md](skills/conversion-tracking/references/browser-side.md)
- [skills/conversion-tracking/references/conversion-moments.md](skills/conversion-tracking/references/conversion-moments.md)
- [skills/conversion-tracking/references/discrepancies.md](skills/conversion-tracking/references/discrepancies.md)
- [skills/conversion-tracking/references/ecommerce-platforms.md](skills/conversion-tracking/references/ecommerce-platforms.md)
- [skills/conversion-tracking/references/google-ads.md](skills/conversion-tracking/references/google-ads.md)
- [skills/conversion-tracking/references/meta.md](skills/conversion-tracking/references/meta.md)
- [skills/conversion-tracking/references/other-platforms.md](skills/conversion-tracking/references/other-platforms.md)
- [skills/conversion-tracking/references/server-side.md](skills/conversion-tracking/references/server-side.md)

</details>



This page provides a high-level overview of the `conversion-tracking` skill, which is designed to set up, audit, verify, or fix website conversion tracking [skills/conversion-tracking/SKILL.md:2-3](). It covers various conversion moments, the distinction between setup and audit flows, browser-side versus server-side tracking approaches, and references to specific advertising platforms. Detailed technical information is provided in linked child pages.

## Conversion Moments

Conversion moments are the specific user actions that signify a successful outcome, such as a form submission, a booked meeting, a chat initiation, a phone call, a signup, or a purchase [skills/conversion-tracking/SKILL.md:3,18-20](). The `conversion-tracking` skill distinguishes between two primary types of conversions:

*   **Lead Generation**: These conversions (e.g., form submissions, meeting bookings) often rely on browser-side signals, as many sites lack a backend record for these events. The challenge lies in accurately detecting the success signal, which varies significantly across different form and booking tools [skills/conversion-tracking/SKILL.md:18-19]().
*   **Ecommerce**: These conversions (e.g., purchases, subscriptions) are typically recorded in a backend order system, simplifying the detection of a real conversion. The complexities shift to ensuring correct value reporting, item data matching, deduplication between browser and server events, and tracking pre-purchase events [skills/conversion-tracking/SKILL.md:20-21]().

The skill provides tested detection snippets for 22 form and booking tools, and 4 universal patterns, which are available as plain JavaScript files in `assets/snippets/` or as importable GTM containers in `assets/gtm-recipes/detect/` [skills/conversion-tracking/references/conversion-moments.md:5](). These snippets push canonical `dataLayer` events, whose names are defined in `assets/gtm-recipes/event-map.json` [skills/conversion-tracking/references/conversion-moments.md:5]().

For details on specific tool signals and detection methods, see [Detection Snippets & GTM Recipes](#4.7.2.1).

Sources:
* skills/conversion-tracking/SKILL.md
* skills/conversion-tracking/references/conversion-moments.md
* skills/conversion-tracking/assets/snippets/README.md
* skills/conversion-tracking/assets/gtm-recipes/event-map.json

## Setup vs. Audit Flows

The `conversion-tracking` skill supports two main workflows:

*   **Setup Flow**: Used when conversion tracking needs to be implemented from scratch [skills/conversion-tracking/SKILL.md:28](). This involves establishing what counts as a conversion, where the data needs to land (e.g., GA4, Google Ads, Meta), and what tools are involved in the conversion moment (e.g., form tool, site platform, GTM) [skills/conversion-tracking/SKILL.md:36-42]().
*   **Audit Flow**: Used when existing tracking is misbehaving or its functionality needs verification [skills/conversion-tracking/SKILL.md:29-30](). This flow also aims to establish the same three core facts as the setup flow, but with the goal of understanding what *should* be true before diagnosing existing issues [skills/conversion-tracking/SKILL.md:36]().

A critical initial step in both flows is to determine if any server-side or native integrations are already sending conversions, as these leave no trace in the page source and can lead to double counting if not accounted for [skills/conversion-tracking/SKILL.md:46-47]().

Sources:
* skills/conversion-tracking/SKILL.md

## Browser-Side vs. Server-Side Tracking

Conversion tracking can be implemented either browser-side or server-side, each with its own advantages and limitations.

### Browser-Side Tracking

Browser-side tracking fires from the visitor's device. While free and self-serve, it is susceptible to data loss due to ad blockers, Safari's Intelligent Tracking Prevention (ITP) cookie limits, and cross-device journeys [skills/conversion-tracking/references/browser-side.md:3](). This can lead to an undercount of conversions, typically by 10-30% depending on the audience [skills/conversion-tracking/references/browser-side.md:3](). Browser tags can send hashed first-party data (email, phone) via features like Google's Enhanced Conversions or Meta's advanced matching to improve attribution, but these still share the same tag losses [skills/conversion-tracking/references/browser-side.md:3]().

The skill provides GTM recipes that bundle detection listeners, custom event triggers, and destination conversion tags for various platforms [skills/conversion-tracking/references/browser-side.md:81-89](). For sites without GTM, detection snippets can be directly pasted into the site's `<head>` [skills/conversion-tracking/references/browser-side.md:91]().

### Server-Side Tracking

Server-side tracking sends conversion data to platforms from a server. This approach offers several benefits:
*   **Resists ad blockers**: Once captured, conversions are sent server-to-server, bypassing browser-based blockers [skills/conversion-tracking/references/server-side.md:10]().
*   **Reliable identity data**: Personal identifiable information (PII) like hashed email and phone, along with click IDs, can be sent reliably, improving match rates and recovering cross-device conversions [skills/conversion-tracking/references/server-side.md:11-12]().

However, server-side tracking does not recover conversions from visitors who deny consent, as it only changes how data travels, not whether it can be collected [skills/conversion-tracking/references/server-side.md:16]().

Many platforms offer native server-side integrations (e.g., Shopify to Google Ads/Meta CAPI, HubSpot to Meta CAPI). These native options are often the first and most cost-effective solution when available [skills/conversion-tracking/references/server-side.md:30-45]().

For a detailed comparison and implementation options for server-side tracking, see [Server-Side Tracking & Platform References](#4.7.2.2).

Sources:
* skills/conversion-tracking/references/browser-side.md
* skills/conversion-tracking/references/server-side.md

## Platform References

The `conversion-tracking` skill provides guidance and recipes for integrating with various advertising and analytics platforms.

### Google Ads

The skill supports setting up Google Ads conversion tracking either directly via `gtag.js` or through Google Tag Manager (GTM) using pre-built recipes [skills/conversion-tracking/references/browser-side.md:21-89](). It covers installing the Google tag, creating conversion actions, firing conversion events, and enabling Enhanced Conversions [skills/conversion-tracking/references/browser-side.md:21-78](). The `build_recipe.py` script can generate a combined GTM import file for a specific tool and Google Ads destination [skills/conversion-tracking/references/browser-side.md:81-89]().

For a step-by-step guide on Google Ads setup, see `skills/conversion-tracking/references/google-ads.md`.

### Meta (Facebook/Instagram)

Meta Pixel installation and standard event tracking (e.g., `ViewContent`, `Lead`, `Purchase`, `AddToCart`) are covered [skills/conversion-tracking/references/browser-side.md:93-149](). The skill also references the Conversions API (CAPI) for server-side tracking with Meta, outlining direct integration, partner integrations, and CAPI Gateway options [skills/conversion-tracking/references/browser-side.md:151-159]().

### Other Platforms

Guidance is also provided for LinkedIn Ads, Microsoft Ads, and TikTok Ads, covering their respective pixel/tag installations, conversion rule/goal creation, and verification processes [skills/conversion-tracking/references/other-platforms.md:1-12]().

### Ecommerce Platforms

Specific considerations for ecommerce platforms like Shopify and WooCommerce are detailed, including deprecation calendars, native integration options, web pixels, and auditing best practices [skills/conversion-tracking/references/ecommerce-platforms.md:1-55](). Key mechanics shared by all ecommerce stores, such as deduplication, value correctness, item ID matching, and funnel optimization, are emphasized [skills/conversion-tracking/references/ecommerce-platforms.md:6-13]().

### Discrepancy Diagnosis

The skill includes resources for understanding and diagnosing discrepancies in conversion numbers across different platforms (e.g., GA4 vs. Google Ads, Meta vs. Google). Common causes include attribution model differences, date attribution, view-through conversions, counting rules, consent mode modeling, and processing lag [skills/conversion-tracking/references/discrepancies.md:7-17](). Environmental factors like consent banners, ad blockers, Safari ITP, and cross-device journeys also contribute to undercounting [skills/conversion-tracking/references/discrepancies.md:31-69]().

Sources:
* skills/conversion-tracking/references/browser-side.md
* skills/conversion-tracking/references/google-ads.md
* skills/conversion-tracking/references/other-platforms.md
* skills/conversion-tracking/references/ecommerce-platforms.md
* skills/conversion-tracking/references/discrepancies.md

## Conversion Tracking Flow

The following diagram illustrates the high-level flow of conversion tracking, from user interaction to data reporting.

```mermaid
graph TD
    A["User Action (e.g., Form Submit, Purchase)"] --> B{{"Detection Snippet / GTM Listener"}}
    B --> C["dataLayer Event (e.g., 'gravity_form_submitted')"]
    C --> D{{"GTM Trigger (Custom Event)"}}
    D --> E["GTM Tag (e.g., Google Ads Conversion Tag)"]
    E --> F{{"Browser-Side Send"}}
    E --> G{{"Server-Side Send (CAPI, Measurement Protocol)"}}
    F --> H["Ad Platform / Analytics (e.g., Google Ads, Meta, GA4)"]
    G --> H
    H --> I["Reporting & Optimization"]

    subgraph "Client-Side"
        A
        B
        C
        D
        E
        F
    end

    subgraph "Server-Side"
        G
    end

    subgraph "Platforms"
        H
        I
    end
```
Sources:
* skills/conversion-tracking/SKILL.md
* skills/conversion-tracking/assets/snippets/README.md
* skills/conversion-tracking/assets/gtm-recipes/README.md
* skills/conversion-tracking/references/browser-side.md
* skills/conversion-tracking/references/server-side.md

## Code Entity Mapping: Detection & GTM Recipes

This diagram maps the natural language concepts of conversion detection and GTM recipes to their corresponding code entities within the repository.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Conversion Moment (e.g., 'Form Submission')"]
        NL2["Tool-Specific Detection (e.g., 'HubSpot Form Submitted')"]
        NL3["Canonical Event Name"]
        NL4["GTM Recipe (Detection)"]
        NL5["GTM Recipe (Sending)"]
        NL6["Combined GTM Recipe"]
    end

    subgraph "Code Entity Space"
        CE1["skills/conversion-tracking/references/conversion-moments.md"]
        CE2["skills/conversion-tracking/assets/snippets/*.js"]
        CE3["skills/conversion-tracking/assets/gtm-recipes/event-map.json"]
        CE4["skills/conversion-tracking/assets/gtm-recipes/detect/"]
        CE5["skills/conversion-tracking/assets/gtm-recipes/send/"]
        CE6["scripts/build_recipe.py"]
        CE7["dataLayer.push({event: 'event_name'})"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL2 --> CE4
    CE2 -- "Pushes" --> CE7
    CE4 -- "Pushes" --> CE7
    CE7 -- "Uses" --> CE3
    NL3 --> CE3
    NL4 --> CE4
    NL5 --> CE5
    NL6 --> CE6
    CE6 -- "Merges" --> CE4
    CE6 -- "Merges" --> CE5
    CE6 -- "Outputs" --> "import-me.json"
```
Sources:
* skills/conversion-tracking/references/conversion-moments.md
* skills/conversion-tracking/assets/snippets/README.md
* skills/conversion-tracking/assets/gtm-recipes/README.md
* skills/conversion-tracking/assets/gtm-recipes/event-map.json

## Code Entity Mapping: Server-Side & Platform References

This diagram illustrates the relationship between server-side tracking concepts, platform-specific configurations, and their corresponding code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Server-Side Tracking (CAPI)"]
        NL2["Native Platform Integrations"]
        NL3["Ecommerce Platform Specifics"]
        NL4["Discrepancy Diagnosis"]
        NL5["Platform-Specific Setup (e.g., Google Ads)"]
    end

    subgraph "Code Entity Space"
        CE1["skills/conversion-tracking/references/server-side.md"]
        CE2["skills/conversion-tracking/references/ecommerce-platforms.md"]
        CE3["skills/conversion-tracking/references/discrepancies.md"]
        CE4["skills/conversion-tracking/references/google-ads.md"]
        CE5["skills/conversion-tracking/references/meta.md"]
        CE6["skills/conversion-tracking/references/other-platforms.md"]
        CE7["skills/conversion-tracking/evals/evals.json"]
    end

    NL1 --> CE1
    NL2 --> CE1
    NL3 --> CE2
    NL4 --> CE3
    NL5 --> CE4
    NL5 --> CE5
    NL5 --> CE6
    CE7 -- "Tests scenarios involving" --> NL1
    CE7 -- "Tests scenarios involving" --> NL3
    CE7 -- "Tests scenarios involving" --> NL5
```
Sources:
* skills/conversion-tracking/references/server-side.md
* skills/conversion-tracking/references/ecommerce-platforms.md
* skills/conversion-tracking/references/discrepancies.md
* skills/conversion-tracking/references/google-ads.md
* skills/conversion-tracking/references/meta.md
* skills/conversion-tracking/references/other-platforms.md
* skills/conversion-tracking/evals/evals.json

---

