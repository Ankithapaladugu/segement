# Cruise Ship Proxy System

A cost-cutting proxy system that minimizes satellite internet costs by reusing a single TCP connection for all outbound HTTP/HTTPS requests from the cruise ship.

## System Overview

This system consists of two main components:

1. **Offshore Proxy Server**: Runs remotely, receives serialized requests over a persistent TCP connection, forwards them to target internet servers, and sends responses back.

2. **Ship Proxy Client**: Runs on the ship, accepts HTTP proxy connections from browsers/tools on port 8080, queues incoming requests, and forwards them sequentially over a single persistent TCP connection to the offshore proxy server.

## Architecture

```
Browser/Client → Ship Proxy (Port 8080) → Offshore Proxy (Port 9999) → Internet
```

- All requests are processed sequentially (one by one) to ensure reliability over potentially unstable satellite links
- The TCP connection between ship and offshore proxy is kept open indefinitely
- Supports all HTTP methods (GET, POST, PUT, DELETE, etc.) and HTTPS via CONNECT tunneling

## Quick Start

### Option 1: Using Docker Compose (Recommended)

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd segements
   ```

2. **Build and run both services**:
   ```bash
   docker-compose up --build
   ```

3. **Test the proxy**:
   ```bash
   # Test HTTP request
   curl -x http://localhost:8080 http://httpforever.com/
   
   # Test HTTPS request
   curl -x http://localhost:8080 https://example.com/
   
   # Test POST request
   curl -x http://localhost:8080 -X POST -d "test data" http://httpbin.org/post
   ```

### Option 2: Running Locally

#### Windows
1. **Start both services**:
   ```cmd
   start_services.bat
   ```

2. **Test the proxy**:
   ```cmd
   # Test with Python
   python simple_test.py
   
   # Test with curl
   curl.exe -x http://localhost:8080 http://httpforever.com/
   ```

#### Linux/Mac
1. **Start offshore proxy server** (in one terminal):
   ```bash
   cd server
   python3 proxy_server.py
   ```

2. **Start ship proxy client** (in another terminal):
   ```bash
   cd client
   python3 proxy_client.py --offshore-host=localhost --offshore-port=9999
   ```

3. **Test the proxy**:
   ```bash
   # Test with Python
   python3 simple_test.py
   
   # Test with curl
   curl -x http://localhost:8080 http://httpforever.com/
   ```

## Manual Docker Setup

### Run Offshore Proxy Server

```bash
# Build the server image
docker build -t offshore-proxy ./server

# Run the server
docker run -p 9999:9999 --name offshore-proxy offshore-proxy
```

### Run Ship Proxy Client

```bash
# Build the client image
docker build -t ship-proxy ./client

# Run the client (replace localhost with actual offshore server IP)
docker run -p 8080:8080 -e OFFSHORE_HOST=localhost -e OFFSHORE_PORT=9999 --name ship-proxy ship-proxy
```

## Testing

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

### Multiple Requests Test
```bash
# Test sequential processing with multiple requests
curl -x http://localhost:8080 http://httpforever.com/ &
curl -x http://localhost:8080 http://httpforever.com/ &
curl -x http://localhost:8080 http://httpforever.com/ &
wait
```

### Different HTTP Methods
```bash
# GET request
curl -x http://localhost:8080 http://httpbin.org/get

# POST request
curl -x http://localhost:8080 -X POST -d "test data" http://httpbin.org/post

# PUT request
curl -x http://localhost:8080 -X PUT -d "update data" http://httpbin.org/put

# DELETE request
curl -x http://localhost:8080 -X DELETE http://httpbin.org/delete
```

## Browser Configuration

To use the proxy in your browser:

1. **Chrome/Edge**: Go to Settings → Advanced → System → Open proxy settings
2. **Firefox**: Go to Settings → Network Settings → Manual proxy configuration
3. Set HTTP Proxy to `localhost:8080`
4. Set HTTPS Proxy to `localhost:8080` (or use the same as HTTP)

## Development

### Running Locally (without Docker)

1. **Start the offshore proxy server**:
   ```bash
   cd server
   python proxy_server.py
   ```

2. **Start the ship proxy client**:
   ```bash
   cd client
   python proxy_client.py --offshore-host=localhost --offshore-port=9999
   ```

### Project Structure

```
segements/
├── server/
│   ├── proxy_server.py    # Offshore proxy server
│   └── Dockerfile         # Server Docker configuration
├── client/
│   ├── proxy_client.py    # Ship proxy client
│   └── Dockerfile         # Client Docker configuration
├── docker-compose.yml     # Docker Compose configuration
├── requirements.txt       # Python dependencies (none required)
└── README.md             # This file
```

## Communication Protocol

The system uses a custom binary protocol over TCP:

- **Message Format**: 4 bytes (payload length) + 1 byte (message type) + payload
- **Message Types**: 0 = Request, 1 = Response
- **Sequential Processing**: All requests are queued and processed one at a time

## Features

- ✅ HTTP/HTTPS support
- ✅ All HTTP methods (GET, POST, PUT, DELETE, etc.)
- ✅ HTTPS tunneling via CONNECT method
- ✅ Sequential request processing
- ✅ Persistent TCP connection
- ✅ Request queuing
- ✅ Error handling and reconnection
- ✅ Docker containerization
- ✅ Cross-platform compatibility (Windows, Mac, Linux)

## Limitations

- HTTPS tunneling is simplified (full bidirectional tunneling not implemented)
- No authentication or security features
- Basic error handling
- Single TCP connection (no failover)

## Troubleshooting

### Connection Issues
- Ensure the offshore proxy server is running and accessible
- Check firewall settings for ports 8080 and 9999
- Verify the OFFSHORE_HOST environment variable is correct

### Performance
- Requests are processed sequentially, so multiple concurrent requests will be queued
- This is by design to ensure reliability over satellite connections

### Logs
- Both components log to stdout
- Use `docker logs <container-name>` to view logs

## License

This project is created for educational and demonstration purposes.
