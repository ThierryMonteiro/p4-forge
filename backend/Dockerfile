# Stage 1: The "builder" stage - where we install dependencies
FROM python:3.11-slim-bullseye AS builder

# Set the working directory
WORKDIR /app

# Set up a virtual environment for clean dependency management
ENV VIRTUAL_ENV=/opt/venv
RUN python -m venv $VIRTUAL_ENV
ENV PATH="$VIRTUAL_ENV/bin:$PATH"

# Copy and install dependencies first to leverage Docker's layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ---

# Stage 2: The "runtime" stage - the final, smaller image
FROM python:3.11-slim-bullseye

# Set the working directory
WORKDIR /app

# Copy the virtual environment from the builder stage
COPY --from=builder /opt/venv /opt/venv

# Copy the application code into the container
COPY ./app ./app

# Activate the virtual environment by setting the PATH
ENV PATH="/opt/venv/bin:$PATH"

# Expose the port the app runs on
EXPOSE 8000

# Command to run the application in production
# The docker-compose.yml file will override this for development to enable --reload
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]