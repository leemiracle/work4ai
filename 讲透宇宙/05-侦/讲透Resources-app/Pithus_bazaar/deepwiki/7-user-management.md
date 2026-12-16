<!-- source: DeepWiki mcp.deepwiki.com · repo Pithus/bazaar · page 7 User Management · fetched 2026-11-16 -->

# 7. User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/core/models.py](bazaar/core/models.py)

</details>



The user management subsystem in Bazaar handles user accounts, authentication, and authorization. It leverages Django's built-in user system, extended with a custom `User` model, and integrates `django-allauth` for robust registration, login, and social authentication, including GitHub OAuth. This page provides a high-level overview of these components, while detailed explanations are provided in child pages.

## Custom User Model

Bazaar utilizes a custom `User` model, extending Django's `AbstractUser`. This allows for greater flexibility and customization of user-related data and behavior compared to using the default `User` model. The custom model is defined in `bazaar/users/models.py` and is configured as `AUTH_USER_MODEL` in the Django settings [config/settings/base.py:127]().

For a detailed examination of the `User` model, its fields, and methods, refer to [User Model & Authentication](#7.1).

Sources:
- [bazaar/users/models.py]()
- [config/settings/base.py:127]()

## Authentication and Registration with `django-allauth`

`django-allauth` is integrated to manage user registration, login, password resets, and email verification. It provides a comprehensive solution for authentication, supporting various methods including username/password and social logins.

### GitHub OAuth

A key feature of the authentication system is the integration of GitHub OAuth, allowing users to register and log in using their GitHub accounts. This simplifies the registration process and leverages GitHub's authentication infrastructure. The `allauth` adapter [bazaar/users/adapters.py]() plays a role in customizing the `allauth` behavior.

### User Profile and Account Settings

Users can manage their account settings, including email verification and other profile-related information, through dedicated views and forms provided by `django-allauth`.

For an in-depth look at `django-allauth` configuration, the custom adapter, and GitHub OAuth setup, see [User Model & Authentication](#7.1).

Sources:
- [bazaar/users/adapters.py]()

## User Management in the Admin Interface

Django's built-in administrative interface provides tools for managing users. Administrators can create, update, and delete user accounts, assign permissions, and manage user groups. The custom `User` model is registered with the admin site, making it fully manageable through this interface.

## User API Endpoints

The user management subsystem also exposes API endpoints for programmatic interaction with user data. The `UserViewSet` in the Django REST Framework (DRF) provides a RESTful interface for managing user resources, including retrieving user details and handling authentication tokens.

For more information on the `UserViewSet` and related API endpoints, refer to [User Model & Authentication](#7.1).

## User Management Subsystem Overview

The following diagram illustrates the high-level components and interactions within the user management subsystem.

```mermaid
graph TD
    A[User] --> B(Django Admin Interface)
    A --> C(Web Browser)
    C --> D{Django Application}
    D -- "User Model (bazaar/users/models.py)" --> E[Database]
    D -- "django-allauth" --> F(Registration/Login Views)
    F -- "Social Account Provider" --> G(GitHub OAuth)
    D -- "DRF UserViewSet" --> H(REST API Endpoints)
    H -- "Token Authentication" --> I(API Clients)

    subgraph "Bazaar Core"
        D
        E
    end

    subgraph "Authentication Flow"
        F
        G
    end

    subgraph "User Interfaces"
        B
        C
        I
    end
```
Title: "User Management Subsystem Overview"
Sources:
- [bazaar/users/models.py]()
- [bazaar/users/api/views.py]()
- [config/settings/base.py:127]()

## Code Entity Relationship

The following diagram shows the key code entities involved in user management and their relationships.

```mermaid
classDiagram
    direction LR
    class User {
        +UUID id
        +CharField title
        +TextField content
        +ForeignKey owner
        +DateTimeField last_update
        +BooleanField is_private
        +check_yara_rule()
        +get_es_index_names()
        +get_es_index_name()
        +find_public_hunting_matches()
    }
    class AbstractUser {
        +username
        +email
        +password
        +is_active
        +is_staff
        +is_superuser
    }
    class AllauthAdapter {
        +pre_social_login()
        +post_social_login()
    }
    class UserViewSet {
        +list()
        +retrieve()
        +create()
        +update()
        +destroy()
    }
    class GitHubSocialAccountProvider {
        +authenticate()
        +get_profile_data()
    }

    AbstractUser <|-- User : extends
    User "1" -- "N" Yara : owns
    User "1" -- "1" AllauthAdapter : uses
    User "1" -- "1" UserViewSet : manages
    AllauthAdapter "1" -- "1" GitHubSocialAccountProvider : integrates
```
Title: "User Management Code Entity Relationship"
Sources:
- [bazaar/users/models.py]()
- [bazaar/users/adapters.py]()
- [bazaar/users/api/views.py]()
- [bazaar/core/models.py:20-27]()

## Testing

The user management subsystem is thoroughly tested to ensure its reliability and correctness. The test suite, located in `bazaar/users/tests/`, includes unit tests for models, views, forms, and API endpoints. It also utilizes `factory_boy` for creating test data.

For a comprehensive overview of the testing strategy and specific test files, refer to [User Tests](#7.2).

Sources:
- [bazaar/users/tests/]()

---

