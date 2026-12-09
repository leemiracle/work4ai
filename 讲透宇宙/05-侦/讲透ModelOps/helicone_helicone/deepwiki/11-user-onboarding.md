<!-- source: DeepWiki mcp.deepwiki.com · repo helicone/helicone · page 11 User Onboarding · fetched 2026-11-28 -->

# User Onboarding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/components/templates/welcome/diffHighlight.tsx](web/components/templates/welcome/diffHighlight.tsx)
- [web/components/templates/welcome/steps/codeIntegration.tsx](web/components/templates/welcome/steps/codeIntegration.tsx)
- [web/components/templates/welcome/steps/features.tsx](web/components/templates/welcome/steps/features.tsx)
- [web/components/templates/welcome/steps/generateAPIKey.tsx](web/components/templates/welcome/steps/generateAPIKey.tsx)
- [web/components/templates/welcome/steps/getStarted.tsx](web/components/templates/welcome/steps/getStarted.tsx)
- [web/components/templates/welcome/steps/integrations.tsx](web/components/templates/welcome/steps/integrations.tsx)
- [web/components/templates/welcome/steps/providerIntegrations.tsx/anthropicSnippets.tsx](web/components/templates/welcome/steps/providerIntegrations.tsx/anthropicSnippets.tsx)
- [web/components/templates/welcome/steps/providerIntegrations.tsx/azureSnippets.tsx](web/components/templates/welcome/steps/providerIntegrations.tsx/azureSnippets.tsx)
- [web/components/templates/welcome/steps/providerIntegrations.tsx/openAISnippets.tsx](web/components/templates/welcome/steps/providerIntegrations.tsx/openAISnippets.tsx)
- [web/components/templates/welcome/steps/stepList.tsx](web/components/templates/welcome/steps/stepList.tsx)
- [web/components/templates/welcome/steps/userSettings.tsx](web/components/templates/welcome/steps/userSettings.tsx)
- [web/pages/onboarding/integrate/proxy/index.tsx](web/pages/onboarding/integrate/proxy/index.tsx)
- [web/pages/welcome.tsx](web/pages/welcome.tsx)
- [web/public/assets/welcome/dark.png](web/public/assets/welcome/dark.png)
- [web/public/assets/welcome/light.png](web/public/assets/welcome/light.png)
- [web/public/static/logo-clear.png](web/public/static/logo-clear.png)

</details>



This document describes the new user onboarding flow in Helicone, which guides users through setting up their first integration and exploring key features. The onboarding system helps users get started with LLM observability by walking them through API key generation, integration setup, and feature discovery.

For information about authentication and organization management, see [Authentication & Organizations](#5.2). For gateway integration details beyond the onboarding flow, see [Gateway Integration](#12).

## Overview

The user onboarding system is implemented as a multi-step wizard that guides new users through:

1. Organization creation and setup
2. Integration method selection and API key generation
3. Code integration with their LLM providers
4. Feature exploration and tooling overview

The onboarding flow is accessible via the `/welcome` and `/onboarding` routes and provides interactive code examples with syntax highlighting for multiple providers and programming languages.

## Onboarding Flow Architecture

```mermaid
graph TD
    Welcome["/welcome"] --> Redirect["Router redirect"]
    Redirect --> OnboardingPage["/onboarding"]
    
    OnboardingPage --> StepList["StepList component"]
    StepList --> Step1["Create Organization"]
    StepList --> Step2["Integrate with Helicone"]
    StepList --> Step3["Send First Event"]
    StepList --> Step4["Explore Features"]
    
    Step2 --> GenerateAPIKey["GenerateAPIKey component"]
    GenerateAPIKey --> IntegrationMethod{"Integration Method"}
    
    IntegrationMethod --> ProxyMethod["Proxy Integration"]
    IntegrationMethod --> AsyncMethod["Async Integration"]
    
    ProxyMethod --> ProviderSelection["Provider Selection"]
    ProviderSelection --> OpenAISnippets["OpenAI Integration"]
    ProviderSelection --> AzureSnippets["Azure Integration"] 
    ProviderSelection --> AnthropicSnippets["Anthropic Integration"]
    
    Step4 --> Features["Features component"]
    Features --> CustomProperties["Custom Properties"]
    Features --> PromptTemplating["Prompt Templating"]
    Features --> Caching["Response Caching"]
```

Sources: [web/pages/welcome.tsx:14-16](), [web/components/templates/welcome/steps/stepList.tsx:10-51](), [web/components/templates/welcome/steps/generateAPIKey.tsx:44-49]()

## Step Components

The onboarding flow consists of several step components that handle different phases of user setup:

### Step Navigation System

```mermaid
graph LR
    StepList["StepList component"] --> StepState["currentStep state"]
    StepState --> Step1["Step 1: Organization"]
    StepState --> Step2["Step 2: Integration"]
    StepState --> Step3["Step 3: First Event"]
    StepState --> Step4["Step 4: Features"]
    
    Step1 --> SetStep["setStep(2)"]
    Step2 --> SetStep
    Step3 --> SetStep
    Step4 --> Dashboard["Navigate to Dashboard"]
```

Sources: [web/components/templates/welcome/steps/stepList.tsx:3-8](), [web/components/templates/welcome/steps/stepList.tsx:134-142]()

### API Key Generation Component

The `GenerateAPIKey` component handles both the generation of Helicone API keys and the display of integration code examples:

```mermaid
graph TD
    GenerateAPIKey["GenerateAPIKey component"] --> UseEffect["useEffect hook"]
    UseEffect --> GenerateAPIKeyHelper["generateAPIKeyHelper"]
    GenerateAPIKeyHelper --> APIKeyState["apiKey state"]
    
    GenerateAPIKey --> IntegrationMethod{"selectedIntegrationMethod"}
    IntegrationMethod --> ProxyFlow["proxy flow"]
    IntegrationMethod --> AsyncFlow["async flow"]
    
    ProxyFlow --> ProviderSelection["Provider Selection UI"]
    ProviderSelection --> OpenAISnippets["OpenAISnippets component"]
    ProviderSelection --> AzureSnippets["AzureSnippets component"]
    ProviderSelection --> AnthropicSnippets["AnthropicSnippets component"]
    
    AsyncFlow --> AsyncCodeSamples["ASYNC_CODE_CONVERTS"]
    AsyncCodeSamples --> NodeJS["Node.js samples"]
    AsyncCodeSamples --> Python["Python samples"]
    
    APIKeyState --> DiffHighlight["DiffHighlight component"]
```

Sources: [web/components/templates/welcome/steps/generateAPIKey.tsx:71-100](), [web/components/templates/welcome/steps/generateAPIKey.tsx:17-42](), [web/components/templates/welcome/steps/generateAPIKey.tsx:105-194]()

## Integration Methods

### Proxy Integration

The proxy integration method changes the base URL of LLM provider SDKs to route through Helicone's gateway:

| Provider | Base URL | Headers Required |
|----------|----------|------------------|
| OpenAI | `https://oai.helicone.ai/v1` | `Helicone-Auth: Bearer {apiKey}` |
| Azure | `https://oai.helicone.ai/openai/deployments/{deployment}` | `Helicone-Auth`, `Helicone-OpenAI-Api-Base` |
| Anthropic | `https://anthropic.helicone.ai` | `Helicone-Auth: Bearer {apiKey}` |

Sources: [web/pages/onboarding/integrate/proxy/index.tsx:8-110](), [web/components/templates/welcome/steps/providerIntegrations.tsx/openAISnippets.tsx:21-29]()

### Async Integration

The async integration uses the `HeliconeAsyncLogger` to capture requests without modifying existing code:

```typescript
// Node.js example from codebase
const logger = new HeliconeAsyncLogger({
  apiKey: "Bearer {key}",
  providers: { openAI: OpenAI, anthropic: Anthropic }
});
logger.init();
```

Sources: [web/components/templates/welcome/steps/generateAPIKey.tsx:18-29](), [web/components/templates/welcome/steps/generateAPIKey.tsx:30-41]()

## Code Highlighting System

The onboarding flow uses a sophisticated code highlighting system to display integration examples:

```mermaid
graph TD
    DiffHighlight["DiffHighlight component"] --> PrismReactRenderer["prism-react-renderer"]
    DiffHighlight --> LangMappings["LANG_MAPPINGS"]
    DiffHighlight --> NewLines["newLines prop"]
    DiffHighlight --> OldLines["oldLines prop"]
    
    LangMappings --> TypeScript["typescript"]
    LangMappings --> Python["python"]
    LangMappings --> Bash["bash/curl"]
    
    NewLines --> GreenHighlight["Green background"]
    OldLines --> RedHighlight["Red background"]
    
    DiffHighlight --> ClipboardButton["Copy to clipboard"]
    ClipboardButton --> NotificationSystem["useNotification"]
```

Sources: [web/components/templates/welcome/diffHighlight.tsx:9-19](), [web/components/templates/welcome/diffHighlight.tsx:33-113]()

## Provider Integration Components

Each provider has a dedicated component that generates code snippets for multiple programming languages:

### OpenAI Integration Component

```mermaid
graph TD
    OpenAISnippets["OpenAISnippets component"] --> CodeConverts["CODE_CONVERTS object"]
    CodeConverts --> TypeScriptCode["TypeScript snippet"]
    CodeConverts --> PythonCode["Python snippet"]
    CodeConverts --> CurlCode["cURL snippet"]
    
    OpenAISnippets --> DiffLines["DIFF_LINES mapping"]
    DiffLines --> HighlightLines["Line highlighting config"]
    
    OpenAISnippets --> LanguageButtons["Language selection buttons"]
    LanguageButtons --> SetLang["setLang state"]
    SetLang --> DiffHighlight["DiffHighlight rendering"]
```

Sources: [web/components/templates/welcome/steps/providerIntegrations.tsx/openAISnippets.tsx:8-40](), [web/components/templates/welcome/steps/providerIntegrations.tsx/openAISnippets.tsx:105-115]()

## Features Exploration

The final onboarding step introduces users to key Helicone features through interactive tabs:

```mermaid
graph TD
    Features["Features component"] --> TabsComponent["Tabs UI component"]
    TabsComponent --> CustomProperties["Custom Properties tab"]
    TabsComponent --> PromptTemplating["Prompt Templating tab"]
    TabsComponent --> CachingTab["Caching tab"]
    
    CustomProperties --> PropertiesCode["Helicone-Property headers"]
    PromptTemplating --> HPFFunction["hpf template function"]
    CachingTab --> CacheHeader["Helicone-Cache-Enabled header"]
    
    Features --> ExternalLinks["Documentation links"]
    ExternalLinks --> DocsLink["docs.helicone.ai"]
    ExternalLinks --> CommunityLink["helicone.ai/community"]
```

Sources: [web/components/templates/welcome/steps/features.tsx:32-56](), [web/components/templates/welcome/steps/features.tsx:57-149]()

## Navigation and State Management

The onboarding flow maintains state through props and manages navigation between steps:

```mermaid
graph TD
    OnboardingState["Onboarding State"] --> CurrentStep["currentStep"]
    OnboardingState --> APIKey["apiKey"]
    OnboardingState --> IntegrationMethod["selectedIntegrationMethod"]
    
    Navigation["Navigation Methods"] --> PreviousStep["previousStep()"]
    Navigation --> NextStep["nextStep()"]
    Navigation --> SetCurrentStep["setCurrentStep()"]
    
    StepButtons["Step Navigation"] --> BackButton["Back button"]
    StepButtons --> NextButton["Next button"]
    StepButtons --> DashboardButton["Go to dashboard"]
    
    BackButton --> PreviousStep
    NextButton --> NextStep
    DashboardButton --> ExitOnboarding["Exit to main app"]
```

Sources: [web/components/templates/welcome/steps/features.tsx:6-10](), [web/components/templates/welcome/steps/features.tsx:161-173](), [web/components/templates/welcome/steps/stepList.tsx:3-8]()

## File Organization

The onboarding system is organized into several key directories and components:

- **Main Pages**: [web/pages/welcome.tsx](), [web/pages/onboarding/integrate/proxy/index.tsx]()
- **Step Components**: [web/components/templates/welcome/steps/]()
- **Provider Integrations**: [web/components/templates/welcome/steps/providerIntegrations.tsx/]()
- **Utilities**: [web/components/templates/welcome/diffHighlight.tsx](), [web/utils/generateAPIKeyHelper.ts]()

The onboarding flow leverages the broader Helicone architecture including the organization context, notification system, and authentication framework to provide a seamless user experience.

Sources: [web/components/templates/welcome/steps/generateAPIKey.tsx:2-15](), [web/components/templates/welcome/steps/features.tsx:1-4]()

---

