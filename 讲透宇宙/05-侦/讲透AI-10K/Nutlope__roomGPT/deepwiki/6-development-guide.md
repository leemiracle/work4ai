<!-- source: DeepWiki mcp.deepwiki.com · repo Nutlope/roomGPT · page 6 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



## Purpose and Scope

This development guide provides comprehensive information for developers working with the RoomGPT codebase. It covers the project structure, development setup, workflow practices, and contribution guidelines to help you effectively navigate and modify the codebase. For installation instructions and running the application locally, see [Setup and Installation](#1.3), and for a high-level overview of how the system works, refer to [System Architecture](#1.1).

## Project Structure

The RoomGPT codebase follows Next.js conventions with a clear separation of frontend components, API routes, and configuration files.

```mermaid
flowchart TD
    Root["Project Root"] --> Public["public/"]
    Root --> Src["src/"]
    Root --> Config["Configuration Files"]
    
    Src --> App["app/"]
    Src --> Components["components/"]
    
    App --> Pages["pages
        - dream
        - index"]
    App --> APIRoutes["api/generate"]
    
    Components --> UI["UI Components
        - CompareSlider
        - DropDown
        - Footer
        - Header
        - SquigglyLines
        - Toggle"]
    
    Config --> Package["package.json"]
    Config --> Next["next.config.js"]
    Config --> TailwindConfig["tailwind.config.js"]
    Config --> TSConfig["tsconfig.json"]
    Config --> Env[".env"]
```

### Key Directories and Files

| Directory/File | Purpose |
|----------------|---------|
| `/app` | Contains page components and API routes following Next.js App Router convention |
| `/app/api/generate` | API endpoint for room image generation |
| `/app/dream` | Main page where users upload and transform room images |
| `/components` | Reusable UI components |
| `/public` | Static assets like images and favicon |
| `next.config.js` | Next.js configuration |
| `package.json` | Project dependencies and scripts |
| `tailwind.config.js` | Tailwind CSS configuration |
| `.env` | Environment variables (not tracked in git) |

Sources: [README.md:1-56](), [package.json:1-36]()

## Development Environment Setup

### Prerequisites

Before starting development, ensure you have:

1. Node.js (v14 or later)
2. npm or yarn
3. Git
4. Code editor (VS Code recommended)

### Setting Up Your Development Environment

1. **Clone the repository**:
   ```bash
   git clone https://github.com/Nutlope/roomGPT
   cd roomGPT
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Set up environment variables**:
   Create a `.env` file in the root directory with the following variables:

   ```
   REPLICATE_API_KEY=your_replicate_api_key
   NEXT_PUBLIC_UPLOAD_API_KEY=your_bytescale_upload_key
   UPSTASH_REDIS_REST_URL=your_upstash_redis_url  # Optional for rate limiting
   UPSTASH_REDIS_REST_TOKEN=your_upstash_redis_token  # Optional for rate limiting
   ```

### External Service Setup

The application requires accounts on these services:

1. **Replicate** - For accessing the ControlNet ML model
2. **Bytescale** - For image upload functionality
3. **Upstash** - For Redis rate limiting (optional)

```mermaid
graph TD
    Dev["Developer"] -->|"Creates account"| ReplicateAccount["Replicate Account"]
    Dev -->|"Creates account"| BytescaleAccount["Bytescale Account"]
    Dev -->|"Creates account<br>(optional)"| UpstashAccount["Upstash Account"]
    
    ReplicateAccount -->|"Generates"| ReplicateAPIKey["REPLICATE_API_KEY"]
    BytescaleAccount -->|"Generates"| UploadAPIKey["NEXT_PUBLIC_UPLOAD_API_KEY"]
    UpstashAccount -->|"Creates Redis database"| RedisCredentials["Redis Credentials"]
    
    ReplicateAPIKey -->|"Added to"| EnvFile[".env file"]
    UploadAPIKey -->|"Added to"| EnvFile
    RedisCredentials -->|"Added to"| EnvFile
    
    EnvFile -->|"Enables"| LocalDev["Local Development"]
```

Sources: [README.md:13-31]()

## Development Workflow

### Running the Development Server

Start the development server with:

```bash
npm run dev
```

This will start the Next.js development server at `http://localhost:3000` with hot-reloading enabled.

### Development Process

```mermaid
flowchart LR
    Start["Start Dev Server"] -->|"npm run dev"| DevServer["Dev Server Running"]
    
    DevServer --> ModifyFrontend["Modify Frontend Components"]
    DevServer --> ModifyAPI["Modify API Routes"]
    DevServer --> ModifyConfig["Modify Configuration"]
    
    ModifyFrontend --> TestChanges["Test in Browser"]
    ModifyAPI --> TestChanges
    ModifyConfig --> TestChanges
    
    TestChanges -->|"Issues found"| FixIssues["Fix Issues"]
    FixIssues --> TestChanges
    
    TestChanges -->|"Changes working"| BuildApp["Build for Production"]
    
    BuildApp -->|"npm run build"| VerifyBuild["Verify Build"]
    VerifyBuild -->|"npm start"| TestProduction["Test Production Build"]
    
    TestProduction -->|"Ready for deployment"| DeployApp["Deploy Application"]
```

### Key Development Commands

| Command | Description |
|---------|-------------|
| `npm run dev` | Start development server |
| `npm run build` | Build application for production |
| `npm start` | Run the production build locally |

Sources: [package.json:3-7]()

## Key Components and How They Work

### Frontend Components

The frontend is built with React components using Next.js and styled with Tailwind CSS. Here are the key components:

1. **Dream Page** (`/app/dream/page.tsx`)
   - Main page for room redesign functionality
   - Manages room type and theme selection
   - Handles image upload and display

2. **CompareSlider** (`/components/CompareSlider.tsx`)
   - Provides a slider UI to compare before/after room images
   - Uses `react-compare-slider` library

3. **DropDown** (`/components/DropDown.tsx`)
   - Dropdown component for selecting room type and style
   - Built with Headless UI components

4. **Toggle** (`/components/Toggle.tsx`)
   - Toggle component for binary options

```mermaid
graph TD
    DreamPage["Dream Page<br>/app/dream/page.tsx"] -->|"Uses"| BytescaleUpload["Bytescale Upload Widget"]
    DreamPage -->|"Uses"| CompareSlider["CompareSlider.tsx"]
    DreamPage -->|"Uses"| DropDown["DropDown.tsx"]
    DreamPage -->|"Uses"| Toggle["Toggle.tsx"]
    
    Header["Header.tsx"] -->|"Used by"| Layout["App Layout"]
    Footer["Footer.tsx"] -->|"Used by"| Layout
    
    DreamPage -->|"Fetches data from"| GenerateAPI["generate API Route"]
    
    subgraph "Frontend Component Interaction"
        DreamPage
        BytescaleUpload
        CompareSlider
        DropDown
        Toggle
        Header
        Footer
        Layout
    end
    
    subgraph "Backend Communication"
        GenerateAPI
    end
```

### API Routes

RoomGPT uses Next.js API routes to handle server-side functionality:

1. **Generate API** (`/app/api/generate/route.ts`)
   - Processes room transformation requests
   - Implements rate limiting using Upstash Redis
   - Communicates with Replicate API for ML model inference
   - Returns the generated room image URL

```mermaid
sequenceDiagram
    participant Client as "Client-side Code"
    participant GenerateAPI as "/api/generate Route"
    participant RateLimit as "Rate Limiter"
    participant ReplicateAPI as "Replicate API"
    
    Client->>GenerateAPI: POST /api/generate
    GenerateAPI->>RateLimit: Check rate limit
    
    alt Rate limit not exceeded
        RateLimit->>GenerateAPI: Allow request
        GenerateAPI->>ReplicateAPI: Send prediction request
        ReplicateAPI->>GenerateAPI: Return prediction ID
        loop Until complete
            GenerateAPI->>ReplicateAPI: Poll for results
        end
        ReplicateAPI->>GenerateAPI: Return generated image
        GenerateAPI->>Client: Return image URL
    else Rate limit exceeded
        RateLimit->>GenerateAPI: Reject request
        GenerateAPI->>Client: Return 429 Too Many Requests
    end
```

### External Service Integration

The application integrates with three main external services:

1. **Replicate API**
   - Used to access the ControlNet ML model
   - Handles image transformation tasks
   
2. **Bytescale Upload**
   - Provides the upload widget for user images
   - Manages image storage and retrieval

3. **Upstash Redis**
   - Implements rate limiting for API requests
   - Prevents abuse of the service

Sources: [README.md:9-11]()

## Contributing Guidelines

### Development Workflow for Contributions

1. **Fork the repository** to your GitHub account
2. **Clone your fork** to local machine
3. **Create a feature branch** (`git checkout -b feature/your-feature-name`)
4. **Make your changes** following the code conventions
5. **Test your changes** thoroughly
6. **Commit your changes** with clear commit messages
7. **Push to your fork** and submit a pull request

### Code Conventions

#### TypeScript

- Use TypeScript for all new code
- Define proper interfaces for props and data structures
- Use proper typing for function parameters and return values

#### React Components

- Use functional components with hooks
- Define prop types for all components
- Keep components focused on a single responsibility

#### API Routes

- Include proper error handling
- Validate input data
- Use appropriate HTTP status codes

#### Styling

- Use Tailwind CSS for styling
- Follow the existing design patterns
- Use responsive design principles

### Pull Request Process

1. Ensure your code follows the project's code style
2. Update documentation if necessary
3. Make sure all tests pass
4. Request review from maintainers
5. Address review comments

```mermaid
flowchart TD
    Fork["Fork Repository"] --> Clone["Clone Fork Locally"]
    Clone --> CreateBranch["Create Feature Branch"]
    CreateBranch --> Develop["Make Changes"]
    Develop --> Test["Test Changes"]
    Test -->|"Tests pass"| Commit["Commit Changes"]
    Test -->|"Tests fail"| Develop
    Commit --> Push["Push to Fork"]
    Push --> CreatePR["Create Pull Request"]
    CreatePR --> Review["Maintainer Review"]
    Review -->|"Changes requested"| Develop
    Review -->|"Approved"| Merge["Merge to Main"]
```

### Documentation

- Update relevant documentation for any new features or changes
- Include comments in code for complex logic
- Document any new environment variables or configuration options

Sources: [README.md:1-56]()

## Troubleshooting Common Issues

### API Key Issues

If you encounter errors related to API keys:

1. Verify that all required environment variables are properly set in your `.env` file
2. Check that your Replicate API key has not expired
3. Ensure you have sufficient credits in your Replicate account

### Rate Limiting Issues

If rate limiting is causing problems during development:

1. You can temporarily disable rate limiting by removing the rate limiting code in the generate API route
2. For testing multiple requests, increase the limit in your local development environment

### Image Upload Issues

If image uploads are failing:

1. Check your Bytescale API key
2. Verify the upload widget configuration
3. Ensure the image format is supported (JPEG, PNG)

Sources: [README.md:27-31]()

---

