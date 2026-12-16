<!-- source: DeepWiki mcp.deepwiki.com · repo ALwrity/ALwrity · page 5 Onboarding & Persona System · fetched 2026-11-19 -->

# Onboarding & Persona System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/OnboardingWizard/IntegrationsStep.tsx](frontend/src/components/OnboardingWizard/IntegrationsStep.tsx)
- [frontend/src/components/OnboardingWizard/WebsiteStep.tsx](frontend/src/components/OnboardingWizard/WebsiteStep.tsx)
- [frontend/src/components/OnboardingWizard/WebsiteStep/components/WebsiteIntegrationsSection.tsx](frontend/src/components/OnboardingWizard/WebsiteStep/components/WebsiteIntegrationsSection.tsx)
- [frontend/src/components/OnboardingWizard/WebsiteStep/components/index.ts](frontend/src/components/OnboardingWizard/WebsiteStep/components/index.ts)
- [frontend/src/components/OnboardingWizard/Wizard.tsx](frontend/src/components/OnboardingWizard/Wizard.tsx)
- [frontend/src/components/OnboardingWizard/common/LinkedInPlatformCard.tsx](frontend/src/components/OnboardingWizard/common/LinkedInPlatformCard.tsx)
- [frontend/src/components/OnboardingWizard/common/PlatformSection.tsx](frontend/src/components/OnboardingWizard/common/PlatformSection.tsx)
- [frontend/src/components/OnboardingWizard/common/usePlatformConnections.ts](frontend/src/components/OnboardingWizard/common/usePlatformConnections.ts)
- [frontend/src/components/WixCallbackPage/WixCallbackPage.tsx](frontend/src/components/WixCallbackPage/WixCallbackPage.tsx)

</details>



The Onboarding & Persona System serves as the foundational entry portal and psychological grounding engine for ALwrity. Its primary objective is to capture user intent, inspect target web properties, configure third-party publishing and analytics integrations, and synthesize a robust "Brand Persona Brain." This synthesized persona ensures that every subsequent content studio—whether generating long-form blog posts, podcast scripts, or social media updates—maintains strict alignment with the user's authentic brand voice, tone, and strategic goals.

---

## 5.1 Onboarding Wizard (Frontend Steps)

The frontend onboarding experience is orchestrated by `Wizard.tsx` [frontend/src/components/OnboardingWizard/Wizard.tsx:43-52](), which manages multi-step state progression, step validation [frontend/src/components/OnboardingWizard/Wizard.tsx:87-114](), and persistent local caching [frontend/src/components/OnboardingWizard/Wizard.tsx:129-136](). The wizard guides users through five discrete phases: website analysis (`WebsiteStep.tsx`), competitor research (`CompetitorAnalysisStep.tsx`), personalization (`PersonalizationStep.tsx`), integrations (`IntegrationsStep.tsx`), and final setup completion.

Within the website and integrations steps, specialized components handle URL validation, content crawling feedback, and OAuth token exchanges for platforms like WordPress, Wix, Google Search Console, Bing Webmaster Tools, and LinkedIn [frontend/src/components/OnboardingWizard/WebsiteStep/components/WebsiteIntegrationsSection.tsx:61-66](), [frontend/src/components/OnboardingWizard/common/LinkedInPlatformCard.tsx:67-77]().

For detailed component hierarchies, UI state machines, and step specifications, see [Onboarding Wizard (Frontend Steps)](#5.1)().

```mermaid
graph TD
    UserOnboarding["User Onboarding Flow"] --> WizardRoot["Wizard Component"]
    WizardRoot --> WebsiteAnalysis["Website Step"]
    WizardRoot --> CompetitorResearch["Research Step"]
    WizardRoot --> PersonalizationEngine["Personalization Step"]
    WizardRoot --> PlatformIntegrations["Integrations Step"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    
    style WizardRoot fill:#f4f4f4,stroke:#333,stroke-width:2px;
    style WebsiteAnalysis fill:#f9f9f9,stroke:#333,stroke-width:1px;
    style CompetitorResearch fill:#f9f9f9,stroke:#333,stroke-width:1px;
    style PersonalizationEngine fill:#f9f9f9,stroke:#333,stroke-width:1px;
    style PlatformIntegrations fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

**Code Entity Mapping:**
- `Wizard.tsx`: `frontend/src/components/OnboardingWizard/Wizard.tsx:43-52`
- `WebsiteStep.tsx`: `frontend/src/components/OnboardingWizard/WebsiteStep.tsx:74-111`
- `IntegrationsStep.tsx`: `frontend/src/components/OnboardingWizard/IntegrationsStep.tsx:24-30`
- `WebsiteIntegrationsSection.tsx`: `frontend/src/components/OnboardingWizard/WebsiteStep/components/WebsiteIntegrationsSection.tsx:61-66`

Sources: `frontend/src/components/OnboardingWizard/Wizard.tsx:43-172`, `frontend/src/components/OnboardingWizard/WebsiteStep.tsx:74-133`, `frontend/src/components/OnboardingWizard/IntegrationsStep.tsx:19-30`, `frontend/src/components/OnboardingWizard/WebsiteStep/components/WebsiteIntegrationsSection.tsx:61-125`

---

## 5.2 Onboarding Backend Services

The backend infrastructure supporting the onboarding workflow is responsible for handling step management routes, progress persistence, asynchronous website scraping, and API key provisioning. Operating in conjunction with Clerk authentication middleware, the backend ensures that user workspaces map securely to isolated configurations and stored analysis data.

These services coordinate website intake automation—fetching sitemaps, extracting SEO metadata, and feeding raw text content into the semantic processing pipeline. They also oversee secure credential management for external publishing targets and analytics providers.

For deep technical details on FastAPI router endpoints, background worker coordination, and database persistence models, see [Onboarding Backend Services](#5.2)().

```mermaid
graph TD
    ClientRequest["FastAPI Client Request"] --> OnboardingRouter["Onboarding API Router"]
    OnboardingRouter --> StepManager["Step Management Service"]
    OnboardingRouter --> CrawlerAutomation["Website Intake & Scraper"]
    OnboardingRouter --> KeyManager["API Key Management"]
    StepManager --> DBPersistence["User Workspace Persistence"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    
    style OnboardingRouter fill:#f4f4f4,stroke:#333,stroke-width:2px;
    style StepManager fill:#f9f9f9,stroke:#333,stroke-width:1px;
    style CrawlerAutomation fill:#f9f9f9,stroke:#333,stroke-width:1px;
    style KeyManager fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

**Code Entity Mapping:**
- FastAPI Routes: `backend/app/api/onboarding_utils.py`
- Website Automation: `backend/app/services/website_intake.py`
- Credential Storage: `backend/app/services/api_key_manager.py`

Sources: `frontend/src/components/OnboardingWizard/Wizard.tsx:71-84`, `frontend/src/components/OnboardingWizard/WebsiteStep/components/WebsiteIntegrationsSection.tsx:75-125`

---

## 5.3 Persona & Brand Voice

The Persona & Brand Voice system acts as the central cognitive brain for ALwrity. Powered by specialized services such as `persona_analysis_service`, this module evaluates linguistic patterns, vocabulary complexity, emotional resonance, and industry context extracted during the website crawl. 

The resulting profile goes beyond a static description; it generates platform-specific persona adaptations (e.g., professional tone for LinkedIn, conversational tone for blogs) and integrates directly into the chat context and prompt generation pipelines. This guarantees that all AI-generated assets adhere consistently to the established brand guidelines.

For comprehensive documentation on linguistic analyzers, platform persona overrides, and persona chat context integration, see [Persona & Brand Voice](#5.3)().

```mermaid
graph TD
    RawCrawlData["Crawled Website Data"] --> PersonaService["persona_analysis_service"]
    PersonaService --> LinguisticAnalyzer["Linguistic & Tone Analyzer"]
    LinguisticAnalyzer --> BrandBrain["Brand Persona Brain"]
    BrandBrain --> PlatformAdaptation["Platform Persona Adaptation"]
    BrandBrain --> LLMPromptInjection["Content Generation Grounding"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    
    style PersonaService fill:#f4f4f4,stroke:#333,stroke-width:2px;
    style LinguisticAnalyzer fill:#f9f9f9,stroke:#333,stroke-width:1px;
    style BrandBrain fill:#f9f9f9,stroke:#333,stroke-width:1px;
    style PlatformAdaptation fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

**Code Entity Mapping:**
- Persona Analysis Service: `backend/app/services/persona_analysis_service.py`
- Linguistic Analysis Engine: `backend/app/services/linguistic_analyzer.py`
- Context Injection: `backend/app/agents/persona_chat_context.py`

Sources: `frontend/src/components/OnboardingWizard/Wizard.tsx:97-105`, `frontend/src/components/OnboardingWizard/WebsiteStep.tsx:98-102`

---

