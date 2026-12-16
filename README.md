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
This project is implemented using a monolithic architecture. In the `src`
directory lives a Flask `app` directory with all of the code for the system.
Along with this directory lives the `requirements.txt` file containing all of
the requirements required, and a Dockerfile describing image of the system, and
how the container will be built.

In the project root lives the `docker-compose.yml` file, which is used as the
compose for our containers. Even though we currently only have a single
container, the `docker-compose.yml` file makes it easier to map volumes, or give
environment variables.
