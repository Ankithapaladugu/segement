FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Copy the client script
COPY proxy_client.py .

# Expose the port
EXPOSE 8080

# Set environment variables with defaults
ENV OFFSHORE_HOST=localhost
ENV OFFSHORE_PORT=9999
ENV LOCAL_PORT=8080

# Run the client
CMD ["python", "proxy_client.py", "--offshore-host=${OFFSHORE_HOST}", "--offshore-port=${OFFSHORE_PORT}", "--local-port=${LOCAL_PORT}"]

