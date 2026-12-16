<!-- source: DeepWiki mcp.deepwiki.com · repo idurar/idurar-erp-crm · page 6 Development Guide · fetched 2026-11-17 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.DS_Store](.DS_Store)
- [INSTALLATION-INSTRUCTIONS.md](INSTALLATION-INSTRUCTIONS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [backend/.env](backend/.env)
- [backend/package-lock.json](backend/package-lock.json)
- [backend/package.json](backend/package.json)
- [backend/src/public/uploads/setting/company-logo.png](backend/src/public/uploads/setting/company-logo.png)
- [backend/src/utils/currency.js](backend/src/utils/currency.js)
- [doc/README.fr.md](doc/README.fr.md)
- [doc/README.sp.md](doc/README.sp.md)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/apps/IdurarOs.jsx](frontend/src/apps/IdurarOs.jsx)
- [frontend/src/favicon.ico](frontend/src/favicon.ico)
- [frontend/src/logo-icon.svg](frontend/src/logo-icon.svg)
- [image.png](image.png)

</details>



This guide provides developers with comprehensive instructions for extending, customizing, and deploying the IDURAR ERP/CRM system. It serves as a reference for understanding the codebase architecture and implementing new features.

For information about specific features of the ERP/CRM modules, see [ERP Core Modules](#4). For details on the frontend UI components, see [UI Components](#5).

## Development Environment Setup

Before you begin development on IDURAR, you'll need to set up your local environment properly.

### Prerequisites

- Node.js version 20.9.0 (as specified in package.json)
- npm version 10.2.4
- MongoDB
- Git

### Installation Steps

Follow these steps to set up your development environment:

1. Clone the repository
```bash
git clone https://github.com/idurar/idurar-erp-crm.git
cd idurar-erp-crm
```

2. Create your MongoDB database (local or cloud-based)

3. Configure backend environment variables by editing the `.env` file in the backend directory:
```
DATABASE="your-mongodb-uri"
JWT_SECRET="your_private_jwt_secret_key"
NODE_ENV="development"
```

4. Install backend dependencies and run setup script:
```bash
cd backend
npm install
npm run setup
```

5. Install frontend dependencies:
```bash
cd frontend
npm install
```

6. Start development servers:
   - Backend: `npm run dev` (from backend directory)
   - Frontend: `npm run dev` (from frontend directory)

### Project Structure

```
idurar-erp-crm/
├── backend/
│   ├── src/
│   │   ├── controllers/     # API controllers
│   │   ├── models/          # Mongoose models
│   │   ├── routes/          # API routes
│   │   ├── middleware/      # Middleware functions
│   │   ├── setup/           # Setup scripts
│   │   ├── utils/           # Utility functions
│   │   ├── public/          # Static files
│   │   ├── app.js           # Express application
│   │   └── server.js        # Server entry point
│   └── package.json        
└── frontend/
    ├── src/
    │   ├── apps/            # Application entry points
    │   ├── components/      # Reusable components
    │   ├── context/         # React contexts
    │   ├── forms/           # Form components
    │   ├── layout/          # Layout components
    │   ├── locale/          # Internationalization
    │   ├── modules/         # Feature modules
    │   ├── redux/           # State management
    │   ├── request/         # API client
    │   ├── router/          # Routing configuration
    │   └── main.jsx         # Entry point
    └── package.json
```

Sources: [frontend/package.json](), [backend/package.json](), [INSTALLATION-INSTRUCTIONS.md]()

## System Architecture

### High-Level Architecture Overview

The diagram below illustrates the high-level architecture of the IDURAR ERP/CRM system:

```mermaid
graph TD
    Client["Client Browser"] --> Frontend["React Frontend"]
    Frontend --> APIClient["API Client Layer"]
    APIClient --> Backend["Express Backend"]
    Backend --> Database["MongoDB Database"]
    
    subgraph "Frontend Components"
        Frontend --> ReactComponents["React Components"]
        Frontend --> ReduxStore["Redux Store"]
        Frontend --> AntDesign["Ant Design Components"]
        Frontend --> I18n["Internationalization"]
    end
    
    subgraph "Backend Components"
        Backend --> Controllers["API Controllers"]
        Backend --> Models["Mongoose Models"]
        Backend --> Middleware["Express Middleware"]
        Backend --> PDFGenerator["PDF Generation"]
    end
```

Sources: [frontend/package.json](), [backend/package.json](), [frontend/src/apps/IdurarOs.jsx]()

### Frontend Architecture

The following diagram shows the frontend architecture, highlighting the main components and their relationships:

```mermaid
graph TD
    EntryPoint["main.jsx"] --> RootApp["RootApp.jsx"]
    RootApp --> IdurarOs["IdurarOs.jsx"]
    IdurarOs --> AuthRouter["AuthRouter"] 
    IdurarOs --> ErpApp["ErpApp"]
    
    subgraph "Routing System"
        AppRouter["AppRouter"] --> PrivateRoute["PrivateRoute"]
        PrivateRoute --> ERPModules["ERP Modules"]
        AuthRouter --> PublicRoute["PublicRoute"] 
        PublicRoute --> AuthForms["Authentication Forms"]
    end
    
    subgraph "State Management"
        ReduxStore["Redux Store"] 
        Actions["Actions"] --> ReduxStore
        ReduxStore --> Reducers["Reducers"]
        Components["UI Components"] --> Actions
        ReduxStore --> Components
    end
    
    subgraph "API Communication"
        APIClient["request.js"] --> ErrorHandler["errorHandler.js"]
        Actions --> APIClient
    end
    
    subgraph "Modules"
        ERPModules --> InvoiceModule["Invoice Module"]
        ERPModules --> QuoteModule["Quote Module"]
        ERPModules --> PaymentModule["Payment Module"]
        ERPModules --> ClientModule["Client Module"]
        ERPModules --> SettingsModule["Settings Module"]
    end
```

Sources: [frontend/src/apps/IdurarOs.jsx](), [frontend/package.json]()

### Backend Architecture

This diagram illustrates the backend architecture, focusing on the API routes, controllers, and models:

```mermaid
graph TD
    EntryPoint["server.js"] --> App["app.js"]
    App --> Routes["Express Routes"]
    Routes --> Controllers["API Controllers"]
    Controllers --> Models["Mongoose Models"]
    Models --> MongoDB["MongoDB"]
    
    subgraph "Routes"
        Routes --> CoreRoutes["Core Routes"]
        Routes --> ERPRoutes["ERP Routes"]
        Routes --> AuthRoutes["Auth Routes"]
        Routes --> DownloadRoutes["Download Routes"]
    end
    
    subgraph "Controllers"
        Controllers --> AuthController["Auth Controller"]
        Controllers --> InvoiceController["Invoice Controller"]
        Controllers --> QuoteController["Quote Controller"]
        Controllers --> PaymentController["Payment Controller"]
        Controllers --> ClientController["Client Controller"]
        Controllers --> AdminController["Admin Controller"]
    end
    
    subgraph "Models"
        Models --> AdminModel["Admin Model"]
        Models --> InvoiceModel["Invoice Model"]
        Models --> QuoteModel["Quote Model"]
        Models --> PaymentModel["Payment Model"]
        Models --> ClientModel["Client Model"]
        Models --> SettingModel["Setting Model"]
    end
    
    App --> Middleware["Middleware"]
    Middleware --> AuthMiddleware["Auth Middleware"]
    Middleware --> UploadMiddleware["Upload Middleware"]
    Middleware --> ErrorHandler["Error Handler"]
```

Sources: [backend/package.json](), [backend/.env]()

## Extending the System

### Adding New Features

This section explains how to extend the IDURAR system by adding new modules, API endpoints, and UI components.

#### Adding a New ERP Module

To add a new module (e.g., "Suppliers"), follow these steps:

1. **Backend Implementation**:
   - Create a new model in `backend/src/models/`
   - Create a new controller in `backend/src/controllers/`
   - Add new routes in `backend/src/routes/`

2. **Frontend Implementation**:
   - Create a new module directory in `frontend/src/modules/`
   - Implement list, create, update, and view components
   - Create Redux actions, reducers, and selectors
   - Update navigation menu

Here's a detailed implementation flow diagram:

```mermaid
graph TD
    Start["New Module Implementation"] --> BackendModel["1. Create Backend Model"]
    BackendModel --> BackendController["2. Create Backend Controller"]
    BackendController --> BackendRoutes["3. Define API Routes"]
    BackendRoutes --> FrontendRedux["4. Create Redux Files"]
    FrontendRedux --> FrontendComponents["5. Create UI Components"]
    FrontendComponents --> Navigation["6. Update Navigation"]
    Navigation --> End["Complete Module"]
    
    subgraph "Backend Steps"
        BackendModel
        BackendController
        BackendRoutes
    end
    
    subgraph "Frontend Steps"
        FrontendRedux
        FrontendComponents
        Navigation
    end
```

##### Backend Model Example

For a new supplier module, create a model with fields like:

```javascript
// Path: backend/src/models/SupplierModel.js
const mongoose = require('mongoose');

const supplierSchema = new mongoose.Schema({
  company: { type: String, required: true },
  contact: { type: String, required: true },
  email: { type: String, required: true },
  phone: { type: String },
  address: { type: String },
  // Other fields...
  created: { type: Date, default: Date.now },
  updated: { type: Date, default: Date.now },
});

module.exports = mongoose.model('Supplier', supplierSchema);
```

##### Backend Controller Example

Create a controller with CRUD operations:

```javascript
// Path: backend/src/controllers/supplierController.js
const Supplier = require('../models/SupplierModel');

// Create controller methods
exports.create = async (req, res) => {
  // Implementation...
};

exports.read = async (req, res) => {
  // Implementation...
};

// Other methods...
```

##### API Routes Example

Add routes to expose the API:

```javascript
// Path: backend/src/routes/api/supplierRoutes.js
const express = require('express');
const router = express.Router();
const supplierController = require('../../controllers/supplierController');

router.post('/', supplierController.create);
router.get('/:id', supplierController.read);
// Other routes...

module.exports = router;
```

##### Frontend Redux Implementation

Create actions, reducers, and selectors for state management.

#### Adding API Endpoints

To add new API endpoints to existing modules:

1. Add a new method to the relevant controller
2. Define a new route in the corresponding router file
3. Implement input validation using Joi
4. Add appropriate error handling
5. Update or add new Redux actions in the frontend

#### Adding UI Components

When adding new UI components:

1. Create the component in `frontend/src/components/` or the appropriate module directory
2. Use Ant Design (AntD) components for UI consistency
3. Add internationalization support using the i18n system
4. Connect the component to Redux state if needed
5. Implement proper validation and error handling

### Customization

#### Customizing Forms

To customize existing forms:

1. Locate the form component in the frontend code
2. Modify the form fields as needed
3. Update validation rules
4. If adding new fields, ensure the backend model and controller are updated accordingly

#### Customizing the UI

To customize the look and feel:

1. Modify the layout components in `frontend/src/layout/`
2. Customize Ant Design themes
3. Change CSS/styling

#### Adding Custom Logic

For custom business logic:

1. Implement the logic in the appropriate controller
2. Create utility functions in `backend/src/utils/` if needed
3. Update frontend components and Redux actions to support the new logic

## Deployment

### Production Build

To build the application for production:

1. **Frontend**:
```bash
cd frontend
npm run build
```
This creates optimized production files in the `dist` directory.

2. **Backend**:
```bash
cd backend
npm run production
```
This runs the server in production mode.

### Environment Configuration

For production deployment, ensure these environment variables are set:

```
DATABASE=<mongodb-connection-uri>
JWT_SECRET=<secure-jwt-secret>
NODE_ENV=production
PUBLIC_SERVER_FILE=<public-server-url>
```

You may add additional variables for email service, file storage, etc.

### Deployment Options

IDURAR can be deployed using various methods:

1. **Traditional Hosting**:
   - Deploy the built frontend to a static hosting service
   - Deploy the backend to a Node.js hosting service
   - Set up a MongoDB database

2. **Docker**:
   - Use the provided Docker configuration for containerized deployment
   - Configure environment variables through Docker

3. **Cloud Platforms**:
   - DigitalOcean (an official sponsor)
   - AWS, Google Cloud, or Azure
   - Heroku or similar PaaS providers

A typical production deployment architecture:

```mermaid
graph TD
    Client["User Browser"] --> CDN["CDN"]
    CDN --> StaticHosting["Static Hosting (Frontend)"]
    Client --> APIServer["API Server (Backend)"]
    APIServer --> Database["MongoDB Database"]
    APIServer --> FileStorage["File Storage"]
    APIServer --> EmailService["Email Service"]
    
    subgraph "Server Environment"
        APIServer
        Database
        FileStorage
        EmailService
    end
```

Sources: [README.md](), [backend/package.json](), [frontend/package.json](), [backend/.env]()

## Best Practices

### Code Organization

- Follow the established module pattern
- Keep components small and focused
- Use descriptive naming for functions and variables
- Document complex logic with comments

### Performance Considerations

- Use React.memo for components that render frequently
- Implement pagination for large data sets
- Use indexes in MongoDB for frequently queried fields
- Optimize API calls and state updates

### Security Best Practices

- Always validate input on both frontend and backend
- Never expose sensitive information in client-side code
- Use proper authentication middleware for protected routes
- Keep JWT secrets secure and use strong secrets in production
- Sanitize user inputs to prevent injection attacks

### Contribution Guidelines

When contributing to the project:

1. Follow the established code style
2. Write tests for new features
3. Document your changes
4. Submit pull requests with clear descriptions

Sources: [README.md](), [CONTRIBUTING.md]()

## Troubleshooting

### Common Issues

1. **OpenSSL Errors**: 
   If you encounter OpenSSL issues with Node.js v17+, set the environment variable:
   ```
   export NODE_OPTIONS=--openssl-legacy-provider
   ```

2. **MongoDB Connection Issues**:
   - Verify your MongoDB URI
   - Ensure your IP is whitelisted in MongoDB Atlas
   - Check for valid database credentials

3. **Build Errors**:
   - Clear node_modules and reinstall dependencies
   - Ensure you're using the specified Node.js and npm versions

Sources: [INSTALLATION-INSTRUCTIONS.md]()

---

