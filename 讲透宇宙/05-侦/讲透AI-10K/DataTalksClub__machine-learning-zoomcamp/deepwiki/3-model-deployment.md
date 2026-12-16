<!-- source: DeepWiki mcp.deepwiki.com · repo DataTalksClub/machine-learning-zoomcamp · page 3 Model Deployment · fetched 2026-11-19 -->

# Model Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cohorts/2024/05-deployment/homework.md](cohorts/2024/05-deployment/homework.md)
- [cohorts/2024/05-deployment/homework/dv.bin](cohorts/2024/05-deployment/homework/dv.bin)
- [cohorts/2024/05-deployment/homework/model1.bin](cohorts/2024/05-deployment/homework/model1.bin)
- [images/zoomcamp.jpg](images/zoomcamp.jpg)
- [learning-in-public.md](learning-in-public.md)

</details>



Model deployment is the critical phase in the machine learning lifecycle where trained models are made available for use in production environments. This document covers the various deployment methods taught in the Machine Learning Zoomcamp, including web services, containerization, and cloud deployments. We'll explore the technical aspects of each approach, focusing on practical implementation details.

For deep learning deployment techniques, see [Neural Networks & Deep Learning](#7).

## Overview of Model Deployment Methods

Model deployment involves taking a trained machine learning model and integrating it into a production system where it can receive inputs and return predictions. The Machine Learning Zoomcamp covers several deployment approaches, each with different trade-offs.

```mermaid
flowchart TD
    A["Model Deployment"] --> B["Flask Web Services"]
    A --> C["Docker Containers"]
    A --> D["Cloud Deployment"]
    A --> E["Serverless Functions"]
    A --> F["Kubernetes"]
    
    B --> B1["predict_flask.py"]
    B --> B2["gunicorn/waitress"]
    
    C --> C1["Dockerfile"]
    C --> C2["Docker image"]
    C --> C3["Container runtime"]
    
    D --> D1["AWS Elastic Beanstalk"]
    
    E --> E1["AWS Lambda"]
    E --> E2["Lambda handler"]
    E --> E3["API Gateway"]
    
    F --> F1["K8s deployment.yaml"]
    F --> F2["K8s service.yaml"]
    F --> F3["TensorFlow Serving"]
```

Sources: [README.md:80-84](), [cohorts/2024/05-deployment/homework.md:86-110]()

## Model Serialization

Before deploying a model, you need to save (serialize) it so it can be loaded in the production environment. The Zoomcamp primarily uses Python's pickle module for this purpose.

### Pickle for Model Persistence

Pickle provides a simple way to serialize and deserialize Python objects, including machine learning models:

```mermaid
sequenceDiagram
    participant T as "Training Script"
    participant M as "ML Model"
    participant S as "Storage (model.bin)"
    participant P as "Production App"
    
    T->>M: "Train model"
    M->>T: "Trained model object"
    T->>S: "pickle.dump(model, file)"
    P->>S: "pickle.load(file)"
    S->>P: "Loaded model object"
    P->>P: "model.predict()"
```

Sources: [cohorts/2024/05-deployment/homework.md:28-40]()

## Flask Web Services

Flask is a lightweight web framework that allows you to create REST APIs for serving your machine learning models.

### Basic Flask Application Structure

A typical Flask application for model deployment includes:

1. Loading the serialized model and vectorizer
2. Creating endpoints that receive input data
3. Preprocessing the input data
4. Making predictions
5. Returning the results as JSON

```mermaid
classDiagram
    class FlaskApp {
        +load_model()
        +load_vectorizer()
        +predict_endpoint()
    }
    
    class SerializedModel {
        +model.bin
        +predict_proba()
    }
    
    class DictVectorizer {
        +dv.bin
        +transform()
    }
    
    class Client {
        +send_request()
        +receive_response()
    }
    
    FlaskApp --> SerializedModel : loads
    FlaskApp --> DictVectorizer : loads
    Client --> FlaskApp : sends JSON
    FlaskApp --> Client : returns prediction
```

Sources: [cohorts/2024/05-deployment/homework.md:84-96]()

### Production Deployment with WSGI Servers

Flask's built-in server isn't suitable for production. Instead, you should use WSGI servers:

- **Gunicorn** for Linux/macOS: `gunicorn --bind=0.0.0.0:9696 predict:app`
- **Waitress** for Windows: `waitress-serve --listen=0.0.0.0:9696 predict:app`

Sources: [cohorts/2024/05-deployment/homework.md:88-89]()

## Environment Management with Pipenv

Pipenv helps manage dependencies and virtual environments, ensuring consistent environments across development and production.

```mermaid
flowchart TD
    A["Project Setup"] --> B["Initialize Pipenv"]
    B --> C["Install Dependencies"]
    C --> D["Generate Pipfile.lock"]
    D --> E["Install in Production"]
    
    B --> B1["pipenv --python 3.11"]
    C --> C1["pipenv install scikit-learn flask"]
    C --> C2["pipenv install gunicorn/waitress"]
    D --> D1["Hash-verified dependencies"]
    E --> E1["pipenv install --deploy"]
```

Sources: [cohorts/2024/05-deployment/homework.md:11-22]()

## Containerization with Docker

Docker provides a way to package applications with their dependencies, ensuring consistency across different environments.

### Basic Dockerfile Structure

```mermaid
flowchart TD
    A["Dockerfile"] --> B["Base Image"]
    A --> C["Working Directory"]
    A --> D["Copy Requirements"]
    A --> E["Install Dependencies"]
    A --> F["Copy Application Files"]
    A --> G["Expose Port"]
    A --> H["Run Command"]
    
    B --> B1["FROM python:3.11-slim"]
    C --> C1["WORKDIR /app"]
    D --> D1["COPY requirements.txt ./"]
    E --> E1["RUN pip install -r requirements.txt"]
    F --> F1["COPY model.bin dv.bin predict.py ./"]
    G --> G1["EXPOSE 9696"]
    H --> H1["CMD ['gunicorn', '--bind=0.0.0.0:9696', 'predict:app']"]
```

### Docker Build and Run Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Docker as "Docker CLI"
    participant Image as "Docker Image"
    participant Container as "Running Container"
    participant Client as "API Client"
    
    Dev->>Docker: "docker build -t ml-model:v1 ."
    Docker->>Image: "Creates image"
    Dev->>Docker: "docker run -p 9696:9696 ml-model:v1"
    Docker->>Container: "Starts container"
    Client->>Container: "HTTP request to :9696/predict"
    Container->>Client: "JSON response with prediction"
```

Sources: [cohorts/2024/05-deployment/homework.md:107-118](), [cohorts/2024/05-deployment/homework.md:144-153]()

## Using Pre-built Images

For convenience and standardization, you can use pre-built images as a base for your deployment:

```mermaid
flowchart TD
    A["Base Image"] --> B["Custom Image"]
    B --> C["Running Container"]
    
    A --> A1["svizor/zoomcamp-model:3.11.5-slim"]
    B --> B1["Your Dockerfile"]
    B1 --> B2["FROM svizor/zoomcamp-model:3.11.5-slim"]
    B1 --> B3["ADD your custom code"]
    C --> C1["Model serving API"]
```

Sources: [cohorts/2024/05-deployment/homework.md:112-127]()

## Cloud Deployment

When deploying to cloud platforms, you have several options depending on your requirements for scalability, cost, and management overhead.

### AWS Elastic Beanstalk

Elastic Beanstalk provides a managed environment for web applications, handling infrastructure provisioning, scaling, and monitoring:

```mermaid
flowchart TD
    A["Local Development"] --> B["Package Application"]
    B --> C["Upload to Elastic Beanstalk"]
    C --> D["EB Creates Environment"]
    D --> E["Application Running"]
    
    B --> B1["ZIP file with code, requirements.txt"]
    C --> C1["AWS EB Console or CLI"]
    D --> D1["EC2 instances, load balancer"]
    E --> E1["Public endpoint for model API"]
```

## Serverless Deployment

Serverless deployment eliminates the need to manage servers, with code running in response to events.

### AWS Lambda for ML Models

```mermaid
flowchart TD
    A["Lambda Function"] --> B["Function Handler"]
    A --> C["Dependencies"]
    A --> D["Model Loading"]
    B --> E["API Gateway"]
    E --> F["Client Requests"]
    
    B --> B1["lambda_handler(event, context)"]
    C --> C1["Lambda Layers with scikit-learn"]
    D --> D1["Load from S3 or package with function"]
    E --> E1["REST API endpoints"]
    F --> F1["Prediction requests/responses"]
```

## Kubernetes and TensorFlow Serving

For large-scale deployments, Kubernetes provides container orchestration, while TensorFlow Serving is specialized for serving TensorFlow models.

```mermaid
flowchart TD
    A["Kubernetes Cluster"] --> B["Deployment"]
    A --> C["Service"]
    A --> D["Ingress"]
    B --> E["Pods"]
    E --> F["TensorFlow Serving Containers"]
    
    B --> B1["deployment.yaml"]
    C --> C1["service.yaml"]
    D --> D1["ingress.yaml"]
    E --> E1["Replica Set"]
    F --> F1["Model Server API"]
```

## Deployment Workflow Example

This diagram illustrates a complete workflow from model training to deployment:

```mermaid
flowchart LR
    A["Training Script"] --> B["Trained Model"]
    B --> C["Serialized Model (model.bin)"]
    C --> D["Flask Application"]
    D --> E["Docker Container"]
    E --> F["Deployment Target"]
    
    A --> A1["train.py"]
    B --> B1["model object"]
    C --> C1["pickle.dump()"]
    D --> D1["predict.py with Flask app"]
    E --> E1["Docker image"]
    F --> F2["Cloud VM"]
    F --> F3["Kubernetes"]
    F --> F4["Serverless"]
```

## Comparing Deployment Options

Each deployment method has its own advantages and trade-offs:

| Method | Complexity | Scalability | Management Overhead | Cost Efficiency | Use Case |
|--------|------------|-------------|---------------------|----------------|----------|
| Flask Web Service | Low | Low | High | Medium | Development, Small applications |
| Docker Container | Medium | Medium | Medium | Medium | Testing, Consistent environments |
| Elastic Beanstalk | Medium | Medium | Low | Low | Web applications with moderate traffic |
| AWS Lambda | Low | High | Very Low | High | Infrequent predictions, Stateless applications |
| Kubernetes | High | Very High | High | Medium | Large-scale deployments, Complex systems |

## Best Practices

When deploying machine learning models:

1. **Version your models** - Use clear versioning for both the model files and APIs
2. **Monitor performance** - Track prediction accuracy and system metrics
3. **Implement logging** - Log predictions and inputs for debugging and auditing
4. **Set up CI/CD pipelines** - Automate testing and deployment
5. **Consider A/B testing** - Compare model versions in production
6. **Plan for updates** - Design your system to allow for easy model updates

In the next sections, we'll explore each deployment method in greater detail. For Flask-specific deployment information, see [Flask Web Services](#3.1).

Sources: [README.md:80-84](), [cohorts/2024/05-deployment/homework.md:184-187]()

---

