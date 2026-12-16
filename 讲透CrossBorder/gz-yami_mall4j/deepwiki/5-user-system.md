<!-- source: DeepWiki mcp.deepwiki.com · repo gz-yami/mall4j · page 5 User System · fetched 2026-11-17 -->

# User System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/UserController.java)
- [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserRegisterController.java](yami-shop-api/src/main/java/com/yami/shop/api/controller/UserRegisterController.java)
- [yami-shop-bean/src/main/java/com/yami/shop/bean/param/UserRegisterParam.java](yami-shop-bean/src/main/java/com/yami/shop/bean/param/UserRegisterParam.java)
- [yami-shop-service/src/main/java/com/yami/shop/dao/ProductMapper.java](yami-shop-service/src/main/java/com/yami/shop/dao/ProductMapper.java)
- [yami-shop-service/src/main/java/com/yami/shop/dao/UserMapper.java](yami-shop-service/src/main/java/com/yami/shop/dao/UserMapper.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/UserService.java](yami-shop-service/src/main/java/com/yami/shop/service/UserService.java)
- [yami-shop-service/src/main/java/com/yami/shop/service/impl/UserServiceImpl.java](yami-shop-service/src/main/java/com/yami/shop/service/impl/UserServiceImpl.java)
- [yami-shop-service/src/main/resources/mapper/ProductMapper.xml](yami-shop-service/src/main/resources/mapper/ProductMapper.xml)
- [yami-shop-service/src/main/resources/mapper/UserMapper.xml](yami-shop-service/src/main/resources/mapper/UserMapper.xml)

</details>



The User System in Mall4j manages user accounts, authentication, registration, and profile management. This document describes the core components, data models, and processes related to user management in the Mall4j e-commerce platform.

For information about payment processing related to users, see [Payment System](#6).

## System Overview

The User System provides essential functionality for customer accounts in the e-commerce platform, including:

- User registration and account creation
- Authentication and security
- Profile management
- Password management

```mermaid
flowchart TD
    subgraph "User Management System"
        UserController["UserController<br>User profile operations"]
        UserRegisterController["UserRegisterController<br>Registration/Password operations"]
        UserService["UserService<br>User business logic"]
        UserMapper["UserMapper<br>Database operations"]
        User["User Data Model"]
        TokenStore["TokenStore<br>JWT token management"]
        PasswordManager["PasswordManager<br>Password encryption/decryption"]
    end

    Client["Client Applications"] -->|"Registration requests"| UserRegisterController
    Client -->|"Profile requests"| UserController
    
    UserController -->|"getUserByUserId()"| UserService
    UserRegisterController -->|"save()/updateById()"| UserService
    
    UserService -->|"Data access"| UserMapper
    UserMapper -->|"CRUD operations"| Database[(MySQL Database)]
    
    UserRegisterController -->|"encode()/matches()"| PasswordManager
    UserRegisterController -->|"storeAndGetVo()"| TokenStore
    
    User -.->|"Mapped to"| UserMapper
```

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserController.java](). [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserRegisterController.java](). [yami-shop-service/src/main/java/com/yami/shop/service/UserService.java](). [yami-shop-service/src/main/java/com/yami/shop/service/impl/UserServiceImpl.java](). [yami-shop-service/src/main/java/com/yami/shop/dao/UserMapper.java]().

## User Data Model

The User entity contains personal information, authentication details, and account status:

| Field | Type | Description |
|-------|------|-------------|
| userId | VARCHAR | Primary key, UUID format |
| nickName | VARCHAR | User's display name |
| realName | VARCHAR | User's real name |
| userMail | VARCHAR | Email address |
| loginPassword | VARCHAR | Encrypted password |
| payPassword | VARCHAR | Separate password for payments |
| userMobile | VARCHAR | Mobile phone number |
| modifyTime | TIMESTAMP | Last modification time |
| userRegtime | TIMESTAMP | Registration time |
| userRegip | VARCHAR | IP address at registration |
| userLasttime | TIMESTAMP | Last login time |
| userLastip | VARCHAR | Last login IP address |
| userMemo | VARCHAR | Notes about the user |
| sex | CHAR | Gender information |
| birthDate | CHAR | Birth date |
| pic | VARCHAR | Profile picture URL |
| status | INTEGER | Account status (1 = active) |

Sources: [yami-shop-service/src/main/resources/mapper/UserMapper.xml:4-25]().

## Registration Process

The user registration process handles account creation and initial authentication:

```mermaid
sequenceDiagram
    participant Client
    participant UserRegController as UserRegisterController
    participant UserService
    participant PasswordManager
    participant TokenStore
    participant Database

    Client->>UserRegController: POST /user/register (UserRegisterParam)
    Note over UserRegController: Validate username is not taken
    UserRegController->>PasswordManager: decryptPassword(password)
    PasswordManager-->>UserRegController: Decrypted password
    UserRegController->>UserRegController: passwordEncoder.encode(password)
    Note over UserRegController: Create User object with UUID
    UserRegController->>UserService: save(user)
    UserService->>Database: Insert user record
    UserRegController->>TokenStore: storeAndGetVo(userInfoInTokenBO)
    TokenStore-->>UserRegController: TokenInfoVO
    UserRegController-->>Client: Return TokenInfoVO
```

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserRegisterController.java:45-75]().

### Registration Flow

1. The client submits registration details including username, password, email, etc.
2. The system checks if the username already exists in the database
3. If the username is available, the password is decrypted (if encrypted client-side) and then re-encrypted using the server's password encoder
4. A new User object is created with a randomly generated UUID as the userId
5. User status is set to active (status = 1)
6. The user record is saved to the database
7. A login token is generated using the TokenStore
8. The token is returned to the client for immediate authentication

### Registration Parameters

The `UserRegisterParam` class defines the data structure for user registration:

```
- passWord: User's password (encrypted client-side)
- userMail: User's email address
- nickName: Display name
- userName: Login username
- mobile: Phone number
- img: Profile picture
- checkRegisterSmsFlag: SMS verification flag
- tempUid: Temporary user ID
- userId: User ID (for binding existing accounts)
```

Sources: [yami-shop-bean/src/main/java/com/yami/shop/bean/param/UserRegisterParam.java:19-49]().

## Authentication System

The Mall4j platform uses JWT (JSON Web Token) for authentication. When users log in or register, they receive a token that is then used for subsequent API requests.

### Security Components

- **PasswordManager**: Handles password encryption/decryption
- **PasswordEncoder**: Encodes passwords for storage
- **TokenStore**: Manages JWT token generation and validation

### Password Management

User passwords undergo several security measures:

1. Client-side encryption for transmission
2. Server-side decryption using PasswordManager
3. Server-side hashing using PasswordEncoder before storage
4. No plain-text password storage

Password update follows a similar pattern:

```mermaid
flowchart TD
    A["Client"] -->|"PUT /user/updatePwd"| B["UserRegisterController"]
    B -->|"getOne()"| C["UserService"]
    C -->|"Query by username"| D["Database"]
    D -->|"User data"| C
    C -->|"User object"| B
    B -->|"decryptPassword()"| E["PasswordManager"]
    E -->|"Decrypted password"| B
    B -->|"encode(password)"| F["PasswordEncoder"]
    F -->|"Encoded password"| B
    
    subgraph "Password Validation"
        B -->|"Compare"| G{"New password != Old password?"}
        G -->|"No"| H["Throw exception"]
        G -->|"Yes"| I["Update password"]
    end
    
    I -->|"updateById()"| C
    C -->|"Update record"| D
```

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserRegisterController.java:78-100]().

## User Profile Management

Users can view and update their profile information through dedicated API endpoints.

### Profile Retrieval

```mermaid
sequenceDiagram
    participant Client
    participant UserController
    participant SecurityUtils
    participant UserService
    participant Database

    Client->>UserController: GET /p/user/userInfo
    UserController->>SecurityUtils: getUser().getUserId()
    SecurityUtils-->>UserController: userId from token
    UserController->>UserService: getById(userId)
    UserService->>Database: Select user by ID
    Database-->>UserService: User data
    UserService-->>UserController: User object
    UserController->>UserController: Convert to UserDto
    UserController-->>Client: Return UserDto
```

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserController.java:39-46]().

### Profile Update

The system allows users to update their profile information:

1. The client sends update request with new profile data
2. User ID is extracted from security context
3. User data is updated in the database

```
PUT /p/user/setUserInfo
```

This endpoint accepts `UserInfoParam` with the following fields:
- `avatarUrl`: Profile picture URL
- `nickName`: Display name

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserController.java:48-58]().

## User API Endpoints

| Endpoint | Method | Description | Authorization Required |
|----------|--------|-------------|------------------------|
| `/user/register` | POST | Register a new user | No |
| `/user/updatePwd` | PUT | Update password | Yes |
| `/p/user/userInfo` | GET | Get user profile information | Yes |
| `/p/user/setUserInfo` | PUT | Update user profile | Yes |

Note: Endpoints with `/p/` prefix require authentication.

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserController.java](). [yami-shop-api/src/main/java/com/yami/shop/api/controller/UserRegisterController.java]().

## Data Access Layer

The User System's data access is implemented using MyBatis Plus:

```mermaid
flowchart TD
    UserService["UserService<br>Business Logic Interface"]
    UserServiceImpl["UserServiceImpl<br>Service Implementation"]
    UserMapper["UserMapper<br>DAO Interface"]
    UserMapperXML["UserMapper.xml<br>SQL Mappings"]
    Database[(MySQL Database<br>tz_user table)]
    
    UserService -->|"Interface"| UserServiceImpl
    UserServiceImpl -->|"Autowired"| UserMapper
    UserMapper -->|"Configured by"| UserMapperXML
    UserMapperXML -->|"SQL operations"| Database
    
    subgraph "Cache Layer"
        RedisCache["Redis Cache"]
    end
    
    UserServiceImpl -.->|"@Cacheable"| RedisCache
    RedisCache -.->|"Cache hit"| UserServiceImpl
```

Sources: [yami-shop-service/src/main/java/com/yami/shop/service/impl/UserServiceImpl.java](). [yami-shop-service/src/main/java/com/yami/shop/dao/UserMapper.java](). [yami-shop-service/src/main/resources/mapper/UserMapper.xml]().

### Performance Optimizations

1. **Caching**: User data is cached in Redis using Spring's `@Cacheable` annotation
   ```java
   @Cacheable(cacheNames = "user", key = "#userId")
   public User getUserByUserId(String userId) {
       return userMapper.selectById(userId);
   }
   ```

2. **MyBatis Plus Extensions**: Leverages `ServiceImpl<UserMapper, User>` for common CRUD operations with minimal code

Sources: [yami-shop-service/src/main/java/com/yami/shop/service/impl/UserServiceImpl.java:37-41]().

## Integration with Other Systems

The User System integrates with other Mall4j components:

1. **Order System**: Uses user IDs to associate orders with customers
2. **Payment System**: User authentication is required for payment operations
3. **Collection System**: Users can add products to favorites
4. **Security System**: User authentication tokens control access to protected resources

For example, the Payment Controller extracts the user ID from the security context before processing a payment:

```java
YamiUser user = SecurityUtils.getUser();
String userId = user.getUserId();
PayInfoDto payInfo = payService.pay(userId, payParam);
```

Sources: [yami-shop-api/src/main/java/com/yami/shop/api/controller/PayController.java:44-46]().

## Security Considerations

1. **Password Storage**: Passwords are encrypted using Spring Security's PasswordEncoder
2. **Token-Based Authentication**: JWT tokens provide stateless authentication
3. **User Verification**: SMS verification is supported for account registration
4. **Password Policies**: System enforces password change validation

The validation process for SMS-based registration includes checking Redis for verification flags:

```java
public void validate(UserRegisterParam userRegisterParam, String checkRegisterSmsFlag) {
    if (StrUtil.isBlank(userRegisterParam.getCheckRegisterSmsFlag())) {
        throw new YamiShopBindException("验证码已过期，请重新发送验证码校验");
    } else {
        String checkRegisterSmsFlagMobile = RedisUtil.get(checkRegisterSmsFlag);
        if (!Objects.equals(checkRegisterSmsFlagMobile, userRegisterParam.getMobile())) {
            throw new YamiShopBindException("验证码已过期，请重新发送验证码校验");
        }
    }
}
```

Sources: [yami-shop-service/src/main/java/com/yami/shop/service/impl/UserServiceImpl.java:48-60]().

---

