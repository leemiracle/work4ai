<!-- source: DeepWiki mcp.deepwiki.com · repo yandexdataschool/nlp_course · page 5 Development Environment · fetched 2026-11-19 -->

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/README.md](docker/README.md)
- [docker/run_jupyter.sh](docker/run_jupyter.sh)
- [resources/__init__.py](resources/__init__.py)
- [resources/banhammer.jpg](resources/banhammer.jpg)

</details>



The Development Environment page provides technical documentation for setting up and working with the NLP course infrastructure. This page is intended to help students, instructors, and contributors establish the necessary computational environment to run the NLP course materials, including notebooks, coding exercises, and homework assignments.

For detailed information on course resources like lecture slides and external references, see [Course Resources](#5.2).

## Overview

The NLP course is designed to run in a containerized environment to ensure consistency across different operating systems and hardware configurations. This approach minimizes installation issues and dependency conflicts, allowing students to focus on learning NLP concepts rather than troubleshooting environment setup problems.

```mermaid
flowchart TD
    User["Student/Instructor"] --> |"Interacts with"| Container
    Container --> |"Hosts"| Jupyter["Jupyter Notebook Server"]
    Jupyter --> |"Serves"| Notebooks["Course Notebooks"]
    Notebooks --> |"Include"| Tutorials["Tutorials"]
    Notebooks --> |"Include"| Exercises["Exercises"]
    Notebooks --> |"Include"| Homework["Homework"]
    Container --> |"Provides"| Libraries["ML/NLP Libraries"]
    Libraries --> TF["TensorFlow"]
    Libraries --> PyTorch["PyTorch"]
    Libraries --> NLP["NLTK, Gensim, etc."]
```

Sources: [Dockerfile](https://github.com/yandexdataschool/nlp_course/blob/master/Dockerfile), [docker/Dockerfile](https://github.com/yandexdataschool/nlp_course/blob/master/docker/Dockerfile), [docker/README.md](https://github.com/yandexdataschool/nlp_course/blob/master/docker/README.md)

## System Requirements

To work with the NLP course materials, you need:

1. A computer with a modern operating system (Windows, macOS, or Linux)
2. Docker installed (or Kitematic for a GUI-based approach)
3. Sufficient disk space (~5GB) for Docker images and course materials
4. Internet connection (for pulling Docker images and downloading datasets)

The containerized setup has been designed to work on systems with modest computational requirements, though some of the more advanced exercises involving transformer models may benefit from additional RAM and CPU cores.

Sources: [docker/README.md](https://github.com/yandexdataschool/nlp_course/blob/master/docker/README.md)

## Docker Container Architecture

The course utilizes Docker containers to provide a consistent Python environment with all necessary dependencies pre-installed. The container exposes a Jupyter Notebook server that can be accessed through a web browser.

```mermaid
flowchart TB
    subgraph "Host Machine"
        LocalFiles["Local Files/Directory"]
        Browser["Web Browser"]
    end
    
    subgraph "Docker Container"
        PythonEnv["Python 3.7 Environment"]
        JupyterServer["Jupyter Notebook Server"]
        CourseRepo["NLP Course Repository"]
        
        subgraph "Libraries"
            TensorFlow["TensorFlow 1.13.1"]
            PyTorch["PyTorch"]
            NLTK["NLTK"]
            Sklearn["scikit-learn"]
            Gensim["Gensim"]
            Other["Other Dependencies"]
        end
    end
    
    LocalFiles <--> |"Volume Mount"| CourseRepo
    JupyterServer --> |"Exposes Port 8888"| Browser
    PythonEnv --> JupyterServer
    CourseRepo --> JupyterServer
    Libraries --> PythonEnv
```

Sources: [Dockerfile:14-19](https://github.com/yandexdataschool/nlp_course/blob/master/Dockerfile), [docker/Dockerfile:25-58](https://github.com/yandexdataschool/nlp_course/blob/master/docker/Dockerfile)

## Container Configuration Details

The Docker container is configured with the following key components:

| Component | Description |
|-----------|-------------|
| Base Image | Python 3.7 slim / Ubuntu 16.04 |
| Python Packages | TensorFlow, PyTorch, Keras, scikit-learn, NLTK, Gensim, etc. |
| Exposed Port | 8888 (Jupyter Notebook) |
| Volume Mount | Maps local directory to container workspace |
| Jupyter Setup | No browser, root access, IP 0.0.0.0 (accessible from host) |

The container automatically clones the NLP course repository, providing immediate access to all course materials once the container is running.

Sources: [Dockerfile](https://github.com/yandexdataschool/nlp_course/blob/master/Dockerfile), [docker/run_jupyter.sh](https://github.com/yandexdataschool/nlp_course/blob/master/docker/run_jupyter.sh)

## Installation and Setup

### Installing Docker

Before setting up the environment, you must install Docker on your system:

- **Windows/macOS**: Install [Docker Desktop](https://www.docker.com/products/docker-desktop)
- **Linux**: Follow the [installation instructions](https://docs.docker.com/engine/install/) for your distribution

Alternatively, you can install [Kitematic](https://kitematic.com/), which provides a graphical interface for managing Docker containers.

### Setting Up the Container

There are two approaches to setting up the container:

#### Using Kitematic (Graphical Interface)

1. Open Kitematic
2. Search for "justheuristic/nlp_course"
3. Download and launch the container
4. Access the Jupyter Notebook via the "Web Preview" button or note the port number (usually 32***)

#### Using Command Line

Run the following command, replacing `<local_dir>` with the path to your local directory where you want to store course files, and `<local_port>` with the port number you want to use (typically 8888):

```
docker run -it -v <local_dir>:/notebooks -p <local_port>:8888 justheuristic/nlp_course sh ../run_jupyter.sh
```

Example:

```
docker run -it -v /Users/student/nlp_course:/notebooks -p 8888:8888 justheuristic/nlp_course sh ../run_jupyter.sh
```

After running the container, access Jupyter Notebook by opening a web browser and navigating to:
```
http://localhost:<local_port>/
```

If prompted for a token, check the container logs for the authentication token.

Sources: [docker/README.md:5-27](https://github.com/yandexdataschool/nlp_course/blob/master/docker/README.md)

## Repository Structure and Workflow

The NLP course repository is organized by weeks, with each week focusing on a specific topic. When using the container, you'll interact with these materials through Jupyter Notebook.

```mermaid
flowchart TD
    Repository["NLP Course Repository"] --> WeekDirectories["Week Directories"]
    WeekDirectories --> Week1["week01_embeddings"]
    WeekDirectories --> Week2["week02_classification"]
    WeekDirectories --> Week3["week03_lm"]
    WeekDirectories --> Week4["week04_seq2seq"]
    WeekDirectories --> WeekN["...other weeks"]
    
    Week1 --> |"Contains"| W1Materials["Lecture Materials, Notebooks, Assignments"]
    Week2 --> |"Contains"| W2Materials["Lecture Materials, Notebooks, Assignments"]
    Week3 --> |"Contains"| W3Materials["Lecture Materials, Notebooks, Assignments"]
    Week4 --> |"Contains"| W4Materials["Lecture Materials, Notebooks, Assignments"]
    WeekN --> |"Contains"| WNMaterials["Lecture Materials, Notebooks, Assignments"]
    
    JupyterServer["Jupyter Notebook Server"] --> |"Provides access to"| Repository
    User["Student/User"] --> |"Interacts with"| JupyterServer
```

Sources: [README.md:9-55](https://github.com/yandexdataschool/nlp_course/blob/master/README.md)

## Typical Workflow

1. **Start the container** using the command or Kitematic interface
2. **Access Jupyter Notebook** through your web browser
3. **Navigate to the appropriate week's directory** based on your current course progress
4. **Open the notebook files** (.ipynb) to view lectures, complete exercises, or work on homework
5. **Save your work** - changes are automatically saved to your local directory through the volume mount

## Dependencies and Libraries

The environment comes pre-configured with all necessary libraries for the course. Key components include:

| Component | Version/Description | Purpose |
|-----------|---------------------|---------|
| Python | 3.7 | Programming language |
| Jupyter Notebook | Latest | Interactive computing environment |
| TensorFlow | 1.13.1 | Deep learning framework |
| PyTorch | Latest | Deep learning framework |
| Keras | Latest | High-level neural networks API |
| scikit-learn | Latest | Machine learning toolkit |
| NLTK | Latest | Natural language processing toolkit |
| Gensim | Latest | Topic modeling library |
| Matplotlib | Latest | Plotting library |
| Other utilities | Various | tqdm, editdistance, graphviz, etc. |

This comprehensive set of libraries supports all the exercises and assignments throughout the course, from basic word embeddings to advanced transformer models.

Sources: [Dockerfile:17-19](https://github.com/yandexdataschool/nlp_course/blob/master/Dockerfile), [docker/Dockerfile:25-58](https://github.com/yandexdataschool/nlp_course/blob/master/docker/Dockerfile)

## Troubleshooting

### Common Issues

1. **Container fails to start**
   - Ensure Docker is properly installed and running
   - Check if the port (8888) is already in use by another application

2. **Cannot access Jupyter Notebook**
   - Verify the correct URL and port in your browser
   - Check container logs for the correct token if authentication is required

3. **Missing libraries or dependencies**
   - The container should include all required libraries
   - If a specific library is missing, you can install it within the container using pip

### Getting Help

For technical issues, ideas, bugs in course materials, or contribution suggestions:
- Add an [issue](https://github.com/yandexdataschool/nlp_course/issues) to the GitHub repository
- For library installation and troubleshooting, refer to [this thread](https://github.com/yandexdataschool/nlp_course/issues/1)

Sources: [README.md:4-5](https://github.com/yandexdataschool/nlp_course/blob/master/README.md)

## Building Custom Container (Advanced)

For advanced users who need to customize the environment, you can build your own container:

1. Clone the repository:
   ```
   git clone https://github.com/yandexdataschool/nlp_course.git
   ```

2. Navigate to the repository directory:
   ```
   cd nlp_course
   ```

3. Build the Docker container:
   ```
   docker build -t nlp .
   ```

4. Run your custom container:
   ```
   docker run --rm -it -v <local_dir>:/notebooks -p <local_port>:8888 nlp
   ```

This approach allows you to modify the Dockerfile to add custom dependencies or adjust configurations to suit your specific needs.

Sources: [docker/README.md:29-44](https://github.com/yandexdataschool/nlp_course/blob/master/docker/README.md)

## Conclusion

The development environment for the NLP course provides a consistent, reproducible platform for learning and applying natural language processing techniques. By using Docker containers, the course minimizes setup challenges and allows students to focus on the course content rather than environment configuration. The pre-configured environment includes all necessary libraries and tools for a wide range of NLP tasks, from basic word embeddings to advanced deep learning models.

Sources: [Dockerfile](https://github.com/yandexdataschool/nlp_course/blob/master/Dockerfile), [docker/README.md](https://github.com/yandexdataschool/nlp_course/blob/master/docker/README.md), [README.md](https://github.com/yandexdataschool/nlp_course/blob/master/README.md)

---

