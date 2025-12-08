FROM python:3.9-slim-bullseye

# Set the working directory in the container.
WORKDIR /app

COPY requirements.txt /app/requirements.txt 
# RUN apt update && apt install -y vim
RUN pip install --no-cache-dir -r requirements.txt

COPY Awesome_runtime.py /app/Awesome_runtime.py 

# Run the application.
# CMD ["python3", "Awesome_runtime.py"]

# Expose the port that the application listens on.
# EXPOSE 50027