# Online2048
## Backend README

This file should helps you understanding the backend of this project.

## Backend presentation

This backend has been developed using PyCharm IDE from JetBrains.

The backend language is Python 3.11, all requests are made thanks Flask and the OpenAPI docs is created with Flasgger.

## Project Setup

### Setting up the virtual environment

```sh
python3.11 -m venv .venv
```

### Installing librairies

```sh
pip install -r requirements.txt
```
### Running the backend for Production

```sh
python -m flask run --port=5001 --debug  
```

## Stack backend

The backend is based on the following technologies:

- Python 3.11
- Flask 3.1.3
- Flasgger 0.9.7.1