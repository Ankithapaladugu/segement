# Deployment Guide

## Docker Commands

### Build and Run with Docker Compose
```bash
# Build and start both services
docker-compose up --build

# Run in background
docker-compose up --build -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Manual Docker Commands

#### Build Images
```bash
# Build offshore proxy server
docker build -t offshore-proxy ./server

# Build ship proxy client
docker build -t ship-proxy ./client
```

#### Run Containers
```bash
# Run offshore proxy server
docker run -p 9999:9999 --name offshore-proxy offshore-proxy

# Run ship proxy client (replace localhost with actual offshore server IP)
docker run -p 8080:8080 -e OFFSHORE_HOST=localhost -e OFFSHORE_PORT=9999 --name ship-proxy ship-proxy
```

## Local Development Commands

### Windows
```cmd
# Start both services
start_services.bat

# Test the system
python simple_test.py

# Test with curl
curl.exe -x http://localhost:8080 http://httpforever.com/
```

### Linux/Mac
```bash
# Terminal 1: Start offshore proxy server
cd server && python3 proxy_server.py

# Terminal 2: Start ship proxy client
cd client && python3 proxy_client.py --offshore-host=localhost --offshore-port=9999

# Terminal 3: Test the system
python3 simple_test.py

# Test with curl
curl -x http://localhost:8080 http://httpforever.com/
```

## Testing Commands

### Basic HTTP Test
```bash
# Linux/Mac
curl -x http://localhost:8080 http://httpforever.com/

# Windows
curl.exe -x http://localhost:8080 http://httpforever.com/
```

### HTTPS Test
```bash
# Linux/Mac
curl -x http://localhost:8080 https://example.com/

# Windows
curl.exe -x http://localhost:8080 https://example.com/
```

### POST Request Test
```bash
# Linux/Mac
curl -x http://localhost:8080 -X POST -d "test data" http://httpbin.org/post

# Windows
curl.exe -x http://localhost:8080 -X POST -d "test data" http://httpbin.org/post
```

### Multiple Requests Test (Sequential Processing)
```bash
# Start multiple requests simultaneously to test queuing
curl -x http://localhost:8080 http://httpforever.com/ &
curl -x http://localhost:8080 http://httpforever.com/ &
curl -x http://localhost:8080 http://httpforever.com/ &
wait
```

## Port Configuration

- **Ship Proxy Client**: Port 8080 (HTTP proxy port)
- **Offshore Proxy Server**: Port 9999 (TCP connection port)

## Environment Variables

### Ship Proxy Client
- `OFFSHORE_HOST`: Hostname/IP of the offshore proxy server (default: localhost)
- `OFFSHORE_PORT`: Port of the offshore proxy server (default: 9999)
- `LOCAL_PORT`: Local proxy port (default: 8080)

## Troubleshooting

### Check if services are running
```bash
# Check ports
netstat -an | grep :8080
netstat -an | grep :9999

# Check Docker containers
docker ps
```

### View logs
```bash
# Docker Compose
docker-compose logs -f

# Individual containers
docker logs offshore-proxy
docker logs ship-proxy
```

### Common Issues
1. **Port already in use**: Change ports in docker-compose.yml or use different ports
2. **Connection refused**: Ensure offshore proxy is running before starting ship proxy
3. **Docker not found**: Install Docker Desktop or use local Python execution
4. **Permission denied**: Run with appropriate permissions or use sudo (Linux/Mac)


