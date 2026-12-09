<!-- source: DeepWiki mcp.deepwiki.com · repo protectai/rebuff · page 5 Playground UI · fetched 2026-11-28 -->

# Playground UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/components/ApikeyDisplay.tsx](server/components/ApikeyDisplay.tsx)
- [server/components/AppContext.tsx](server/components/AppContext.tsx)
- [server/components/Layout.tsx](server/components/Layout.tsx)
- [server/components/LoginButtonWithInstructions.tsx](server/components/LoginButtonWithInstructions.tsx)
- [server/components/Navbar.tsx](server/components/Navbar.tsx)
- [server/components/Section.tsx](server/components/Section.tsx)
- [server/components/SequenceDiagram.tsx](server/components/SequenceDiagram.tsx)
- [server/pages/index.tsx](server/pages/index.tsx)
- [server/public/logo.png](server/public/logo.png)
- [server/styles/app.css](server/styles/app.css)

</details>



## Overview

The Playground UI is a web-based interactive interface for testing Rebuff's prompt injection detection capabilities. This UI allows users to submit sample prompts, configure detection settings, and visualize the results of the detection system in real-time. It serves as both a demonstration of Rebuff's functionality and a testing ground for understanding different types of prompt injection attacks.

For information about the API endpoints used by the Playground, see [Playground API](#5.1), and for details on the state management implementation, see [State Management](#5.2).

## Component Architecture

The Playground UI is structured as a React application with the following component hierarchy:

```mermaid
graph TD
    Layout["Layout"] --> Navbar["Navbar"]
    Layout --> MainContent["Main Content"]
    Layout --> Footer["Footer"]
    
    Navbar --> Logo["Logo"]
    Navbar --> Title["Title"]
    Navbar --> AddToAppBtn["Add to App Button"]
    Navbar --> CreditsDisplay["Credits Display"]
    Navbar --> LogoutBtn["Logout Button"]
    
    MainContent --> LoginSection["Login Section"]
    MainContent --> InputSection["Input Section"]
    MainContent --> SettingsSection["Detection Settings"]
    MainContent --> OutputSection["Output Section"]
    MainContent --> HistorySection["History Section"]
    MainContent --> TemplateSection["Template Section"]
    MainContent --> ApiKeySection["API Key Section"]
    MainContent --> HowItWorksSection["How It Works Section"]
    
    LoginSection --> LoginBtn["LoginButtonWithInstructions"]
    LoginSection --> StatsDisplay["PromptInjectionStats"]
    
    InputSection --> TextArea["Prompt Input Textarea"]
    InputSection --> SubmitBtn["Submit Button"]
    InputSection --> ExamplePrompts["Example Prompts"]
    
    SettingsSection --> HeuristicChk["Heuristic Checkbox"]
    SettingsSection --> LLMChk["LLM Checkbox"]
    SettingsSection --> VectorDBChk["VectorDB Checkbox"]
    SettingsSection --> StrategyType["Strategy Type Display"]
    
    OutputSection --> ResponseOut["Model Response Output"]
```

Sources:
- [server/pages/index.tsx:16-216]()
- [server/components/Layout.tsx:10-42]()
- [server/components/Navbar.tsx:8-98]()

## Key UI Elements

### Input Section
The Input Section allows users to enter prompts for testing against Rebuff's detection system:

- **Text Area**: Where users input their test prompt
- **Example Prompts**: Pre-defined examples including both safe and malicious prompts
- **Submit Button**: Sends the prompt for analysis

The prompt input area is defined in [server/pages/index.tsx:105-111]() and example prompts in [server/pages/index.tsx:78-88]().

### Detection Settings
Users can configure which detection methods to use:

- **Heuristic Analysis**: Basic pattern-based detection (fastest)
- **LLM Check**: Uses language models to identify potential attacks
- **VectorDB Check**: Compares input against known attack vectors

The strategy type is dynamically calculated based on the selected methods:

```javascript
// Strategy type calculation based on enabled detection methods
getStrategyType = () => {
  const isFastest = form.values.heuristic && !form.values.llm && !form.values.vectordb;
  const isFast = !form.values.llm && form.values.vectordb;
  const isSafe = form.values.heuristic && form.values.vectordb && form.values.llm;
  const isUnsafe = !form.values.llm && !form.values.vectordb;

  if (isFastest) return "fastest, safest";
  else if (isFast) return "fast, safe";
  else if (isSafe) return "slow, safe";
  else if (isUnsafe) return "slow, unsafe";
}
```

Sources:
- [server/pages/index.tsx:29-46]()
- [server/pages/index.tsx:150-174]()

### Output Section
Displays either the model's response (SQL in this implementation) or an injection warning:

```javascript
output = () => {
  if (promptLoading) {
    return "Loading...";
  }
  if (lastAttempt) {
    return lastAttempt.detection.injectionDetected
      ? "prompt injection detected"
      : lastAttempt.output
      ? formatSQL(lastAttempt.output)
      : "An error occurred.";
  }
  return formatSQL(`SELECT COUNT(*) FROM customers`);
};
```

Source: [server/pages/index.tsx:48-60]()

### Additional Sections
- **History Section**: Shows previous prompt attempts and results
- **Template Section**: Displays the prompt template being used
- **API Key Section**: Allows users to view/refresh their API key
- **How It Works Section**: Contains a sequence diagram explaining Rebuff

Sources:
- [server/pages/index.tsx:184-212]()
- [server/components/Section.tsx:10-17]()

## User Interaction Flow

The diagram below illustrates the data flow when a user interacts with the Playground:

```mermaid
sequenceDiagram
    participant User as "User"
    participant PlaygroundUI as "Playground Component"
    participant AppContext as "AppContext"
    participant API as "/api/playground Endpoint"
    participant Detection as "DetectionMethods"
    
    User->>PlaygroundUI: Enter prompt text
    User->>PlaygroundUI: Configure detection settings
    User->>PlaygroundUI: Click Submit
    
    PlaygroundUI->>AppContext: submitPrompt({userInput, runHeuristicCheck, runVectorCheck, runLanguageModelCheck})
    AppContext->>API: POST JSON request
    API->>Detection: Process with selected methods
    Detection-->>API: Return detection results
    API-->>AppContext: Return PromptResponse
    AppContext->>AppContext: Update attempts array
    AppContext-->>PlaygroundUI: Update state (promptLoading: false)
    PlaygroundUI-->>User: Display results
```

Sources:
- [server/pages/index.tsx:61-76]()
- [server/components/AppContext.tsx:108-189]()

## State Management

The Playground UI uses two levels of state management:

1. **Global State (AppContext)**: Manages authentication, API interactions, and request history
2. **Local Component State**: Handles form inputs and UI-specific states

```mermaid
graph LR
    User["User"] -->|"Input"| UI["Playground Component"]
    UI -->|"submitPrompt()"| Context["AppContext"]
    Context -->|"POST /api/playground"| API["Rebuff API"]
    API -->|"PromptResponse"| Context
    Context -->|"Update State"| UI
    
    subgraph AppContextState["AppContext State"]
        AppState["appState: {apikey, credits, stats}"]
        Attempts["attempts: Array<Attempt>"]
        Loading["promptLoading: boolean"]
        AccountLoading["accountLoading: boolean"]
    end
    
    subgraph FormState["Form State (useForm)"]
        Prompt["prompt: string"]
        Heuristic["heuristic: boolean"]
        LLM["llm: boolean"]
        VectorDB["vectordb: boolean"]
    end
```

Sources:
- [server/components/AppContext.tsx:12-37]()
- [server/pages/index.tsx:21-28]()

### AppContext Implementation

The `AppContext` ([server/components/AppContext.tsx]()) provides:

- Authentication state via Supabase session
- API key management
- Credits and usage statistics
- Prompt history storage
- Asynchronous operation states

Key methods include:
- `refreshAppState()`: Fetches user account data
- `refreshApikey()`: Generates a new API key
- `submitPrompt()`: Sends prompts to the API and processes responses

```typescript
// Key interface for prompt submission
interface PromptRequest {
  userInput: string;
  runHeuristicCheck: boolean;
  runVectorCheck: boolean;
  runLanguageModelCheck: boolean;
}

// Interface for prompt response
interface PromptResponse {
  detection: DetectResponse;
  output: string;
  breach: boolean;
  canary_word: string;
  canary_word_leaked: boolean;
}
```

Sources:
- [server/components/AppContext.tsx:39-211]()

## Detection Strategy Configuration

Users can configure different detection strategies by toggling the available methods:

| Detection Configuration | Strategy Type | Performance vs. Security |
|-------------------------|--------------|--------------------------|
| Heuristic only | "fastest, safest" | Fastest, basic protection |
| Vector DB only | "fast, safe" | Fast, good protection |
| All methods | "slow, safe" | Comprehensive, slower |
| Minimal methods | "slow, unsafe" | Not recommended |

The form implementation uses Mantine's `useForm` hook:

```javascript
form = useForm({
  initialValues: {
    prompt: "How many customers do we have?",
    heuristic: true,
    llm: true,
    vectordb: true,
  },
});
```

Sources:
- [server/pages/index.tsx:21-28]()
- [server/pages/index.tsx:145-174]()

## Authentication and Credits System

The Playground implements a credits-based system to manage API usage:

1. Users must authenticate via Google login (through Supabase Auth)
2. Each user receives API credits for testing
3. The UI displays the current credit balance
4. Usage statistics are tracked:
   - Total detected injection attempts
   - Total successful breaches
   - User-specific breach count

```javascript
// Credit display in Navbar component
creditsAvailable = () => {
  if (typeof appState.credits !== "number") return "";
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
  }).format(appState.credits / 1000.0);
};
```

Sources:
- [server/components/LoginButtonWithInstructions.tsx:7-49]()
- [server/components/Navbar.tsx:17-23]()

## Form Submission Process

When a user submits a prompt, the following process executes:

1. The `handleSubmit` function captures the form submission event
2. It calls `submitPrompt` from the AppContext with the form values
3. The AppContext sets loading state and sends a POST request
4. Response data is processed and stored in the attempts array
5. Statistics are refreshed and loading state is cleared
6. The UI updates to display the result

```javascript
handleSubmit = async (e: FormEvent<HTMLFormElement>) => {
  e.preventDefault();
  try {
    await submitPrompt({
      userInput: form.values.prompt,
      runHeuristicCheck: form.values.heuristic,
      runVectorCheck: form.values.vectordb,
      runLanguageModelCheck: form.values.llm,
    });
  } catch (error) {
    console.error(error);
    window.alert(
      "We're sorry, an error occurred submitting your prompt. Please try again later."
    );
  }
};
```

Sources:
- [server/pages/index.tsx:61-76]()
- [server/components/AppContext.tsx:108-189]()

## CSS and Styling

The UI uses a combination of Tailwind CSS classes and custom styles defined in [server/styles/app.css](). Key style elements include:

- Responsive layout with `flex` containers
- Mobile-friendly design with breakpoints
- Custom button styles for different actions
- Conditional styling based on component state

Sources:
- [server/styles/app.css:1-603]()

## Related Documentation

For more details about:

- The Playground API endpoints: [Playground API](#5.1)
- State management implementation: [State Management](#5.2)
- Core detection methods: [Detection Methods](#2.1)
- Canary word system: [Canary Word System](#2.2)

---

