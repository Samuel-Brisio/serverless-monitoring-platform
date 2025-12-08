FROM python:3.9-slim-bullseye

# Set the working directory in the container.
WORKDIR /app

COPY Dashbord.py /app/Dashbord.py 
COPY requirements.txt /app/requirements.txt 

# RUN apt update && apt install -y vim
RUN pip install --no-cache-dir -r requirements.txt

# Run the application.
# CMD ["python3", "app.py"]

# Expose the port that the application listens on.
EXPOSE 50027