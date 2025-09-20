#!/usr/bin/env python3
"""
Offshore Proxy Server

This server runs offshore and maintains a persistent TCP connection with the ship proxy.
It receives serialized HTTP requests, forwards them to target servers, and sends responses back.
"""

import socket
import threading
import struct
import http.client
import ssl
import logging
from urllib.parse import urlparse

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class OffshoreProxyServer:
    def __init__(self, host='0.0.0.0', port=9999):
        self.host = host
        self.port = port
        self.server_socket = None
        self.running = False
        
    def start(self):
        """Start the offshore proxy server"""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(1)
        self.running = True
        
        logger.info(f"Offshore proxy server listening on {self.host}:{self.port}")
        
        try:
            while self.running:
                conn, addr = self.server_socket.accept()
                logger.info(f"Accepted connection from {addr}")
                
                # Handle the connection in a separate thread
                client_thread = threading.Thread(
                    target=self.handle_client_connection,
                    args=(conn, addr),
                    daemon=True
                )
                client_thread.start()
                
        except KeyboardInterrupt:
            logger.info("Shutting down server...")
        finally:
            self.stop()
    
    def stop(self):
        """Stop the server"""
        self.running = False
        if self.server_socket:
            self.server_socket.close()
    
    def handle_client_connection(self, conn, addr):
        """Handle a client connection from the ship proxy"""
        try:
            while True:
                # Read message header (5 bytes: 4 bytes length + 1 byte type)
                header = conn.recv(5)
                if not header:
                    logger.info(f"Connection closed by {addr}")
                    break
                
                if len(header) < 5:
                    logger.error(f"Incomplete header from {addr}")
                    break
                
                # Parse header
                length = struct.unpack('>I', header[:4])[0]  # Big-endian 32-bit unsigned int
                msg_type = header[4]
                
                # Read payload
                payload = b''
                while len(payload) < length:
                    chunk = conn.recv(length - len(payload))
                    if not chunk:
                        logger.error(f"Connection closed while reading payload from {addr}")
                        return
                    payload += chunk
                
                logger.info(f"Received message from {addr}: type={msg_type}, length={length}")
                
                if msg_type == 0:  # Request
                    response = self.process_request(payload)
                    if response:
                        self.send_message(conn, 1, response)  # Type 1 = Response
                else:
                    logger.warning(f"Unknown message type: {msg_type}")
                    
        except Exception as e:
            logger.error(f"Error handling connection from {addr}: {e}")
        finally:
            conn.close()
            logger.info(f"Connection to {addr} closed")
    
    def process_request(self, request_data):
        """Process an HTTP request and return the response"""
        try:
            # Parse the raw HTTP request
            request_str = request_data.decode('utf-8', errors='ignore')
            lines = request_str.split('\r\n')
            
            if not lines:
                return self.create_error_response(400, "Bad Request")
            
            # Parse request line
            request_line = lines[0]
            parts = request_line.split(' ')
            if len(parts) < 3:
                return self.create_error_response(400, "Bad Request")
            
            method = parts[0]
            url = parts[1]
            version = parts[2]
            
            logger.info(f"Processing {method} request to {url}")
            
            # Handle CONNECT method for HTTPS tunneling
            if method == 'CONNECT':
                return self.handle_connect_request(request_data, url)
            
            # Parse headers
            headers = {}
            body_start = 0
            for i, line in enumerate(lines[1:], 1):
                if line == '':
                    body_start = i + 1
                    break
                if ':' in line:
                    key, value = line.split(':', 1)
                    headers[key.strip()] = value.strip()
            
            # Get body if present
            body = '\r\n'.join(lines[body_start:]) if body_start < len(lines) else ''
            
            # Forward the request
            return self.forward_http_request(method, url, headers, body, version)
            
        except Exception as e:
            logger.error(f"Error processing request: {e}")
            return self.create_error_response(500, "Internal Server Error")
    
    def handle_connect_request(self, request_data, url):
        """Handle CONNECT method for HTTPS tunneling"""
        try:
            # Parse the CONNECT URL (host:port)
            if ':' in url:
                host, port = url.split(':', 1)
                port = int(port)
            else:
                host = url
                port = 443
            
            logger.info(f"Establishing CONNECT tunnel to {host}:{port}")
            
            # Create connection to target server
            target_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            target_sock.settimeout(30)
            target_sock.connect((host, port))
            
            # Wrap in SSL if needed
            try:
                target_sock = ssl.wrap_socket(target_sock)
            except:
                pass  # Not HTTPS or SSL wrap failed
            
            # Send 200 Connection Established response
            response = b'HTTP/1.1 200 Connection Established\r\n\r\n'
            
            return response
            
        except Exception as e:
            logger.error(f"Error establishing CONNECT tunnel: {e}")
            return self.create_error_response(502, "Bad Gateway")
    
    def forward_http_request(self, method, url, headers, body, version):
        """Forward HTTP request to target server"""
        try:
            # Parse URL
            parsed_url = urlparse(url if url.startswith('http') else f'http://{url}')
            host = parsed_url.hostname
            port = parsed_url.port or (443 if parsed_url.scheme == 'https' else 80)
            path = parsed_url.path or '/'
            if parsed_url.query:
                path += '?' + parsed_url.query
            
            # Create connection
            if parsed_url.scheme == 'https':
                conn = http.client.HTTPSConnection(host, port, timeout=30)
            else:
                conn = http.client.HTTPConnection(host, port, timeout=30)
            
            # Prepare headers (remove proxy-specific headers)
            forward_headers = {}
            for key, value in headers.items():
                if key.lower() not in ['proxy-connection', 'proxy-authorization']:
                    forward_headers[key] = value
            
            # Make request
            conn.request(method, path, body, forward_headers)
            response = conn.getresponse()
            
            # Read response
            response_data = response.read()
            
            # Build response string
            response_str = f"{version} {response.status} {response.reason}\r\n"
            for header, value in response.getheaders():
                response_str += f"{header}: {value}\r\n"
            response_str += "\r\n"
            
            # Add response body
            full_response = response_str.encode('utf-8') + response_data
            
            conn.close()
            return full_response
            
        except Exception as e:
            logger.error(f"Error forwarding request: {e}")
            return self.create_error_response(502, "Bad Gateway")
    
    def create_error_response(self, status_code, reason):
        """Create an error response"""
        response = f"HTTP/1.1 {status_code} {reason}\r\n"
        response += "Content-Type: text/plain\r\n"
        response += f"Content-Length: {len(reason)}\r\n"
        response += "\r\n"
        response += reason
        return response.encode('utf-8')
    
    def send_message(self, conn, msg_type, payload):
        """Send a message over the connection"""
        try:
            # Create header: 4 bytes length + 1 byte type
            header = struct.pack('>I', len(payload)) + struct.pack('B', msg_type)
            conn.sendall(header + payload)
            logger.info(f"Sent message: type={msg_type}, length={len(payload)}")
        except Exception as e:
            logger.error(f"Error sending message: {e}")

def main():
    """Main function to run the offshore proxy server"""
    server = OffshoreProxyServer()
    try:
        server.start()
    except KeyboardInterrupt:
        logger.info("Server interrupted by user")
    finally:
        server.stop()

if __name__ == "__main__":
    main()

