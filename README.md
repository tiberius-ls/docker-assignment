# Docker Assignment: Patient Vitals Tracker

## Student Details

Full Name: Ogbonna Chukwuemeka

GitHub Repository: https://github.com/tiberius-ls/docker-assignment

Docker Hub Repository: https://hub.docker.com/repository/docker/em3kabuilds/vitals-tracker/general

## Application Description

Patient Vitals Tracker is a real-life demonstration web application used to record basic patient vitals. The application allows a user to enter details such as patient name, age, pulse, systolic blood pressure, diastolic blood pressure, temperature, oxygen saturation, and notes.

The application is built with Python Flask and uses a PostgreSQL database to store the records. It is deployed using Docker and Docker Compose.

This project demonstrates:

- Building a simple real-life application
- Containerizing the application using Docker
- Running multiple containers with Docker Compose
- Persisting data using Docker volumes
- Connecting containers using Docker networks
- Pushing a Docker image to Docker Hub
- Making the Docker Hub repository public

This is a demonstration project only and is not intended for real clinical use.

## Project Structure

```text
docker-assignment/
├── README.md
└── vitals-tracker/
    ├── app.py
    ├── requirements.txt
    ├── Dockerfile
    ├── compose.yaml
    ├── README.md
    └── screenshots/
        ├── docker-images.png
        ├── dockerhub-repository.png
        ├── docker-volumes.png
        ├── docker-network.png
        └── docker-compose.png
```

## How to Build and Run

Clone the repository:

```bash
git clone https://github.com/tiberius-ls/docker-assignment.git
cd docker-assignment/vitals-tracker
```

Build the Docker image:

```bash
docker build -t em3kabuilds/vitals-tracker:latest .
```

Start the application using Docker Compose:

```bash
docker compose up -d --build
```

Check the running containers:

```bash
docker compose ps
```

View logs:

```bash
docker compose logs -f
```

Open the application in your browser:

```text
http://localhost:5000
```

If port 5000 is already in use, change the port mapping in `compose.yaml`:

```yaml
ports:
  - "8080:5000"
```

Then open:

```text
http://localhost:8080
```

## How the Docker Volume Works

This project uses a named Docker volume called `postgres-data`.

In the `compose.yaml` file, the PostgreSQL service mounts the volume like this:

```yaml
volumes:
  - postgres-data:/var/lib/postgresql/data
```

PostgreSQL stores its database files inside `/var/lib/postgresql/data` in the database container. By mounting this directory to the Docker volume `postgres-data`, the database files are stored outside the container.

This means the patient vitals data remains available even if the database container is stopped, removed, or restarted.

## How the Containers Communicate

The application uses two containers:

1. The Flask web application container
2. The PostgreSQL database container

Both containers are connected to the same Docker network called `vitals-net`.

In `compose.yaml`:

```yaml
networks:
  - vitals-net
```

The web application connects to the database using the service name `db`:

```yaml
environment:
  DB_HOST: db
  DB_PORT: "5432"
```

Docker Compose provides internal DNS name resolution, so the web container can communicate with the PostgreSQL container using the hostname `db`.

## Services Defined in Docker Compose

Two services are defined in `compose.yaml`.

### 1. web

The `web` service runs the Flask Patient Vitals Tracker application.

It:

- Builds the image from the Dockerfile
- Exposes port 5000
- Connects to PostgreSQL using the hostname `db`
- Uses the Docker network `vitals-net`

### 2. db

The `db` service runs the PostgreSQL database.

It:

- Uses the official `postgres:16-alpine` image
- Stores persistent data using the `postgres-data` Docker volume
- Communicates with the web container through the `vitals-net` network

## Docker Compose Commands

Start the application:

```bash
docker compose up -d
```

Build and start the application:

```bash
docker compose up -d --build
```

Stop the application:

```bash
docker compose down
```

Stop the application and remove volumes:

```bash
docker compose down -v
```

Check service status:

```bash
docker compose ps
```

View logs:

```bash
docker compose logs -f
```

Check images used by Docker Compose:

```bash
docker compose images
```

## Push Image to Docker Hub

Login to Docker Hub:

```bash
docker login
```

Build the image:

```bash
docker build -t em3kabuilds/vitals-tracker:latest .
```

Push the image to Docker Hub:

```bash
docker push em3kabuilds/vitals-tracker:latest
```

## Screenshots

The following screenshots are included in the `screenshots/` folder:

| Screenshot | Description |
|---|---|
| `docker-images.png` | Shows the built Docker image in the terminal |
| `dockerhub-repository.png` | Shows the public Docker Hub repository |
| `docker-volumes.png` | Shows the Docker volume used for persistent storage |
| `docker-network.png` | Shows the Docker network used by the containers |
| `docker-compose.png` | Shows Docker Compose services and containers running |
