<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Analytics Tracking · fetched 2026-11-19 -->

# Analytics Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/analytics/SKILL.md](skills/analytics/SKILL.md)
- [skills/analytics/evals/evals.json](skills/analytics/evals/evals.json)
- [skills/analytics/references/event-library.md](skills/analytics/references/event-library.md)
- [skills/analytics/references/ga4-implementation.md](skills/analytics/references/ga4-implementation.md)
- [skills/analytics/references/gtm-implementation.md](skills/analytics/references/gtm-implementation.md)

</details>



This page documents the `analytics` skill, which provides knowledge and frameworks for implementing event instrumentation, measurement systems, and analytics setup. The skill helps define tracking plans that inform marketing and product decisions through proper event design, naming conventions, and tool implementation.

For A/B test measurement strategy, see [A/B Testing](4.7.4). For using tracking data to optimize conversions, see [Page CRO](4.2.1) and other CRO skills.

Sources: [skills/analytics/SKILL.md:1-6](), [skills/analytics/references/event-library.md:1-13]()

---

## Skill Purpose and Scope

The `analytics` skill focuses on three primary objectives:

1.  **Event Design** - Defining what to track based on business questions, creating tracking plans, and establishing naming conventions [skills/analytics/SKILL.md:27-46]().
2.  **Implementation** - Setting up GA4, Google Tag Manager (GTM), data layers, and custom event tracking [skills/analytics/SKILL.md:163-189]().
3.  **Data Quality** - Validation, debugging, privacy compliance, and maintaining clean data [skills/analytics/SKILL.md:43-45]().

The skill emphasizes tracking for actionable insights rather than collecting data for its own sake. Every recommended event should inform a specific business decision [skills/analytics/SKILL.md:27-30]().

Sources: [skills/analytics/SKILL.md:8-22]()

---

## Skill Invocation

### Natural Language Triggers

The skill activates when users mention tracking-related concepts:

| Trigger Pattern | Example |
|----------------|---------|
| Tool names | "set up GA4", "configure Mixpanel", "implement GTM", "Segment" |
| Tracking actions | "track conversions", "event tracking", "set up analytics" |
| Measurement goals | "measure signups", "track user behavior", "conversion tracking" |
| Implementation tasks | "UTM parameters", "data layer", "tracking plan", "attribution" |

Sources: [skills/analytics/SKILL.md:3]()

### Context Integration

The skill checks for `product-marketing.md` before asking questions, reducing repetitive information gathering:

```
If .agents/product-marketing.md exists → Read context
Only ask for information not covered or task-specific details
```

This pattern allows the AI agent to understand business context (key conversions, user segments, business model) without re-asking on every invocation [skills/analytics/SKILL.md:14-22]().

Sources: [skills/analytics/SKILL.md:14-22]()

---

## Core Tracking Principles

### Decision-Driven Tracking

Title: Logic Flow for Event Instrumentation
```mermaid
graph TB
    ["BusinessQuestion"] --> ["DecisionToMake"]
    ["DecisionToMake"] --> ["ActionBasedOnData"]
    ["ActionBasedOnData"] --> ["EventToTrack"]
    ["EventToTrack"] --> ["Properties"]
    
    ["Properties"] -.->|"Informs"| ["BusinessQuestion"]

    subgraph "Logic Definitions"
        ["BusinessQuestion"] ["Business Question:<br/>'What drives retention?'"]
        ["DecisionToMake"] ["Decision to Make:<br/>'Which features to prioritize?'"]
        ["ActionBasedOnData"] ["Action Based on Data:<br/>'Build/improve feature X'"]
        ["EventToTrack"] ["Event to Track:<br/>'feature_used'"]
        ["Properties"] ["Properties:<br/>'feature_name, user_id, session_duration'"]
    end
```

**Principle: Track for Decisions, Not Data**
The skill emphasizes working backward from decisions to required data. Each event must answer "What will we do differently based on this data?" [skills/analytics/SKILL.md:27-35]().

Sources: [skills/analytics/SKILL.md:27-35]()

### Naming Consistency

The skill recommends the **Object-Action** naming pattern [skills/analytics/SKILL.md:100-108]():

| Pattern | Examples |
|---------|----------|
| Object-Action | `signup_completed`, `button_clicked`, `form_submitted` |
| Format Rules | Lowercase, underscores, no spaces |
| Context Location | In properties, not event name |

**Example:**
- Good: `cta_hero_clicked` with property `button_text: "Start Free Trial"` [skills/analytics/SKILL.md:112-113]()
- Bad: `start_free_trial_button_hero_clicked` (too specific in name)

Sources: [skills/analytics/SKILL.md:98-117]()

---

## Tool Layer Integration

The system includes dedicated CLI tools for interacting with major analytics platforms. These tools follow a zero-dependency design and use standard environment variables for authentication.

### Analytics CLI Tool Mapping

Title: CLI Tool to Analytics Service Mapping
```mermaid
graph LR
    subgraph "Code Entity Space (tools/clis/)"
        mixpanel_js["mixpanel.js"]
        amplitude_js["amplitude.js"]
        ga4_js["ga4.js"]
        segment_js["segment.js"]
        onesignal_js["onesignal.js"]
        semrush_js["semrush.js"]
        paddle_js["paddle.js"]
        livestorm_js["livestorm.js"]
    end

    subgraph "Natural Language Space (Services)"
        MixpanelService["Mixpanel API"]
        AmplitudeService["Amplitude API"]
        GA4Service["Google Analytics 4"]
        SegmentService["Segment.io"]
        OneSignalService["OneSignal Push"]
        SemrushService["Semrush SEO"]
        PaddleService["Paddle Billing"]
        LivestormService["Livestorm Webinars"]
    end

    mixpanel_js --> MixpanelService
    amplitude_js --> AmplitudeService
    ga4_js --> GA4Service
    segment_js --> SegmentService
    onesignal_js --> OneSignalService
    semrush_js --> SemrushService
    paddle_js --> PaddleService
    livestorm_js --> LivestormService
```

Sources: [tools/clis/mixpanel.js:6-8](), [tools/clis/amplitude.js:5-6](), [tools/clis/ga4.js:4-6](), [tools/clis/segment.js:5-6](), [tools/clis/onesignal.js:5-5](), [tools/clis/semrush.js:4-4](), [tools/clis/paddle.js:4-6](), [tools/clis/livestorm.js:4-4]()

### Common CLI Implementation Pattern

All analytics tools implement a standard `main` dispatcher and `parseArgs` function [tools/clis/mixpanel.js:88-114](). They support a `--dry-run` flag to preview API requests without executing them [tools/clis/amplitude.js:14-18](), [tools/clis/ga4.js:14-16]().

Title: Data Flow for CLI Tracking Request
```mermaid
sequenceDiagram
    participant User as "CLI User"
    participant main as "main() in mixpanel.js"
    participant api as "ingestApi() / trackApi()"
    participant Service as "Analytics Provider"

    User->>main: "node tools/clis/mixpanel.js track event --event 'signup'"
    main->>api: "POST /track with properties"
    api->>Service: "fetch(INGESTION_URL/track)"
    Service-->>api: "JSON response"
    api-->>main: "Parsed Object"
    main->>User: "JSON.stringify(result)"
```

Sources: [tools/clis/mixpanel.js:15-36](), [tools/clis/mixpanel.js:115-134](), [tools/clis/segment.js:13-35](), [tools/clis/amplitude.js:83-113]()

---

## Tracking Implementation Patterns

### GA4 Implementation

The `analytics` skill provides guidance on setting up Google Analytics 4 (GA4).

#### Quick Setup Steps
1.  Create GA4 property and data stream.
2.  Install `gtag.js` or GTM.
3.  Enable enhanced measurement.
4.  Configure custom events.
5.  Mark conversions in Admin.
[skills/analytics/SKILL.md:166-171]()

#### Event Example (gtag.js)
```javascript
// GA4's recommended sign_up event, not a custom name, so it feeds built-in reports.
// Your tracking plan can still call this signup_completed; map the name explicitly.
gtag('event', 'sign_up', {
  'method': 'email',
  'plan': 'free'
});
```
This example demonstrates sending a `sign_up` event with `method` and `plan` parameters, which GA4 uses for built-in reports [skills/analytics/SKILL.md:176-182]().

#### Enhanced Measurement Events
GA4 automatically tracks several events if enhanced measurement is enabled:
- `page_view`: Page loads.
- `scroll`: 90% scroll depth.
- `click`: Outbound link clicks.
- `view_search_results`: Search results pages.
- `video_start`, `video_progress`, `video_complete`: Embedded YouTube video interactions.
- `file_download`: Downloads of common file types.
[skills/analytics/references/ga4-implementation.md:26-34]()

It's crucial to use these exact names in event filters and triggers, and to verify enabled options and observed parameters in DebugView [skills/analytics/references/ga4-implementation.md:35-36]().

#### Custom Dimensions and Metrics
Custom dimensions are used for properties to segment or filter by (e.g., `user_type`, `author`), while custom metrics are for numeric values to aggregate (e.g., scores, counts) [skills/analytics/references/ga4-implementation.md:169-179](). They are configured in Admin > Data display > Custom definitions, with a chosen scope (Event, User, or Item) [skills/analytics/references/ga4-implementation.md:180-187]().

Sources: [skills/analytics/SKILL.md:163-182](), [skills/analytics/references/ga4-implementation.md:1-255]()

### Google Tag Manager (GTM) Implementation

The `analytics` skill also covers GTM for flexible tag deployment.

#### Data Layer Patterns
GTM relies on the `dataLayer` object to receive event and variable data from the website.

**Basic Structure:**
```javascript
// Initialize (in <head> before GTM)
window.dataLayer = window.dataLayer || [];

// Push event
dataLayer.push({
  'event': 'event_name',
  'property1': 'value1',
  'property2': 'value2'
});
```
[skills/analytics/references/gtm-implementation.md:95-104]()

**Example for `signup_completed`:**
```javascript
// Internal event name; a GTM GA4 Event tag sends it to GA4 as sign_up
dataLayer.push({
  'event': 'signup_completed',
  'method': 'email',
  'plan': 'free'
});
```
This `dataLayer.push` sends a custom event `signup_completed` with associated properties. A GTM tag would then be configured to listen for this custom event and send it to GA4 (potentially mapping it to GA4's `sign_up` recommended event) [skills/analytics/references/ga4-implementation.md:101-106]().

#### Container Structure
GTM containers consist of:
-   **Tags**: Code snippets (e.g., GA4 Configuration, GA4 Event, Facebook Pixel) [skills/analytics/references/gtm-implementation.md:18-28]().
-   **Triggers**: Define when tags fire (e.g., Page View, Click, Custom Event) [skills/analytics/references/gtm-implementation.md:31-44]().
-   **Variables**: Capture dynamic values (e.g., Data Layer variables, Built-in variables) [skills/analytics/references/gtm-implementation.md:47-61]().

#### Naming Conventions
Recommended GTM naming convention: `[Type] - [Description] - [Detail]` for Tags, Triggers, and Variables [skills/analytics/references/gtm-implementation.md:68-87]().

Sources: [skills/analytics/SKILL.md:188-189](), [skills/analytics/references/gtm-implementation.md:1-197](), [skills/analytics/references/ga4-implementation.md:99-138]()

### Server-Side Tracking (Measurement Protocol)

For high-accuracy tracking that bypasses ad-blockers, the system supports server-side event ingestion via the Measurement Protocol or Ingestion APIs.

| Platform | CLI Command | Implementation Details |
|----------|-------------|------------------------|
| **GA4** | `ga4.js events send` | Uses `MP_URL` and `api_secret` [tools/clis/ga4.js:33-50]() |
| **Mixpanel** | `mixpanel.js track event` | Targets `INGESTION_URL/track` [tools/clis/mixpanel.js:15-36]() |
| **Amplitude** | `amplitude.js track event` | Targets `INGESTION_URL/2/httpapi` [tools/clis/amplitude.js:83-100]() |
| **Segment** | `segment.js track event` | Targets `TRACKING_URL/track` [tools/clis/segment.js:13-35]() |

Sources: [tools/clis/ga4.js:146-169](), [tools/clis/mixpanel.js:115-130](), [tools/clis/amplitude.js:83-100](), [tools/clis/segment.js:87-101]()

### User Profile and Identity Management

Tracking is not limited to events; maintaining user state is critical for retention analysis.

*   **Identify**: The `segment.js identify` command maps traits to a `userId` [tools/clis/segment.js:107-121]().
*   **Profiles**: `mixpanel.js profiles set` updates user properties in the Mixpanel People database [tools/clis/mixpanel.js:136-153]().
*   **OneSignal**: `onesignal.js users create` allows setting external IDs and tags for cross-channel messaging [tools/clis/onesignal.js:149-182]().

Sources: [tools/clis/segment.js:107-121](), [tools/clis/mixpanel.js:136-153](), [tools/clis/onesignal.js:149-182]()

---

## Querying and Reporting

Beyond instrumentation, the analytics tools allow retrieving data for analysis.

*   **Funnel Analysis**: `mixpanel.js funnels get` retrieves conversion data for specific funnel IDs [tools/clis/mixpanel.js:178-192]().
*   **Retention**: Both `mixpanel.js` [tools/clis/mixpanel.js:194-208]() and `amplitude.js` [tools/clis/amplitude.js:145-162]() support retention queries to measure long-term user engagement.
*   **GA4 Reporting**: `ga4.js reports run` allows querying dimensions and metrics from the Data API [tools/clis/ga4.js:79-102]().
*   **External Signals**: `semrush.js domain overview` and `backlinks list` provide external competitive analytics [tools/clis/semrush.js:77-86](), [tools/clis/semrush.js:168-178]().
*   **Revenue Analytics**: `paddle.js subscriptions list` and `products list` provide financial performance data [tools/clis/paddle.js:190-206]().

Sources: [tools/clis/mixpanel.js:178-208](), [tools/clis/amplitude.js:145-162](), [tools/clis/ga4.js:79-102](), [tools/clis/semrush.js:75-182](), [tools/clis/paddle.js:70-206]()

---

## Skill Relationships

### Direct Dependencies

Title: Analytics Skill Dependency Graph
```mermaid
graph LR
    AnalyticsSkill["analytics<br/>Event instrumentation"] -->|"Enables"| ABTestingSkill["ab-testing<br/>Experiment tracking"]
    AnalyticsSkill -->|"Provides data for"| PageCROSkill["cro<br/>Conversion optimization"]
    AnalyticsSkill -->|"Provides data for"| SignupOnboardingCROSkill["signup<br/>onboarding<br/>Activation metrics"]
```

**Related Skills:**
- [ab-testing](4.7.4): Uses analytics tracking to measure experiment results and define metrics [skills/analytics/SKILL.md:3]().
- [cro](4.2.1): Uses tracking data to identify high-impact pages and measure conversion improvements.
- [signup](4.2.2) and [onboarding](4.2.2): Track activation rates, "aha moments," and funnel drop-offs.

Sources: [skills/analytics/SKILL.md:3](), [skills/analytics/evals/evals.json:77-87]()

---

