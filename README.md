
# Serverless Monitoring Platform

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat&logo=docker&logoColor=white)
![Kubernetes](https://img.shields.io/badge/Kubernetes-326CE5?style=flat&logo=kubernetes&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-DC382D?style=flat&logo=redis&logoColor=white)
![Serverless](https://img.shields.io/badge/Serverless-FD5750?style=flat)
![Linux](https://img.shields.io/badge/Linux-FCC624?style=flat&logo=linux&logoColor=black)
![Cloud Computing](https://img.shields.io/badge/Cloud_Computing-4285F4?style=flat)

## Overview

A cloud-native infrastructure monitoring platform designed around serverless computing, periodic resource usage processing, and dynamic function execution.

The project combines a serverless metrics processing function, a monitoring dashboard, and a configurable serverless runtime to explore the infrastructure behind Function as a Service (FaaS) platforms.

Developed as part of the Cloud Computing course at the Federal University of Minas Gerais (UFMG), the project focuses on distributed application architecture, infrastructure monitoring, container orchestration, and serverless computing.

## Project Objectives

- Process infrastructure metrics using serverless functions.
- Monitor CPU, memory, and network resource utilization.
- Integrate independent application components through Redis.
- Visualize resource usage through a monitoring dashboard.
- Explore the implementation of a custom serverless runtime.
- Support configurable function execution environments.
- Maintain application context between function invocations.
- Containerize and deploy application components using Docker and Kubernetes.

## System Architecture

The proposed architecture separates resource collection, function execution, data storage, and visualization into independent components.

Redis acts as the communication layer between the resource monitoring process, the serverless runtime, and the monitoring dashboard.

```mermaid
flowchart TD
    VM[Virtual Machine]
    Collector[Resource Metrics Collector]

    subgraph Redis
        Input[(Raw Metrics)]
        Output[(Processed Metrics)]
    end

    subgraph Kubernetes Cluster
        Runtime[Serverless Runtime]
        Function[Metrics Processing Function]
        Context[Execution Context]
        Config[Kubernetes ConfigMaps]
        Dashboard[Monitoring Dashboard]
        Service[Kubernetes Service]

        Runtime -->|Invoke| Function
        Function -->|Return results| Runtime
        Function <-->|Read and update state| Context
        Config -->|Configure| Runtime
        Service --> Dashboard
    end

    VM --> Collector
    Collector -->|Publish JSON measurements| Input
    Input -->|Read measurements| Runtime
    Runtime -->|Store processed metrics| Output
    Output -->|Retrieve metrics| Dashboard
    User[User] -->|HTTP| Service
```

## Main Components

### 1. Resource Metrics Collector

The monitoring pipeline receives infrastructure measurements from a resource collection process provided by the course environment.

The collector uses the Python `psutil` library to gather system information, including:

- CPU utilization and frequency.
- Physical memory utilization.
- Cached and buffered memory.
- Network traffic.
- Network packet statistics.
- Running processes.
- System interrupts and context switches.

Measurements are collected every five seconds and stored in Redis as JSON objects.

### 2. Serverless Metrics Processing Function

The serverless function is responsible for transforming raw infrastructure measurements into meaningful monitoring metrics.

The function receives resource usage data and execution context information from the serverless runtime.

Its main processing responsibilities include:

- Computing outgoing network traffic percentages.
- Computing memory cache utilization.
- Calculating moving averages of CPU utilization.
- Maintaining historical information between function invocations.
- Returning structured, JSON-serializable results.

The function interface is inspired by AWS Lambda.

```python
def handler(input: dict, context: object) -> dict:
    # Process infrastructure measurements
    # Update execution context when necessary
    # Return computed monitoring metrics
    ...
```

The runtime handles function invocation, input retrieval, and output persistence, allowing the function to focus exclusively on data processing.

### 3. Monitoring Dashboard

The monitoring dashboard is responsible for presenting processed infrastructure metrics.

Its responsibilities include:

- Connecting to Redis.
- Retrieving processed monitoring data.
- Presenting CPU, memory, and network metrics.
- Periodically refreshing displayed information.
- Providing a web-based interface for infrastructure monitoring.

The dashboard is designed to run as an independent containerized application exposed through a Kubernetes Service.

### 4. Custom Serverless Runtime

The custom runtime explores the infrastructure required to execute user-defined serverless functions.

Instead of relying exclusively on an existing serverless platform, the project addresses the execution lifecycle of serverless functions within a containerized environment.

The runtime is designed to handle:

- Redis connection management.
- Periodic input data retrieval.
- Dynamic loading of Python modules.
- User-defined function invocation.
- Execution context management.
- JSON serialization of function results.
- Output persistence in Redis.
- Configuration through Kubernetes ConfigMaps.

## Serverless Execution Workflow

```mermaid
sequenceDiagram
    participant Collector as Metrics Collector
    participant Redis as Redis
    participant Runtime as Serverless Runtime
    participant Function as User Function
    participant Dashboard as Monitoring Dashboard

    loop Periodic resource collection
        Collector->>Redis: Store resource measurements
    end

    loop Periodic function execution
        Runtime->>Redis: Retrieve input data
        Redis-->>Runtime: JSON measurements
        Runtime->>Function: Invoke handler(input, context)
        Function->>Function: Process metrics
        Function-->>Runtime: Return computed metrics
        Runtime->>Redis: Store function results
    end

    loop Dashboard refresh
        Dashboard->>Redis: Retrieve processed metrics
        Redis-->>Dashboard: Monitoring data
        Dashboard->>Dashboard: Update visualization
    end
```

This architecture separates application-specific processing logic from the infrastructure responsible for executing functions.

## Infrastructure Metrics

The platform focuses on three categories of infrastructure monitoring.

| Category | Metric | Description |
|---|---|---|
| CPU | Moving Average Utilization | Average utilization of each CPU over the previous 60 seconds |
| Memory | Cache Utilization | Percentage of physical memory allocated to cached and buffered content |
| Network | Outgoing Traffic | Percentage of outgoing bytes relative to total network traffic |

### CPU Utilization

Moving averages provide a smoother representation of CPU utilization by reducing the impact of short-term fluctuations.

The monitoring function uses historical information from previous executions to calculate CPU utilization over a 60-second interval.

### Memory Utilization

Memory monitoring focuses on the proportion of physical memory allocated to cached and buffered content.

This metric provides information about how system memory is being used for caching operations.

### Network Utilization

Network monitoring evaluates the proportion of outgoing network traffic relative to the total amount of transmitted and received data.

## Execution Context

The serverless runtime provides contextual information to user-defined functions.

| Attribute | Description |
|---|---|
| `host` | Redis server hostname |
| `port` | Redis server port |
| `input_key` | Redis key containing input measurements |
| `output_key` | Redis key used to store function results |
| `function_getmtime` | Timestamp of the last function source modification |
| `last_execution` | Timestamp of the last function execution |
| `env` | Mutable dictionary maintained between function invocations |

The `context.env` attribute allows functions to preserve small amounts of information between consecutive executions.

This mechanism is particularly useful for processing operations that depend on historical measurements, such as moving averages.

Unlike the remaining context attributes, `env` is designed to be modified by the user-defined function.

## Runtime Configuration

The custom serverless runtime specification includes configurable execution parameters.

| Configuration | Purpose |
|---|---|
| Redis Input Key | Defines where the runtime retrieves input data |
| Redis Output Key | Defines where function results are stored |
| Monitoring Period | Controls the interval between Redis checks |
| Function Source | Provides the Python source code to execute |
| ZIP Package | Supports functions composed of multiple Python modules |
| Function Handler | Defines the entry point to invoke |

### Single-File Functions

Simple serverless functions can be provided through a Kubernetes ConfigMap containing the Python source code.

### Multi-Module Functions

More complex applications can be packaged into ZIP archives containing multiple Python modules.

This approach allows developers to organize their functions into independent modules rather than restricting their implementation to a single source file.

### Configurable Entry Points

The runtime specification supports configurable function entry points while maintaining a consistent input and context interface.

This allows the execution infrastructure to remain independent of the application-specific processing logic.

## Cloud Infrastructure

### Docker

Docker provides isolated execution environments for the application components.

Containerization is used to separate:

- Serverless function execution.
- Custom runtime infrastructure.
- Monitoring dashboard.

This approach improves application portability and dependency isolation.

### Kubernetes

Kubernetes provides the infrastructure required to deploy and manage the containerized application components.

The project explores:

- Pod management.
- Application deployments.
- Service exposure.
- Container orchestration.
- Environment configuration.
- Application component isolation.
- Kubernetes ConfigMaps.

### Kubernetes ConfigMaps

ConfigMaps provide a mechanism for separating application configuration from container images.

In the serverless architecture, they are used to provide function source code and runtime configuration without requiring changes to the underlying runtime image.

### Redis

Redis acts as the intermediate storage and communication layer between independent components.

Its responsibilities include:

- Storing raw infrastructure measurements.
- Providing input data to the serverless runtime.
- Storing processed monitoring metrics.
- Providing monitoring data to the dashboard.

This design reduces direct dependencies between resource collection, processing, and visualization components.

## Repository Structure

```text
serverless-monitoring-platform/
├── task_1/
├── task_2/
├── task_3/
└── .gitignore
```

The repository is organized according to the three main stages of the academic project.

| Directory | Purpose |
|---|---|
| `task_1/` | Serverless function and resource metrics processing |
| `task_2/` | Infrastructure monitoring dashboard |
| `task_3/` | Custom serverless runtime |

## Technologies

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Containerization | Docker |
| Container Orchestration | Kubernetes |
| Data Storage | Redis |
| Infrastructure Monitoring | psutil, System Metrics |
| Data Exchange | JSON |
| Configuration Management | Kubernetes ConfigMaps |
| Operating System | Linux |
| Version Control | Git, GitHub |
| Architecture | Serverless, Function as a Service |

## Engineering Concepts

This project explores several software engineering and cloud computing concepts:

- Serverless Computing
- Function as a Service (FaaS)
- Distributed Systems
- Infrastructure Monitoring
- Dynamic Function Execution
- Container Orchestration
- Separation of Concerns
- Configuration Management
- State Management
- Periodic Data Processing
- Time-Series Data Processing
- Inter-Service Communication
- Cloud-Native Application Architecture

## Getting Started

### Prerequisites

- Python
- Docker
- Kubernetes cluster
- kubectl
- Redis
- Git

### Clone the Repository

```bash
git clone https://github.com/Samuel-Brisio/serverless-monitoring-platform.git

cd serverless-monitoring-platform
```

The original project was designed to operate within the university's cloud computing infrastructure, which provided a Kubernetes cluster, Redis instance, and resource metrics collection process.

Reproducing the complete environment locally requires configuring equivalent infrastructure components.

### Deployment Overview

The general deployment workflow consists of:

1. Configuring a Redis instance.
2. Providing a resource metrics collection process.
3. Configuring the serverless function.
4. Creating the required Kubernetes ConfigMaps.
5. Building the application container images.
6. Deploying the serverless runtime.
7. Deploying and exposing the monitoring dashboard.
8. Validating the resource metrics processing pipeline.

### Monitoring Kubernetes Resources

Inspect application resources:

```bash
kubectl get pods
kubectl get deployments
kubectl get services
kubectl get configmaps
```

Inspect application logs:

```bash
kubectl logs <pod-name>
```

Inspect pod configuration and status:

```bash
kubectl describe pod <pod-name>
```

### Inspecting Redis Data

Connect to a Redis instance:

```bash
redis-cli -h <redis-host> -p <redis-port>
```

Retrieve raw monitoring data:

```bash
GET metrics
```

Retrieve processed monitoring data:

```bash
GET <output-key>
```

## Future Improvements

Potential extensions to the platform include:

- Automated unit and integration testing.
- Event-driven function invocation using Redis Streams.
- Historical metrics storage.
- Prometheus and Grafana integration.
- Function execution timeouts.
- Resource limits and execution isolation.
- Structured logging and error handling.
- Automatic scaling of function execution workers.
- Support for multiple independent serverless functions.
- Function versioning and lifecycle management.
- Authentication and access control.
- Local development environment using Docker Compose.
- Automated CI/CD pipelines.

## Academic Context

This project was developed as part of the undergraduate Computer Science program at the Federal University of Minas Gerais (UFMG).

Its primary purpose is to explore the infrastructure behind serverless computing platforms and understand how cloud-native technologies can support configurable function execution, infrastructure monitoring, and distributed data processing.

The project complements the Cloud-Native Music Recommender, which explores microservice architectures, machine learning deployment, and continuous delivery.

## Related Projects

- [Cloud-Native Music Recommender](https://github.com/Samuel-Brisio/cloud-native-music-recommender) — Cloud-native machine learning application integrating Docker, Kubernetes, and GitOps-based continuous delivery.

## Author

**Samuel Brísio**

Computer Science — Federal University of Minas Gerais (UFMG)

[![GitHub](https://img.shields.io/badge/GitHub-Samuel--Brisio-181717?style=flat&logo=github)](https://github.com/Samuel-Brisio)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Samuel_Brísio-0077B5?style=flat&logo=linkedin)](https://www.linkedin.com/in/samuel-brisio/)
