FROM --platform=linux/amd64 python:3.10

# Prevent Python from writing .pyc files and buffering stdout/stderr
ENV PYTHONUNBUFFERED=1

# Set the working directory
WORKDIR /app

# Copy the requirements file into the container. Install the dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code into the container
COPY . /app

# # Set environment variables
# ENV PORT=8000

# # Expose the port the app runs on
# EXPOSE 8000

# # Command to run the application
# RUN python ./backend/manage.py runserver 0.0.0.0:8000

