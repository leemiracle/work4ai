<!-- source: DeepWiki mcp.deepwiki.com · repo GreaterWMS/GreaterWMS · page 5 Development Guide · fetched 2026-11-17 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_start.sh](backend_start.sh)
- [greaterwms/settings.py](greaterwms/settings.py)
- [greaterwms/urls.py](greaterwms/urls.py)
- [greaterwms/views.py](greaterwms/views.py)
- [requirements.txt](requirements.txt)
- [templates/package.json](templates/package.json)
- [utils/auth.py](utils/auth.py)
- [utils/throttle.py](utils/throttle.py)
- [web_start.sh](web_start.sh)

</details>



This guide provides comprehensive instructions for developers working with the GreaterWMS codebase. It covers setting up a development environment, building and testing procedures, and guidelines for extending the system. For deployment instructions, see [Deployment Guide](#6), and for details about specific functional modules, see [Core Functional Modules](#4).

## System Overview

Before diving into development, it's essential to understand the architecture of GreaterWMS.

```mermaid
graph TB
    subgraph "Development Environment"
        Dev["Developer Workstation"]
        Dev --> DevServer["Development Server"]
    end
    
    subgraph "Frontend Layer"
        WebUI["Vue.js/Quasar UI"]
        Templates["templates/ Directory"]
        WebUI --> Templates
    end
    
    subgraph "Backend Layer"
        Django["Django Application"]
        DRF["Django REST Framework"]
        Auth["utils/auth.py Authentication"]
        Throttle["utils/throttle.py Rate Limiting"]
        Django --> DRF
        Django --> Auth
        Django --> Throttle
    end
    
    subgraph "Data Layer"
        SQLite["SQLite Database (db.sqlite3)"]
        Media["Media Files"]
    end
    
    DevServer --> WebUI
    DevServer --> Django
    Django --> SQLite
    Django --> Media
```

Sources: [greaterwms/settings.py:102-111](), [utils/auth.py](), [utils/throttle.py]()

## Prerequisites

The following software is required for GreaterWMS development:

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.6+ | Backend development |
| Node.js | 10.18.1+ | Frontend development |
| npm | 6.13.4+ | Package management for frontend |
| yarn | 1.21.1+ | Package management for frontend |
| SQLite | Latest | Database (built into Python) |

Sources: [requirements.txt](), [templates/package.json:65-69]()

## Setting Up Development Environment

### 1. Clone the Repository

```bash
git clone https://github.com/GreaterWMS/GreaterWMS.git
cd GreaterWMS
```

### 2. Backend Setup

#### Install Python Dependencies

```bash
pip install -r requirements.txt
```

The main dependencies include:
- Django 4.1.2
- Django REST Framework 3.14.0
- Daphne 4.0.0 (ASGI server)
- Other supporting packages for data processing and API documentation

Sources: [requirements.txt]()

#### Initialize the Database

```bash
python manage.py makemigrations
python manage.py migrate
```

Sources: [backend_start.sh:2-3]()

### 3. Frontend Setup

The frontend is a Vue.js/Quasar application located in the `templates/` directory.

```bash
cd templates
yarn install --force
```

This will install all the JavaScript dependencies defined in `package.json`, including:
- Quasar Framework (v1.15.23)
- Vue.js
- Axios for API requests
- ECharts for data visualization
- Vue-i18n for internationalization

Sources: [templates/package.json:12-39](), [web_start.sh:3]()

## Development Workflow

```mermaid
flowchart TD
    subgraph "Backend Development"
        B1["Edit Django Models"]
        B2["Create/Modify API Views"]
        B3["Configure URLs"]
        B4["Run Backend Server"]
        
        B1 --> B2
        B2 --> B3
        B3 --> B4
    end
    
    subgraph "Frontend Development"
        F1["Edit Vue Components"]
        F2["Manage State/API Calls"]
        F3["Build Frontend"]
        F4["Run Development Server"]
        
        F1 --> F2
        F2 --> F3
        F3 --> F4
    end
    
    B4 --> F2
```

Sources: [web_start.sh](), [backend_start.sh]()

### Running the Backend

To start the Django development server:

```bash
python manage.py runserver
```

For development with supervisor (as used in production):

```bash
sh backend_start.sh
```

Sources: [backend_start.sh]()

### Running the Frontend

To build and run the frontend development server:

```bash
cd templates
sh ../web_start.sh
```

This script:
1. Installs dependencies with yarn
2. Builds the application with Quasar
3. Starts the development server

Sources: [web_start.sh]()

## System Structure

The GreaterWMS system is organized into multiple Django apps, each handling a specific business function.

```mermaid
graph TD
    subgraph "Core Components"
        Main["greaterwms/ - Main Django Project"]
        Utils["utils/ - Utility Modules"]
        Templates["templates/ - Frontend Code"]
    end
    
    subgraph "Business Modules"
        Goods["goods/ - Product Management"]
        Stock["stock/ - Inventory Management"]
        ASN["asn/ - Inbound Management"]
        DN["dn/ - Outbound Management"]
        Warehouse["warehouse/ - Warehouse Setup"]
        BinSet["binset/ - Storage Location"]
        Supplier["supplier/ - Supplier Management"]
        Customer["customer/ - Customer Management"]
    end
    
    subgraph "Support Modules"
        Auth["userlogin/ - Authentication"]
        Register["userregister/ - User Registration"]
        Profile["userprofile/ - User Profiles"]
        Upload["uploadfile/ - File Uploads"]
        Dashboard["dashboard/ - Reporting"]
    end
    
    Main --> Utils
    Main --> Business["Business Modules"]
    Main --> Support["Support Modules"]
    
    Business --> Goods
    Business --> Stock
    Business --> ASN
    Business --> DN
    Business --> Warehouse
    Business --> BinSet
    Business --> Supplier
    Business --> Customer
    
    Support --> Auth
    Support --> Register
    Support --> Profile
    Support --> Upload
    Support --> Dashboard
```

Sources: [greaterwms/urls.py:15-56](), [greaterwms/settings.py:23-64]()

## Understanding Core Configurations

### Django Settings

Key configurations in `settings.py`:

- Database configuration (SQLite by default)
- REST Framework settings
- Authentication
- File storage
- Rate limiting

Sources: [greaterwms/settings.py]()

### URL Patterns

All API endpoints are registered in the main `urls.py` file and each app's respective `urls.py` file:

```python
urlpatterns = [
    path('admin/', admin.site.urls),
    path('asn/', include('asn.urls')),
    path('dn/', include('dn.urls')),
    path('stock/', include('stock.urls')),
    # ... more endpoints
    path('api/', SpectacularAPIView.as_view(), name='schema'),
    path('api/debug/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/docs/', SpectacularRedocView.as_view(url_name='schema'), name='docs'),
]
```

Sources: [greaterwms/urls.py:15-63]()

### Authentication System

Authentication is handled using token-based authentication with the `utils/auth.py` module:

```python
class Authtication(object):
    def authenticate(self, request):
        if request.path in ['/api/docs/', '/api/debug/', '/api/']:
            return (False, None)
        else:
            token = request.META.get('HTTP_TOKEN')
            if token:
                if Users.objects.filter(openid__exact=str(token)).exists():
                    user = Users.objects.filter(openid__exact=str(token)).first()
                    return (True, user)
                else:
                    raise APIException({"detail": "User Does Not Exists"})
            else:
                raise APIException({"detail": "Please Add Token To Your Request Headers"})
```

Sources: [utils/auth.py:4-20]()

## API Development

### API Documentation

GreaterWMS uses Spectacular for API documentation. You can access the API docs at:

- `/api/` - API Schema
- `/api/docs/` - RedDoc UI
- `/api/debug/` - Swagger UI

Sources: [greaterwms/urls.py:58-62]()

### Adding New API Endpoints

To add a new API endpoint:

1. Create a new Django app or use an existing one
2. Define models in `models.py`
3. Create serializers in `serializers.py`
4. Implement views in `views.py`
5. Configure URLs in `urls.py`
6. Add the app to `INSTALLED_APPS` in `settings.py`
7. Include the app's URLs in the main `urls.py`

## Frontend Development

The frontend is built with Vue.js and Quasar Framework:

```mermaid
graph TB
    subgraph "Frontend Structure"
        Quasar["Quasar Framework"]
        Vue["Vue.js"]
        Components["Vue Components"]
        Routes["Vue Router"]
        State["State Management"]
        I18n["Internationalization"]
        
        Quasar --> Vue
        Vue --> Components
        Vue --> Routes
        Vue --> State
        Vue --> I18n
    end
    
    subgraph "Build Process"
        Yarn["yarn install"]
        Build["quasar build"]
        Dev["quasar d (development)"]
        
        Yarn --> Build
        Build --> Dev
    end
    
    Components --> API["API Calls to Backend"]
    API --> Backend["Django Backend"]
```

Sources: [templates/package.json](), [web_start.sh]()

### Frontend Dev Workflow

1. Navigate to the templates directory
2. Run `yarn install` to install dependencies
3. Make changes to Vue components
4. Run `quasar dev` or use `web_start.sh` to start the development server

Sources: [web_start.sh]()

## Testing

### Backend Testing

Use Django's built-in testing framework for unit and integration tests:

```bash
python manage.py test
```

### Frontend Testing

The Quasar project has a basic testing setup:

```bash
cd templates
yarn test
```

Sources: [templates/package.json:10]()

## Common Development Tasks

### Adding a New Business Module

1. Create a new Django app
   ```bash
   python manage.py startapp mymodule
   ```

2. Define models, serializers, views, and URLs

3. Add to `INSTALLED_APPS` in `settings.py`

4. Include URLs in the main `urls.py`

5. Create corresponding frontend components

### Extending Authentication

Authentication is based on token validation through the `utils/auth.py` module. To extend:

1. Modify `Authtication` class in `utils/auth.py`
2. Update `Users` model in `userprofile/models.py` if needed

Sources: [utils/auth.py:4-20]()

### Modifying Rate Limiting

Rate limiting is implemented in `utils/throttle.py`. To adjust:

1. Modify the `VisitThrottle` class
2. Update throttle settings in `settings.py`:
   ```python
   GET_THROTTLE = 500
   POST_THROTTLE = 500
   PUT_THROTTLE = 500
   PATCH_THROTTLE = 500
   DELETE_THROTTLE = 500
   ```

Sources: [utils/throttle.py](), [greaterwms/settings.py:350-354]()

## Troubleshooting

### Common Backend Issues

- Database migration errors: Run `python manage.py makemigrations` followed by `python manage.py migrate`
- Authentication issues: Check token handling in `utils/auth.py`
- Rate limiting: Adjust throttle settings in `settings.py`

### Common Frontend Issues

- Dependencies issues: Run `yarn install --force` in the templates directory
- Build errors: Check console output and fix component errors
- API connection issues: Verify API endpoints and authentication token

## Best Practices

1. Follow the existing project structure
2. Document API endpoints using docstrings
3. Use Django models for data integrity
4. Implement proper error handling
5. Write unit tests for new functionality
6. Follow Vue.js best practices for frontend components

Sources: [greaterwms/settings.py](), [utils/auth.py](), [utils/throttle.py]()

---

