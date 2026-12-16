<!-- source: DeepWiki mcp.deepwiki.com · repo immersive-translate/immersive-translate · page 9 Contributing · fetched 2026-11-19 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_english.md](README_english.md)

</details>



This document explains how to contribute to the Immersive Translate project. Because Immersive Translate is a closed-source commercial product, traditional source code contributions are not possible. However, the project welcomes and relies on community participation through bug reports, feature requests, testing, feedback, and financial support.

For information about the project's transition to a closed-source model, see [Project History](#1.2). For details about subscription tiers and how financial contributions support development, see [Subscription & Monetization](#8).

**Important Note:** This repository does not contain the source code for Immersive Translate. It serves as a release distribution point and feedback collection hub. The old open-source version was archived on January 17, 2023.

Sources: [README.md:1-12](), [README_english.md:1-14]()

---

## Contribution Channels

Since Immersive Translate is closed-source software, contributions follow a different model than traditional open-source projects. The following diagram illustrates the available contribution channels and how they flow through the project ecosystem:

### Contribution Workflow

```mermaid
graph TB
    subgraph "Community Contributors"
        USER["Users"]
        TESTERS["Beta Testers"]
        SUPPORTERS["Financial Supporters"]
    end
    
    subgraph "Contribution Channels"
        ISSUES["GitHub Issues<br/>Bug Reports & Feature Requests"]
        RELEASES["GitHub Releases<br/>Testing & Feedback"]
        FINANCIAL["Financial Support<br/>Subscriptions & Donations"]
        SOCIAL["Social Media<br/>Reviews & Recommendations"]
    end
    
    subgraph "Project Responses"
        TRIAGE["Issue Triage<br/>Bug Tracking"]
        DEV["Development Team<br/>Closed Source"]
        ROADMAP["Product Roadmap<br/>Feature Planning"]
        RELEASE_CYCLE["Release Cycle<br/>New Versions"]
    end
    
    subgraph "Output"
        NEW_RELEASE["New Release<br/>dist/ artifacts"]
        DOCS["Documentation Updates<br/>immersivetranslate.com"]
        CHANGELOG["Release Notes<br/>GitHub Release Page"]
    end
    
    USER --> ISSUES
    USER --> SOCIAL
    TESTERS --> RELEASES
    SUPPORTERS --> FINANCIAL
    
    ISSUES --> TRIAGE
    RELEASES --> TRIAGE
    SOCIAL --> ROADMAP
    FINANCIAL --> DEV
    
    TRIAGE --> DEV
    DEV --> RELEASE_CYCLE
    ROADMAP --> DEV
    
    RELEASE_CYCLE --> NEW_RELEASE
    RELEASE_CYCLE --> DOCS
    RELEASE_CYCLE --> CHANGELOG
    
    NEW_RELEASE --> RELEASES
    CHANGELOG --> ISSUES
```

Sources: [README.md:1-12](), [README_english.md:1-14]()

---

## Bug Reports and Feature Requests

The primary way to contribute to Immersive Translate is through GitHub Issues. The repository uses Issues to collect bug reports, feature requests, and user feedback. This system feeds directly into the development team's issue tracking and prioritization process.

For detailed guidelines on submitting effective reports, see [Bug Reports and Feature Requests](#9.1).

### Issue Submission Process

```mermaid
graph TB
    subgraph "User Actions"
        ENCOUNTER["Encounter Bug or<br/>Identify Missing Feature"]
        SEARCH["Search Existing Issues<br/>Check for Duplicates"]
        PREPARE["Prepare Information<br/>Screenshots, Logs, Steps"]
        SUBMIT["Submit GitHub Issue"]
    end
    
    subgraph "Issue Types"
        BUG["Bug Report<br/>Translation errors<br/>UI glitches<br/>Performance problems"]
        FEATURE["Feature Request<br/>New translation services<br/>UI improvements<br/>Platform support"]
        FEEDBACK["General Feedback<br/>User experience<br/>Suggestions"]
    end
    
    subgraph "Repository Processing"
        TRIAGE["Team Triage<br/>Label assignment<br/>Priority assessment"]
        TRACKING["Internal Tracking<br/>Development board"]
        CLOSURE["Issue Resolution<br/>Fix in release or<br/>Won't fix decision"]
    end
    
    ENCOUNTER --> SEARCH
    SEARCH --> PREPARE
    PREPARE --> SUBMIT
    
    SUBMIT --> BUG
    SUBMIT --> FEATURE
    SUBMIT --> FEEDBACK
    
    BUG --> TRIAGE
    FEATURE --> TRIAGE
    FEEDBACK --> TRIAGE
    
    TRIAGE --> TRACKING
    TRACKING --> CLOSURE
    
    CLOSURE -.->|"Reference in release notes"| SUBMIT
```

### Effective Bug Report Components

A high-quality bug report should include the following information to help the development team reproduce and fix the issue:

| Component | Description | Example |
|-----------|-------------|---------|
| **Title** | Clear, concise summary of the problem | "DeepL translation fails on Twitter for Japanese to English" |
| **Environment** | Browser, extension version, OS | Chrome 120, Extension v0.9.5, Windows 11 |
| **Steps to Reproduce** | Numbered list of actions to trigger the bug | 1. Navigate to twitter.com<br/>2. Select DeepL service<br/>3. Click translate button |
| **Expected Behavior** | What should happen | Translation should appear below original text |
| **Actual Behavior** | What actually happens | Error message appears: "Translation failed" |
| **Screenshots/Video** | Visual evidence of the problem | Screenshot showing error state |
| **Console Logs** | Browser developer console output | Error messages or warnings |
| **Configuration** | Relevant extension settings | Translation mode: dual, Target language: English |
| **Frequency** | How often the bug occurs | Always / Sometimes / Rarely |

### Feature Request Guidelines

When submitting feature requests, consider the following:

**Clearly Define the Use Case:**
- What problem does this feature solve?
- Who would benefit from this feature?
- How frequently would users need this functionality?

**Provide Context:**
- Are there existing workarounds?
- How does this fit with existing features?
- Examples from other tools or extensions

**Consider Scope:**
- Is this a small enhancement or major feature?
- Would this require new translation services or APIs?
- Does it affect specific content types (PDF, video, images)?

Sources: [README.md:1-12](), [README_english.md:1-14]()

---

## Financial Support

Financial contributions directly support the development and maintenance of Immersive Translate. The project operates on a freemium model with multiple subscription tiers, and also accepts direct donations.

For details on subscription features and pricing, see [Subscription Tiers](#8.1).

### Support Options

```mermaid
graph LR
    subgraph "Free Users"
        FREE_USER["Free User<br/>Basic features"]
    end
    
    subgraph "Subscription Tiers"
        PRO_SUB["Pro Subscription<br/>Premium translation services<br/>PDF Pro, AI subtitles<br/>Cloud sync"]
        MAX_SUB["Max Subscription<br/>Advanced AI models<br/>Higher quotas<br/>Premium support"]
    end
    
    subgraph "Alternative Support"
        DONATION["Direct Donation<br/>One-time or recurring<br/>PayPal, Patreon, etc"]
        REWARD["Reward System<br/>Complete tasks<br/>Earn tokens"]
    end
    
    subgraph "Impact"
        DEV_FUNDING["Development Resources<br/>New features<br/>Bug fixes<br/>Infrastructure"]
        SUSTAINABILITY["Project Sustainability<br/>Long-term maintenance<br/>Server costs<br/>API expenses"]
    end
    
    FREE_USER -->|"Upgrade"| PRO_SUB
    PRO_SUB -->|"Upgrade"| MAX_SUB
    FREE_USER -->|"Contribute"| DONATION
    FREE_USER -->|"Participate"| REWARD
    
    PRO_SUB --> DEV_FUNDING
    MAX_SUB --> DEV_FUNDING
    DONATION --> DEV_FUNDING
    
    DEV_FUNDING --> SUSTAINABILITY
```

### Subscription Benefits

Subscribing to Immersive Translate provides several benefits beyond accessing premium features:

1. **Direct Development Support:** Subscription revenue funds ongoing development, server infrastructure, and API costs for translation services
2. **Feature Prioritization:** Subscriber feedback often receives higher priority in feature planning
3. **Premium Support:** Higher-tier subscribers receive dedicated support channels
4. **Cloud Services:** Access to cloud synchronization, backup, and cross-device settings

### Donation Options

For users who want to support the project without subscribing, direct donations are accepted. These contributions help maintain the free tier and fund development of new features that benefit all users.

For current donation links and sponsorship options, see [Support and Donations](#9.2).

Sources: [README.md:1-12](), [README_english.md:1-14]()

---

## Testing and Feedback

Beta testing and early feedback on new releases help identify issues before they affect the broader user base. The extension releases new versions regularly through GitHub Releases, and users can help test these versions and provide feedback.

### Release Testing Workflow

```mermaid
graph TB
    subgraph "Release Preparation"
        DEV_BUILD["Development Team<br/>Builds new version"]
        DIST_PACKAGE["Package dist/ artifacts<br/>Chrome, Firefox, Userscript"]
        PRE_RELEASE["Create GitHub Release<br/>Tag version"]
    end
    
    subgraph "Distribution Channels"
        GH_RELEASE["GitHub Releases<br/>Download packages"]
        CHROME_STORE["Chrome Web Store<br/>Auto-update"]
        FIREFOX_STORE["Firefox Add-ons<br/>Auto-update"]
        USERSCRIPT["GreasyFork<br/>Tampermonkey update"]
    end
    
    subgraph "Testing Activities"
        INSTALL["Install/Update<br/>Extension"]
        TEST_BASIC["Test Basic Functions<br/>Web translation<br/>Service selection"]
        TEST_ADVANCED["Test Advanced Features<br/>PDF translation<br/>Video subtitles<br/>Image translation"]
        TEST_EDGE["Test Edge Cases<br/>Specific sites<br/>Unusual content"]
    end
    
    subgraph "Feedback Submission"
        WORKS["Report Success<br/>Comment on release"]
        BROKEN["Report Issues<br/>Create GitHub Issue<br/>Reference release version"]
        REGRESSION["Report Regressions<br/>Features that broke<br/>Comparison with previous"]
    end
    
    DEV_BUILD --> DIST_PACKAGE
    DIST_PACKAGE --> PRE_RELEASE
    
    PRE_RELEASE --> GH_RELEASE
    PRE_RELEASE --> CHROME_STORE
    PRE_RELEASE --> FIREFOX_STORE
    PRE_RELEASE --> USERSCRIPT
    
    GH_RELEASE --> INSTALL
    CHROME_STORE --> INSTALL
    FIREFOX_STORE --> INSTALL
    USERSCRIPT --> INSTALL
    
    INSTALL --> TEST_BASIC
    TEST_BASIC --> TEST_ADVANCED
    TEST_ADVANCED --> TEST_EDGE
    
    TEST_BASIC --> WORKS
    TEST_BASIC --> BROKEN
    TEST_ADVANCED --> BROKEN
    TEST_EDGE --> BROKEN
    TEST_EDGE --> REGRESSION
    
    WORKS -.->|"Confidence"| DEV_BUILD
    BROKEN -.->|"Fix"| DEV_BUILD
    REGRESSION -.->|"Priority fix"| DEV_BUILD
```

### What to Test

When testing new releases, focus on the following areas:

**Core Functionality:**
- Web page translation on common sites (Wikipedia, news sites, social media)
- Translation service selection (verify API keys still work)
- Language detection and target language selection
- Translation modes (dual display vs. translation-only)

**Content Type Support:**
- PDF translation with layout preservation
- Video subtitle translation on platforms like YouTube, Netflix
- Image and manga translation
- E-book translation (EPUB files)
- Input box translation

**Platform-Specific:**
- Browser compatibility (Chrome, Firefox, Edge)
- Userscript functionality (Tampermonkey, Violentmonkey)
- Mobile browser behavior (iOS Safari, Android Chrome)

**Configuration Persistence:**
- Settings saved correctly
- Cloud sync working (for Pro users)
- Custom service configurations retained

### Providing Useful Feedback

When testing, provide feedback that includes:

1. **Version Information:** Exact extension version from release notes
2. **Test Environment:** Browser, OS, device type
3. **Test Results:** What you tested and what you found
4. **Comparisons:** How it differs from the previous version
5. **Specifics:** URLs, translation services, settings used

Sources: [README.md:1-12](), [README_english.md:1-14]()

---

## Community Participation

Beyond direct contributions, community members can help grow and improve Immersive Translate through various indirect activities:

### Spreading Awareness

**Social Media and Reviews:**
- Write reviews on browser extension stores (Chrome Web Store, Firefox Add-ons)
- Share experiences on social media platforms
- Create tutorial videos or blog posts
- Recommend to friends, colleagues, or online communities

**Content Creation:**
- Write guides for specific use cases (academic research, language learning, manga reading)
- Create comparison videos with other translation tools
- Document workflows and productivity tips
- Share configuration tips for specific languages or sites

### Helping Other Users

**Community Support:**
- Answer questions in GitHub Issues
- Share solutions to common problems
- Provide translations for error messages or interface elements
- Help troubleshoot user configuration issues

**Knowledge Sharing:**
- Document site-specific configuration tips
- Share custom service configurations (for Ollama, custom APIs)
- Explain translation quality differences between services
- Provide language-specific usage recommendations

### Localization Assistance

While the extension's localization files are maintained internally, users can:
- Report incorrect or unclear translations in the interface
- Suggest better phrasing for specific languages
- Identify untranslated UI elements
- Provide context for better localization

For information on the localization system, see [Localization](#7).

Sources: [README.md:1-12](), [README_english.md:1-14]()

---

## Contribution Best Practices

To make contributions as effective as possible:

### Before Submitting Issues

1. **Search existing issues** to avoid duplicates
2. **Check documentation** at immersivetranslate.com
3. **Test with different services** to isolate the problem
4. **Verify extension is up to date** by checking GitHub Releases
5. **Clear cache and restart** browser to eliminate transient issues

### When Reporting Problems

1. **Be specific:** Vague reports like "translation doesn't work" are difficult to act on
2. **Provide context:** What were you doing? What site? What service?
3. **Include evidence:** Screenshots, console logs, network traces
4. **Respect maintainers' time:** Format reports clearly with all necessary information
5. **Follow up:** Respond to questions from the development team

### When Requesting Features

1. **Explain the value:** Why is this feature important?
2. **Consider feasibility:** Some features may require significant API changes
3. **Be patient:** Feature development takes time, especially for complex requests
4. **Understand priorities:** Critical bugs and Pro features may be prioritized
5. **Respect decisions:** Not all feature requests can be implemented

### Community Guidelines

1. **Be respectful:** Treat maintainers and other users with courtesy
2. **Stay on topic:** Keep discussions focused on Immersive Translate
3. **Be constructive:** Focus on solutions, not just complaints
4. **Help others:** Share knowledge when you can
5. **Follow platform rules:** Adhere to GitHub's community guidelines

Sources: [README.md:1-12](), [README_english.md:1-14]()

---

## Contribution Impact

Understanding how contributions flow through the project ecosystem:

```mermaid
graph TB
    subgraph "Community Input"
        BUG_REPORTS["Bug Reports<br/>Issue identification"]
        FEATURE_REQ["Feature Requests<br/>User needs"]
        TESTING["Testing Feedback<br/>Quality assurance"]
        FINANCIAL["Financial Support<br/>Resource funding"]
    end
    
    subgraph "Development Process"
        PRIORITIZATION["Priority Assessment<br/>Impact vs effort<br/>User count<br/>Severity"]
        IMPLEMENTATION["Implementation<br/>Closed source development"]
        TESTING_INT["Internal Testing<br/>Quality control"]
        RELEASE_PREP["Release Preparation<br/>Packaging & notes"]
    end
    
    subgraph "Distribution"
        RELEASE["GitHub Release<br/>dist/ packages"]
        STORES["Store Updates<br/>Chrome, Firefox"]
        CHANGELOG["Release Notes<br/>Acknowledgments"]
    end
    
    subgraph "User Impact"
        FIXES["Bug Fixes<br/>Resolved issues"]
        NEW_FEATURES["New Features<br/>Enhanced functionality"]
        IMPROVEMENTS["Improvements<br/>Better UX, performance"]
        STABILITY["Stability<br/>Fewer crashes"]
    end
    
    BUG_REPORTS --> PRIORITIZATION
    FEATURE_REQ --> PRIORITIZATION
    TESTING --> PRIORITIZATION
    FINANCIAL --> IMPLEMENTATION
    
    PRIORITIZATION --> IMPLEMENTATION
    IMPLEMENTATION --> TESTING_INT
    TESTING_INT --> RELEASE_PREP
    
    RELEASE_PREP --> RELEASE
    RELEASE_PREP --> STORES
    RELEASE_PREP --> CHANGELOG
    
    RELEASE --> FIXES
    RELEASE --> NEW_FEATURES
    STORES --> IMPROVEMENTS
    CHANGELOG --> STABILITY
```

### Measurable Impact

Community contributions have measurable effects:

| Contribution Type | Direct Impact | Examples |
|-------------------|---------------|----------|
| **Bug Reports** | Issues fixed in next release | Translation failures, UI glitches, performance problems |
| **Feature Requests** | New capabilities added | New translation services, improved PDF handling, additional sites |
| **Testing** | Release quality improved | Fewer post-release hotfixes, better stability |
| **Financial Support** | Development resources increased | Faster feature development, better infrastructure |
| **Reviews** | User base growth | Higher store rankings, more downloads |
| **Documentation** | Reduced support burden | Fewer duplicate questions, better self-service |

### Acknowledgments

Contributors are acknowledged through:
- Issue comments and closure notes
- Release notes mentioning significant bug reports
- Credit in documentation for substantial feedback
- Recognition in community channels

Sources: [README.md:1-12](), [README_english.md:1-14]()

---

