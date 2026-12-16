<!-- source: DeepWiki mcp.deepwiki.com · repo GreaterWMS/GreaterWMS · page 6 Deployment Guide · fetched 2026-11-17 -->

# Deployment Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.en.md](README.en.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [README_CN.md](README_CN.md)
- [app/src-cordova/plugins/fetch.json](app/src-cordova/plugins/fetch.json)
- [app/src/layouts/MainLayout.vue](app/src/layouts/MainLayout.vue)
- [docker-compose.yml](docker-compose.yml)

</details>



This document provides comprehensive instructions for deploying the GreaterWMS system in various environments. It covers Docker-based deployment, traditional server deployment with Nginx and Supervisor, and mobile application deployment. For information about development environment setup, refer to [Setting Up Development Environment](#5.1).

## Prerequisites

Before deploying GreaterWMS, ensure you have the following requirements installed:

| Component | Required Version |
|-----------|------------------|
| Python    | 3.8.10           |
| Django    | 4.1.2            |
| Node.js   | 14.19.3          |
| Quasar CLI | 1.2.1           |
| Vue       | 2.6.0            |

Sources: [README.md:21-26]()

## Deployment Options Overview

```mermaid
graph TB
    subgraph "Deployment Methods"
        Docker["Docker Deployment"]
        Server["Server Deployment<br>with Nginx & Supervisor"]
        Mobile["Mobile App Deployment"]
    end
    
    subgraph "System Components"
        Backend["Django Backend<br>Daphne ASGI"]
        Frontend["Vue.js/Quasar<br>Frontend"]
        MobileApp["Cordova Mobile App"]
    end
    
    Docker --> Backend
    Docker --> Frontend
    Server --> Backend
    Server --> Frontend
    Mobile --> MobileApp
    
    MobileApp --> Backend
```

Sources: [README.md:96-103](), [README.md:192-204]()

## Docker Deployment

Docker provides the simplest way to deploy GreaterWMS with minimum configuration. The system uses two containers: one for the backend and one for the frontend.

### Setting Up with Docker Compose

1. Clone the repository:
   ```shell
   git clone https://github.com/GreaterWMS/GreaterWMS.git
   ```

2. Navigate to the project directory:
   ```shell
   cd GreaterWMS/
   ```

3. Launch the containers:
   ```shell
   docker-compose up -d
   ```

4. Update the BaseURL configuration:
   ```shell
   # Edit this file to point to your server
   # templates/public/statics/baseurl.txt
   ```

5. Restart the containers to apply changes:
   ```shell
   docker-compose restart
   ```

Sources: [README.md:96-103](), [docker-compose.yml:1-41]()

### Docker Deployment Architecture

```mermaid
graph TB
    subgraph "Docker Compose Environment"
        FrontContainer["Frontend Container<br>greaterwms_front<br>Port 8080"]
        BackContainer["Backend Container<br>greaterwms_backend<br>Port 8008"]
    end
    
    subgraph "Shared Volumes"
        TemplatesVolume["./templates:/GreaterWMS/templates"]
        RootVolume["./:/GreaterWMS/"]
    end
    
    subgraph "Network"
        BasicNet["basic network"]
    end
    
    Client["Client Browser/App"] --> FrontContainer
    FrontContainer --> BackContainer
    
    FrontContainer --- BasicNet
    BackContainer --- BasicNet
    
    TemplatesVolume --> FrontContainer
    RootVolume --> BackContainer
```

Sources: [docker-compose.yml:1-41](), [Dockerfile:1-42]()

### Docker Compose Configuration Details

The `docker-compose.yml` file defines two services:

1. **Frontend (greaterwms_front)**:
   - Uses the `greaterwms/greaterwms:front` image
   - Exposes port 8080
   - Mounts the templates directory for web content
   - Depends on the backend service

2. **Backend (greaterwms_backend)**:
   - Uses the `greaterwms/greaterwms:backend` image
   - Exposes port 8008
   - Mounts the entire project directory
   - Configured with Supervisor for process management

Sources: [docker-compose.yml:4-40]()

## Server Deployment

For production environments, a traditional server deployment provides more control and better performance.

### Backend Deployment with Supervisor

Supervisor ensures the Daphne ASGI server runs continuously and restarts automatically if it crashes.

1. Install Supervisor:
   ```shell
   apt-get install supervisor
   ```

2. Create a Supervisor configuration file for GreaterWMS:
   ```ini
   [program:greaterwms]
   command=daphne -b 0.0.0.0 -p 8008 greaterwms.asgi:application
   directory=/path/to/GreaterWMS
   autostart=true
   autorestart=true
   stderr_logfile=/var/log/greaterwms.err.log
   stdout_logfile=/var/log/greaterwms.out.log
   ```

3. Update Supervisor to apply the configuration:
   ```shell
   supervisorctl reread
   supervisorctl update
   ```

Sources: [README.md:195-197]()

### Frontend Deployment

1. Build the frontend for production:
   ```shell
   cd templates
   quasar build
   ```

2. This creates optimized production files in `templates/dist/spa/` directory.

Sources: [README.md:186-189]()

### Nginx Configuration

Nginx serves static frontend files and proxies API requests to the backend:

1. Install Nginx:
   ```shell
   apt-get install nginx
   ```

2. Create a Nginx configuration file for GreaterWMS:

   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       # Frontend static files
       location / {
           root /path/to/GreaterWMS/templates/dist/spa;
           try_files $uri $uri/ /index.html;
       }
       
       # Backend API proxy
       location /api/ {
           proxy_pass http://localhost:8008;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
       
       # WebSocket proxy
       location /ws/ {
           proxy_pass http://localhost:8008;
           proxy_http_version 1.1;
           proxy_set_header Upgrade $http_upgrade;
           proxy_set_header Connection "upgrade";
       }
   }
   ```

3. Enable and restart Nginx:
   ```shell
   ln -s /etc/nginx/sites-available/greaterwms /etc/nginx/sites-enabled/
   nginx -t
   systemctl restart nginx
   ```

Sources: [README.md:198-200]()

### SSL Configuration

For secure deployments, configure SSL in your Nginx configuration:

```nginx
server {
    listen 443 ssl;
    server_name your-domain.com;
    
    ssl_certificate /path/to/fullchain.pem;
    ssl_certificate_key /path/to/privkey.pem;
    
    # Frontend static files
    location / {
        root /path/to/GreaterWMS/templates/dist/spa;
        try_files $uri $uri/ /index.html;
    }
    
    # Backend API proxy
    location /api/ {
        proxy_pass http://localhost:8008;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
    
    # WebSocket proxy
    location /ws/ {
        proxy_pass http://localhost:8008;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}

# Redirect HTTP to HTTPS
server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$host$request_uri;
}
```

**Important**: When using SSL, update the BaseURL in `templates/public/statics/baseurl.txt` to use HTTPS protocol.

Sources: [README.md:201-204]()

### Server Deployment Architecture

```mermaid
graph TB
    subgraph "Server Components"
        Nginx["Nginx Web Server"]
        Supervisor["Supervisor"]
        DaphneServer["Daphne ASGI Server"]
        StaticFiles["Frontend Static Files<br>/templates/dist/spa"]
        MediaFiles["Media Files"]
    end
    
    subgraph "Request Types"
        HTTPRequest["HTTP/HTTPS Requests"]
        WSRequest["WebSocket Requests"]
        APIRequest["API Requests"]
    end
    
    Client["Client"] --> HTTPRequest
    Client --> WSRequest
    Client --> APIRequest
    
    HTTPRequest --> Nginx
    WSRequest --> Nginx
    APIRequest --> Nginx
    
    Nginx --> StaticFiles
    Nginx --> MediaFiles
    Nginx --> DaphneServer
    
    Supervisor --> DaphneServer
```

Sources: [README.md:194-200]()

## Mobile App Deployment

GreaterWMS includes a companion mobile app built with Cordova for both Android and iOS platforms.

### Building the Mobile App from Source

1. Install Cordova globally:
   ```shell
   npm install cordova -g
   ```

2. Navigate to the app directory and install dependencies:
   ```shell
   cd app
   yarn install
   ```

3. For development environment:
   ```shell
   # For Android
   quasar d -m cordova -T android
   
   # For iOS
   quasar d -m cordova -T ios
   ```

4. For production builds:
   ```shell
   # For Android
   quasar build -m android
   
   # For iOS
   quasar build -m ios
   ```

Sources: [README.md:148-157]()

### Using Pre-built Mobile Apps

If you prefer not to build the app yourself, you can use the pre-built versions:

- **iOS**: Available on the [App Store](https://apps.apple.com/gb/app/intelligent-warehousing-gwms/id6444078526)
- **Android**: Download [GWMS.apks](https://production.56yhz.com/media/GWMS.apks)

For Android, you'll need to install the Split APKs Installer (SAI) to install the .apks file.

Sources: [README.md:160-180]()

### Mobile App Architecture

The mobile app is built with Cordova and leverages several plugins for native functionality:

```mermaid
graph TB
    subgraph "Mobile App Architecture"
        Cordova["Cordova Container"]
        Quasar["Quasar Framework"]
        
        subgraph "Native Plugins"
            BarcodeScanner["phonegap-plugin-barcodescanner"]
            Device["cordova-plugin-device"]
            Insomnia["cordova-plugin-insomnia"]
            Battery["cordova-plugin-battery-status"]
            Vibration["cordova-plugin-vibration"]
            Dialogs["cordova-plugin-dialogs"]
            Keyboard["ionic-plugin-keyboard"]
            Splash["cordova-plugin-splashscreen"]
        end
        
        subgraph "UI Components"
            MainLayout["MainLayout.vue"]
            ScanModule["Scanning Module"]
            LoginModule["Authentication Module"]
            SettingsModule["Settings Module"]
        end
    end
    
    Cordova --> Quasar
    Cordova --> BarcodeScanner
    Cordova --> Device
    Cordova --> Insomnia
    Cordova --> Battery
    Cordova --> Vibration
    Cordova --> Dialogs
    Cordova --> Keyboard
    Cordova --> Splash
    
    Quasar --> MainLayout
    MainLayout --> ScanModule
    MainLayout --> LoginModule
    MainLayout --> SettingsModule
    
    BarcodeScanner --> ScanModule
```

Sources: [app/src-cordova/plugins/fetch.json:1-66](), [app/src/layouts/MainLayout.vue:1-500]()

### Mobile App Configuration

After installing the mobile app, you need to configure it to connect to your GreaterWMS server:

1. Launch the app
2. Navigate to Settings
3. Enter your server URL
4. Save the configuration

Sources: [app/src/layouts/MainLayout.vue:235-241]()

## Post-Deployment Configuration

### BaseURL Configuration

The most crucial post-deployment step is configuring the correct BaseURL for API requests:

1. Edit the file at `templates/public/statics/baseurl.txt`
2. Set the URL to your server address (including protocol)
3. If using SSL, use `https://` protocol
4. Restart services to apply changes

Sources: [README.md:134-135]()

### Accessing API Documentation

After deployment, you can access the API documentation at:
```
{baseurl}/docs/
```

Sources: [README.md:137-141]()

### Protocol Considerations

If your server has SSL enabled:
- Use HTTPS for web requests
- Use WSS for WebSocket connections

If SSL is not enabled:
- Use HTTP for web requests
- Use WS for WebSocket connections

Sources: [README.md:201-204]()

## Troubleshooting

### Common Issues

1. **Container Startup Failures**:
   - Check logs with `docker logs greaterwms_backend`
   - Verify volume permissions are correct

2. **Connection Issues**:
   - Ensure ports 8008 and 8080 are open in your firewall
   - Check that the BaseURL is correctly configured

3. **WebSocket Connection Failures**:
   - Verify Nginx is properly configured for WebSocket proxying
   - Ensure protocol matches (WSS with HTTPS, WS with HTTP)

4. **Mobile App Connection Problems**:
   - Confirm the server URL is accessible from the device
   - Check for network restrictions on the mobile device

Sources: [README.md:96-103](), [README.md:201-204]()

## Deployment Checklist

| Step | Description | Status |
|------|-------------|--------|
| 1 | Install prerequisites | □ |
| 2 | Choose deployment method (Docker/Server) | □ |
| 3 | Clone repository | □ |
| 4 | Configure environment | □ |
| 5 | Deploy backend | □ |
| 6 | Deploy frontend | □ |
| 7 | Configure BaseURL | □ |
| 8 | Set up SSL (if needed) | □ |
| 9 | Deploy mobile app (optional) | □ |
| 10 | Verify deployment | □ |

Sources: [README.md:81-90](), [README.md:116-135](), [README.md:192-204]()

---

