# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [public/og-image.png](public/og-image.png)
- [public/screenshot.png](public/screenshot.png)

</details>



This document provides an introduction to RoomGPT, an open-source AI tool that allows users to redesign rooms using artificial intelligence. This overview describes the system's purpose, high-level architecture, and main components.

RoomGPT is designed to transform photos of rooms by applying AI-generated interior design styles. It leverages the ControlNet machine learning model to generate redesigned variations of rooms based on user-selected design themes.

## Purpose and Features

RoomGPT enables users to:

- Upload photos of existing rooms
- Select a room type (living room, bedroom, etc.)
- Choose a design theme (modern, minimalist, etc.)
- Receive AI-generated redesigns of their rooms
- Compare before and after images

This repository represents the open-source version of what later evolved into a commercial SaaS product (RoomGPT.io). This version provides the core functionality without authentication, payments, or additional features, making it ideal for experimentation and learning.

Sources: [README.md:1-11]()

## System Architecture

RoomGPT follows a modern web application architecture with distinct frontend and backend components.

**Core System Architecture**

```mermaid
flowchart TD
    User["User"] -->|"Uploads Room Image"| Frontend["Next.js Frontend"]
    Frontend -->|"Sends Image"| APIRoute["Next.js API Route"]
    APIRoute -->|"Rate Limiting"| Redis["Upstash Redis"]
    APIRoute -->|"Sends Request"| Replicate["Replicate API"]
    Replicate -->|"Runs"| ControlNet["ControlNet ML Model"]
    ControlNet -->|"Returns Generated Image"| Replicate
    Replicate -->|"Returns Result"| APIRoute
    APIRoute -->|"Stores Images"| Bytescale["Bytescale Storage"]
    APIRoute -->|"Returns Generated Room"| Frontend
    Frontend -->|"Displays to"| User
```

The diagram above illustrates the data flow in the RoomGPT application:

1. Users upload a room image via the web interface
2. The frontend sends the image to a Next.js API route
3. Rate limiting is applied using Upstash Redis
4. The image is sent to Replicate's API to run the ControlNet ML model
5. The generated image is stored and returned to the user

Sources: [README.md:9-11]()

## Technology Stack

RoomGPT leverages several modern technologies to deliver its functionality:

```mermaid
graph TD
    subgraph "Frontend"
        Next["Next.js"]
        React["React"]
        Tailwind["Tailwind CSS"]
        HeadlessUI["Headless UI"]
        FramerMotion["Framer Motion"]
    end
    
    subgraph "Backend"
        NextAPI["Next.js API Routes"]
        TypeScript["TypeScript"]
    end
    
    subgraph "External Services"
        Replicate["Replicate API"]
        Bytescale["Bytescale Upload"]
        Upstash["Upstash Redis"]
        Vercel["Vercel Platform"]
    end
    
    subgraph "ML Components"
        ControlNet["ControlNet Model"]
    end

    Next --> React
    Next --> NextAPI
    React --> HeadlessUI
    React --> FramerMotion
    React --> Tailwind
    NextAPI --> TypeScript
    NextAPI --> Replicate
    NextAPI --> Upstash
    React --> Bytescale
    Replicate --> ControlNet
    Next --> Vercel
```

**Key Components:**

1. **Frontend**: Built with Next.js and React, enhanced with Tailwind CSS for styling, Headless UI for accessible components, and Framer Motion for animations.

2. **Backend**: Utilizes Next.js API routes written in TypeScript to handle requests.

3. **External Services**:
   - **Replicate API**: Hosts and runs the ControlNet ML model
   - **Bytescale**: Manages image uploads and storage
   - **Upstash Redis**: Provides rate limiting functionality
   - **Vercel**: Deployment platform

4. **ML Component**: Uses ControlNet, an ML model specifically designed for controlled image generation.

Sources: [README.md:9-11](), [README.md:13-45]()

## User Flow

The typical user interaction with RoomGPT follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant UI as "RoomGPT UI"
    participant Upload as "Bytescale Upload"
    participant API as "Generate API"
    participant Redis as "Upstash Redis"
    participant Replicate as "Replicate API"
    
    User->>UI: 1. Select theme & room type
    User->>UI: 2. Upload room image
    UI->>Upload: 3. Process upload
    Upload->>UI: 4. Return image URL
    UI->>API: 5. POST /generate with image URL, theme, room
    API->>Redis: 6. Check rate limit
    
    alt Rate limit not exceeded
        Redis->>API: 7a. Allow request
        API->>Replicate: 8. Send image for processing
        
        loop Until complete
            API->>Replicate: 9. Poll for result
        end
        
        Replicate->>API: 10. Return generated image
        API->>UI: 11. Return transformed image URL
        UI->>User: 12. Display before/after comparison
    else Rate limit exceeded
        Redis->>API: 7b. Block request
        API->>UI: Return error
        UI->>User: Show error message
    end
```

This diagram shows the detailed flow of a room transformation request, including:
1. Initial user input (room type and theme selection)
2. Image upload process 
3. API request processing
4. Rate limiting check
5. ML model processing
6. Result display

Sources: [README.md:9-11](), [README.md:13-45]()

## Component Organization

RoomGPT's frontend is organized into reusable components:

```mermaid
flowchart TD
    subgraph "Frontend Components"
        App["/_app.tsx"] --> DreamPage["/dream/page.tsx"]
        App --> Header["Header.tsx"]
        App --> Footer["Footer.tsx"]
        DreamPage --> UploadWidget["Bytescale Upload Widget"]
        DreamPage --> CompareSlider["CompareSlider.tsx"]
        DreamPage --> Toggle["Toggle.tsx"]
        DreamPage --> DropDown["DropDown.tsx"]
    end
    
    subgraph "Backend API Routes"
        GenerateRoute["/generate/route.ts"]
    end
    
    DreamPage -->|"API Call"| GenerateRoute
```

The main components are:
- **DreamPage**: The main page where users upload and transform room images
- **CompareSlider**: Allows users to compare original and transformed images
- **Toggle**: Provides interface controls for options
- **DropDown**: Allows selection of room types and themes
- **GenerateRoute**: The API endpoint that handles image transformation requests

Sources: [README.md:9-11]()

## Running the Application

RoomGPT can be run locally after cloning the repository and configuring the necessary environment variables. It requires API keys for Replicate (for the ML model) and optionally for Upstash Redis (for rate limiting).

The application is also designed for easy deployment on Vercel, with a one-click deploy option available in the repository.

Sources: [README.md:13-45]()

## Additional Resources

For more detailed information about specific components, please refer to the following wiki pages:
- For details on the system architecture, see [System Architecture](#1.1)
- For more about the technology stack, see [Technology Stack](#1.2)
- For setup instructions, see [Setup and Installation](#1.3)
- For information on frontend components, see [Frontend Components](#2)
- For details on the API, see [Backend API](#3)

Sources: [README.md:1-55]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



## Purpose and Scope

This document outlines the high-level architecture of the RoomGPT application, describing how various components interact to deliver AI-powered room redesign functionality. It covers the core system structure, data flow, component interactions, and integration with external services. For detailed information about specific technologies used, see [Technology Stack](#1.2). For setup instructions, refer to [Setup and Installation](#1.3).

## System Overview

RoomGPT is a web application that enables users to upload photos of rooms and transform them into redesigned spaces using AI. The system uses a machine learning model called ControlNet hosted on Replicate to generate room redesigns, Bytescale for image storage, and Upstash Redis for rate limiting.

```mermaid
flowchart TD
    User["User"] -->|"Uploads room image"| Frontend["RoomGPT Frontend"]
    Frontend -->|"Sends image"| APIRoute["Next.js API Route"]
    APIRoute -->|"Rate limiting"| Redis["Upstash Redis"]
    APIRoute -->|"Sends request"| Replicate["Replicate API"]
    Replicate -->|"Runs"| ControlNet["ControlNet ML Model"]
    ControlNet -->|"Returns generated image"| Replicate
    Replicate -->|"Returns result"| APIRoute
    APIRoute -->|"Stores images"| Bytescale["Bytescale Storage"]
    APIRoute -->|"Returns generated room"| Frontend
    Frontend -->|"Displays to"| User
```

Sources: [README.md:1-11]()

## Core Architecture

RoomGPT follows a modern web application architecture with a clear separation between frontend, backend API routes, and external services. The application is built on Next.js, which provides both the frontend React framework and backend API routes.

### Architectural Layers

```mermaid
flowchart TB
    subgraph "User Interface Layer"
        UI["React Components"]
        UploadWidget["Bytescale Upload Widget"]
        CompareSlider["Image Comparison Interface"]
    end
    
    subgraph "Application Layer"
        APIRoutes["Next.js API Routes"]
        RateLimiter["Rate Limiting Middleware"]
    end
    
    subgraph "Service Layer"
        ReplicateService["Replicate AI Service"]
        BytescaleService["Bytescale Storage Service"]
        RedisService["Upstash Redis Service"]
    end
    
    UI --> APIRoutes
    UI --> UploadWidget
    UploadWidget --> BytescaleService
    APIRoutes --> RateLimiter
    RateLimiter --> RedisService
    APIRoutes --> ReplicateService
    ReplicateService --> ControlNet["ControlNet Model"]
```

Sources: [package.json:8-25]()

### Key Components

The system consists of three primary architectural components:

1. **Frontend**: React-based UI components that handle user interactions, image uploads, and result display
2. **Backend API**: Next.js API routes that process requests, implement rate limiting, and communicate with external services
3. **External Services**: Third-party services for AI image generation (Replicate), image storage (Bytescale), and rate limiting (Upstash Redis)

Sources: [README.md:9-11]()

## Data Flow Architecture

The following sequence diagram illustrates how data flows through the RoomGPT system during a typical room transformation request:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Frontend UI"
    participant Upload as "Bytescale Upload"
    participant API as "Generate API Route"
    participant Redis as "Upstash Redis"
    participant Replicate as "Replicate API"
    
    User->>UI: 1. Select theme & room type
    User->>UI: 2. Upload room image
    UI->>Upload: 3. Process upload
    Upload->>UI: 4. Return image URL
    UI->>API: 5. Send image URL, theme, room
    API->>Redis: 6. Check rate limit
    
    alt Rate limit not exceeded
        Redis->>API: 7a. Allow request
        API->>Replicate: 8. Send image for processing
        
        loop Until complete
            API->>Replicate: 9. Poll for result
        end
        
        Replicate->>API: 10. Return generated image
        API->>UI: 11. Return transformed image URL
        UI->>User: 12. Display before/after comparison
    else Rate limit exceeded
        Redis->>API: 7b. Block request
        API->>UI: Return error
        UI->>User: Show error message
    end
```

Sources: [README.md:9-11](), [package.json:9-24]()

## Frontend Architecture

The frontend of RoomGPT is built with React and Next.js, featuring various components that handle different aspects of the user interface.

```mermaid
flowchart TD
    subgraph "Frontend Components"
        App["_app.tsx"] --> DreamPage["dream/page.tsx"]
        App --> Header["Header.tsx"]
        App --> Footer["Footer.tsx"]
        DreamPage --> UploadWidget["Bytescale Upload Widget"]
        DreamPage --> CompareSlider["CompareSlider.tsx"]
        DreamPage --> Toggle["Toggle.tsx"]
        DreamPage --> DropDown["DropDown.tsx"]
    end
```

### Key Frontend Components

| Component | Description | Purpose |
|-----------|-------------|---------|
| `dream/page.tsx` | Main page component | Handles room image uploads and displays transformed results |
| `CompareSlider.tsx` | UI widget | Allows users to compare original and transformed images |
| `UploadWidget` | Third-party component | Manages image upload functionality |
| `DropDown.tsx` | UI control | Enables selection of room types and themes |
| `Toggle.tsx` | UI control | Provides toggle switches for options |

Sources: [package.json:9-24]()

## Backend API Architecture

The backend of RoomGPT consists of Next.js API routes that handle requests from the frontend, implement rate limiting, and integrate with external services.

```mermaid
flowchart TD
    Client["Client Browser"] -->|"HTTP Request"| NextServer["Next.js Server"]
    
    subgraph "Next.js API Routes"
        NextServer --> GenerateRoute["Generate API Route"]
    end
    
    subgraph "Middleware"
        GenerateRoute --> RateLimiting["Rate Limiting Logic"]
    end
    
    subgraph "External Services"
        RateLimiting --> UpstashRedis["Upstash Redis"]
        GenerateRoute --> ReplicateAPI["Replicate API"]
        GenerateRoute --> BytescaleStorage["Bytescale Storage"]
    end
```

Sources: [package.json:14-16]()

## External Service Integration

RoomGPT integrates with several external services to provide its functionality. These integrations are key to the system's operation.

### Replicate AI Integration

```mermaid
flowchart LR
    GenerateRoute["Generate API Route"] -->|"API Key Authentication"| ReplicateAPI["Replicate API"]
    ReplicateAPI -->|"Prediction Request"| ControlNetModel["ControlNet Model"]
    ControlNetModel -->|"Room Transformation"| GeneratedImage["Generated Image"]
    GeneratedImage -->|"URL Response"| GenerateRoute
```

The application uses Replicate's API to access the ControlNet machine learning model for room transformations.

Sources: [README.md:9-11](), [package.json:14-16]()

### Bytescale Upload Integration

```mermaid
flowchart LR
    UploadWidget["Bytescale Upload Widget"] -->|"User Uploads"| BytescaleAPI["Bytescale API"]
    BytescaleAPI -->|"Store Image"| BytescaleStorage["Bytescale Storage"]
    BytescaleStorage -->|"Image URL"| UploadWidget
    UploadWidget -->|"Return URL"| FrontendComponents["Frontend Components"]
```

Bytescale handles file uploads and provides storage for both original and transformed room images.

Sources: [README.md:9-11](), [package.json:9]()

### Upstash Redis Integration

```mermaid
flowchart LR
    GenerateRoute["Generate API Route"] -->|"Check/Update Rate Limit"| RateLimitLib["@upstash/ratelimit"]
    RateLimitLib -->|"Redis Operations"| UpstashRedis["Upstash Redis"]
    UpstashRedis -->|"Rate Limit Status"| RateLimitLib
    RateLimitLib -->|"Allow/Block"| GenerateRoute
```

Upstash Redis is used to implement rate limiting to prevent abuse of the service.

Sources: [README.md:31](), [package.json:14-15]()

## Configuration Architecture

RoomGPT requires several environment variables to connect to external services. These are managed through the `.env` file.

```mermaid
flowchart TD
    subgraph "Environment Configuration"
        ENV[".env File"]
        ENV -->|"REPLICATE_API_KEY"| Replicate["Replicate Integration"]
        ENV -->|"NEXT_PUBLIC_UPLOAD_API_KEY"| Bytescale["Bytescale Integration"]
        ENV -->|"UPSTASH_REDIS_REST_URL"| Redis["Redis Integration"]
        ENV -->|"UPSTASH_REDIS_REST_TOKEN"| Redis
    end
```

### Required Environment Variables

| Variable | Purpose | Required |
|----------|---------|----------|
| `REPLICATE_API_KEY` | Authentication for Replicate API | Yes |
| `NEXT_PUBLIC_UPLOAD_API_KEY` | Authentication for Bytescale Upload | Yes |
| `UPSTASH_REDIS_REST_URL` | Endpoint for Upstash Redis | For rate limiting |
| `UPSTASH_REDIS_REST_TOKEN` | Authentication for Upstash Redis | For rate limiting |

Sources: [README.md:27-31]()

## Deployment Architecture

RoomGPT is designed to be deployed on Vercel, which provides serverless functions for the API routes and static hosting for the frontend assets.

```mermaid
flowchart TD
    subgraph "Deployment"
        GitHub["GitHub Repository"] -->|"CI/CD Pipeline"| Vercel["Vercel Platform"]
        Vercel -->|"Static Assets"| CDN["Vercel CDN"]
        Vercel -->|"API Routes"| Serverless["Serverless Functions"]
    end
    
    subgraph "Runtime Environment"
        CDN --> UserBrowser["User's Browser"]
        Serverless --> UserBrowser
        Serverless -->|"External API Calls"| ExternalServices["External Services"]
    end
```

The one-click deployment option makes it easy to deploy the application to Vercel with all the necessary environment variables.

Sources: [README.md:47-51]()

## Summary

The RoomGPT architecture exemplifies a modern web application approach that leverages specialized external services rather than implementing complex functionality in-house. This architecture provides several benefits:

1. **Simplified Development**: By delegating specialized tasks to third-party services, the codebase remains lean and focused
2. **Scalability**: Serverless deployment on Vercel with external services that scale independently
3. **Maintainability**: Clear separation of concerns between frontend, backend, and external services
4. **Resource Efficiency**: Rate limiting ensures the application can prevent abuse while maintaining service quality

This approach allows RoomGPT to deliver sophisticated AI-powered room transformation with a relatively simple codebase by effectively leveraging specialized third-party services.

---

# Page: Technology Stack

# Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [next.config.js](next.config.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This document provides a detailed overview of the technologies, frameworks, and services used in the RoomGPT application. It covers the frontend and backend components, external service integrations, and development tools. For information about the high-level system architecture, see [System Architecture](#1.1).

## Core Technology Overview

RoomGPT is built with a modern JavaScript/TypeScript stack centered around Next.js and React. The application leverages several cloud services for AI image generation, storage, and rate limiting.

```mermaid
flowchart TD
    subgraph "Frontend"
        next["Next.js"]
        react["React"]
        tailwind["Tailwind CSS"]
        headless["Headless UI"]
        framer["Framer Motion"]
        heroicons["Heroicons"]
        compareSlider["React Compare Slider"]
    end
    
    subgraph "Backend Services"
        nextapi["Next.js API Routes"]
        typescript["TypeScript"]
        ratelimit["Upstash Rate Limiting"]
    end
    
    subgraph "External Services"
        replicate["Replicate AI API"]
        bytescale["Bytescale Upload"]
        upstash["Upstash Redis"]
        vercel["Vercel Deployment"]
    end
    
    next --> react
    next --> nextapi
    react --> headless
    react --> framer
    react --> tailwind
    react --> heroicons
    react --> compareSlider
    
    nextapi --> typescript
    nextapi --> ratelimit
    
    ratelimit --> upstash
    nextapi --> replicate
    next --> bytescale
    next --> vercel
```

Sources: [package.json:8-24](), [next.config.js:1-7]()

## Frontend Framework and UI

### Next.js and React Foundation

RoomGPT uses Next.js 13.4.4 with React 18.2.0 as its core frontend framework. Next.js provides server-side rendering capabilities, API routes, and optimized image handling that are essential for the application's functionality.

Key features utilized:
- Server-side rendering for improved SEO and performance
- API routes for backend functionality
- Client-side navigation for a smooth user experience
- Image optimization through Next.js built-in features

### UI Component Libraries

The application uses several UI component libraries to create a polished user interface:

| Library | Version | Purpose |
|---------|---------|---------|
| @headlessui/react | ^1.7.7 | Accessible UI components without styling |
| @headlessui/tailwindcss | ^0.1.2 | Integration between Headless UI and Tailwind CSS |
| @heroicons/react | ^2.0.16 | SVG icons for the interface |
| @tailwindcss/forms | ^0.5.3 | Form styling enhancements for Tailwind |

### Styling and Animation

RoomGPT uses a combination of Tailwind CSS for styling and Framer Motion for animations:

- **Tailwind CSS** (3.2.4): A utility-first CSS framework that allows for rapid UI development through composable utility classes
- **Framer Motion** (8.2.4): A production-ready motion library for React that provides animations and interactive UI elements

### Image Comparison and Upload

The application uses specialized components for image handling:

- **react-compare-slider** (2.2.0): Creates the before/after slider comparison view for room transformations
- **@bytescale/upload-widget-react** (4.9.0): Provides the image upload functionality with cloud storage integration

```mermaid
flowchart LR
    subgraph "Image Processing Components"
        upload["BytescaleUploadWidget"]
        compare["ReactCompareSlider"]
        toggle["ThemeToggle"]
        dropdown["RoomTypeDropdown"]
    end
    
    subgraph "User Flow"
        user["User"]
        originalImg["Original Room Image"]
        generatedImg["AI Generated Room"]
    end
    
    user -->|"Uploads"| originalImg
    originalImg -->|"Processed by"| upload
    upload -->|"Sends URL to"| backend["Generate API"]
    backend -->|"Returns"| generatedImg
    originalImg --> compare
    generatedImg --> compare
    compare -->|"Displays to"| user
    toggle -->|"Affects"| backend
    dropdown -->|"Affects"| backend
```

Sources: [package.json:9](), [package.json:20]()

## Backend Services

### Next.js API Routes

RoomGPT leverages Next.js API routes to implement its backend functionality. These serverless functions handle:
- Request validation
- Rate limiting
- External API calls to AI services
- Image processing coordination

The API routes are written in TypeScript, providing type safety and better code organization.

### External Services Integration

#### AI Image Generation

RoomGPT uses the Replicate API to access ControlNet, the AI model that performs room transformations. The application interacts with this API through a Next.js API route.

#### Cloud Storage

Bytescale (formerly Upload.io) provides image storage and upload functionality. The application uses it to:
- Store user-uploaded room images
- Store AI-generated room transformations
- Provide URLs for image comparison

#### Rate Limiting and Caching

Upstash Redis is used for:
- Rate limiting to prevent API abuse
- Temporary data storage
- Session management

```mermaid
flowchart TD
    subgraph "Backend Architecture"
        generateAPI["generate API Route"]
        rateLimit["@upstash/ratelimit"]
        redis["@upstash/redis"]
        requestIP["request-ip"]
    end
    
    subgraph "External APIs"
        replicateAPI["Replicate AI API"]
        bytescaleAPI["Bytescale Upload API"]
    end
    
    client["Client Browser"] -->|"POST /api/generate"| generateAPI
    generateAPI -->|"Check rate limit"| rateLimit
    rateLimit -->|"Store/check limits"| redis
    generateAPI -->|"Get user IP"| requestIP
    generateAPI -->|"Request image transformation"| replicateAPI
    replicateAPI -->|"Return generated image URL"| generateAPI
    generateAPI -->|"Return results"| client
    client -->|"Upload original image"| bytescaleAPI
```

Sources: [package.json:14-15](), [package.json:9](), [package.json:23]()

## Development Tools

RoomGPT uses several tools to enhance the development experience:

### TypeScript Integration

The application is written in TypeScript (4.9.4), providing:
- Static type checking
- Enhanced IDE support
- Better code documentation
- Improved refactoring capabilities

### CSS Processing

PostCSS (8.4.18) and Autoprefixer (10.4.12) are used for CSS processing:
- PostCSS provides a framework for transforming CSS
- Autoprefixer automatically adds vendor prefixes for broader browser compatibility

### Analytics and Monitoring

The application uses @vercel/analytics (0.1.11) for user analytics and performance monitoring.

```mermaid
flowchart TD
    subgraph "Development Technologies"
        typescript["TypeScript"]
        postcss["PostCSS"]
        autoprefixer["Autoprefixer"]
        tailwindConfig["Tailwind Configuration"]
    end
    
    subgraph "Deployment Pipeline"
        localDev["Local Development"]
        buildProcess["Next.js Build"]
        vercelDeploy["Vercel Deployment"]
        analytics["Vercel Analytics"]
    end
    
    typescript -->|"Type checking"| localDev
    postcss -->|"CSS processing"| localDev
    autoprefixer -->|"Add vendor prefixes"| postcss
    tailwindConfig -->|"Configure utility classes"| postcss
    
    localDev -->|"git push"| buildProcess
    buildProcess -->|"Deploy"| vercelDeploy
    vercelDeploy -->|"Monitor"| analytics
```

Sources: [package.json:26-35](), [package.json:16]()

## Technology Interactions

The following diagram illustrates how the different technologies interact within the RoomGPT application during a typical room transformation request:

```mermaid
sequenceDiagram
    participant User
    participant NextApp as "Next.js Application"
    participant BytescaleWidget as "Bytescale Upload Widget"
    participant GenerateAPI as "generate API Route"
    participant UpstashRedis as "Upstash Redis"
    participant ReplicateAPI as "Replicate API"
    
    User->>NextApp: Select room type & theme
    User->>NextApp: Upload room image
    NextApp->>BytescaleWidget: Initialize widget
    BytescaleWidget->>User: Display upload UI
    User->>BytescaleWidget: Submit image
    BytescaleWidget->>BytescaleWidget: Process upload
    BytescaleWidget->>NextApp: Return image URL
    
    NextApp->>GenerateAPI: POST with image URL, theme, room
    GenerateAPI->>UpstashRedis: Check rate limit
    
    alt Rate limit not exceeded
        UpstashRedis->>GenerateAPI: Allow request
        GenerateAPI->>ReplicateAPI: Send transformation request
        
        loop Until complete
            GenerateAPI->>ReplicateAPI: Poll for result
        end
        
        ReplicateAPI->>GenerateAPI: Return generated image URL
        GenerateAPI->>NextApp: Return transformation result
        NextApp->>User: Display comparison slider
    else Rate limit exceeded
        UpstashRedis->>GenerateAPI: Block request
        GenerateAPI->>NextApp: Return error
        NextApp->>User: Show rate limit message
    end
```

Sources: [package.json:8-24](), [next.config.js:1-7]()

## Key Dependencies Map

The following table lists the major dependencies and their specific roles in the RoomGPT application:

| Category | Technology | Version | Purpose |
|----------|------------|---------|---------|
| **Core Framework** | Next.js | ^13.4.4 | React framework with SSR and API routes |
| | React | ^18.2.0 | UI library |
| **Styling** | Tailwind CSS | ^3.2.4 | Utility-first CSS framework |
| | @tailwindcss/forms | ^0.5.3 | Form styling for Tailwind |
| **UI Components** | @headlessui/react | ^1.7.7 | Accessible UI components |
| | @heroicons/react | ^2.0.16 | SVG icons |
| **Animation** | Framer Motion | ^8.2.4 | Motion library for React |
| **Image Handling** | @bytescale/upload-widget-react | ^4.9.0 | Image upload widget |
| | react-compare-slider | ^2.2.0 | Before/after image comparison |
| **Backend Services** | @upstash/ratelimit | ^0.3.8 | API rate limiting |
| | @upstash/redis | ^1.19.1 | Redis client for data storage |
| | request-ip | ^3.3.0 | IP address extraction |
| **Analytics** | @vercel/analytics | ^0.1.11 | User analytics |
| **Development** | TypeScript | 4.9.4 | Static typing |
| | PostCSS | ^8.4.18 | CSS processing |
| | Autoprefixer | ^10.4.12 | CSS vendor prefixing |

Sources: [package.json:8-35]()

---

# Page: Setup and Installation

# Setup and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.example.env](.example.env)
- [README.md](README.md)
- [next.config.js](next.config.js)
- [utils/redis.ts](utils/redis.ts)

</details>



This document provides step-by-step instructions for setting up and running the RoomGPT application locally. It covers repository cloning, environment configuration, dependency installation, and launching the application. For information about the system architecture, see [System Architecture](#1.1), and for details on the technology stack, see [Technology Stack](#1.2).

## Overview

RoomGPT requires configuration with several external services before it can function properly. The setup process involves obtaining API keys, configuring environment variables, and installing dependencies.

```mermaid
flowchart TD
    subgraph "Setup Process"
        Clone["Clone Repository"] --> APIKeys["Obtain API Keys"]
        APIKeys --> EnvVars["Configure Environment Variables"]
        EnvVars --> Install["Install Dependencies"]
        Install --> Run["Run Application"]
    end

    subgraph "Required External Services"
        Replicate["Replicate Account\nFor AI Model Access"]
        Bytescale["Bytescale Account\nFor Image Storage"]
        Redis["Upstash Redis\n(Optional for Rate Limiting)"]
    end

    APIKeys --> Replicate
    APIKeys --> Bytescale
    APIKeys --> Redis
```

Sources: [README.md:13-45]()

## Prerequisites

Before starting the installation process, ensure you have the following:

1. **Node.js and npm** installed on your system
2. **Git** for cloning the repository
3. **Accounts and API keys** for the required external services:
   - Replicate account (for the ControlNet ML model)
   - Bytescale account (for image upload handling)
   - Upstash Redis account (optional, for rate limiting)

## Step 1: Clone the Repository

Clone the RoomGPT repository to your local machine using Git:

```bash
git clone https://github.com/Nutlope/roomGPT
cd roomGPT
```

Sources: [README.md:15-19]()

## Step 2: Set Up External Services

### Replicate API Setup

Replicate hosts the ControlNet ML model that powers the room transformation functionality.

1. Create an account at [Replicate](https://replicate.com/)
2. Navigate to your profile picture in the top left corner
3. Click on "API Tokens"
4. Copy your API token for use in the environment variables

```mermaid
sequenceDiagram
    participant User
    participant Replicate as Replicate Website
    
    User->>Replicate: Create account
    User->>Replicate: Navigate to profile
    User->>Replicate: Access API Tokens section
    Replicate->>User: Display API token
    User->>User: Copy API token
```

Sources: [README.md:21-25]()

### Bytescale Setup (Upload API)

Bytescale is used for image storage in the application.

1. Create an account at [Bytescale](https://www.bytescale.com/)
2. Obtain your Upload API key
3. Copy the API key for use in the environment variables

### Upstash Redis Setup (Optional)

Upstash Redis is used for rate limiting to prevent API abuse.

1. Create an account at [Upstash](https://upstash.com/)
2. Create a new Redis database
3. Get your REST URL and REST Token for use in the environment variables

Sources: [README.md:31]()

## Step 3: Configure Environment Variables

Create a `.env` file in the root directory of your project to store the API keys and configuration values:

1. Copy the example environment file:
   ```bash
   cp .example.env .env
   ```

2. Open the `.env` file and add your API keys:
   ```
   REPLICATE_API_KEY=your_replicate_api_key
   NEXT_PUBLIC_UPLOAD_API_KEY=your_bytescale_upload_api_key
   
   # Optional, if you're doing rate limiting
   UPSTASH_REDIS_REST_URL=your_upstash_redis_rest_url
   UPSTASH_REDIS_REST_TOKEN=your_upstash_redis_rest_token
   ```

```mermaid
graph TD
    subgraph "Environment Variables"
        env[".env File"]
        replicate_key["REPLICATE_API_KEY"]
        upload_key["NEXT_PUBLIC_UPLOAD_API_KEY"]
        redis_url["UPSTASH_REDIS_REST_URL"]
        redis_token["UPSTASH_REDIS_REST_TOKEN"]
    end
    
    subgraph "Services"
        replicate_service["Replicate API\nControlNet ML Model"]
        bytescale_service["Bytescale\nImage Upload Service"]
        redis_service["Upstash Redis\nRate Limiting Service"]
    end
    
    env --> replicate_key
    env --> upload_key
    env --> redis_url
    env --> redis_token
    
    replicate_key --> replicate_service
    upload_key --> bytescale_service
    redis_url --> redis_service
    redis_token --> redis_service
```

Sources: [.example.env:1-6](), [README.md:27-31](), [utils/redis.ts:1-11]()

## Step 4: Install Dependencies

Install the required Node.js dependencies:

```bash
npm install
```

This command will install all the packages defined in the `package.json` file, including:
- Next.js framework
- React and React DOM
- Tailwind CSS for styling
- Other UI components and utilities

Sources: [README.md:33-37]()

## Step 5: Run the Application

After installing the dependencies, you can start the development server:

```bash
npm run dev
```

The application will be available at `http://localhost:3000` in your web browser.

Sources: [README.md:39-45]()

## Deployment Options

### Deploying with Vercel

For a production deployment, RoomGPT can be easily deployed using Vercel:

1. Click the "Deploy with Vercel" button below or in the repository README
2. Follow the Vercel setup wizard
3. Configure the required environment variables (REPLICATE_API_KEY, etc.) in the Vercel dashboard

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/Nutlope/roomGPT&env=REPLICATE_API_KEY&project-name=room-GPT&repo-name=roomGPT)

```mermaid
sequenceDiagram
    participant User
    participant Vercel as Vercel Platform
    participant GitHub as GitHub Repository
    participant Services as External Services
    
    User->>Vercel: Click "Deploy with Vercel"
    Vercel->>GitHub: Clone repository
    Vercel->>User: Request environment variables
    User->>Vercel: Provide API keys and config
    Vercel->>Services: Connect with configured services
    Vercel->>Vercel: Build and deploy application
    Vercel->>User: Provide deployment URL
```

Sources: [README.md:47-51]()

## Configuration Details

### Next.js Configuration

The `next.config.js` file contains configuration settings for the Next.js application, including image domain whitelisting for Bytescale and Replicate:

```javascript
module.exports = {
  reactStrictMode: true,
  images: {
    domains: ["upcdn.io", "replicate.delivery"],
  },
};
```

This configuration allows the application to display images from both Bytescale (`upcdn.io`) and Replicate (`replicate.delivery`) domains.

Sources: [next.config.js:1-7]()

### Redis Configuration Utility

If you're using rate limiting, the Redis client is configured in the `utils/redis.ts` file:

```typescript
const redis =
  !!process.env.UPSTASH_REDIS_REST_URL && !!process.env.UPSTASH_REDIS_REST_TOKEN
    ? new Redis({
        url: process.env.UPSTASH_REDIS_REST_URL,
        token: process.env.UPSTASH_REDIS_REST_TOKEN,
      })
    : undefined;
```

This utility creates a Redis client if the required environment variables are present, and returns `undefined` otherwise, making the rate limiting feature optional.

Sources: [utils/redis.ts:1-11]()

## Troubleshooting

### Common Issues

1. **Missing API keys**: Ensure all required environment variables are properly set in your `.env` file
2. **Redis connection errors**: Verify your Upstash Redis credentials if you're using rate limiting
3. **Image upload failures**: Check your Bytescale configuration and API key
4. **Model inference errors**: Validate your Replicate API key and check the Replicate dashboard for usage limits

For detailed information about specific components, please refer to the following wiki pages:
- [Image Generation API](#3.1) for API integration details
- [Replicate AI Integration](#4.1) for AI model configuration
- [Bytescale Upload](#4.2) for image upload configuration
- [Upstash Redis](#4.3) for rate limiting setup

---

# Page: Frontend Components

# Frontend Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/dream/page.tsx](app/dream/page.tsx)
- [components/Footer.tsx](components/Footer.tsx)
- [components/Header.tsx](components/Header.tsx)
- [tailwind.config.js](tailwind.config.js)

</details>



This document provides an overview of the frontend UI structure and main components of the RoomGPT application. The frontend is built with React and Next.js, creating an intuitive interface for users to transform room images using AI. For information about the backend API that processes these transformations, see [Backend API](#3).

## Component Architecture

```mermaid
flowchart TD
    subgraph "Page Structure"
        DreamPage["Dream Page"]
    end

    subgraph "Layout Components"
        Header["Header Component"]
        Footer["Footer Component"]
    end

    subgraph "UI Components"
        UploadWidget["UploadDropzone"]
        CompareSlider["CompareSlider"]
        Toggle["Toggle View"]
        DropDown["DropDown Selector"]
        LoadingDots["LoadingDots"]
        ResizablePanel["ResizablePanel"]
    end

    DreamPage --> Header
    DreamPage --> Footer
    DreamPage --> UploadWidget
    DreamPage --> CompareSlider
    DreamPage --> Toggle
    DreamPage --> DropDown
    DreamPage --> LoadingDots
    DreamPage --> ResizablePanel
```

Sources: 
- [app/dream/page.tsx:9-14]()
- [components/Header.tsx]()
- [components/Footer.tsx]()

The frontend architecture follows a component-based design pattern where each UI element is encapsulated in its own component. The main page users interact with is the Dream page, which integrates various smaller components to create a cohesive experience.

## Component Hierarchy

```mermaid
flowchart TD
    DreamPage["DreamPage"] --> Header
    DreamPage --> MainContent["Main Content Area"]
    DreamPage --> Footer
    
    MainContent --> Title["Page Title"]
    MainContent --> ResizablePanel
    
    ResizablePanel --> AnimatePresence
    AnimatePresence --> MotionDiv["motion.div"]
    
    MotionDiv --> ThemeSection["Theme Selection"]
    MotionDiv --> RoomSection["Room Type Selection"]
    MotionDiv --> UploadSection["Image Upload"]
    MotionDiv --> ResultsSection["Results Display"]
    MotionDiv --> ActionButtons["Action Buttons"]
    
    ThemeSection --> ThemeDropDown["DropDown (Themes)"]
    RoomSection --> RoomDropDown["DropDown (Rooms)"]
    UploadSection --> UploadDropzone
    
    ResultsSection --> Toggle
    ResultsSection --> CompareSlider
    ResultsSection --> ImageDisplay["Image Display (Original/Generated)"]
    
    ActionButtons --> GenerateNewButton["Generate New Button"]
    ActionButtons --> DownloadButton["Download Button"]
```

Sources:
- [app/dream/page.tsx:103-278]()

## Core UI Components

### Header Component

The Header component provides the RoomGPT branding and navigation elements at the top of the application.

```mermaid
classDiagram
    class Header {
        +render() JSX
    }
    
    class Link {
        +href: string
    }
    
    class Image {
        +alt: string
        +src: string
        +width: number
        +height: number
    }
    
    class Github {
        +className: string
        +render() SVG
    }
    
    Header --> Link: uses
    Header --> Image: uses
    Header --> Github: uses
```

The Header includes:
- App logo (`/bed.svg`) and "roomGPT.io" text that links to the home page
- "Star on GitHub" button with a custom GitHub SVG icon implementation

Sources:
- [components/Header.tsx:4-45]()

### Footer Component

The Footer component appears at the bottom of the application and displays attribution information and social links.

```mermaid
classDiagram
    class Footer {
        +render() JSX
    }
    
    class Link {
        +href: string
        +className: string
    }
    
    Footer --> Link: uses
```

The Footer includes:
- Credits for technologies powering the app (Replicate, Bytescale, and Vercel)
- Social media links to Twitter and GitHub with SVG icons

Sources:
- [components/Footer.tsx:3-62]()

### Dream Page Component

The Dream Page is the main page where users interact with the application to transform their room images. It manages the entire user flow from selection of theme and room type to uploading an image and viewing results.

#### State Management

The Dream Page component maintains several pieces of state to control the UI flow:

| State Variable    | Type             | Purpose                                           |
|-------------------|------------------|---------------------------------------------------|
| originalPhoto     | string \| null   | URL of the uploaded room image                    |
| restoredImage     | string \| null   | URL of the AI-generated room image               |
| loading           | boolean          | Indicates if image generation is in progress      |
| restoredLoaded    | boolean          | Indicates if generated image has loaded           |
| sideBySide        | boolean          | Controls comparison view mode                     |
| error             | string \| null   | Error message, if any                             |
| photoName         | string \| null   | Original filename of the uploaded image           |
| theme             | themeType        | Selected room theme (e.g., "Modern")              |
| room              | roomType         | Selected room type (e.g., "Living Room")          |

Sources:
- [app/dream/page.tsx:45-53]()

## Interactive UI Elements

### Upload Widget

```mermaid
sequenceDiagram
    participant User
    participant UploadDropzone
    participant BytescaleAPI as "Bytescale Upload API"
    participant DreamPage
    
    User->>UploadDropzone: Drops or selects image
    UploadDropzone->>BytescaleAPI: Uploads image
    BytescaleAPI->>UploadDropzone: Returns accountId, filePath
    UploadDropzone->>DreamPage: Calls onUpdate callback with uploadedFiles
    DreamPage->>DreamPage: Extracts imageUrl using UrlBuilder
    DreamPage->>DreamPage: Sets photoName & originalPhoto
    DreamPage->>DreamPage: Calls generatePhoto(imageUrl)
```

The upload functionality is implemented using the Bytescale Upload Widget, configured with specific options:

```javascript
const options: UploadWidgetConfig = {
  apiKey: process.env.NEXT_PUBLIC_UPLOAD_API_KEY || "free",
  maxFileCount: 1,
  mimeTypes: ["image/jpeg", "image/png", "image/jpg"],
  editor: { images: { crop: false } },
  styles: {
    colors: {
      primary: "#2563EB",
      // ... other color configurations
    },
  },
};
```

Sources:
- [app/dream/page.tsx:20-42]()
- [app/dream/page.tsx:55-78]()

### Dropdown Selectors

The application uses dropdown selectors for theme and room type selection, implemented through the `DropDown` component:

```mermaid
flowchart TD
    ThemeDropdown["Theme DropDown"] -->|Sets| ThemeState["theme state"]
    RoomDropdown["Room DropDown"] -->|Sets| RoomState["room state"]
    ThemeState -->|Used in| GenerateAPIRequest["Generate API Request"]
    RoomState -->|Used in| GenerateAPIRequest
```

The dropdown implementations include:
- Theme selector (Modern, Minimalist, etc.)
- Room type selector (Living Room, Bedroom, etc.)

Both are rendered with numbered icons to guide users through the selection process.

Sources:
- [app/dream/page.tsx:114-151]()

### Image Comparison Tools

```mermaid
flowchart TD
    Toggle["Toggle Component"] -->|Controls| ViewMode["View Mode State"]
    ViewMode -->|true| CompareSlider["CompareSlider"]
    ViewMode -->|false| SeparateViews["Original & Generated Images"]
```

After generating a transformed room image, the application provides two viewing modes:
1. Side-by-side comparison with an interactive slider (using `CompareSlider`)
2. Two separate images displayed with labels

The `Toggle` component allows users to switch between these viewing modes.

Sources:
- [app/dream/page.tsx:178-188]()
- [app/dream/page.tsx:200-226]()

## Image Generation Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as "Dream Page UI"
    participant API as "/generate API Route"
    participant Replicate as "Replicate AI API"
    
    User->>UI: 1. Select theme & room type
    User->>UI: 2. Upload room image
    UI->>UI: 3. Set originalPhoto state
    UI->>UI: 4. Call generatePhoto(imageUrl)
    UI->>UI: 5. Set loading = true
    UI->>API: 6. POST /generate with imageUrl, theme, room
    API->>Replicate: 7. Send image for processing
    Replicate-->>API: 8. Return generated image URL
    API-->>UI: 9. Return generated image URL
    UI->>UI: 10. Set restoredImage state
    UI->>UI: 11. Set loading = false
    UI->>User: 12. Display results
```

The `generatePhoto` function handles the API communication:

```javascript
async function generatePhoto(fileUrl: string) {
  await new Promise((resolve) => setTimeout(resolve, 200));
  setLoading(true);
  const res = await fetch("/generate", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ imageUrl: fileUrl, theme, room }),
  });

  let newPhoto = await res.json();
  if (res.status !== 200) {
    setError(newPhoto);
  } else {
    setRestoredImage(newPhoto[1]);
  }
  setTimeout(() => {
    setLoading(false);
  }, 1300);
}
```

Sources:
- [app/dream/page.tsx:80-100]()

## User Interface States

The Dream Page UI adapts based on the current state of the application:

1. **Initial State**: Shows theme selection, room type selection, and upload widget
2. **Loading State**: Shows loading indicator while generating the transformed image
3. **Result State**: Shows original and generated images with comparison options
4. **Error State**: Shows error message if something goes wrong

Each state transition is managed through conditional rendering based on state variables.

Sources:
- [app/dream/page.tsx:112-272]()

## Styling and Responsiveness

RoomGPT uses TailwindCSS for styling, with custom configuration for responsive breakpoints:

```mermaid
flowchart TD
    TailwindConfig["tailwind.config.js"] --> ContentPaths["Content Paths (.js, .ts, .jsx, .tsx)"]
    TailwindConfig --> CustomBreakpoints["Custom Breakpoints"]
    TailwindConfig --> Plugins["Plugins"]
    
    CustomBreakpoints --> XS["xs: 330px"]
    
    Plugins --> Forms["@tailwindcss/forms"]
    Plugins --> HeadlessUI["@headlessui/tailwindcss"]
```

The application implements responsive design patterns:
- Flexible layouts that adapt to different screen sizes
- Column layout on mobile, row layout on larger screens
- Responsive text sizes and padding

Sources:
- [tailwind.config.js:1-16]()
- [app/dream/page.tsx:103-278]()

## Action Buttons and User Controls

The Dream Page includes several action buttons that appear contextually:
- **Generate New Room**: Resets the application state to allow a new transformation
- **Download Generated Room**: Saves the transformed image to the user's device

These buttons appear only when appropriate based on the current state.

Sources:
- [app/dream/page.tsx:245-272]()

---

# Page: Dream Page

# Dream Page

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/dream/page.tsx](app/dream/page.tsx)
- [components/DropDown.tsx](components/DropDown.tsx)
- [public/1-black.png](public/1-black.png)
- [public/number-1-white.svg](public/number-1-white.svg)
- [public/number-2-white.svg](public/number-2-white.svg)
- [public/number-3-white.svg](public/number-3-white.svg)
- [utils/dropdownTypes.ts](utils/dropdownTypes.ts)

</details>



## Purpose and Scope

The Dream Page is the central interactive component of RoomGPT where users upload images of their rooms and have them automatically transformed into different design styles using AI technology. This page guides users through selecting a room theme, choosing a room type, and uploading an image of their existing room.

This document covers the Dream Page component implementation and functionality, including its user interface, state management, upload integration, API communication, and results display. For information about the backend processing of images, see [Image Generation API](#3.1).

## Component Architecture

The Dream Page is implemented as a client-side Next.js component that integrates several UI components and external services.

```mermaid
flowchart TD
    DreamPage["DreamPage()"]
    Header["Header()"]
    Footer["Footer()"]
    UploadDropzone["UploadDropzone()"]
    DropDownTheme["DropDown(theme)"]
    DropDownRoom["DropDown(room)"]
    CompareSlider["CompareSlider()"]
    Toggle["Toggle()"]
    ResizablePanel["ResizablePanel()"]
    LoadingDots["LoadingDots()"]
    BytescaleAPI["Bytescale Upload API"]
    GenerateAPI["/generate API"]
    
    DreamPage --> Header
    DreamPage --> Footer
    DreamPage --> UploadDropzone
    DreamPage --> DropDownTheme
    DreamPage --> DropDownRoom
    DreamPage --> CompareSlider
    DreamPage --> Toggle
    DreamPage --> ResizablePanel
    DreamPage --> LoadingDots
    UploadDropzone -->|"onUpdate callback"| DreamPage
    UploadDropzone -->|"Upload Image"| BytescaleAPI
    DreamPage -->|"POST /generate"| GenerateAPI
```

Sources: [app/dream/page.tsx:3-14](), [app/dream/page.tsx:44-279]()

## State Management

The Dream Page maintains several state variables to control the UI flow and track image processing:

| State Variable | Type | Initial Value | Purpose |
|----------------|------|--------------|---------|
| `originalPhoto` | `string \| null` | `null` | URL of uploaded room image |
| `restoredImage` | `string \| null` | `null` | URL of AI-generated room image |
| `loading` | `boolean` | `false` | Indicates if processing is in progress |
| `restoredLoaded` | `boolean` | `false` | Tracks if generated image has loaded |
| `sideBySide` | `boolean` | `false` | Controls comparison view mode |
| `error` | `string \| null` | `null` | Stores error messages |
| `photoName` | `string \| null` | `null` | Name of uploaded photo |
| `theme` | `themeType` | `"Modern"` | Selected room theme |
| `room` | `roomType` | `"Living Room"` | Selected room type |

Sources: [app/dream/page.tsx:45-53]()

The state transitions follow this pattern:

```mermaid
stateDiagram-v2
    [*] --> Initial
    
    state Initial {
        theme = "Modern"
        room = "Living Room"
        originalPhoto = null
        restoredImage = null
    }
    
    Initial --> Uploading: "User uploads image"
    
    state Uploading {
        originalPhoto = "URL"
        loading = true
    }
    
    Uploading --> Processing: "Call generatePhoto()"
    
    state Processing {
        fetch = "/generate API"
    }
    
    Processing --> Generated: "API returns success"
    Processing --> Error: "API returns error"
    
    state Error {
        error = "Error message"
        loading = false
    }
    
    state Generated {
        originalPhoto = "URL"
        restoredImage = "URL"
        loading = false
        restoredLoaded = true
    }
    
    Generated --> Initial: "User clicks 'Generate New Room'"
```

Sources: [app/dream/page.tsx:45-53](), [app/dream/page.tsx:80-100](), [app/dream/page.tsx:246-253]()

## User Flow Components

### Step 1-2: Theme and Room Selection

Users begin by selecting a room theme (e.g., Modern, Vintage) and room type (e.g., Living Room, Bedroom) using dropdown components.

The available options are defined in `utils/dropdownTypes.ts`:

```mermaid
flowchart TD
    themeSelection["Theme Selection"]
    roomSelection["Room Selection"]
    
    subgraph "Theme Options"
        Modern
        Minimalist
        Professional
        Tropical
        Vintage
    end
    
    subgraph "Room Options"
        LivingRoom["Living Room"]
        DiningRoom["Dining Room"]
        Office
        Bedroom
        Bathroom
        GamingRoom["Gaming Room"]
    end
    
    themeSelection --> "Theme Options"
    roomSelection --> "Room Options"
```

Sources: [app/dream/page.tsx:114-151](), [utils/dropdownTypes.ts:1-30]()

### Step 3: Image Upload

The `UploadDropZone` component renders a Bytescale upload widget for image selection:

```mermaid
flowchart TD
    UploadDropZone["UploadDropZone()"] -->|"renders"| BytescaleWidget["Bytescale UploadDropzone"]
    BytescaleWidget -->|"onUpdate callback"| UploadHandler["Upload Handler"]
    UploadHandler -->|"1. setPhotoName()"| State
    UploadHandler -->|"2. setOriginalPhoto()"| State
    UploadHandler -->|"3. generatePhoto()"| APICall["Generate API Call"]
```

Configuration options for the upload widget include:
- Maximum file count: 1
- Accepted MIME types: image/jpeg, image/png, image/jpg
- Custom styling to match application theme

Sources: [app/dream/page.tsx:20-42](), [app/dream/page.tsx:55-78]()

### Image Generation

The `generatePhoto` function handles communication with the backend API:

```mermaid
flowchart LR
    generatePhoto["generatePhoto()"]
    setState["setLoading(true)"]
    apiCall["fetch('/generate')"]
    processResponse["Process Response"]
    setResult["setRestoredImage()"]
    setError["setError()"]
    
    generatePhoto --> setState
    setState --> apiCall
    apiCall --> processResponse
    processResponse -->|"Success"| setResult
    processResponse -->|"Error"| setError
```

Request payload to the "/generate" endpoint:
```json
{
  "imageUrl": "[URL from Bytescale]",
  "theme": "[Selected theme]",
  "room": "[Selected room type]"
}
```

Sources: [app/dream/page.tsx:80-100]()

### Results Display

The Dream Page offers two ways to view and compare the original and generated images:

1. Side-by-side view: Original and generated images displayed next to each other
2. Slider view: Using the `CompareSlider` component that allows sliding between images

```mermaid
flowchart TD
    ResultsView["Results View"] -->|"sideBySide = false"| SideBySideView["Side-by-Side View"]
    ResultsView -->|"sideBySide = true"| SliderView["Slider View (CompareSlider)"]
    Toggle["Toggle Component"] -->|"Controls"| ResultsView
```

Sources: [app/dream/page.tsx:178-226]()

## Page Rendering Logic

The Dream Page rendering logic follows a conditional flow based on the current state:

```mermaid
flowchart TD
    RenderLogic["Render Logic"]
    
    RenderLogic -->|"!restoredImage"| ShowSteps["Show 3-Step Process"]
    RenderLogic -->|"restoredImage"| ShowResult["Show Result Message"]
    
    ShowSteps --> Step1["1. Choose room theme"]
    ShowSteps --> Step2["2. Choose room type"]
    ShowSteps --> Step3["3. Upload room image"]
    
    RenderLogic -->|"restoredLoaded && sideBySide"| ShowCompareSlider["Show CompareSlider"]
    RenderLogic -->|"!originalPhoto"| ShowUploadZone["Show UploadDropZone"]
    RenderLogic -->|"originalPhoto && !restoredImage"| ShowOriginal["Show Original Image"]
    RenderLogic -->|"restoredImage && originalPhoto && !sideBySide"| ShowBothImages["Show Both Images"]
    
    RenderLogic -->|"loading"| ShowLoading["Show Loading Indicator"]
    RenderLogic -->|"error"| ShowError["Show Error Message"]
    
    RenderLogic -->|"originalPhoto && !loading"| ShowNewButton["Show Generate New Button"]
    RenderLogic -->|"restoredLoaded"| ShowDownloadButton["Show Download Button"]
```

Sources: [app/dream/page.tsx:102-279]()

## Implementation Details

### Upload Widget Configuration

The Bytescale upload widget is configured with specific options for image handling:

```typescript
const options: UploadWidgetConfig = {
  apiKey: process.env.NEXT_PUBLIC_UPLOAD_API_KEY || "free",
  maxFileCount: 1,
  mimeTypes: ["image/jpeg", "image/png", "image/jpg"],
  editor: { images: { crop: false } },
  styles: { /* Custom styling */ }
};
```

Sources: [app/dream/page.tsx:20-42]()

### Image Generation API Call

The API call to generate images is implemented as:

```typescript
async function generatePhoto(fileUrl: string) {
  await new Promise((resolve) => setTimeout(resolve, 200));
  setLoading(true);
  const res = await fetch("/generate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ imageUrl: fileUrl, theme, room }),
  });

  let newPhoto = await res.json();
  if (res.status !== 200) {
    setError(newPhoto);
  } else {
    setRestoredImage(newPhoto[1]);
  }
  setTimeout(() => {
    setLoading(false);
  }, 1300);
}
```

Sources: [app/dream/page.tsx:80-100]()

## Error Handling

The Dream Page handles errors during the image generation process by:

1. Capturing API errors in the `error` state variable
2. Displaying error messages in a visually distinct error banner
3. Allowing users to retry by generating a new room

Sources: [app/dream/page.tsx:237-244]()

## User Actions

After generation, users can:

1. Generate a new room (resets state and starts over)
2. Download the generated image
3. Toggle between comparison views

Sources: [app/dream/page.tsx:246-272]()

## Summary

The Dream Page serves as the central user interface for RoomGPT, providing a step-by-step process for transforming room images using AI. It handles user input, image uploads, API communication, and results display, delivering a complete room transformation experience with comparison tools and download capabilities.

Sources: [app/dream/page.tsx:44-279]()

---

# Page: Comparison Interface

# Comparison Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/dream/page.tsx](app/dream/page.tsx)
- [components/CompareSlider.tsx](components/CompareSlider.tsx)
- [components/Toggle.tsx](components/Toggle.tsx)

</details>



This document covers the components and functionality that enable users to compare original room images with AI-generated transformed images in RoomGPT. This is a key feature that allows users to visualize the before and after states of their room transformation.

## Overview

The Comparison Interface offers users two distinct ways to compare original and generated room images:

1. **Side-by-Side View**: Displays the original and generated images adjacent to each other
2. **Interactive Slider**: Provides a draggable divider that users can move to reveal portions of each image for direct comparison

A toggle control allows users to switch between these two comparison modes.

Sources: [components/CompareSlider.tsx:1-21](), [components/Toggle.tsx:1-55](), [app/dream/page.tsx:178-189]()

## Component Architecture

The following diagram illustrates the relationship between the main components that make up the Comparison Interface:

```mermaid
flowchart TD
    subgraph "DreamPage Component"
        sideBySideState["sideBySide state"]
        restoredLoadedState["restoredLoaded state"]
        conditionalRendering["conditional rendering logic"]
    end
    
    subgraph "Comparison Interface Components"
        toggle["Toggle Component"]
        compareSlider["CompareSlider Component"]
        sideBySideView["Side-by-Side View"]
    end
    
    sideBySideState -->|"controls which view to show"| conditionalRendering
    restoredLoadedState -->|"determines if toggle is visible"| conditionalRendering
    conditionalRendering -->|"renders when restoredLoaded=true"| toggle
    conditionalRendering -->|"renders when sideBySide=true"| compareSlider
    conditionalRendering -->|"renders when sideBySide=false"| sideBySideView
    toggle -->|"updates"| sideBySideState
```

Sources: [app/dream/page.tsx:48-49](), [app/dream/page.tsx:178-189](), [app/dream/page.tsx:200-226]()

## Core Components

### CompareSlider Component

The `CompareSlider` component provides an interactive slider interface that allows users to directly compare the original and transformed images by dragging a divider between them.

```mermaid
classDiagram
    class CompareSlider {
        +string original
        +string restored
        +render() ReactCompareSlider
    }
    
    class ReactCompareSlider {
        +ReactNode itemOne
        +ReactNode itemTwo
        +boolean portrait
        +string className
    }
    
    CompareSlider ..> ReactCompareSlider : "uses to create\ninteractive comparison"
```

**Implementation Details:**
- Takes two props: `original` (URL of original image) and `restored` (URL of generated image)
- Utilizes the third-party `ReactCompareSlider` component 
- Sets up in portrait mode with a fixed width (600px) and height (96px)
- Renders both images within the slider interface for direct comparison

Sources: [components/CompareSlider.tsx:1-21]()

### Toggle Component

The `Toggle` component provides a switch control that lets users choose between the side-by-side view and the comparison slider view.

```mermaid
classDiagram
    class Toggle {
        +boolean sideBySide
        +function setSideBySide()
        +HTMLAttributes props
        +render() Switch.Group
    }
    
    class HeadlessUISwitch {
        +boolean checked
        +function onChange()
        +string className
    }
    
    Toggle ..> HeadlessUISwitch : "uses to create\ntoggle control"
```

**Implementation Details:**
- Takes two props: `sideBySide` (boolean state) and `setSideBySide` (state setter function)
- Implements using the `Switch` component from Headless UI library
- Displays "Side by Side" and "Compare" labels on either side of the toggle
- Changes text color based on the active state
- Applies appropriate styling and animations for the toggle switch

Sources: [components/Toggle.tsx:1-55]()

## Integration in Dream Page

The Comparison Interface components are integrated into the main `dream/page.tsx` component through conditional rendering based on application state:

| Condition | Component Rendered | Implementation Location |
|-----------|-------------------|------------------------|
| `restoredLoaded` is true | `Toggle` | [app/dream/page.tsx:178-183]() |
| `restoredLoaded && sideBySide` | `CompareSlider` | [app/dream/page.tsx:184-188]() |
| `restoredImage && originalPhoto && !sideBySide` | Side-by-Side View | [app/dream/page.tsx:200-226]() |

The side-by-side view is implemented directly within the Dream Page component rather than as a separate component. It consists of two columns, each containing an image with a heading.

## User Flow and State Transitions

The following diagram illustrates how users interact with the Comparison Interface and the state transitions that occur:

```mermaid
stateDiagram-v2
    [*] --> "No Images"
    "No Images" --> "Original Image Only": User uploads image
    "Original Image Only" --> "Loading": Processing begins
    "Loading" --> "Both Images Available": Generation complete
    
    state "Both Images Available" {
        [*] --> "Side-by-Side View"
        "Side-by-Side View" --> "Slider View": User toggles to Compare
        "Slider View" --> "Side-by-Side View": User toggles to Side by Side
    }
    
    "Both Images Available" --> "No Images": "Generate New Room" clicked
```

Sources: [app/dream/page.tsx:44-53](), [app/dream/page.tsx:178-189](), [app/dream/page.tsx:246-272]()

## Detailed View Comparison

| Feature | Side-by-Side View | Comparison Slider |
|---------|-------------------|-------------------|
| Visual Presentation | Two separate images with labels | Single interactive slider component |
| Implementation | Direct JSX in `dream/page.tsx` | `CompareSlider` component |
| Control State | `sideBySide === false` | `sideBySide === true` |
| Image Display | Fixed adjacent images | Adjustable slider to reveal portions |
| Image Size | 475×475 pixels each | 600px width, 96px height combined |
| Additional Features | Generated image can be opened in new tab | Direct in-place comparison |

Sources: [app/dream/page.tsx:184-188](), [app/dream/page.tsx:200-226](), [components/CompareSlider.tsx:13-20]()

## Usage Example

The Comparison Interface becomes available after a user uploads a room image and the system generates a transformed version. Once both images are loaded, the toggle control appears, allowing the user to switch between viewing modes.

1. When the toggle is set to "Side by Side" (default), the two images appear next to each other with labels
2. When the toggle is set to "Compare", the interactive slider appears, allowing the user to drag the divider to compare specific portions of each image
3. Users can switch between these modes at any time as long as both images are loaded

Sources: [app/dream/page.tsx:48-49](), [app/dream/page.tsx:178-189]()

## Technical Implementation Details

### Toggle State Management

The Dream Page component manages the toggle state using React's `useState` hook:

```javascript
const [sideBySide, setSideBySide] = useState<boolean>(false);
```

This state is passed to the Toggle component:

```jsx
<Toggle
  className={`${restoredLoaded ? "visible mb-6" : "invisible"}`}
  sideBySide={sideBySide}
  setSideBySide={(newVal) => setSideBySide(newVal)}
/>
```

Sources: [app/dream/page.tsx:49](), [app/dream/page.tsx:178-182]()

### Conditional Rendering Logic

The rendering logic ensures the appropriate comparison view is shown based on the current state:

```jsx
{restoredLoaded && sideBySide && (
  <CompareSlider
    original={originalPhoto!}
    restored={restoredImage!}
  />
)}

{restoredImage && originalPhoto && !sideBySide && (
  <div className="flex sm:space-x-4 sm:flex-row flex-col">
    {/* Side-by-side view implementation */}
  </div>
)}
```

Sources: [app/dream/page.tsx:184-188](), [app/dream/page.tsx:200-226]()

## Summary

The Comparison Interface in RoomGPT provides an intuitive way for users to visualize and compare their original room with the AI-generated transformation. By offering both side-by-side and interactive slider comparison modes, it gives users flexibility in how they interact with the results.

The implementation uses a combination of specialized components (`CompareSlider` and `Toggle`) along with conditional rendering in the main Dream Page component, creating a seamless and responsive user experience that enhances the overall room transformation functionality.

---

# Page: Header and Footer

# Header and Footer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/Footer.tsx](components/Footer.tsx)
- [components/Header.tsx](components/Header.tsx)
- [tailwind.config.js](tailwind.config.js)

</details>



This document provides a detailed overview of the Header and Footer components in the RoomGPT application. These components serve as the consistent UI elements that appear across the application, providing navigation, branding, attribution, and external links. For information about the main application interface, see [Dream Page](#2.1) or [Comparison Interface](#2.2).

## Purpose and Scope

The Header and Footer components in RoomGPT establish a consistent frame around the application content. They fulfill several key functions:

- **Branding**: Presenting the application name and logo
- **Navigation**: Providing easy access to the homepage
- **External Links**: Offering links to GitHub repository and social media
- **Attribution**: Acknowledging the technologies powering the application

These components remain consistent across all pages, creating a unified user experience throughout the application.

Sources: [components/Header.tsx:1-46](), [components/Footer.tsx:1-62]()

## Component Structure

```mermaid
flowchart TD
    subgraph "Page Layout"
        direction TB
        Header["Header.tsx Component"]
        Content["Main Content (varies by page)"]
        Footer["Footer.tsx Component"]
        
        Header --> Content --> Footer
    end
```

The Header appears at the top of each page, while the Footer is positioned at the bottom, with the main page content in between.

Sources: [components/Header.tsx:4-30](), [components/Footer.tsx:3-62]()

## Header Component

The Header component (`Header.tsx`) creates the top navigation bar for the RoomGPT application. It features the application branding and a link to the GitHub repository.

```mermaid
flowchart LR
    subgraph "Header Component"
        direction LR
        subgraph "Left Section (Branding)"
            Logo["bed.svg Image"]
            AppName["roomGPT.io Text"]
            HomeLink["Link to /"]
        end
        
        subgraph "Right Section"
            GitHubButton["GitHub Button"]
            GitHubIcon["Github() SVG Component"]
            ButtonText["Star on GitHub"]
        end
        
        HomeLink --> Logo
        HomeLink --> AppName
        GitHubButton --> GitHubIcon
        GitHubButton --> ButtonText
    end
```

### Key Features

- **Home Navigation**: The left side contains a link to the homepage with the application logo and name
- **GitHub Link**: The right side features a prominent button linking to the project's GitHub repository
- **Responsive Design**: The layout adjusts from column (mobile) to row (desktop) arrangement
- **Visual Styling**: Uses Tailwind CSS for consistent styling with border, padding, and spacing

The component includes an embedded `Github()` function that renders the GitHub logo SVG.

Sources: [components/Header.tsx:4-45]()

### Code Structure

The Header component is implemented as a functional React component that returns a JSX structure:

1. A header container with responsive flex layout
2. A Link component pointing to the homepage
3. An image element displaying the bed.svg logo
4. The application name "roomGPT.io"
5. A GitHub link button with custom styling
6. The `Github()` component embedded in the same file

Sources: [components/Header.tsx:4-30](), [components/Header.tsx:32-45]()

## Footer Component

The Footer component (`Footer.tsx`) creates the bottom section of each page, providing attribution to the technologies powering the application and social media links.

```mermaid
flowchart LR
    subgraph "Footer Component"
        direction LR
        subgraph "Attribution Section"
            PoweredBy["Powered by text"]
            ReplicateLink["Replicate Link"]
            BytescaleLink["Bytescale Link"]
            VercelLink["Vercel Link"]
        end
        
        subgraph "Social Links Section"
            TwitterLink["Twitter Link"]
            TwitterSVG["Twitter SVG"]
            GitHubLink["GitHub Link"]
            GitHubSVG["GitHub SVG"]
        end
        
        PoweredBy --> ReplicateLink
        PoweredBy --> BytescaleLink
        PoweredBy --> VercelLink
        TwitterLink --> TwitterSVG
        GitHubLink --> GitHubSVG
    end
```

### Key Features

- **Technology Attribution**: Credits the key technologies powering the application:
  - Replicate (AI model API)
  - Bytescale (file upload functionality)
  - Vercel (hosting platform)
- **Social Links**: Provides links to:
  - Twitter profile (@nutlope)
  - GitHub repository
- **Responsive Design**: Adapts from column layout on mobile to row layout on larger screens
- **Visual Styling**: Uses a top border, consistent spacing, and hover effects

Sources: [components/Footer.tsx:3-62]()

### Code Structure

The Footer component is implemented as a functional React component with:

1. A footer container with responsive flex layout and top border
2. A text section with links to technology providers
3. A social links section with SVG icons for Twitter and GitHub
4. Hover effects on all links for better user interaction

Sources: [components/Footer.tsx:3-62]()

## Responsive Behavior

Both Header and Footer components use Tailwind CSS utility classes to implement responsive design. They share similar responsive strategies:

```mermaid
flowchart TD
    subgraph "Responsive Layout Changes"
        direction LR
        MobileLayout["Mobile Layout"]
        DesktopLayout["Desktop Layout"]
        
        subgraph "Header Changes"
            HMobile["Column Orientation<br>Smaller Text & Logo"]
            HDesktop["Row Orientation<br>Larger Text & Logo"]
        end
        
        subgraph "Footer Changes"
            FMobile["Column Orientation<br>Stacked Content"]
            FDesktop["Row Orientation<br>Spaced Content"]
        end
        
        MobileLayout --> HMobile
        MobileLayout --> FMobile
        DesktopLayout --> HDesktop
        DesktopLayout --> FDesktop
    end
```

The responsive behavior is controlled by Tailwind's breakpoint prefixes:
- `xs:` - Extra small screens (330px and up)
- `sm:` - Small screens (640px and up)

Key responsive techniques used:
- Flex direction changes (`flex-col` to `flex-row`)
- Font size adjustments (`text-xl` to `text-3xl`)
- Margin and padding variations
- Element spacing differences

Sources: [components/Header.tsx:6-17](), [components/Footer.tsx:5-59](), [tailwind.config.js:8-13]()

## Integration with Application

The Header and Footer components are used in the application's layout structure, likely within the main App component or layout wrapper.

```mermaid
flowchart TD
    subgraph "Application Component Structure"
        App["_app.tsx"]
        Header["Header.tsx"]
        PageContent["Current Page Content"]
        Footer["Footer.tsx"]
        
        App -->|"Imports and Renders"| Header
        App -->|"Renders Child Route"| PageContent
        App -->|"Imports and Renders"| Footer
    end
```

This consistent application of Header and Footer across pages ensures a uniform user experience throughout the application.

Sources: [components/Header.tsx:4-30](), [components/Footer.tsx:3-62]()

## Styling Implementation

Both components use Tailwind CSS extensively for styling. The styling approach focuses on:

1. **Utility-First**: Using Tailwind's utility classes rather than custom CSS
2. **Responsiveness**: Employing breakpoint prefixes for different screen sizes
3. **Consistency**: Maintaining visual harmony with the rest of the application
4. **Interactive Elements**: Adding hover states and transitions for links

The project's Tailwind configuration extends the default configuration with an extra small screen breakpoint (`xs`) at 330px, which is used in the Header component.

```
// Tailwind Configuration Highlights
- Extends default breakpoints with xs: 330px
- Incorporates form and Headless UI plugins
- Applies styling to components, pages, and app directories
```

Sources: [tailwind.config.js:1-16](), [components/Header.tsx:6](), [components/Footer.tsx:5]()

## Summary

The Header and Footer components in RoomGPT provide a consistent frame for the application with the following characteristics:

- **Simple and Focused**: Each component has a clear, limited purpose
- **Responsive Design**: Both adapt to different screen sizes
- **Consistent Styling**: Tailwind CSS ensures visual harmony
- **External Connections**: Links to GitHub, Twitter, and technology providers
- **Branding**: Establishes and reinforces the RoomGPT identity

These components work together to create a cohesive user interface framework that maintains consistency while allowing the main content area to vary based on the current page.

Sources: [components/Header.tsx:1-46](), [components/Footer.tsx:1-62](), [tailwind.config.js:1-16]()

---

# Page: Backend API

# Backend API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/generate/route.ts](app/generate/route.ts)

</details>



The Backend API of RoomGPT serves as the bridge between the frontend user interface and the AI infrastructure that performs room transformations. This document covers the server-side API implementation, its architecture, endpoints, and integration with external services. For information about frontend components that interact with this API, see [Frontend Components](#2).

## Architecture Overview

The RoomGPT Backend API is implemented as a serverless function using Next.js API routes. It follows a simple yet effective architecture pattern where a single endpoint handles image transformation requests, integrating with external services for AI processing and rate limiting.

```mermaid
flowchart TD
    subgraph "Frontend"
        DreamPage["Dream Page Component"]
    end
    
    subgraph "Backend API"
        GenerateRoute["generate/route.ts POST Handler"]
        RateLimiter["Upstash Rate Limiter"]
    end
    
    subgraph "External Services"
        ReplicateAPI["Replicate API"]
        ControlNet["ControlNet ML Model"]
        Redis["Upstash Redis"]
    end
    
    DreamPage -->|"POST /generate\n{imageUrl, theme, room}"| GenerateRoute
    GenerateRoute -->|"Check rate limit"| RateLimiter
    RateLimiter -->|"Uses"| Redis
    
    GenerateRoute -->|"POST /v1/predictions"| ReplicateAPI
    ReplicateAPI -->|"Runs model"| ControlNet
    ControlNet -->|"Generated image"| ReplicateAPI
    
    GenerateRoute -->|"Poll until complete"| ReplicateAPI
    ReplicateAPI -->|"Return image URL"| GenerateRoute
    GenerateRoute -->|"Return image URL"| DreamPage
```

Sources: [app/generate/route.ts](), [README.md]()

## API Endpoints

### Image Generation Endpoint

**Endpoint**: `/generate`  
**Method**: POST  
**Implementation**: The entire endpoint is implemented in [app/generate/route.ts]()

This endpoint receives room images and transformation parameters, processes them through the Replicate API, and returns the URL of the transformed image.

#### Request Format

```json
{
  "imageUrl": "string",  // URL of the uploaded room image
  "theme": "string",     // Selected theme (e.g., "Modern", "Vintage")
  "room": "string"       // Selected room type (e.g., "Living Room", "Gaming Room")
}
```

#### Response Format

- Success: The URL of the transformed image as a string
- Failure: Error message string
- Rate Limit Exceeded: 429 status code with appropriate headers

Sources: [app/generate/route.ts:15-92]()

## Rate Limiting Implementation

The API implements rate limiting to prevent abuse and ensure fair usage of the service. The rate limiting logic uses Upstash Redis through the `@upstash/ratelimit` package.

```mermaid
sequenceDiagram
    participant Client as Frontend Client
    participant APIHandler as "generate/route.ts"
    participant RateLimiter as "Upstash Ratelimit"
    participant Redis as "Upstash Redis"
    participant ReplicateAPI as "Replicate API"
    
    Client->>APIHandler: POST /generate request
    APIHandler->>RateLimiter: limit(ipIdentifier)
    RateLimiter->>Redis: Check limit for IP
    Redis->>RateLimiter: Return limit stats
    
    alt Limit exceeded
        RateLimiter->>APIHandler: result.success = false
        APIHandler->>Client: 429 Too Many Requests
        note over Client,APIHandler: With X-RateLimit headers
    else Limit not exceeded
        RateLimiter->>APIHandler: result.success = true
        APIHandler->>ReplicateAPI: Proceed with generation
        ReplicateAPI->>APIHandler: Return result
        APIHandler->>Client: Return generated image URL
    end
```

### Configuration

- **Limit**: 5 requests per 24 hours (1440 minutes)
- **Identifier**: User's IP address extracted from the `x-real-ip` header
- **Implementation**: Fixed window rate limiting strategy

When a rate limit is exceeded, the API returns a 429 status code with the following headers:
- `X-RateLimit-Limit`: Maximum number of requests allowed
- `X-RateLimit-Remaining`: Number of requests remaining in the current window

Sources: [app/generate/route.ts:1-35]()

## Replicate API Integration

The backend communicates with Replicate's API to run the ControlNet model for room transformations.

### Request Flow

1. **Initial Request**: The API sends a POST request to the Replicate predictions endpoint
   ```
   https://api.replicate.com/v1/predictions
   ```

2. **Model Parameters**: 
   - **Model Version**: `854e8727697a057c525cdb45ab037f64ecca770a1769cc52287c2e56472a247b`
   - **Input Parameters**:
     - `image`: URL of the uploaded room image
     - `prompt`: Generated based on theme and room (special handling for "Gaming Room")
     - `a_prompt`: Positive prompt enhancers for quality
     - `n_prompt`: Negative prompt to avoid common generation issues

3. **Result Polling**: After initiating the prediction, the API polls for results at 1-second intervals until completion.

### Prompt Construction

The model prompt is constructed differently based on the selected room type:

- For "Gaming Room": 
  ```
  "a room for gaming with gaming computers, gaming consoles, and gaming chairs"
  ```
- For other rooms: 
  ```
  `a ${theme.toLowerCase()} ${room.toLowerCase()}`
  ```

Additional prompt parameters enhance generation quality:

- `a_prompt` (positive enhancements):
  ```
  "best quality, extremely detailed, photo from Pinterest, interior, cinematic photo, ultra-detailed, ultra-realistic, award-winning"
  ```
- `n_prompt` (negative restrictions):
  ```
  "longbody, lowres, bad anatomy, bad hands, missing fingers, extra digit, fewer digits, cropped, worst quality, low quality"
  ```

Sources: [app/generate/route.ts:39-92]()

## Polling Mechanism

The API uses a polling mechanism to wait for the Replicate model to complete processing:

```mermaid
flowchart TD
    Start["Initiate Prediction Request"] -->|"Get polling URL"| PollLoop["Start Polling Loop"]
    PollLoop -->|"GET request"| CheckStatus["Check Generation Status"]
    
    CheckStatus --> StatusCheck{"Status?"}
    StatusCheck -->|"succeeded"| ExtractResult["Extract Image URL"]
    StatusCheck -->|"failed"| HandleFailure["Return Error Message"]
    StatusCheck -->|"processing"| Wait["Wait 1 second"]
    
    Wait --> PollLoop
    ExtractResult --> ReturnResult["Return Result to Client"]
    HandleFailure --> ReturnError["Return Error to Client"]
```

The polling implementation:
1. Retrieves the polling URL from the initial prediction response
2. Sends GET requests to check the prediction status
3. When status is "succeeded", extracts the output image URL
4. When status is "failed", returns an error message
5. Otherwise, waits 1 second before checking again

Sources: [app/generate/route.ts:65-88]()

## Error Handling

The Backend API handles several types of errors:

1. **Rate Limiting Errors**:
   - Returns 429 status code with appropriate headers
   - Includes message: "Too many uploads in 1 day. Please try again in a 24 hours."

2. **Generation Failures**:
   - Detects "failed" status from Replicate API
   - Returns message: "Failed to restore image"

3. **Polling Timeout**:
   - Continuous polling until explicit success or failure
   - No built-in timeout, relies on Replicate's internal timeouts

Sources: [app/generate/route.ts:17-93]()

## Environment Variables

For the Backend API to function correctly, the following environment variables must be configured:

| Variable | Purpose | Required |
|----------|---------|----------|
| `REPLICATE_API_KEY` | Authentication token for Replicate API | Yes |
| `UPSTASH_REDIS_REST_URL` | URL for Upstash Redis connection | For rate limiting |
| `UPSTASH_REDIS_REST_TOKEN` | Authentication token for Upstash Redis | For rate limiting |

If the Redis environment variables are not provided, the application will still function but without rate limiting.

Sources: [README.md:21-31](), [app/generate/route.ts:7-13](), [app/generate/route.ts:44]()

---

# Page: Image Generation API

# Image Generation API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/generate/route.ts](app/generate/route.ts)
- [components/SquigglyLines.tsx](components/SquigglyLines.tsx)
- [public/generated-pic.png](public/generated-pic.png)
- [public/generatedpic.png](public/generatedpic.png)
- [public/original-pic.jpg](public/original-pic.jpg)

</details>



The Image Generation API is the core backend component of RoomGPT that transforms user-uploaded room images into redesigned versions based on specified themes and room types. This API route handles the integration with Replicate's AI service to leverage its ControlNet ML model for image transformation, while also implementing rate limiting to prevent abuse.

For information about the frontend components that interact with this API, see [Dream Page](#2.1). For details on rate limiting implementation, see [Rate Limiting](#3.2).

## API Endpoint Overview

- **Route**: `/generate`
- **Method**: POST
- **Request Body**: JSON object with the following properties:
  - `imageUrl`: URL of the uploaded room image
  - `theme`: Selected design theme (e.g., "Modern", "Minimalist")
  - `room`: Type of room (e.g., "Living Room", "Bedroom", "Gaming Room")
- **Response**: JSON containing the generated image URL or error message

Sources: [app/generate/route.ts:15-93]()

## Request Flow

The following sequence diagram illustrates the end-to-end flow of a room transformation request:

```mermaid
sequenceDiagram
    participant Client as "Frontend Client"
    participant API as "Generate API Route"
    participant Redis as "Upstash Redis"
    participant Replicate as "Replicate API"
    
    Client->>API: POST /generate (imageUrl, theme, room)
    API->>Redis: Check rate limit for IP
    
    alt Rate limit not exceeded
        Redis->>API: Allow request
        API->>Replicate: POST /predictions (image, prompt)
        Replicate-->>API: Return prediction ID and polling URL
        
        loop Until status is "succeeded" or "failed"
            API->>Replicate: GET polling URL
            Replicate-->>API: Return status & result
            Note over API: Wait 1 second if still processing
        end
        
        alt Generation successful
            API->>Client: Return generated image URL
        else Generation failed
            API->>Client: Return "Failed to restore image"
        end
    else Rate limit exceeded
        Redis->>API: Deny request
        API->>Client: Return 429 Too Many Requests
    end
```

Sources: [app/generate/route.ts:15-93]()

## Component Architecture

This diagram shows the key components and their interactions in the image generation process:

```mermaid
flowchart TD
    FrontendPage["Dream Page\n/dream/page.tsx"] -->|POST Request| GenerateRoute["Generate API Route\napp/generate/route.ts"]
    
    subgraph "API Processing"
        GenerateRoute -->|Check Quota| RateLimit["Rate Limiter\nUpstash Redis"]
        GenerateRoute -->|Extract| Parameters["Request Parameters\nimageUrl, theme, room"]
        Parameters -->|Construct| Prompt["AI Prompt\nGeneration"]
        Prompt -->|Send to| ReplicateAPI["Replicate API\nPrediction"]
    end
    
    ReplicateAPI -->|Run| ControlNet["ControlNet ML Model\nversion: 854e8727..."]
    ControlNet -->|Generate| Result["Generated Image"]
    Result -->|Return to| GenerateRoute
    GenerateRoute -->|JSON Response| FrontendPage
```

Sources: [app/generate/route.ts:15-93]()

## Rate Limiting Implementation

The API implements rate limiting to prevent abuse and manage resource consumption:

```javascript
// Create a new ratelimiter, that allows 5 requests per 24 hours
const ratelimit = redis
  ? new Ratelimit({
      redis: redis,
      limiter: Ratelimit.fixedWindow(5, "1440 m"),
      analytics: true,
    })
  : undefined;
```

Key details:
- Uses Upstash Redis with the `@upstash/ratelimit` library
- Limits users to 5 requests per 24 hours (1440 minutes)
- Identifies users by their IP address via the `x-real-ip` header
- Returns a 429 status code with appropriate headers when the limit is exceeded

Sources: [app/generate/route.ts:6-35]()

## Replicate API Integration

The generate route interacts with Replicate's API in two steps:

1. **Initial request** to start the image generation:

```mermaid
flowchart LR
    GenerateRoute["app/generate/route.ts"] -->|POST| ReplicateAPI["Replicate API\n/v1/predictions"]
    ReplicateAPI -->|Response| PollingURL["endpointUrl"]
```

2. **Polling loop** to retrieve the final result:

```mermaid
flowchart LR
    GenerateRoute["app/generate/route.ts"] -->|GET| PollingURL["endpointUrl"]
    PollingURL -->|Status| Check{{"status === 'succeeded'?"}}
    Check -->|Yes| Result["restoredImage"]
    Check -->|No| Retry["Wait 1s and retry"]
    Retry --> GenerateRoute
```

Implementation details:
- Uses Replicate model version: `854e8727697a057c525cdb45ab037f64ecca770a1769cc52287c2e56472a247b`
- Authenticates with Replicate using `REPLICATE_API_KEY` environment variable
- Implements polling with 1-second intervals until the generation completes
- Handles both success and failure states from the Replicate API

Sources: [app/generate/route.ts:39-88]()

## Prompt Engineering

The API constructs specialized prompts based on user input to achieve optimal results from the ControlNet model:

```javascript
prompt:
  room === "Gaming Room"
    ? "a room for gaming with gaming computers, gaming consoles, and gaming chairs"
    : `a ${theme.toLowerCase()} ${room.toLowerCase()}`,
a_prompt:
  "best quality, extremely detailed, photo from Pinterest, interior, cinematic photo, ultra-detailed, ultra-realistic, award-winning",
n_prompt:
  "longbody, lowres, bad anatomy, bad hands, missing fingers, extra digit, fewer digits, cropped, worst quality, low quality",
```

This approach includes:

1. **Conditional prompt generation**:
   - Gaming rooms receive a specialized fixed prompt
   - Other rooms use a combination of the user's selected theme and room type

2. **Quality enhancement prompts** (`a_prompt`):
   - Positive attributes to enhance the quality and realism of the generated image

3. **Negative prompts** (`n_prompt`):
   - Characteristics to avoid in the generated image, preventing common AI generation issues

Sources: [app/generate/route.ts:46-59]()

## Error Handling

The API implements several error handling strategies:

| Error Scenario | Handling Approach | Response |
|----------------|-------------------|----------|
| Rate limit exceeded | Check against Redis limit | 429 status with rate limit headers |
| Replicate API failure | Check for "failed" status | "Failed to restore image" |
| Ongoing processing | Poll until complete or failed | Wait with 1-second intervals |

Code example for rate limit error response:

```javascript
if (!result.success) {
  return new Response(
    "Too many uploads in 1 day. Please try again in a 24 hours.",
    {
      status: 429,
      headers: {
        "X-RateLimit-Limit": result.limit,
        "X-RateLimit-Remaining": result.remaining,
      } as any,
    }
  );
}
```

Sources: [app/generate/route.ts:17-35](), [app/generate/route.ts:68-88]()

## Complete Implementation Flow

The overall implementation follows these steps:

1. Check rate limits using Upstash Redis
2. Extract `imageUrl`, `theme`, and `room` from the request JSON
3. Construct appropriate prompts based on the room type
4. Send the request to Replicate API
5. Poll the Replicate endpoint until the job completes
6. Return the generated image URL or an error message

This implementation serves as the critical bridge between the RoomGPT frontend interface and the Replicate AI service that powers the room transformation functionality.

Sources: [app/generate/route.ts:15-93]()

---

# Page: Rate Limiting

# Rate Limiting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.example.env](.example.env)
- [app/generate/route.ts](app/generate/route.ts)
- [utils/redis.ts](utils/redis.ts)

</details>



## Purpose and Scope

This document details the rate limiting system implemented in RoomGPT to prevent abuse of the image generation API. Rate limiting restricts the number of requests a user can make within a specified time period, protecting server resources and ensuring fair usage of the service. For information about the Image Generation API itself, see [Image Generation API](#3.1).

## Overview of Rate Limiting in RoomGPT

RoomGPT implements a fixed window rate limiting strategy using Upstash Redis. The system allows a maximum of 5 image generation requests per user in a 24-hour period. This mechanism is optional in the codebase but recommended for production deployments to prevent abuse.

```mermaid
flowchart TD
    User["User"] -->|"Makes Request"| API["Generate API Route"]
    API -->|"Check Rate Limit"| RateLimiter["Ratelimit (Upstash)"]
    RateLimiter -->|"User ID + Timestamp"| Redis["Redis Database"]
    Redis -->|"Current Count"| RateLimiter
    
    RateLimiter -->|"Within Limit"| ProcessRequest["Process Image Request"]
    RateLimiter -->|"Limit Exceeded"| RejectRequest["Reject with 429 Status"]
    
    ProcessRequest -->|"Generated Image"| ReturnSuccess["Return Success Response"]
    RejectRequest -->|"Error Message"| ReturnError["Return Error Response"]
```

*Rate Limiting Flow in RoomGPT*

Sources: [app/generate/route.ts:1-35](), [utils/redis.ts:1-11]()

## Implementation Details

### Redis Integration

RoomGPT uses Upstash Redis as the storage backend for rate limiting counters. The Redis connection is conditionally initialized based on the presence of required environment variables.

```mermaid
classDiagram
    class Redis {
        +url: string
        +token: string
        +constructor(config)
    }
    
    class RateLimitSetup {
        +redis: Redis|undefined
        +initialize()
    }
    
    Redis <-- RateLimitSetup : uses if configured
```

*Redis Integration for Rate Limiting*

The Redis client is initialized in the `redis.ts` utility file and only created when both `UPSTASH_REDIS_REST_URL` and `UPSTASH_REDIS_REST_TOKEN` environment variables are provided.

Sources: [utils/redis.ts:1-11]()

### Rate Limit Configuration

Rate limiting in RoomGPT is configured to allow 5 requests per 24 hours (1440 minutes) using a fixed window strategy. The configuration creates a rate limiter instance only if Redis is properly configured.

```markdown
| Parameter | Value | Description |
|-----------|-------|-------------|
| Strategy | Fixed Window | Resets counter after a fixed time period |
| Limit | 5 | Maximum number of requests allowed |
| Time Window | 1440 minutes (24h) | Time period before counter resets |
| Identifier | IP Address | Used to identify unique users |
| Analytics | Enabled | Tracks usage statistics |
```

Sources: [app/generate/route.ts:6-13]()

### Implementation in API Route

The rate limiting logic is implemented in the `/generate` API route, which handles image transformation requests. The implementation follows these steps:

1. Check if rate limiting is enabled (Redis is configured)
2. Extract the user's IP address from the request headers
3. Apply rate limiting based on the IP address
4. Return a 429 status code with appropriate headers if the limit is exceeded
5. Process the image generation request if within limits

```mermaid
sequenceDiagram
    participant Client as Client
    participant API as Generate API Route
    participant RL as Ratelimiter
    participant Redis as Upstash Redis
    participant Replicate as Replicate API
    
    Client->>API: POST /generate
    
    alt Rate Limiting Enabled
        API->>API: Extract IP address from headers
        API->>RL: limit(ipIdentifier)
        RL->>Redis: Check/update counter
        Redis->>RL: Return result
        
        alt Limit Exceeded
            RL->>API: Return failure result
            API->>Client: 429 Too Many Requests
            note over Client,API: Response includes X-RateLimit headers
        else Within Limit
            RL->>API: Return success result
            API->>Replicate: Process image generation
            Replicate->>API: Return transformed image
            API->>Client: 200 OK with image data
        end
    else Rate Limiting Disabled
        API->>Replicate: Process image generation
        Replicate->>API: Return transformed image
        API->>Client: 200 OK with image data
    end
```

*Rate Limiting Sequence in Generate API Route*

Sources: [app/generate/route.ts:15-35]()

## Rate Limiting Response

When a user exceeds the rate limit, the system returns a 429 response with custom headers that provide information about the rate limit:

```markdown
| Header | Description |
|--------|-------------|
| Status | 429 Too Many Requests |
| X-RateLimit-Limit | The maximum number of requests allowed in the time window |
| X-RateLimit-Remaining | The number of requests remaining in the current time window |
| Body | Error message: "Too many uploads in 1 day. Please try again in a 24 hours." |
```

These headers help clients understand when they can make their next request and how many requests they have remaining.

Sources: [app/generate/route.ts:23-34]()

## Configuration

To enable rate limiting in RoomGPT, you need to configure the following environment variables:

```markdown
| Variable | Purpose |
|----------|---------|
| UPSTASH_REDIS_REST_URL | URL endpoint for the Upstash Redis instance |
| UPSTASH_REDIS_REST_TOKEN | Authentication token for the Upstash Redis instance |
```

If either of these variables is missing, rate limiting will be automatically disabled, and all API requests will be processed without restrictions.

Sources: [.example.env:4-6](), [utils/redis.ts:3-9]()

## Best Practices and Considerations

### Security Considerations

- The system relies on the `x-real-ip` header for identifying users. In production, ensure your proxy or load balancer correctly sets this header.
- The current implementation could be circumvented by users with changing IP addresses. Consider implementing additional authentication for more robust rate limiting.

### Performance Considerations

- Using Redis as an external dependency introduces network latency. This is generally negligible compared to the AI image generation time.
- The rate limiting check occurs before the computationally expensive image generation, efficiently blocking excessive requests early.

### Scalability

- The current fixed window implementation might lead to "stampede effects" at the start of a new time window.
- For higher traffic scenarios, consider implementing a sliding window or token bucket algorithm for smoother rate limiting.

Sources: [app/generate/route.ts:1-35]()

## Integration with Other Components

The rate limiting system is positioned as a gateway before the image generation process, as shown in the following diagram:

```mermaid
flowchart LR
    subgraph "Client"
        User["User"]
    end
    
    subgraph "RoomGPT Server"
        Route["generate/route.ts"]
        RateLimit["Ratelimit Check"]
        ImageGen["Image Generation"]
    end
    
    subgraph "External Services"
        Redis["Upstash Redis"]
        Replicate["Replicate API"]
    end
    
    User -->|"Upload Image + Preferences"| Route
    Route -->|"Check Limits"| RateLimit
    RateLimit -->|"Track Usage"| Redis
    RateLimit -->|"If Allowed"| ImageGen
    ImageGen -->|"Process Image"| Replicate
    Replicate -->|"Generated Image"| Route
    Route -->|"Final Result"| User
```

*Rate Limiting in the RoomGPT System Architecture*

Sources: [app/generate/route.ts:1-93]()

---

# Page: External Integrations

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.example.env](.example.env)
- [README.md](README.md)
- [utils/redis.ts](utils/redis.ts)

</details>



This page documents the third-party services integrated with RoomGPT and explains how they function within the application. RoomGPT relies on several external services to provide key functionality, including AI image generation, image storage, and rate limiting. For information about the main application architecture, see [System Architecture](#1.1).

## Integration Overview

RoomGPT integrates with three primary external services to deliver its core functionality:

```mermaid
flowchart TD
    subgraph "RoomGPT Application"
        Frontend["Frontend Components"]
        APIRoutes["API Routes"]
    end
    
    subgraph "External Services"
        Replicate["Replicate API
        (AI Image Generation)"]
        Bytescale["Bytescale
        (Image Upload & Storage)"]
        UpstashRedis["Upstash Redis
        (Rate Limiting)"]
    end
    
    Frontend -->|"Uploads images"| Bytescale
    Frontend -->|"Requests room transformation"| APIRoutes
    APIRoutes -->|"Checks rate limits"| UpstashRedis
    APIRoutes -->|"Sends image for processing"| Replicate
    Replicate -->|"Returns generated room image"| APIRoutes
    APIRoutes -->|"Returns result to user"| Frontend
```

Sources: [README.md:11-11](), [.example.env:1-6]()

## Service Integration Details

The following table provides a summary of each external integration, its purpose, and the required configuration:

| Service | Purpose | Environment Variables | Optional |
|---------|---------|------------------------|----------|
| Replicate API | AI image generation using ControlNet | `REPLICATE_API_KEY` | No |
| Bytescale | Image upload and storage | `NEXT_PUBLIC_UPLOAD_API_KEY` | No |
| Upstash Redis | Rate limiting to prevent abuse | `UPSTASH_REDIS_REST_URL`, `UPSTASH_REDIS_REST_TOKEN` | Yes |

Sources: [README.md:11-11](), [.example.env:1-6]()

## Data Flow Process

The following sequence diagram illustrates how data flows through the external integrations during a typical room transformation:

```mermaid
sequenceDiagram
    participant User
    participant Frontend as RoomGPT Frontend
    participant API as Next.js API Route
    participant Redis as Upstash Redis
    participant Replicate as Replicate API
    participant Bytescale as Bytescale Storage
    
    User->>Frontend: Upload room image
    Frontend->>Bytescale: Store original image
    Bytescale->>Frontend: Return image URL
    Frontend->>API: Send image URL + room style
    
    alt Rate limiting enabled
        API->>Redis: Check rate limit for user
        Redis->>API: Return rate limit status
        
        alt Rate limit exceeded
            API->>Frontend: Return error message
            Frontend->>User: Display error
        end
    end
    
    API->>Replicate: Send image URL for transformation
    Replicate->>Replicate: Process with ControlNet model
    Replicate->>API: Return generated room image
    API->>Frontend: Return result
    Frontend->>User: Display original and generated images
```

Sources: [README.md:11-11](), [utils/redis.ts:1-11]()

## Replicate AI Integration

### Overview

Replicate hosts the ControlNet machine learning model that RoomGPT uses to generate redesigned room images. ControlNet is a neural network architecture that allows for controlled image generation while preserving the structure of the original image.

### Integration Details

The application sends the user's room image to Replicate's API, which processes it through the ControlNet model and returns a redesigned version based on the selected room style.

### Configuration

To use Replicate with RoomGPT:

1. Create an account on [Replicate](https://replicate.com/)
2. Generate an API token from your profile settings
3. Add the API token to your environment variables as `REPLICATE_API_KEY`

```mermaid
flowchart LR
    subgraph "RoomGPT"
        APIRoute["Next.js API Route
        (/generate/route.ts)"]
    end
    
    subgraph "Replicate"
        ReplicateAPI["Replicate API"]
        ControlNet["ControlNet ML Model"]
    end
    
    APIRoute -->|"1. Send room image"| ReplicateAPI
    ReplicateAPI -->|"2. Process with"| ControlNet
    ControlNet -->|"3. Generate result"| ReplicateAPI
    ReplicateAPI -->|"4. Return transformed image"| APIRoute
```

Sources: [README.md:11-11](), [README.md:21-25](), [.example.env:1-1]()

## Bytescale Upload Integration

### Overview

Bytescale (formerly known as Upload) provides image storage functionality for RoomGPT. When users upload room images, they are stored in Bytescale's cloud storage before being processed.

### Integration Details

The frontend uses Bytescale's upload widget to handle image uploads directly from the browser. Once uploaded, the image URL is passed to the API route for processing.

### Configuration

To use Bytescale with RoomGPT:

1. Create an account on [Bytescale](https://www.bytescale.com/)
2. Generate an API key
3. Add the API key to your environment variables as `NEXT_PUBLIC_UPLOAD_API_KEY`

```mermaid
flowchart LR
    subgraph "RoomGPT Frontend"
        UploadWidget["Bytescale Upload Widget"]
        DreamPage["/dream/page.tsx"]
    end
    
    subgraph "Bytescale"
        Storage["Cloud Storage"]
    end
    
    UploadWidget -->|"1. Upload room image"| Storage
    Storage -->|"2. Return image URL"| UploadWidget
    UploadWidget -->|"3. Provide image URL"| DreamPage
    DreamPage -->|"4. Send to API for processing"| APIRoute["API Route"]
```

Sources: [README.md:11-11](), [.example.env:2-2]()

## Upstash Redis Integration

### Overview

Upstash Redis is an optional integration that provides rate limiting functionality for RoomGPT. This helps prevent abuse of the system by limiting how many requests a user can make within a specific time period.

### Integration Details

The API route checks with Upstash Redis before processing a request to ensure the user hasn't exceeded their rate limit. The integration is optional - if environment variables aren't provided, rate limiting is disabled.

### Configuration

To use Upstash Redis with RoomGPT:

1. Create an account on [Upstash](https://upstash.com/)
2. Create a Redis database
3. Get the REST URL and REST token
4. Add them to your environment variables as `UPSTASH_REDIS_REST_URL` and `UPSTASH_REDIS_REST_TOKEN`

### Code Implementation

The Redis client is conditionally initialized based on the presence of environment variables:

```mermaid
flowchart TD
    subgraph "utils/redis.ts"
        Check["Check if environment 
        variables exist"]
        Initialize["Initialize Redis client"]
        Skip["Return undefined"]
    end
    
    subgraph "API Route"
        RateLimit["Rate limiting logic"]
        Process["Process request"]
    end
    
    Check -->|"Variables exist"| Initialize
    Check -->|"Variables don't exist"| Skip
    Initialize --> RateLimit
    Skip -->|"Skip rate limiting"| Process
    RateLimit -->|"Allow request"| Process
```

Sources: [utils/redis.ts:1-11](), [README.md:31-31](), [.example.env:4-6]()

The Redis client is initialized in [utils/redis.ts:3-9]() only if both required environment variables are present. This allows the application to run with or without rate limiting.

## Security and API Key Management

All API keys for external integrations are stored as environment variables. For local development, these are stored in a `.env` file (see [.example.env]() for the required variables). For production deployment, the environment variables are set in the hosting environment (e.g., Vercel).

Important security notes:

1. Never commit API keys to the repository
2. The `.env` file is included in `.gitignore` to prevent accidental key exposure
3. The `NEXT_PUBLIC_` prefix on the Bytescale API key indicates it's exposed to the client-side code

For more information about configuring these environment variables, see [Environment Variables](#5.1).

Sources: [.example.env:1-6](), [README.md:27-31]()

---

# Page: Replicate AI Integration

# Replicate AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.example.env](.example.env)
- [README.md](README.md)
- [app/generate/route.ts](app/generate/route.ts)
- [utils/redis.ts](utils/redis.ts)

</details>



This document details how RoomGPT integrates with Replicate to power its core AI room transformation functionality. The integration connects the application with a hosted ControlNet machine learning model that transforms user-uploaded room images into redesigned versions based on selected themes.

For information about image upload functionality, see [Bytescale Upload](#4.2).
For details about API rate limiting implementation, see [Rate Limiting](#3.2).

## Integration Overview

RoomGPT leverages Replicate's API to access a specific version of the ControlNet model for room redesign. The integration handles submitting room images to the model with appropriate styling prompts and retrieving the generated results.

```mermaid
flowchart TD
    subgraph "RoomGPT System"
        Frontend["Frontend (Dream Page)"]
        GenerateAPI["Generate API Route"]
    end
    
    subgraph "External Service"
        ReplicateAPI["Replicate API"]
        ControlNet["ControlNet Model"]
    end
    
    User["User"] -->|"Uploads image & selects theme"| Frontend
    Frontend -->|"POST /generate with imageUrl, theme, room"| GenerateAPI
    GenerateAPI -->|"POST to api.replicate.com/v1/predictions"| ReplicateAPI
    ReplicateAPI -->|"Processes request"| ControlNet
    ControlNet -->|"Returns generated image"| ReplicateAPI
    ReplicateAPI -->|"Returns prediction results"| GenerateAPI
    GenerateAPI -->|"Returns transformed image URL"| Frontend
    Frontend -->|"Displays before/after comparison"| User
```

Sources: [README.md:9-11](), [app/generate/route.ts:38-93]()

## Configuration Setup

### API Key Requirement

The integration requires a Replicate API key, which must be configured as an environment variable:

```
REPLICATE_API_KEY=your_replicate_api_key
```

This key is used to authenticate all requests to the Replicate API.

Sources: [README.md:21-29](), [.example.env:1]()

### Obtaining a Replicate API Key

1. Create an account on [Replicate](https://replicate.com/)
2. Navigate to profile settings and access "API Tokens"
3. Copy the API token
4. Add it to your project's `.env` file

Sources: [README.md:21-25]()

## API Integration Flow

The integration follows a specific sequence of API interactions:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant GenRoute as "generate/route.ts"
    participant Replicate as "Replicate API"
    
    Client->>GenRoute: POST /generate with image, theme, room
    GenRoute->>Replicate: POST /v1/predictions
    Note over GenRoute,Replicate: Includes ControlNet model version and prompt parameters
    Replicate-->>GenRoute: Returns prediction ID and polling URL
    
    loop Until completion
        GenRoute->>Replicate: GET polling URL
        Replicate-->>GenRoute: Status update
        Note over GenRoute: Waits 1 second if still processing
    end
    
    Replicate-->>GenRoute: Final output image URL
    GenRoute-->>Client: Returns transformed image URL
```

Sources: [app/generate/route.ts:38-93]()

## Request Parameters

### Model Version

The integration uses a specific ControlNet model version:

```
854e8727697a057c525cdb45ab037f64ecca770a1769cc52287c2e56472a247b
```

This version identifier ensures consistent generation results.

Sources: [app/generate/route.ts:47-48]()

### Request Structure

The request to Replicate's API includes the following parameters:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `version` | Model version identifier | `854e8727697a057c525cdb45ab037f64ecca770a1769cc52287c2e56472a247b` |
| `input.image` | URL of the room image to transform | `https://example.com/room.jpg` |
| `input.prompt` | Description of desired transformation | `a modern living room` |
| `input.a_prompt` | Positive prompt elements | `best quality, extremely detailed...` |
| `input.n_prompt` | Negative prompt elements | `longbody, lowres, bad anatomy...` |

Sources: [app/generate/route.ts:46-60]()

### Dynamic Prompt Construction

The prompt is dynamically constructed based on user input:

```mermaid
flowchart TD
    Input["User Input:
    theme = 'Modern'
    room = 'Living Room'"]
    
    Check{"Is room === 
    'Gaming Room'?"}
    
    GamingPrompt["Use fixed gaming room prompt:
    'a room for gaming with gaming computers, 
    gaming consoles, and gaming chairs'"]
    
    DynamicPrompt["Construct dynamic prompt:
    'a modern living room'"]
    
    FinalPrompt["Final prompt used in API request"]
    
    Input --> Check
    Check -->|"Yes"| GamingPrompt
    Check -->|"No"| DynamicPrompt
    GamingPrompt --> FinalPrompt
    DynamicPrompt --> FinalPrompt
```

Sources: [app/generate/route.ts:50-54]()

## Response Handling

### Processing the Response

The generate route processes the Replicate API response in two stages:

1. Initial response: Contains URLs for polling the prediction status
2. Polling: Repeatedly checking the prediction status until completion

```javascript
// Initial response structure
{
  id: "prediction_id",
  status: "starting",
  urls: {
    get: "https://api.replicate.com/v1/predictions/prediction_id",
    cancel: "https://api.replicate.com/v1/predictions/prediction_id/cancel"
  }
}

// Final response structure
{
  status: "succeeded",
  output: "https://replicate-outputs.s3.amazonaws.com/generated_image.png"
}
```

Sources: [app/generate/route.ts:63-88]()

### Polling Mechanism

The code implements a polling loop to wait for prediction completion:

```mermaid
flowchart TD
    Start["Start Polling"] --> Poll["Poll Replicate API"]
    Poll --> CheckStatus{"Check Status"}
    CheckStatus -->|"succeeded"| Success["Return image URL"]
    CheckStatus -->|"failed"| Failure["Break loop"]
    CheckStatus -->|"processing"| Wait["Wait 1 second"]
    Wait --> Poll
    Success --> End["End"]
    Failure --> End
```

The polling continues until the status is either "succeeded" or "failed".

Sources: [app/generate/route.ts:68-88]()

## Error Handling

The integration includes error handling for various failure scenarios:

1. If the prediction fails, the loop breaks and returns an error message
2. If the API response is malformed, the loop will eventually time out
3. The response includes appropriate error messages for client-side handling

Sources: [app/generate/route.ts:81-92]()

## Authentication Implementation

The Replicate API requests are authenticated using the configured API key:

```typescript
headers: {
  "Content-Type": "application/json",
  Authorization: "Token " + process.env.REPLICATE_API_KEY,
}
```

This authentication header is included in both the initial prediction request and subsequent polling requests.

Sources: [app/generate/route.ts:42-45](), [app/generate/route.ts:73-77]()

## Complete Integration Flow

This diagram shows the complete code flow for the Replicate AI integration:

```mermaid
flowchart TD
    subgraph "generate/route.ts"
        RequestStart["POST /generate"]
        ParseRequest["Extract imageUrl, theme, room"]
        
        subgraph "Replicate API Interactions"
            InitialRequest["POST to Replicate API"]
            ParseResponse["Extract polling URL"]
            
            subgraph "Polling Loop"
                PollStatus["GET prediction status"]
                CheckComplete["Check if complete"]
                Wait["Wait 1 second"]
            end
        end
        
        ReturnResult["Return transformed image URL"]
    end
    
    RequestStart --> ParseRequest
    ParseRequest --> InitialRequest
    InitialRequest --> ParseResponse
    ParseResponse --> PollStatus
    PollStatus --> CheckComplete
    
    CheckComplete -->|"succeeded"| ReturnResult
    CheckComplete -->|"failed"| ReturnResult
    CheckComplete -->|"processing"| Wait
    Wait --> PollStatus
```

Sources: [app/generate/route.ts:15-93]()

This document provides a comprehensive overview of how RoomGPT integrates with Replicate's API to power its AI room transformation functionality. The integration handles the complexities of API authentication, request construction, response processing, and error handling to provide a seamless experience for users.

---

# Page: Bytescale Upload

# Bytescale Upload

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.example.env](.example.env)
- [README.md](README.md)
- [app/dream/page.tsx](app/dream/page.tsx)
- [utils/redis.ts](utils/redis.ts)

</details>



## Purpose and Scope

This document details the implementation and usage of Bytescale Upload within the RoomGPT application. Bytescale provides image storage capabilities that are essential for the room transformation process, handling user-uploaded room photos before they are processed by the AI model. For information about how these images are processed by the AI, see [Replicate AI Integration](#4.1).

Sources: [README.md:11-11]()

## Integration Overview

Bytescale Upload is integrated into RoomGPT through the official Bytescale SDK and React components. The integration enables a streamlined user experience for uploading room images, storing them securely, and retrieving URLs that can be passed to the image generation API.

```mermaid
flowchart TD
    User["User"] -->|"Uploads Room Image"| UploadWidget["Bytescale Upload Widget"]
    UploadWidget -->|"Stores Image"| BytescaleStorage["Bytescale Cloud Storage"]
    BytescaleStorage -->|"Returns File Information"| UploadWidget
    UploadWidget -->|"Provides Image URL"| Application["RoomGPT Application"]
    Application -->|"Sends URL to"| GenerationAPI["Generation API"]
    GenerationAPI -->|"Returns Transformed Image"| Application
    Application -->|"Displays Results"| User
```

Sources: [app/dream/page.tsx:6-8](), [app/dream/page.tsx:55-78]()

## Implementation Details

### Upload Widget Configuration

The Bytescale Upload Widget is configured with specific parameters to control file uploads, UI appearance, and behavior. The configuration includes:

- API key authentication
- File type restrictions (JPEG, PNG, JPG only)
- Maximum file count (1 file per upload)
- Disabled image cropping
- Custom UI styling

```mermaid
classDiagram
    class UploadWidgetConfig {
        apiKey: string
        maxFileCount: number
        mimeTypes: string[]
        editor: object
        styles: object
    }
    
    class UploadDropzone {
        options: UploadWidgetConfig
        onUpdate: function
        width: string
        height: string
    }
    
    UploadWidgetConfig -- UploadDropzone : configures
```

Sources: [app/dream/page.tsx:20-42]()

### Widget Implementation

The Upload Dropzone component is implemented as a functional component in the Dream Page. When a user uploads an image, the `onUpdate` callback processes the upload result and:

1. Extracts the uploaded file information
2. Obtains the original filename
3. Constructs an image URL using the Bytescale `UrlBuilder`
4. Stores the filename and image URL in the application state
5. Triggers the image generation process with the new URL

This implementation pattern allows for seamless integration between the upload process and the subsequent AI image generation.

Sources: [app/dream/page.tsx:55-78]()

## Data Flow

The following sequence diagram illustrates how data flows through the Bytescale Upload system:

```mermaid
sequenceDiagram
    participant User
    participant UploadDropzone as "UploadDropzone Component"
    participant BytescaleService as "Bytescale Service"
    participant AppState as "Application State"
    participant GenerateAPI as "Generate API"
    
    User->>UploadDropzone: Upload room image
    UploadDropzone->>BytescaleService: Send file
    BytescaleService->>BytescaleService: Process and store file
    BytescaleService->>UploadDropzone: Return uploadedFiles array
    
    Note over UploadDropzone: Extract file information
    
    UploadDropzone->>UploadDropzone: Create image URL with UrlBuilder
    UploadDropzone->>AppState: setPhotoName(imageName)
    UploadDropzone->>AppState: setOriginalPhoto(imageUrl)
    UploadDropzone->>GenerateAPI: generatePhoto(imageUrl)
    
    GenerateAPI->>AppState: setRestoredImage(result)
```

Sources: [app/dream/page.tsx:55-78](), [app/dream/page.tsx:80-100]()

## URL Construction

After a successful upload, the application uses the Bytescale `UrlBuilder` to construct a URL for accessing the uploaded image. This URL includes:

- Account ID from the upload result
- File path to the uploaded image
- Transformation options (in this case, a thumbnail preset)

```mermaid
flowchart LR
    UploadResult["Upload Result"] -->|"Extract Information"| UrlBuilder["UrlBuilder.url()"]
    UrlBuilder -->|"Constructs"| ImageURL["Image URL"]
    
    subgraph "URL Parameters"
        AccountID["accountId"]
        FilePath["filePath"]
        TransformationOptions["transformation options"]
    end
    
    AccountID -->|"Used by"| UrlBuilder
    FilePath -->|"Used by"| UrlBuilder
    TransformationOptions -->|"Used by"| UrlBuilder
```

Sources: [app/dream/page.tsx:62-69]()

## Configuration Setup

### Environment Variables

Bytescale integration requires an API key configured through environment variables:

| Variable | Purpose | Default |
|----------|---------|---------|
| `NEXT_PUBLIC_UPLOAD_API_KEY` | Authentication with Bytescale service | "free" |

The API key is accessed in the application code with a fallback to "free" if not provided, allowing for development without a paid account.

Sources: [.example.env:2-2](), [app/dream/page.tsx:21-23]()

## Integration with Room Generation Flow

The Bytescale Upload component is strategically positioned in the RoomGPT user interface to facilitate the room transformation process:

1. User selects a room theme and type
2. User uploads an image using the Bytescale Upload Dropzone
3. Uploaded image URL is sent to the generation API with theme and room parameters
4. Generated room image is displayed alongside the original

This integration enables a smooth, end-to-end user experience from upload to transformation.

```mermaid
flowchart TD
    Theme["Theme Selection"] -->|"Required for"| Generate["Generate Process"]
    RoomType["Room Type Selection"] -->|"Required for"| Generate
    BytescaleUpload["Bytescale Upload"] -->|"Provides Image URL"| Generate
    Generate -->|"Creates"| TransformedImage["Transformed Room Image"]
```

Sources: [app/dream/page.tsx:112-165](), [app/dream/page.tsx:190-198]()

## Error Handling and Validation

The Bytescale Upload implementation includes several measures to ensure proper file handling:

1. **File Type Validation**: Only JPEG, PNG, and JPG files are accepted
2. **File Count Limitation**: Only one file can be uploaded at a time
3. **UI Feedback**: The upload widget provides visual feedback during the upload process
4. **Error Display**: Application errors are displayed to the user when they occur

These measures help prevent invalid uploads and provide a better user experience.

Sources: [app/dream/page.tsx:24-25](), [app/dream/page.tsx:237-244]()

## Summary

The Bytescale Upload system is a critical component of RoomGPT that handles the initial step in the room transformation process. By integrating with Bytescale's cloud storage service through their SDK and React components, RoomGPT provides users with a seamless upload experience while ensuring that images are properly stored and accessible for AI processing.

The implementation leverages Bytescale's `UploadDropzone` component and `UrlBuilder` utility to handle file uploads and URL generation, respectively, creating a smooth workflow from user upload to image transformation.

---

# Page: Upstash Redis

# Upstash Redis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.example.env](.example.env)
- [README.md](README.md)
- [app/generate/route.ts](app/generate/route.ts)
- [utils/redis.ts](utils/redis.ts)

</details>



Upstash Redis serves as the rate limiting solution in the RoomGPT application. This document explains how Upstash Redis is integrated, configured, and utilized to prevent API abuse by limiting the number of room transformation requests per user.

For information about other external integrations, see [External Integrations](#4) and for specific details about rate limiting implementation, see [Rate Limiting](#3.2).

## Integration Architecture

Upstash Redis is implemented as an optional component in RoomGPT. When configured, it enables rate limiting on the image generation API endpoint, restricting users to a maximum of 5 requests per 24-hour period.

```mermaid
flowchart TD
    User["User"] -->|"Uploads Room Image"| Frontend["RoomGPT Frontend"]
    Frontend -->|"POST Request"| GenerateAPI["/generate API Route"]
    GenerateAPI -->|"1. Check Rate Limit"| RateLimiter["Ratelimit Utility"]
    RateLimiter -->|"2. Query/Update Limits"| UpstashRedis["Upstash Redis Database"]
    UpstashRedis -->|"3. Return Limit Status"| RateLimiter
    RateLimiter -->|"4. Return Limit Result"| GenerateAPI
    
    GenerateAPI -->|"If Within Limits"| ReplicateAPI["Replicate AI API"]
    GenerateAPI -->|"If Limit Exceeded"| RateLimitError["Return 429 Error"]
    
    ReplicateAPI -->|"Return Generated Image"| GenerateAPI
    GenerateAPI -->|"Return Result"| Frontend
```

Sources: [utils/redis.ts:1-11](), [app/generate/route.ts:1-35]()

## Rate Limiting Process Flow

The following sequence diagram illustrates the detailed flow of rate limiting during an image generation request:

```mermaid
sequenceDiagram
    actor User
    participant Frontend as "RoomGPT Frontend"
    participant API as "/generate API Route"
    participant Ratelimit as "Ratelimit Class"
    participant Redis as "Upstash Redis"
    participant Replicate as "Replicate API"
    
    User->>Frontend: Upload room image
    Frontend->>API: POST request with image data
    
    Note over API,Redis: Rate Limiting Check
    API->>Ratelimit: limit(ipIdentifier)
    Ratelimit->>Redis: Check rate limit for IP
    Redis->>Ratelimit: Return limit status
    
    alt Limit not exceeded
        Ratelimit->>API: Return success
        API->>Replicate: Send image for processing
        Replicate-->>API: Return generated image
        API-->>Frontend: Return transformed image
        Frontend-->>User: Display result
    else Limit exceeded
        Ratelimit->>API: Return failure
        API->>Frontend: Return 429 status code
        Frontend->>User: Show error message
    end
```

Sources: [app/generate/route.ts:15-35]()

## Configuration and Setup

### Environment Variables

Upstash Redis requires two environment variables to be configured:

| Variable | Description |
|----------|-------------|
| `UPSTASH_REDIS_REST_URL` | REST URL endpoint for your Upstash Redis database |
| `UPSTASH_REDIS_REST_TOKEN` | Authentication token for your Upstash Redis database |

Both variables must be present for rate limiting to be enabled. If either is missing, the rate limiting functionality will be disabled automatically.

Sources: [.example.env:4-6](), [utils/redis.ts:3-9]()

### Redis Client Initialization

The Redis client is conditionally initialized in the utility file:

```mermaid
flowchart LR
    env["Environment Variables"] -->|"Check if present"| Condition["redis.ts Conditional Check"]
    Condition -->|"Both variables exist"| RedisClient["Redis Client Instance"]
    Condition -->|"Missing variables"| Undefined["undefined (Rate limiting disabled)"]
```

The code checks for the existence of both environment variables and only creates a Redis client if both are present:

Sources: [utils/redis.ts:1-11]()

## Rate Limiter Implementation

### Ratelimit Configuration

The rate limiter is configured in the `/generate` API route with the following parameters:

- **Algorithm**: Fixed window
- **Limit**: 5 requests
- **Window**: 1440 minutes (24 hours)
- **Analytics**: Enabled

This configuration allows each user (identified by IP address) to make 5 room transformation requests within a 24-hour period.

Sources: [app/generate/route.ts:7-13]()

### Rate Limiting Logic

The rate limiting implementation in the API route follows these steps:

1. Check if the rate limiter is enabled
2. Extract the user's IP address from request headers
3. Call the rate limiter with the IP identifier
4. If the limit is exceeded, return a 429 response with appropriate headers
5. If within limits, proceed with the image generation request

When a rate limit is exceeded, the API returns a standardized error response with HTTP status code 429 (Too Many Requests) and includes the following headers:

- `X-RateLimit-Limit`: Maximum number of requests allowed
- `X-RateLimit-Remaining`: Number of requests remaining in the current window

Sources: [app/generate/route.ts:15-35]()

## Integration with RoomGPT System

Upstash Redis fits into the broader RoomGPT system as shown in this diagram:

```mermaid
flowchart TD
    User["User"] -->|"Uploads Image"| Frontend["RoomGPT Frontend"]
    Frontend -->|"API Request"| APIRoute["/generate API Route"]
    
    subgraph "Rate Limiting"
        APIRoute -->|"Check Rate"| RedisClient["Redis Client"]
        RedisClient -->|"Query"| UpstashRedis["Upstash Redis Database"]
        UpstashRedis -->|"Response"| RedisClient
        RedisClient -->|"Allow/Deny"| APIRoute
    end
    
    APIRoute -->|"If Allowed"| ReplicateAPI["Replicate API"]
    ReplicateAPI -->|"Process Image"| ControlNet["ControlNet ML Model"]
    ControlNet -->|"Return Result"| ReplicateAPI
    ReplicateAPI -->|"AI Generated Room"| APIRoute
    APIRoute -->|"Result"| Frontend
    Frontend -->|"Display"| User
```

Sources: [app/generate/route.ts:1-93](), [utils/redis.ts:1-11]()

## Setting Up Upstash Redis (Optional)

To enable rate limiting with Upstash Redis:

1. Create an account on [Upstash](https://upstash.com/)
2. Create a new Redis database
3. Copy the REST URL and REST Token
4. Add them to your `.env` file as `UPSTASH_REDIS_REST_URL` and `UPSTASH_REDIS_REST_TOKEN`

If you don't want to use rate limiting, you can leave these environment variables unset, and the application will function without rate limits.

Sources: [README.md:31-32](), [.example.env:4-6]()

## Benefits of Upstash Redis Integration

- **Serverless-Friendly**: Upstash provides a REST API for Redis, making it ideal for serverless environments like Vercel
- **Protection Against Abuse**: Prevents excessive usage of the AI model, which helps control costs
- **Flexible Configuration**: Can be enabled or disabled based on deployment needs
- **IP-Based Limiting**: Identifies users by IP address without requiring authentication
- **Developer Monitoring**: Enables analytics for monitoring rate limit usage patterns

Sources: [app/generate/route.ts:7-13]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.example.env](.example.env)
- [next.config.js](next.config.js)
- [utils/redis.ts](utils/redis.ts)

</details>



This document provides a comprehensive overview of the configuration options and settings for the RoomGPT system. It covers environment variables, Next.js configuration, and Redis setup required to run the application properly. For information about system architecture, see [System Architecture](#1.1), and for details on external integrations, refer to [External Integrations](#4).

## Environment Variables

RoomGPT requires several environment variables to function properly. These variables establish connections to external services and APIs that are essential for the application's operation.

### Required Environment Variables

| Variable | Purpose | Required |
|----------|---------|----------|
| `REPLICATE_API_KEY` | Authentication for Replicate AI service | Yes |
| `NEXT_PUBLIC_UPLOAD_API_KEY` | Authentication for Bytescale upload service | Yes |
| `UPSTASH_REDIS_REST_URL` | URL for Upstash Redis instance | Optional (for rate limiting) |
| `UPSTASH_REDIS_REST_TOKEN` | Authentication token for Upstash Redis | Optional (for rate limiting) |

These variables should be defined in a `.env` file at the root of the project. A template file `.example.env` is provided as a reference.

```mermaid
flowchart LR
    subgraph "Environment Configuration"
        env[".env file"]
        env_example[".example.env template"]
    end
    
    subgraph "External Services"
        replicate["Replicate AI API"]
        bytescale["Bytescale Upload"]
        redis["Upstash Redis"]
    end
    
    env --> |"REPLICATE_API_KEY"| replicate
    env --> |"NEXT_PUBLIC_UPLOAD_API_KEY"| bytescale
    env --> |"UPSTASH_REDIS_REST_URL\nUPSTASH_REDIS_REST_TOKEN"| redis
    env_example -.- |"provides template for"| env
```

Sources: [.example.env:1-7]()

## Next.js Configuration

RoomGPT uses Next.js as its framework, which requires specific configuration to handle image domains and other settings.

### Image Domains

The application needs to load images from external domains. These domains are specified in the `next.config.js` file:

```mermaid
flowchart LR
    subgraph "next.config.js"
        config["Next.js Configuration"]
    end
    
    subgraph "Image Domains"
        upcdn["upcdn.io"]
        replicate["replicate.delivery"]
    end
    
    config --> |"configures allowed domains"| upcdn
    config --> |"configures allowed domains"| replicate
```

The configuration specifies that images can be loaded from:
- `upcdn.io` - Bytescale's upload service domain
- `replicate.delivery` - Replicate AI's image delivery domain

This configuration is essential for the Next.js Image component to properly optimize and serve images from these external sources.

Sources: [next.config.js:1-7]()

## Redis Configuration

RoomGPT optionally uses Upstash Redis for rate limiting functionality. The Redis client is initialized conditionally based on the presence of required environment variables.

### Redis Client Initialization

```mermaid
flowchart TD
    env["Environment Variables"] --> check["Check for Redis Variables"]
    check -->|"Both variables present"| init["Initialize Redis Client"]
    check -->|"Variables missing"| skip["Set redis to undefined"]
    init --> client["Redis Client"]
    skip --> no_client["No Redis Client (Rate limiting disabled)"]
    
    subgraph "Redis Configuration Flow"
        check
        init
        skip
    end
```

The Redis client is created only if both `UPSTASH_REDIS_REST_URL` and `UPSTASH_REDIS_REST_TOKEN` environment variables are provided. If either is missing, the Redis client will be undefined, effectively disabling rate limiting functionality.

Sources: [utils/redis.ts:1-11]()

## Configuration Integration

The following diagram illustrates how configuration components integrate with the main application systems:

```mermaid
flowchart TD
    subgraph "Configuration Components"
        env[".env File"]
        next_config["next.config.js"]
        redis_config["Redis Configuration"]
    end
    
    subgraph "Application Systems"
        api["API Routes"]
        frontend["Frontend Components"]
        image_handling["Image Processing"]
    end
    
    subgraph "External Services"
        replicate_service["Replicate API"]
        bytescale_service["Bytescale Upload"]
        redis_service["Upstash Redis"]
    end
    
    env -->|"REPLICATE_API_KEY"| api
    env -->|"NEXT_PUBLIC_UPLOAD_API_KEY"| frontend
    env -->|"Redis Variables"| redis_config
    
    next_config -->|"Image Domain Config"| image_handling
    next_config -->|"React Strict Mode"| frontend
    
    redis_config -->|"Redis Client"| api
    
    api -->|"API Requests"| replicate_service
    frontend -->|"Image Upload"| bytescale_service
    api -->|"Rate Limiting"| redis_service
```

Sources: [.example.env:1-7](), [next.config.js:1-7](), [utils/redis.ts:1-11]()

## Configuration Setup Process

Setting up the RoomGPT configuration involves the following steps:

1. Create a `.env` file based on the `.example.env` template
2. Obtain API keys from Replicate and Bytescale
3. (Optional) Configure Upstash Redis for rate limiting
4. Ensure Next.js configuration is properly set up for image domains

```mermaid
sequenceDiagram
    participant Developer
    participant LocalEnv as Local Environment
    participant ReplicateAI as Replicate AI
    participant Bytescale
    participant UpstashRedis as Upstash Redis
    
    Developer->>ReplicateAI: Register and obtain API key
    Developer->>Bytescale: Register and obtain API key
    Developer->>UpstashRedis: (Optional) Create Redis instance
    
    Developer->>LocalEnv: Create .env file
    Developer->>LocalEnv: Add REPLICATE_API_KEY
    Developer->>LocalEnv: Add NEXT_PUBLIC_UPLOAD_API_KEY
    Developer->>LocalEnv: (Optional) Add Redis credentials
    
    Note over Developer,LocalEnv: Configuration complete
    
    LocalEnv->>ReplicateAI: Test connection
    LocalEnv->>Bytescale: Test connection
    LocalEnv->>UpstashRedis: (Optional) Test connection
```

Sources: [.example.env:1-7](), [utils/redis.ts:1-11]()

## Environment-Specific Configuration

RoomGPT handles different environments (development, production) through standard Next.js environment configuration methods. Environment variables can be configured differently based on the runtime environment:

| Environment | Configuration Approach |
|-------------|------------------------|
| Development | Local `.env` or `.env.local` file |
| Production | Environment variables configured in deployment platform (e.g., Vercel) |
| Testing | `.env.test` file or environment-specific variables |

This approach ensures that sensitive credentials are kept secure across different environments while maintaining the application's functionality.

Sources: [.example.env:1-7]()

---

# Page: Environment Variables

# Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.example.env](.example.env)
- [README.md](README.md)
- [utils/redis.ts](utils/redis.ts)

</details>



This document explains the environment variables required and optional for running the RoomGPT application. These variables configure connections to essential external services, including Replicate for AI model processing, Bytescale for image storage, and Upstash Redis for optional rate limiting.

For information about Next.js configuration options, see [Next.js Configuration](#5.2).

## Required and Optional Variables

RoomGPT uses environment variables to securely store API keys and configuration parameters needed to connect with external services.

### Environment Variables Diagram

```mermaid
flowchart TD
    subgraph "Environment Variables"
        ReplicateKey["REPLICATE_API_KEY"]
        UploadKey["NEXT_PUBLIC_UPLOAD_API_KEY"]
        RedisURL["UPSTASH_REDIS_REST_URL (optional)"]
        RedisToken["UPSTASH_REDIS_REST_TOKEN (optional)"]
    end
    
    subgraph "External Services"
        Replicate["Replicate API\n(ControlNet ML Model)"]
        Bytescale["Bytescale\n(Image Storage)"]
        Redis["Upstash Redis\n(Rate Limiting)"]
    end
    
    ReplicateKey -->|"Authenticates"| Replicate
    UploadKey -->|"Authenticates"| Bytescale
    RedisURL -->|"Configures"| Redis
    RedisToken -->|"Authenticates"| Redis
```

Sources: [README.md:21-31](), [.example.env:1-6]()

### Environment Variable Reference

| Variable | Purpose | Required? |
|----------|---------|-----------|
| `REPLICATE_API_KEY` | Authentication for Replicate API | Yes |
| `NEXT_PUBLIC_UPLOAD_API_KEY` | Authentication for Bytescale upload | Yes |
| `UPSTASH_REDIS_REST_URL` | Redis instance URL for rate limiting | Optional |
| `UPSTASH_REDIS_REST_TOKEN` | Redis authentication token | Optional |

Sources: [.example.env:1-6](), [README.md:31]()

## Environment Variable Integration

The following diagram illustrates how environment variables connect to specific code components in the RoomGPT repository:

```mermaid
flowchart TD
    subgraph "Environment Variables"
        RKEY["REPLICATE_API_KEY"]
        UKEY["NEXT_PUBLIC_UPLOAD_API_KEY"]
        RURL["UPSTASH_REDIS_REST_URL"]
        RTOKEN["UPSTASH_REDIS_REST_TOKEN"]
    end
    
    subgraph "Code Components"
        GenRoute["API Route\n(room generation)"]
        RedisClient["Redis Client\n(utils/redis.ts)"]
        UploadWidget["Upload Widget\n(frontend)"]
    end
    
    RKEY -->|"Used by"| GenRoute
    UKEY -->|"Used by"| UploadWidget
    RURL -->|"Configures"| RedisClient
    RTOKEN -->|"Configures"| RedisClient
    RedisClient -->|"Enables rate limiting in"| GenRoute
```

Sources: [README.md:11](), [utils/redis.ts:1-11]()

### Redis Configuration Logic

The Redis client is conditionally initialized based on the presence of both Redis environment variables, making rate limiting an optional feature:

```mermaid
flowchart TD
    Start["Check Environment Variables"] -->|"Check UPSTASH_REDIS_REST_URL\nand UPSTASH_REDIS_REST_TOKEN"| Condition
    Condition{"Both variables present?"} -->|"Yes"| Initialize["Initialize Redis Client"]
    Condition -->|"No"| Skip["Set redis to undefined"]
    Initialize --> End["Redis Client Ready"]
    Skip --> End2["Rate Limiting Disabled"]
```

Sources: [utils/redis.ts:3-9]()

## Setting Up Environment Variables

To configure the environment variables for local development:

1. Create a `.env` file in the root directory of the project
2. Add the required and optional variables following the format in `.example.env`

Example configuration:
```
REPLICATE_API_KEY=your_replicate_api_key
NEXT_PUBLIC_UPLOAD_API_KEY=your_bytescale_api_key

# Optional, for rate limiting
UPSTASH_REDIS_REST_URL=your_redis_url
UPSTASH_REDIS_REST_TOKEN=your_redis_token
```

Sources: [README.md:27-31](), [.example.env:1-6]()

## Obtaining API Keys

### Replicate API Key

The `REPLICATE_API_KEY` is essential for accessing the ControlNet ML model used for room transformations:

1. Create an account at [Replicate](https://replicate.com/)
2. Navigate to your profile picture in the top left corner
3. Click on "API Tokens"
4. Copy your API token

Sources: [README.md:21-25]()

### Bytescale API Key

The `NEXT_PUBLIC_UPLOAD_API_KEY` is required for image storage functionality. You'll need to create an account on Bytescale to obtain this key.

Sources: [README.md:11](), [.example.env:2]()

### Upstash Redis (Optional)

For implementing rate limiting with Upstash Redis:

1. Create an account at [Upstash](https://upstash.com/)
2. Create a Redis database
3. Obtain the REST URL and REST Token
4. Configure `UPSTASH_REDIS_REST_URL` and `UPSTASH_REDIS_REST_TOKEN` in your `.env` file

Sources: [README.md:31](), [.example.env:4-6]()

## Environment Variables in Deployment

When deploying RoomGPT to platforms like Vercel:

1. The README includes a one-click deploy button that will prompt for the required environment variables
2. You can manually add the environment variables in your deployment platform's settings
3. At minimum, you must configure `REPLICATE_API_KEY` for the application to function

Sources: [README.md:47-51](), [README.md:5]()

---

# Page: Next.js Configuration

# Next.js Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [next.config.js](next.config.js)
- [tsconfig.json](tsconfig.json)

</details>



This document details the Next.js configuration settings used in the RoomGPT application. It focuses on how Next.js is configured to enable core functionality, particularly around image processing and optimization. For information about environment variables that complement these settings, see [Environment Variables](#5.1).

## Configuration Files Overview

RoomGPT uses two main configuration files for Next.js:

| File | Purpose |
|------|---------|
| `next.config.js` | Core Next.js framework configuration |
| `tsconfig.json` | TypeScript configuration with Next.js-specific settings |

## next.config.js

The `next.config.js` file at the project root defines how Next.js behaves in the RoomGPT application:

```javascript
module.exports = {
  reactStrictMode: true,
  images: {
    domains: ["upcdn.io", "replicate.delivery"],
  },
};
```

This configuration includes two main settings:

1. **React Strict Mode**: Enables additional development-time checks and warnings
2. **Image Domains**: Specifies external domains allowed for Next.js image optimization

### Image Domain Configuration

The `images.domains` setting is particularly critical for RoomGPT as it:

- Authorizes optimization of images from Bytescale (`upcdn.io`) where user room photos are stored
- Permits optimization of AI-generated images from Replicate (`replicate.delivery`)
- Enables the use of Next.js's `<Image>` component with these external URLs

Without this configuration, Next.js would block the optimization and loading of images from these domains for security reasons, breaking the application's core functionality.

Sources: [next.config.js:4-6]()

## TypeScript Configuration for Next.js

The `tsconfig.json` file includes Next.js-specific settings that enhance TypeScript integration:

```json
{
  "compilerOptions": {
    "jsx": "preserve",
    "plugins": [
      {
        "name": "next"
      }
    ]
  },
  "include": [
    "next-env.d.ts",
    "**/*.ts",
    "**/*.tsx",
    ".next/types/**/*.ts"
  ]
}
```

Key Next.js-related TypeScript configurations:
- `"jsx": "preserve"` - Keeps JSX syntax intact for Next.js processing
- Next.js plugin for enhanced TypeScript support
- Inclusion of Next.js type definitions via `next-env.d.ts` and `.next/types/**/*.ts`

Sources: [tsconfig.json:19-25](), [tsconfig.json:27-32]()

## Image Processing Configuration Flow

The following diagram illustrates how Next.js configuration enables RoomGPT's image processing pipeline:

```mermaid
flowchart TD
    subgraph "NextConfig"
        direction LR
        nextConfigFile["next.config.js"]
        imageDomains["images.domains configuration"]
    end
    
    subgraph "ExternalImageSources"
        direction LR
        bytescaleDomain["upcdn.io (Bytescale)"]
        replicateDomain["replicate.delivery (Replicate)"]
    end
    
    subgraph "RoomGPTComponents"
        direction LR
        imageComponent["Next.js <Image> component"]
        compareSlider["CompareSlider.tsx"]
    end
    
    nextConfigFile -->|"contains"| imageDomains
    imageDomains -->|"authorizes"| bytescaleDomain
    imageDomains -->|"authorizes"| replicateDomain
    
    bytescaleDomain -->|"provides original images to"| imageComponent
    replicateDomain -->|"provides generated images to"| imageComponent
    
    imageComponent -->|"used in"| compareSlider
    compareSlider -->|"displays in"| userInterface["User Interface"]
```

Sources: [next.config.js:4-6]()

## Integration with Application Flow

This diagram shows how the Next.js image configuration supports the complete image transformation workflow in RoomGPT:

```mermaid
flowchart LR
    subgraph "Configuration"
        nextConfigFile["next.config.js"]
        imageDomains["images.domains configuration"]
    end
    
    subgraph "FrontendComponents"
        dreamPage["/app/dream/page.tsx"]
        compareComponent["CompareSlider.tsx"]
        nextImage["Next.js <Image> component"]
    end
    
    subgraph "BackendAPI"
        generateRoute["/app/api/generate/route.ts"]
    end
    
    subgraph "ExternalServices"
        bytescaleService["Bytescale Upload"]
        replicateService["Replicate AI"]
    end
    
    nextConfigFile -->|"defines"| imageDomains
    
    dreamPage -->|"uploads to"| bytescaleService
    bytescaleService -->|"returns URL from"| bytescaleDomain["upcdn.io"]
    
    dreamPage -->|"calls"| generateRoute
    generateRoute -->|"requests from"| replicateService
    replicateService -->|"returns URL from"| replicateDomain["replicate.delivery"]
    
    imageDomains -->|"authorizes"| bytescaleDomain
    imageDomains -->|"authorizes"| replicateDomain
    
    bytescaleDomain -->|"source for"| nextImage
    replicateDomain -->|"source for"| nextImage
    
    nextImage -->|"used in"| compareComponent
    compareComponent -->|"rendered in"| dreamPage
```

Sources: [next.config.js:4-6]()

## Benefits of Next.js Configuration in RoomGPT

The Next.js configuration provides several technical benefits for RoomGPT:

| Configuration | Benefit |
|---------------|---------|
| `reactStrictMode: true` | Identifies potential React issues early in development |
| `images.domains` | Enables secure loading of external images |
| `images.domains` | Provides automatic responsive image optimization |
| `images.domains` | Prevents layout shift with proper image dimensions |
| TypeScript Next.js plugin | Enhances type checking for Next.js-specific features |

Sources: [next.config.js:3-6](), [tsconfig.json:21-24]()

While RoomGPT's Next.js configuration is minimal, it plays a crucial role in enabling the application's core image transformation functionality by creating a secure bridge between the frontend components and the external image processing services.

---

# Page: Development Guide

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

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [next.config.js](next.config.js)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



This document provides a detailed overview of the RoomGPT repository's directory and file organization. It explains the key files, their roles, and how they relate to each other to help developers navigate the codebase efficiently. For information about setting up and running the application locally, see [Setup and Installation](#1.3).

## Overview of Directory Structure

RoomGPT follows a Next.js application structure with a focus on maintaining a clean separation between frontend components and API routes. The project organization reflects the system architecture described in [System Architecture](#1.1).

```mermaid
graph TD
    Root["RoomGPT Repository"]
    App["app/ - Application code"]
    Public["public/ - Static assets"]
    Config["Configuration Files"]
    
    Root --> App
    Root --> Public
    Root --> Config
    
    App --> Pages["Pages"]
    App --> Components["UI Components"]
    App --> API["API Routes"]
    
    Pages --> Dream["dream/ - Room transformation page"]
    
    Components --> Header["Header.tsx"]
    Components --> Footer["Footer.tsx"]
    Components --> CompareSlider["CompareSlider.tsx"]
    Components --> Dropdown["DropDown.tsx"]
    Components --> Toggle["Toggle.tsx"]
    
    API --> Generate["generate/ - AI transformation endpoint"]
    
    Config --> NextConfig["next.config.js"]
    Config --> PackageJson["package.json"]
    Config --> TSConfig["tsconfig.json"]
    Config --> Env[".env"]
    Config --> TailwindConfig["tailwind.config.js"]
```

Sources: [package.json](), [next.config.js](), [tsconfig.json]()

## Configuration Files

The root directory contains several configuration files that define the project setup, dependencies, and build process.

### package.json

This file defines the project dependencies and scripts:

```mermaid
graph TD
    PackageJSON["package.json"]
    
    PackageJSON --> Scripts["Scripts"]
    PackageJSON --> Dependencies["Dependencies"]
    PackageJSON --> DevDependencies["DevDependencies"]
    
    Scripts --> Dev["dev - Next.js development server"]
    Scripts --> Build["build - Production build"]
    Scripts --> Start["start - Start production server"]
    
    Dependencies --> NextJS["next - Framework"]
    Dependencies --> React["react - UI library"]
    Dependencies --> Bytescale["@bytescale/upload-widget-react - File uploads"]
    Dependencies --> HeadlessUI["@headlessui/react - Accessible UI components"]
    Dependencies --> Upstash["@upstash/redis, @upstash/ratelimit - Rate limiting"]
    Dependencies --> Framer["framer-motion - Animations"]
    Dependencies --> CompareSlider["react-compare-slider - Before/after comparison"]
    
    DevDependencies --> TypeScript["typescript - Type checking"]
    DevDependencies --> Tailwind["tailwindcss - CSS framework"]
```

Sources: [package.json:3-35]()

### next.config.js

Configures Next.js-specific settings:

```javascript
module.exports = {
  reactStrictMode: true,
  images: {
    domains: ["upcdn.io", "replicate.delivery"],
  },
};
```

The configuration enables React Strict Mode for better development experience and configures image optimization to allow images from Bytescale (`upcdn.io`) and Replicate (`replicate.delivery`).

Sources: [next.config.js:1-7]()

### tsconfig.json

Defines TypeScript settings for the project, including compiler options, module resolution, and file inclusion/exclusion patterns.

Sources: [tsconfig.json:1-36]()

## Application Structure

The `app` directory contains the main application code organized according to Next.js App Router conventions.

### Pages and Routes

```mermaid
graph LR
    App["app/"]
    Layout["layout.tsx - Root layout"]
    Page["page.tsx - Landing page"]
    Dream["dream/ - Room transformation"]
    DreamPage["dream/page.tsx - Main UI"]
    API["api/"]
    Generate["api/generate/"]
    GenerateRoute["api/generate/route.ts - API endpoint"]
    
    App --> Layout
    App --> Page
    App --> Dream
    App --> API
    
    Dream --> DreamPage
    API --> Generate
    Generate --> GenerateRoute
```

- **layout.tsx**: Root layout component including global elements like Header and Footer
- **page.tsx**: Landing page with introduction and features
- **dream/page.tsx**: Main room transformation interface
- **api/generate/route.ts**: API endpoint for room transformation

Sources: [next.config.js:1-7](), [package.json:8-25]()

### Component Organization

```mermaid
graph TD
    Components["components/"]
    Header["Header.tsx - Navigation"]
    Footer["Footer.tsx - Site footer"]
    UI["UI Components"]
    
    Components --> Header
    Components --> Footer
    Components --> UI
    
    UI --> CompareSlider["CompareSlider.tsx - Before/after comparison"]
    UI --> DropDown["DropDown.tsx - Room type and theme selection"]
    UI --> Toggle["Toggle.tsx - UI state toggles"]
```

The components directory contains reusable UI elements that are used throughout the application:

- **Header.tsx**: Navigation bar and branding elements
- **Footer.tsx**: Site footer with links
- **CompareSlider.tsx**: Interactive slider for comparing original and transformed images
- **DropDown.tsx**: Dropdown selector for room types and design themes
- **Toggle.tsx**: Toggle switch component for UI options

Sources: [package.json:8-25]()

## Data Flow Through Project Structure

The following diagram illustrates how data flows through different parts of the project structure:

```mermaid
flowchart TD
    User["User"]
    DreamPage["dream/page.tsx"]
    UIComponents["UI Components"]
    GenerateAPI["api/generate/route.ts"]
    BytescaleSDK["Bytescale Upload Widget"]
    ReplicateAPI["Replicate API Client"]
    UpstashRedis["Upstash Redis Client"]
    
    User -->|"1. Access"| DreamPage
    DreamPage -->|"2. Render"| UIComponents
    User -->|"3. Upload image"| BytescaleSDK
    BytescaleSDK -->|"4. Return image URL"| DreamPage
    User -->|"5. Select room type/theme"| UIComponents
    UIComponents -->|"6. Update state"| DreamPage
    DreamPage -->|"7. POST with image, room type, theme"| GenerateAPI
    GenerateAPI -->|"8. Check rate limit"| UpstashRedis
    GenerateAPI -->|"9. Transform image"| ReplicateAPI
    ReplicateAPI -->|"10. Return generated image URL"| GenerateAPI
    GenerateAPI -->|"11. Return result"| DreamPage
    DreamPage -->|"12. Update UI"| UIComponents
    UIComponents -->|"13. Show comparison"| User
```

Sources: [package.json:8-25](), [next.config.js:1-7]()

## Integration Points

The codebase includes several integration points with external services:

```mermaid
graph TD
    RoomGPT["RoomGPT Application"]
    
    RoomGPT --> Replicate["Replicate Integration"]
    RoomGPT --> Bytescale["Bytescale Integration"]
    RoomGPT --> Upstash["Upstash Redis Integration"]
    
    Replicate -->|"AI Model Inference"| ReplicateAPI["api/generate/route.ts"]
    Bytescale -->|"Image Upload"| DreamPage["dream/page.tsx"]
    Upstash -->|"Rate Limiting"| RateLimiter["api/generate/route.ts"]
    
    ReplicateAPI -->|"REPLICATE_API_KEY"| EnvConfig[".env configuration"]
    DreamPage -->|"NEXT_PUBLIC_UPLOAD_API_KEY"| EnvConfig
    RateLimiter -->|"UPSTASH_REDIS_REST_URL\nUPSTASH_REDIS_REST_TOKEN"| EnvConfig
```

Sources: [package.json:8-25](), [next.config.js:4-6]()

## File Types and Their Roles

| File Extension | Role | Examples |
|----------------|------|----------|
| `.tsx` | React components with TypeScript | Header.tsx, CompareSlider.tsx |
| `.ts` | TypeScript files (non-component) | route.ts |
| `.js` | JavaScript configuration | next.config.js |
| `.json` | Configuration files | package.json, tsconfig.json |
| `.css` | Styling (alongside Tailwind) | global.css |
| `.env` | Environment variables | API keys and service credentials |

Sources: [package.json:1-36](), [next.config.js:1-7](), [tsconfig.json:1-36]()

## Development Workflow

The project structure supports the following development workflow:

1. Edit frontend components in the `app` directory
2. Modify API routes in the `api` directory 
3. Run the development server with `npm run dev`
4. Build for production with `npm run build`
5. Start the production server with `npm run start`

Sources: [package.json:3-7]()

## Summary

RoomGPT follows a clean, modular structure that separates concerns between:

- Frontend components (pages, reusable UI elements)
- Backend API routes (generate endpoint)
- Configuration (environment variables, project settings)
- External service integrations (Replicate, Bytescale, Upstash)

This organization makes it easy to understand the application flow and maintain the codebase as it grows.

Sources: [package.json:1-36](), [next.config.js:1-7](), [tsconfig.json:1-36]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.example.env](.example.env)
- [README.md](README.md)
- [package.json](package.json)
- [utils/redis.ts](utils/redis.ts)

</details>



This page outlines the process for contributing to the RoomGPT project. It covers setting up your development environment, contribution workflow, code conventions, and submission guidelines. For information about the project structure, refer to [Project Structure](#6.1).

## Getting Started with Development

Before making contributions to RoomGPT, you'll need to set up your local development environment.

### Setting Up the Development Environment

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Install Dependencies"]
    C --> D["Configure Environment"]
    D --> E["Run Development Server"]
    
    subgraph "Environment Setup"
        D
    end
    
    subgraph "Repository Setup"
        A
        B
    end
    
    subgraph "Project Initialization"
        C
        E
    end
```

1. **Fork the repository** - Create your own fork of the [RoomGPT repository](https://github.com/Nutlope/roomGPT)
2. **Clone your fork locally** - `git clone https://github.com/YOUR-USERNAME/roomGPT.git`
3. **Install dependencies** - Run `npm install` in the project root
4. **Configure environment variables** - Create a `.env` file based on `.example.env`
   - Obtain a Replicate API key
   - Optional: Set up Upstash Redis for rate limiting
5. **Start the development server** - Run `npm run dev`

Sources: [README.md:13-45](), [.example.env:1-7]()

## Contribution Workflow

Follow this workflow to contribute changes to RoomGPT:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Create Feature Branch"]
    B --> C["Implement Changes"]
    C --> D["Run Local Tests"]
    D --> E["Commit Changes"]
    E --> F["Push to Your Fork"]
    F --> G["Create Pull Request"]
    G --> H["Address Review Feedback"]
    H --> I["Merge Approved PR"]
    
    subgraph "Development Work"
        B
        C
        D
        E
    end
    
    subgraph "Submission Process"
        F
        G
        H
        I
    end
```

1. **Create a feature branch** - Branch off from `main` with a descriptive name
   - `git checkout -b feature/your-feature-name`
   - For bug fixes: `git checkout -b fix/issue-description`
2. **Make your changes** - Implement the feature or fix
3. **Test your changes** - Ensure everything works locally
4. **Commit your changes** - Use clear, descriptive commit messages
5. **Push to your fork** - `git push origin feature/your-feature-name`
6. **Create a pull request** - Submit a PR to the main repository
7. **Address review feedback** - Make requested changes if needed

Sources: [README.md:1-7]()

## Code Standards and Conventions

RoomGPT follows modern React and Next.js conventions. When contributing, please adhere to these practices:

### Project Structure

The project follows a standard Next.js application structure with key directories:

```mermaid
graph TD
    A["Root Directory"] --> B["app/"]
    A --> C["components/"]
    A --> D["public/"]
    A --> E["utils/"]
    A --> F["styles/"]
    
    B --> B1["API Routes"]
    B --> B2["Page Components"]
    
    C --> C1["UI Components"]
    C --> C2["Layout Components"]
    
    E --> E1["Helper Functions"]
    E --> E2["External Service Integrations"]
```

### Technology Integration Map

When working with the codebase, you'll interact with these key technologies:

```mermaid
flowchart TD
    A["RoomGPT Codebase"] --> B["Frontend"]
    A --> C["Backend"]
    A --> D["External Services"]
    
    B --> B1["Next.js Components"]
    B --> B2["React Hooks"]
    B --> B3["Tailwind Styling"]
    
    C --> C1["API Routes"]
    C --> C2["Redis Integration"]
    
    D --> D1["Replicate API"]
    D --> D2["Bytescale Upload"]
    D --> D3["Upstash Redis"]
    
    C1 --"Uses"--> D1
    C1 --"Uses"--> D3
    B1 --"Uses"--> D2
    C2 --"Uses"--> utils/redis.ts
```

Sources: [package.json:8-25](), [utils/redis.ts:1-11]()

### Coding Standards

1. **TypeScript**: Use proper typing for all variables and functions
2. **Component Structure**: Follow functional component patterns with hooks
3. **Styling**: Use Tailwind CSS classes for styling
4. **API Routes**: Follow the Next.js API route standards
5. **Error Handling**: Implement proper error handling in all asynchronous operations

## Pull Request Guidelines

When submitting a pull request:

1. **Provide a clear description** of the changes and their purpose
2. **Reference any related issues** using GitHub issue references (#issue-number)
3. **Include screenshots** if your PR includes visual changes
4. **Keep PRs focused** on a single feature or fix
5. **Update documentation** if your changes affect user-facing features

### PR Review Process

| Stage | Description | Expected Timeframe |
|-------|-------------|-------------------|
| Initial Review | Maintainers will review your code | 1-7 days |
| Requested Changes | Make requested changes if needed | Varies |
| Approval | PR is approved by maintainers | After passing review |
| Merge | Changes are merged into main branch | After approval |

## Environment Variables and Configuration

When contributing, you'll need to configure your environment variables properly:

```
REPLICATE_API_KEY=            # Required for AI model integration
NEXT_PUBLIC_UPLOAD_API_KEY=   # Required for Bytescale upload
UPSTASH_REDIS_REST_URL=       # Optional, for rate limiting
UPSTASH_REDIS_REST_TOKEN=     # Optional, for rate limiting
```

Sources: [.example.env:1-7]()

## Adding New Features

When adding new features to RoomGPT:

1. **Discuss first** - Open an issue to discuss new features before implementation
2. **Consider architecture** - Ensure new features align with the existing architecture
3. **Maintain performance** - Optimize for performance, especially in user-facing components
4. **Document thoroughly** - Update documentation to reflect new features

### Feature Development Workflow

```mermaid
sequenceDiagram
    participant Contributor
    participant Issue as GitHub Issue
    participant PR as Pull Request
    participant Repository
    
    Contributor->>Issue: 1. Create feature proposal
    Note over Issue: Discuss implementation
    Issue->>Contributor: 2. Receive feedback
    Contributor->>Contributor: 3. Implement feature
    Contributor->>PR: 4. Submit pull request
    PR->>Contributor: 5. Receive review feedback
    Contributor->>PR: 6. Make requested changes
    PR->>Repository: 7. Merge approved PR
```

## Bug Reporting and Fixing

If you find a bug:

1. **Check existing issues** to see if it's already reported
2. **Create a new issue** with detailed reproduction steps
3. **Include environment details** (browser, OS, etc.)
4. **Provide screenshots** if applicable

When fixing bugs:

1. **Reference the issue** in your commit and PR
2. **Include tests** that verify the fix
3. **Document the root cause** in your PR description

## Documentation Standards

Documentation is crucial for the project. When contributing:

1. **Update README.md** if your changes affect setup or usage
2. **Add inline comments** for complex logic
3. **Update wiki pages** for significant architecture changes
4. **Use JSDoc format** for documenting functions and components

## Legal and Licensing

The RoomGPT repository is MIT licensed. By contributing to the project, you agree to license your contributions under the same license.

Sources: [README.md:53-55]()

## Getting Help

If you need assistance with your contribution:

1. **Check existing documentation** - Review the wiki pages and README
2. **Open a discussion** - Use GitHub discussions for questions
3. **Ask in an issue** - Tag maintainers in your issue for guidance

## Development Tips

1. **Understand the architecture** - Review the [System Architecture](#1.1) before making changes
2. **Review the technology stack** - See [Technology Stack](#1.2) for details on technologies used
3. **Use the development server** - Run `npm run dev` to test changes in real-time
4. **Test thoroughly** - Test your changes with different room types and themes

By following these guidelines, you'll help maintain the quality and consistency of the RoomGPT codebase while making the contribution process smoother for everyone involved.