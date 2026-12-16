<!-- source: DeepWiki mcp.deepwiki.com · repo dair-ai/Prompt-Engineering-Guide · page 12 Services and Monetization · fetched 2026-11-13 -->

# Services and Monetization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/AnnouncementBar.tsx](components/AnnouncementBar.tsx)
- [pages/services.ca.mdx](pages/services.ca.mdx)
- [pages/services.de.mdx](pages/services.de.mdx)
- [pages/services.en.mdx](pages/services.en.mdx)
- [pages/services.es.mdx](pages/services.es.mdx)
- [pages/services.fi.mdx](pages/services.fi.mdx)
- [pages/services.fr.mdx](pages/services.fr.mdx)
- [pages/services.it.mdx](pages/services.it.mdx)
- [pages/services.jp.mdx](pages/services.jp.mdx)
- [pages/services.kr.mdx](pages/services.kr.mdx)
- [pages/services.pt.mdx](pages/services.pt.mdx)
- [pages/services.tr.mdx](pages/services.tr.mdx)
- [pages/services.zh.mdx](pages/services.zh.mdx)

</details>



## Purpose and Scope

This document describes DAIR.AI's service offerings and monetization strategy for the Prompt Engineering Guide. The guide employs a freemium model that provides free educational content while offering paid services including training, consulting, and custom AI implementations. This page covers the service page architecture, promotional components, external platform integrations, and pricing structure.

For information about the free educational content and tools, see [Tools and Ecosystem](#9). For the interactive learning features, see [Interactive Learning Resources](#11).

---

## Monetization Architecture Overview

The repository implements a freemium model that balances open-source educational content (MIT licensed) with commercial service offerings through DAIR.AI Academy. The architecture separates free and paid offerings while providing clear conversion pathways.

```mermaid
graph TB
    subgraph "Free_Tier"
        WebDocs["Web Documentation<br/>promptingguide.ai"]
        GitHubRepo["GitHub Repository<br/>MIT License"]
        Notebooks["Jupyter Notebooks<br/>Executable examples"]
        Community["Community Channels<br/>Discord/Twitter/YouTube"]
    end
    
    subgraph "Promotional_Integration"
        AnnouncementBar["AnnouncementBar Component<br/>components/AnnouncementBar.tsx"]
        CourseMenu["Courses Menu<br/>theme.config.tsx"]
        ServicesPages["Services Pages<br/>pages/services.*.mdx"]
    end
    
    subgraph "External_Platforms"
        Thinkific["Thinkific Platform<br/>dair-ai.thinkific.com"]
        Calendly["Calendly Booking<br/>calendly.com/elvisosaravia"]
        EmailContacts["Email Contacts<br/>training@dair.ai<br/>hello@dair.ai"]
    end
    
    subgraph "Service_Tiers"
        Courses["Course Offerings<br/>$199-$249 range"]
        PrivateTraining["Private Training<br/>Team workshops"]
        Consulting["Technical Consulting<br/>Hourly/project based"]
        CustomDev["Custom Solutions<br/>AI implementation"]
    end
    
    WebDocs --> AnnouncementBar
    WebDocs --> CourseMenu
    WebDocs --> ServicesPages
    
    AnnouncementBar --> Thinkific
    CourseMenu --> Thinkific
    ServicesPages --> Calendly
    ServicesPages --> EmailContacts
    
    Thinkific --> Courses
    EmailContacts --> PrivateTraining
    Calendly --> Consulting
    EmailContacts --> CustomDev
    
    GitHubRepo -.provides content.-> WebDocs
    Notebooks -.demonstrates techniques.-> WebDocs
    Community -.supports.-> WebDocs
```

**Sources:** [components/AnnouncementBar.tsx:1-69](), [pages/services.en.mdx:1-28]()

---

## Service Offerings

DAIR.AI provides three primary service categories, each targeting different customer needs and scales.

### Training and Workshops

Training services are offered in two formats:

| Format | Description | Target Audience | Scheduling |
|--------|-------------|-----------------|------------|
| Cohort-Based | Structured group training with fixed curriculum | Teams of 5-20 people | Scheduled cohorts (e.g., Dec 8, 2025) |
| Private Training | Customized workshops for individual organizations | Enterprise teams | On-demand scheduling |

**Topics Covered:**
- Prompt engineering techniques
- Context engineering best practices
- Retrieval Augmented Generation (RAG) systems
- AI Agents development and deployment

Cohort-based training is promoted through the website and links to the Thinkific platform. Private training inquiries are handled via `training@dair.ai`.

**Sources:** [pages/services.en.mdx:7-12](), [pages/services.tr.mdx:7-12]()

### Consulting Services

Technical consulting services provide expert guidance on AI implementation:

- **Scope:** Prompt engineering, context engineering, RAG architectures, AI agent systems
- **Engagement Models:** Hourly consulting or project-based engagements
- **Booking Methods:**
  - Email: `hello@dair.ai`
  - Direct scheduling: Calendly integration (calendly.com/elvisosaravia/connect-with-elvis-saravia)

**Sources:** [pages/services.en.mdx:16-19](), [pages/services.de.mdx:16-19]()

### Custom Solutions

Custom AI implementation services for organizations requiring tailored solutions:

- **Service Type:** End-to-end AI system development
- **Contact:** `hello@dair.ai`
- **Use Cases:** Organization-specific AI solutions, custom model integration, proprietary workflow automation

**Sources:** [pages/services.en.mdx:23-26](), [pages/services.jp.mdx:23-26]()

---

## Implementation Components

### Services Pages Architecture

The services content is implemented as MDX pages with multilingual support across 11 languages.

```mermaid
graph LR
    subgraph "Service_Page_Files"
        EN["services.en.mdx"]
        ZH["services.zh.mdx"]
        KR["services.kr.mdx"]
        JP["services.jp.mdx"]
        ES["services.es.mdx"]
        FR["services.fr.mdx"]
        IT["services.it.mdx"]
        PT["services.pt.mdx"]
        DE["services.de.mdx"]
        TR["services.tr.mdx"]
        FI["services.fi.mdx"]
        CA["services.ca.mdx"]
    end
    
    subgraph "Content_Structure"
        Header["Header: Services"]
        Offerings["Offerings Section"]
        Trainings["Trainings & Workshops<br/>cohort/private"]
        Consulting["Consulting<br/>expert guidance"]
        Custom["Custom Solutions<br/>tailored AI"]
    end
    
    subgraph "External_Links"
        ThinkificCourse["Thinkific Course<br/>dair-ai.thinkific.com/courses/claude-code"]
        CalendlyLink["Calendly Booking<br/>calendly.com/elvisosaravia"]
        EmailTraining["training@dair.ai"]
        EmailHello["hello@dair.ai"]
    end
    
    EN --> Header
    Header --> Offerings
    Offerings --> Trainings
    Offerings --> Consulting
    Offerings --> Custom
    
    Trainings --> ThinkificCourse
    Trainings --> EmailTraining
    Consulting --> CalendlyLink
    Consulting --> EmailHello
    Custom --> EmailHello
```

**File Structure:**
- All service page files follow the naming pattern: `pages/services.{locale}.mdx`
- Each language variant contains identical structure with English content (localization appears to be pending)
- Content organized into three main sections separated by horizontal rules

**Content Components:**
1. **Header Section** [pages/services.en.mdx:1-3]() - Page title and welcome message
2. **Trainings Section** [pages/services.en.mdx:7-12]() - Cohort and private training information
3. **Consulting Section** [pages/services.en.mdx:16-19]() - Technical consulting details
4. **Custom Solutions Section** [pages/services.en.mdx:23-26]() - Tailored AI implementation services

**Sources:** [pages/services.en.mdx:1-28](), [pages/services.zh.mdx:1-28](), [pages/services.kr.mdx:1-28]()

### AnnouncementBar Component

The `AnnouncementBar` component provides persistent promotional messaging across the documentation site.

```mermaid
graph TB
    subgraph "Component_Implementation"
        Component["AnnouncementBar<br/>React.FC"]
        State["useState: isMenuOpen<br/>boolean state"]
        Observer["MutationObserver<br/>watches body.classList"]
        Render["Conditional Render<br/>display based on menu state"]
    end
    
    subgraph "UI_Elements"
        Container["div.announcement-bar<br/>width: 100%<br/>backgroundColor: #8b5cf6"]
        Message["Promotional Text<br/>Master building AI workflows"]
        PromoCode["AGENTX20<br/>20% discount code"]
        CTAButton["Enroll now button<br/>Link to Thinkific"]
    end
    
    subgraph "Behavior"
        MenuDetection["Detect Nextra Menu<br/>nx-overflow-hidden class"]
        HideOnMenu["Hide when menu open<br/>display: none"]
        HoverEffects["Hover animations<br/>scale + color change"]
    end
    
    Component --> State
    Component --> Observer
    Component --> Render
    
    Render --> Container
    Container --> Message
    Container --> PromoCode
    Container --> CTAButton
    
    Observer --> MenuDetection
    MenuDetection --> HideOnMenu
    CTAButton --> HoverEffects
```

**Component Details:**

**State Management** [components/AnnouncementBar.tsx:5]():
- `isMenuOpen` state tracks Nextra's mobile menu status
- MutationObserver [components/AnnouncementBar.tsx:9-20]() watches document.body for class changes
- Hides announcement bar when `nx-overflow-hidden` class is present

**Styling Configuration** [components/AnnouncementBar.tsx:26-35]():
- Purple background (`#8b5cf6`) matching brand colors
- Full-width positioning
- Conditional display based on menu state

**Promotional Content** [components/AnnouncementBar.tsx:37]():
- Current promotion: Claude Code course with `AGENTX20` discount code
- Call-to-action button with hover effects [components/AnnouncementBar.tsx:53-60]()
- Direct link to Thinkific course page: `dair-ai.thinkific.com/courses/claude-code-for-everyone-2`

**Interactive Features:**
- Hover animation: `scale(1.05)` and background color transition
- Inline styles for immediate visual feedback
- External link with `target="_blank"` and security attributes

**Sources:** [components/AnnouncementBar.tsx:1-69]()

---

## External Platform Integration

### Thinkific Course Platform

DAIR.AI hosts course content on the Thinkific learning management system.

**Course Catalog Structure:**

| Course Name | Level | Topics | Promotional Link |
|-------------|-------|--------|------------------|
| Intro to Prompt Engineering | Beginner | Basic prompting techniques | Referenced in services |
| Advanced Prompt Engineering | Advanced | Complex reasoning patterns | Referenced in services |
| Intro to AI Agents | Intermediate | Agent frameworks | Referenced in services |
| Agents with n8n | Intermediate | Workflow automation | Referenced in services |
| RAG Systems | Advanced | Retrieval augmented generation | Referenced in services |
| Advanced Agents | Advanced | Production agent systems | Referenced in services |
| Claude Code for Everyone | All levels | Claude API, AI workflows | Featured in AnnouncementBar |

**Integration Points:**
- Base URL: `dair-ai.thinkific.com`
- Course links embedded in [components/AnnouncementBar.tsx:39]()
- Services pages reference cohort scheduling [pages/services.en.mdx:10]()
- Discount code distribution through announcement bar

**Sources:** [components/AnnouncementBar.tsx:37-63](), [pages/services.en.mdx:10]()

### Calendly Booking Integration

Direct scheduling integration for consulting sessions:

**Configuration:**
- Booking URL: `calendly.com/elvisosaravia/connect-with-elvis-saravia`
- Linked from services pages [pages/services.en.mdx:19]()
- Enables immediate consultation scheduling without email back-and-forth

**Sources:** [pages/services.en.mdx:19](), [pages/services.kr.mdx:19]()

### Email Contact System

Two primary email addresses serve different service inquiries:

| Email Address | Purpose | Referenced In |
|---------------|---------|---------------|
| `training@dair.ai` | Private training inquiries | [pages/services.en.mdx:12]() |
| `hello@dair.ai` | General consulting, custom solutions | [pages/services.en.mdx:19,26]() |

**Sources:** [pages/services.en.mdx:12,19,26]()

---

## Conversion Funnel Architecture

The system implements multiple touchpoints to guide users from free content to paid services.

```mermaid
graph TB
    subgraph "Entry_Points"
        FreeContent["Free Documentation<br/>Learning techniques"]
        GitHubUsers["GitHub Visitors<br/>Technical audience"]
        SearchTraffic["Search Traffic<br/>Technical queries"]
    end
    
    subgraph "Engagement_Layer"
        ReadContent["User reads guides<br/>Learns techniques"]
        TryNotebooks["Executes notebooks<br/>Hands-on practice"]
        FollowCommunity["Joins community<br/>Discord/Twitter"]
    end
    
    subgraph "Conversion_Touchpoints"
        AnnouncementBarView["AnnouncementBar<br/>Persistent top banner"]
        ServicesPageVisit["Services Page<br/>Explicit offerings"]
        CourseMenuClick["Courses Menu<br/>Navigation link"]
    end
    
    subgraph "Conversion_Actions"
        CourseEnroll["Course Enrollment<br/>Thinkific platform"]
        TrainingInquiry["Training Inquiry<br/>Email to training@dair.ai"]
        ConsultingBook["Consulting Booking<br/>Calendly scheduling"]
        CustomInquiry["Custom Solutions<br/>Email to hello@dair.ai"]
    end
    
    FreeContent --> ReadContent
    GitHubUsers --> ReadContent
    SearchTraffic --> ReadContent
    
    ReadContent --> TryNotebooks
    ReadContent --> FollowCommunity
    
    TryNotebooks --> AnnouncementBarView
    FollowCommunity --> AnnouncementBarView
    ReadContent --> ServicesPageVisit
    ReadContent --> CourseMenuClick
    
    AnnouncementBarView --> CourseEnroll
    ServicesPageVisit --> TrainingInquiry
    ServicesPageVisit --> ConsultingBook
    ServicesPageVisit --> CustomInquiry
    CourseMenuClick --> CourseEnroll
```

**Conversion Strategy:**
1. **Awareness Phase:** Users discover free content through search, GitHub, or social media
2. **Engagement Phase:** Users learn from documentation, execute notebooks, join community
3. **Conversion Phase:** Multiple touchpoints (announcement bar, services page, courses menu) present paid offerings
4. **Action Phase:** Users convert through course enrollment, training inquiry, consulting booking, or custom solution request

**Sources:** [components/AnnouncementBar.tsx:1-69](), [pages/services.en.mdx:1-28]()

---

## Multilingual Service Support

Service pages are replicated across 11 language variants to match the documentation's internationalization.

**Language Coverage:**

| Language | File | Completion Status |
|----------|------|-------------------|
| English | services.en.mdx | Full content |
| Chinese | services.zh.mdx | English content (pending translation) |
| Korean | services.kr.mdx | English content (pending translation) |
| Japanese | services.jp.mdx | English content (pending translation) |
| Spanish | services.es.mdx | English content (pending translation) |
| French | services.fr.mdx | English content (pending translation) |
| Italian | services.it.mdx | English content (pending translation) |
| Portuguese | services.pt.mdx | English content (pending translation) |
| German | services.de.mdx | English content (pending translation) |
| Turkish | services.tr.mdx | English content (pending translation) |
| Finnish | services.fi.mdx | English content (pending translation) |
| Catalan | services.ca.mdx | English content (pending translation) |

**Implementation Pattern:**
All files follow identical structure [pages/services.en.mdx:1-28]() with same external links and contact information. The multilingual strategy ensures service accessibility regardless of user language preference, though actual localization is pending.

**Sources:** [pages/services.en.mdx:1-28](), [pages/services.zh.mdx:1-28](), [pages/services.kr.mdx:1-28](), [pages/services.jp.mdx:1-28](), [pages/services.es.mdx:1-28](), [pages/services.fr.mdx:1-28]()

---

## Business Model Summary

The Prompt Engineering Guide implements a sustainable open-source business model:

**Free Tier:**
- Complete documentation (745+ pages)
- Jupyter notebooks with executable examples
- 70+ external tool catalog
- Community support channels
- MIT licensed codebase

**Revenue Streams:**
1. **Course Sales:** Thinkific-hosted courses ($199-$249 range with promotional discounts)
2. **Private Training:** Custom team workshops (price on inquiry)
3. **Consulting Services:** Expert technical guidance (hourly/project rates)
4. **Custom Solutions:** Tailored AI implementations (project-based pricing)
5. **Sponsorship:** Footer placement (SerpAPI)

**Value Proposition Separation:**
- Free content builds expertise and trust
- Paid services offer implementation support and structured learning
- Clear separation prevents paywall perception while monetizing advanced needs

This architecture enables DAIR.AI to maintain the guide as a public educational resource while generating sustainable revenue from professional services and structured training programs.

**Sources:** [components/AnnouncementBar.tsx:1-69](), [pages/services.en.mdx:1-28]()