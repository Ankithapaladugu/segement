FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Copy the server script
COPY proxy_server.py .

# Expose the port
EXPOSE 9999

# Run the server
CMD ["python", "proxy_server.py"]

