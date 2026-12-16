<!-- source: DeepWiki mcp.deepwiki.com · repo Nutlope/roomGPT · page 1 Overview · fetched 2026-11-19 -->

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

