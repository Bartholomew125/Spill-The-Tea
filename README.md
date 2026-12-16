# Spill-The-Tea

# What is it?
This is a service for a community hub called Spill The Tea where people can post
and read about tea recipes.

# Who is it for?
It is for people who want a cleaner, more modern solution to sharing their tea
recipes, and browsing new and exciting tea recipes.

# How do i run it?
## Setup
Simply clone, or copy this repository to your local machine.

## Dependencies
All you need is docker. For mac and windows, it is recommended to use Docker
Desktop, and for Linux you can start docker using systemctl.
```
systemctl start docker
```

## Running the system
When docker is running, simply go to the root of this project and run
```
docker compose up --build
```

# Documentation

## Structure
This project is implemented using a microservice architecture. Each services
lives in their own directory in the `services` directory. Within each service is
a Flask `app` directory with the code for that service. Along with this
directory lives the `requirements.txt` file containing the requirements required
for that service, and a Dockerfile describing how this service should be
created.

In the project root lives the `docker-compose.yml` file describing each service,
and how it is built.
