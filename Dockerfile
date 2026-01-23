
FROM python:3.9-slim

# working directory inside the container
WORKDIR /app

# Copying requirements and installing dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the app code
COPY . .

# Expose the gRPC port
EXPOSE 50051

# Command to run the server
CMD ["python", "src/server.py"]