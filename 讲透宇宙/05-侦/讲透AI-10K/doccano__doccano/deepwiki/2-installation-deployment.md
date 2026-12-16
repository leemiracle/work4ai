<!-- source: DeepWiki mcp.deepwiki.com · repo doccano/doccano · page 2 Installation & Deployment · fetched 2026-11-19 -->

# Installation & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docker/.env.example](docker/.env.example)
- [docs/advanced/auto_labelling_config.md](docs/advanced/auto_labelling_config.md)
- [docs/images/auto-labeling/custom_rest_request_body.png](docs/images/auto-labeling/custom_rest_request_body.png)
- [docs/images/auto-labeling/custom_rest_request_parameters.png](docs/images/auto-labeling/custom_rest_request_parameters.png)
- [docs/images/auto-labeling/custom_rest_request_template.png](docs/images/auto-labeling/custom_rest_request_template.png)
- [docs/images/auto-labeling/custom_rest_request_test_parameters.png](docs/images/auto-labeling/custom_rest_request_test_parameters.png)
- [docs/install_and_upgrade_doccano.md](docs/install_and_upgrade_doccano.md)

</details>



This page provides comprehensive instructions for installing and deploying Doccano in various environments. It covers different installation methods, from basic pip installation to containerized deployments with Docker and cloud-based deployments. For information about setting up a development environment, see [Development Guide](#9).

## System Requirements

Doccano can be installed on Linux, Windows, or macOS machines running Python 3.8+. The application consists of a web server component and a task queue for handling background operations.

### Web Browser Support

Doccano is tested with the latest version of Google Chrome and is expected to work in the latest versions of:
- Google Chrome
- Apple Safari

Using other web browsers or older versions may result in unexpected behavior.

### Port Requirements

Doccano uses port 8000 by default. To use a different port, specify it when running the Doccano webserver.

Sources: [README.md:68-76](), [docs/install_and_upgrade_doccano.md:26-41]()

## Installation Methods Overview

Doccano offers several installation methods to accommodate different needs:

**Installation Methods Comparison**

| Method | Use Case | Complexity | Requirements |
|--------|----------|------------|--------------|
| pip | Simplest for Python users | Low | Python 3.8+ |
| Docker | Production environments | Medium | Docker |
| Docker Compose | Multi-container setup | Medium-High | Docker, Docker Compose |
| Cloud Deployment | Hosted solution | Low | AWS or Heroku account |
| Source | Development | High | Python, Node.js |

### Installation Methods Diagram

```mermaid
graph TD
    subgraph "Installation Methods"
        Pip["pip Install"]
        Docker["Docker Container"]
        DockerCompose["Docker Compose"]
        Cloud["Cloud Deployment"]
        Source["Source Install"]
    end

    subgraph "Components"
        WebServer["doccano webserver"]
        TaskQueue["doccano task"]
        Database["Database (SQLite/PostgreSQL)"]
        RabbitMQ["RabbitMQ (optional)"]
    end

    Pip --> WebServer
    Pip --> TaskQueue
    Docker --> WebServer
    Docker --> TaskQueue
    DockerCompose --> WebServer
    DockerCompose --> TaskQueue
    DockerCompose --> RabbitMQ
    Cloud --> WebServer
    Cloud --> TaskQueue
    Source --> WebServer
    Source --> TaskQueue
    
    WebServer --> Database
    TaskQueue --> Database
    TaskQueue --> RabbitMQ
```

Sources: [README.md:32-37](), [docs/install_and_upgrade_doccano.md:42-421]()

## Installation with pip

This is the simplest installation method using Python's package manager.

### Basic Installation

```bash
pip install doccano
```

After installation, run the following commands:

```bash
# Initialize database
doccano init

# Create a super user
doccano createuser --username admin --password pass

# Start the web server (in one terminal)
doccano webserver --port 8000

# In another terminal, run the command:
doccano task
```

Access Doccano at http://127.0.0.1:8000/

### pip Installation Workflow

```mermaid
sequenceDiagram
    participant User
    participant pip as "pip install"
    participant Init as "doccano init"
    participant User_Create as "doccano createuser"
    participant Web as "doccano webserver"
    participant Task as "doccano task"
    participant Browser

    User->>pip: Install package
    pip-->>User: Installation complete
    User->>Init: Initialize database
    Init-->>User: Database created
    User->>User_Create: Create admin user
    User_Create-->>User: User created
    User->>Web: Start web server
    User->>Task: Start task queue
    User->>Browser: Access localhost:8000
    Browser-->>User: Doccano UI displayed
```

Sources: [README.md:41-76](), [docs/install_and_upgrade_doccano.md:43-69]()

## Docker Deployment

Using Docker is recommended for production environments or if you want to avoid installing Python directly.

### Using Pre-built Docker Image

```bash
# Pull the Docker image
docker pull doccano/doccano

# Create a Docker container
docker container create --name doccano \
  -e "ADMIN_USERNAME=admin" \
  -e "ADMIN_EMAIL=admin@example.com" \
  -e "ADMIN_PASSWORD=password" \
  -v doccano-db:/data \
  -p 8000:8000 doccano/doccano

# Start the container
docker container start doccano
```

Access Doccano at http://127.0.0.1:8000/

To stop the container, run `docker container stop doccano -t 5`. All data created in the container will persist across restarts.

If you want to use the latest features, specify the `nightly` tag:

```bash
docker pull doccano/doccano:nightly
```

### Building a Local Docker Image

If you want to build a local Docker image:

```bash
docker build -t doccano:latest . -f docker/Dockerfile
```

### Docker Deployment Architecture

```mermaid
graph TD
    subgraph "Docker Container"
        WebServer["Web Server (Django)"]
        TaskQueue["Task Queue (Celery)"]
        Database["SQLite Database"]
        Volume["Persistent Volume: /data"]
    end
    
    User["User Browser"]
    
    User <--> WebServer
    WebServer --> TaskQueue
    WebServer --> Database
    TaskQueue --> Database
    Database --- Volume
```

Sources: [README.md:79-107](), [docs/install_and_upgrade_doccano.md:138-167]()

## Docker Compose Deployment

Docker Compose allows you to run multi-container Docker applications, making it easier to set up Doccano with PostgreSQL and RabbitMQ.

### Setup and Configuration

1. Clone the repository:
```bash
git clone https://github.com/doccano/doccano.git
cd doccano
```

2. Create an `.env` file with variables in the following format (or copy from the template):
```bash
cp docker/.env.example .env
# Edit the .env file as needed
```

Required environment variables include:

```
# platform settings
ADMIN_USERNAME=admin
ADMIN_PASSWORD=password
ADMIN_EMAIL=admin@example.com

# rabbit mq settings
RABBITMQ_DEFAULT_USER=doccano
RABBITMQ_DEFAULT_PASS=doccano

# database settings
POSTGRES_USER=doccano
POSTGRES_PASSWORD=doccano
POSTGRES_DB=doccano
```

3. Run with Docker Compose:
```bash
docker-compose -f docker/docker-compose.prod.yml --env-file .env up
```

Access Doccano at http://127.0.0.1/

### Docker Compose Architecture

```mermaid
graph TD
    subgraph "Docker Compose Environment"
        Doccano["Doccano Container"]
        Postgres["PostgreSQL Container"]
        RabbitMQ["RabbitMQ Container"]
        
        subgraph "Doccano Container"
            WebServer["Django Web Server"]
            TaskQueue["Celery Worker"]
        end
    end
    
    User["User Browser"]
    
    User <--> WebServer
    WebServer --> Postgres
    WebServer --> TaskQueue
    TaskQueue --> RabbitMQ
    TaskQueue --> Postgres
```

Sources: [README.md:109-145](), [docs/install_and_upgrade_doccano.md:191-210]()

## Cloud Deployment

Doccano provides one-click deployment options for cloud platforms.

### AWS CloudFormation

Click the AWS CloudFormation Launch Stack button in the README to deploy Doccano to AWS. Follow the CloudFormation wizard to complete the setup.

**Note**: EC2 KeyPair cannot be created automatically, so make sure you have an existing EC2 KeyPair in your region or create one yourself.

### Heroku Deployment

Click the Deploy to Heroku button in the README to deploy Doccano to Heroku. Follow the Heroku deployment wizard to complete the setup.

### Cloud Deployment Options

```mermaid
graph TD
    CloudDeployment["Cloud Deployment"]
    
    CloudDeployment --> AWS["AWS CloudFormation"]
    CloudDeployment --> Heroku["Heroku Platform"]
    
    AWS --> AWSComponents["EC2 Instance\nEBS Volume\nSecurity Group"]
    Heroku --> HerokuComponents["Heroku Dyno\nPostgreSQL Add-on"]
    
    User["User Browser"]
    
    User <--> AWSComponents
    User <--> HerokuComponents
```

Sources: [README.md:148-157](), [docs/install_and_upgrade_doccano.md:316-323]()

## Advanced Configuration

### Using PostgreSQL as a Database

By default, SQLite 3 is used as the database. To use PostgreSQL:

1. Install additional dependencies:
```bash
pip install 'doccano[postgresql]'
```

2. Set up PostgreSQL (example using Docker):
```bash
docker run -d \
  --name doccano-postgres \
  -e POSTGRES_USER=doccano_admin \
  -e POSTGRES_PASSWORD=doccano_pass \
  -e POSTGRES_DB=doccano \
  -v doccano-db:/var/lib/postgresql/data \
  -p 5432:5432 \
  postgres:13.8-alpine
```

3. Set the DATABASE_URL environment variable:
```bash
export DATABASE_URL="postgres://doccano_admin:doccano_pass@localhost:5432/doccano?sslmode=disable"
```

### Using RabbitMQ as a Message Broker

Doccano uses Celery and a message broker to handle long tasks. To use RabbitMQ:

1. Set up RabbitMQ (example using Docker):
```bash
docker run -d \
  --hostname doccano \
  --name doccano-rabbit \
  -e RABBITMQ_DEFAULT_USER=doccano_rabit \
  -e RABBITMQ_DEFAULT_PASS=doccano_pass \
  -p 5672:5672 \
  rabbitmq:3.10.7-alpine
```

2. Set the CELERY_BROKER_URL environment variable:
```bash
export CELERY_BROKER_URL='amqp://doccano_rabit:doccano_pass@localhost:5672//'
```

### Using Flower to Monitor Celery Tasks

Flower allows you to monitor and manage Celery tasks:

```bash
doccano flower --basic_auth=user1:password1,user2:password2
```

Access Flower at http://localhost:5555/

With Docker, set the `FLOWER_BASIC_AUTH` environment variable and expose port 5555:

```bash
docker container create --name doccano \
  -e "ADMIN_USERNAME=admin" \
  -e "ADMIN_EMAIL=admin@example.com" \
  -e "ADMIN_PASSWORD=password" \
  -e "FLOWER_BASIC_AUTH=username:password" \
  -v doccano-db:/data \
  -p 8000:8000 -p 5555:5555 doccano/doccano
```

### Advanced Configuration Components

```mermaid
graph TD
    subgraph "Doccano Components"
        WebServer["doccano webserver"]
        TaskQueue["doccano task"]
        Flower["doccano flower (monitoring)"]
    end
    
    subgraph "External Services"
        PostgreSQL["PostgreSQL Database"]
        RabbitMQ["RabbitMQ Message Broker"]
    end
    
    EnvVars["Environment Variables:
    - DATABASE_URL
    - CELERY_BROKER_URL
    - FLOWER_BASIC_AUTH"]
    
    WebServer --> EnvVars
    TaskQueue --> EnvVars
    Flower --> EnvVars
    
    EnvVars --> PostgreSQL
    EnvVars --> RabbitMQ
```

Sources: [README.md:47-57](), [docs/install_and_upgrade_doccano.md:71-136]()

## Installation from Source

For development purposes, you can install Doccano from source code.

### Clone the Repository

```bash
git clone https://github.com/doccano/doccano.git
cd doccano
```

### Backend Setup

The backend is built in Python 3.8+ and uses Poetry for dependency management:

```bash
cd backend
poetry install
poetry shell

# Set up the database and run the development server
python manage.py migrate
python manage.py create_roles
python manage.py create_admin --noinput --username "admin" --email "admin@example.com" --password "password"
python manage.py runserver
```

In another terminal, run Celery:

```bash
cd doccano/backend
celery --app=config worker --loglevel=INFO --concurrency=1
```

### Frontend Setup

The frontend uses Node.js and Yarn:

```bash
cd frontend
yarn install
yarn dev
```

Access the development server at http://localhost:3000/

### Source Installation Architecture

```mermaid
graph TD
    subgraph "Development Environment"
        Backend["Backend (Django)"]
        Frontend["Frontend (Vue.js)"]
        Celery["Celery Worker"]
        Database["SQLite/PostgreSQL Database"]
        
        Backend --> Database
        Backend <--> Frontend
        Backend <--> Celery
        Celery --> Database
    end
    
    Browser["Browser"]
    Browser <--> Backend
    Browser <--> Frontend
```

Sources: [docs/install_and_upgrade_doccano.md:212-291]()

## Upgrading Doccano

### After v1.6.0

To upgrade to the latest version:

```bash
pip install -U doccano
```

If you need to update the database schema:

```bash
doccano migrate
```

### Before v1.6.0

For versions before v1.6.0, you need to backup your data first:

```bash
mkdir -p ~/doccano
# Replace with your path
cp venv/lib/python3.8/site-packages/backend/db.sqlite3 ~/doccano/
cp -r venv/lib/python3.8/site-packages/backend/media ~/doccano/
```

Then upgrade the package and run migration:

```bash
pip install -U doccano
doccano migrate
```

Sources: [docs/install_and_upgrade_doccano.md:325-366]()

---

