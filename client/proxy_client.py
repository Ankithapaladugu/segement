#!/usr/bin/env python3
"""
Ship Proxy Client

This client runs on the ship and accepts HTTP proxy requests on port 8080.
It queues incoming requests and forwards them sequentially over a single
persistent TCP connection to the offshore proxy server.
"""

import socket
import threading
import struct
import queue
import time
import logging
import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class RequestItem:
    """Represents a queued request"""
    def __init__(self, handler, request_data):
        self.handler = handler
        self.request_data = request_data
        self.response_event = threading.Event()
        self.response_data = None
        self.error = None

class ShipProxyClient:
    def __init__(self, offshore_host, offshore_port=9999, local_port=8080):
        self.offshore_host = offshore_host
        self.offshore_port = offshore_port
        self.local_port = local_port
        self.request_queue = queue.Queue()
        self.tcp_socket = None
        self.tcp_lock = threading.Lock()
        self.running = False
        self.worker_thread = None
        
    def start(self):
        """Start the ship proxy client"""
        self.running = True
        
        # Start the TCP connection worker
        self.worker_thread = threading.Thread(target=self.tcp_worker, daemon=True)
        self.worker_thread.start()
        
        # Start the HTTP proxy server
        self.start_http_proxy()
    
    def stop(self):
        """Stop the ship proxy client"""
        self.running = False
        if self.tcp_socket:
            self.tcp_socket.close()
    
    def tcp_worker(self):
        """Worker thread that maintains TCP connection and processes requests"""
        while self.running:
            try:
                # Connect to offshore server
                self.tcp_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.tcp_socket.settimeout(30)
                self.tcp_socket.connect((self.offshore_host, self.offshore_port))
                logger.info(f"Connected to offshore server at {self.offshore_host}:{self.offshore_port}")
                
                # Process requests from queue
                while self.running:
                    try:
                        # Get next request (blocking with timeout)
                        request_item = self.request_queue.get(timeout=1.0)
                        
                        with self.tcp_lock:
                            # Send request to offshore server
                            self.send_message(0, request_item.request_data)
                            
                            # Read response
                            response_data = self.read_message()
                            
                        # Set response and notify waiting thread
                        request_item.response_data = response_data
                        request_item.response_event.set()
                        
                        self.request_queue.task_done()
                        
                    except queue.Empty:
                        continue
                    except Exception as e:
                        logger.error(f"Error processing request: {e}")
                        if 'request_item' in locals():
                            request_item.error = e
                            request_item.response_event.set()
                        break
                        
            except Exception as e:
                logger.error(f"TCP connection error: {e}")
                if self.tcp_socket:
                    self.tcp_socket.close()
                    self.tcp_socket = None
                
                # Wait before reconnecting
                if self.running:
                    logger.info("Reconnecting in 5 seconds...")
                    time.sleep(5)
    
    def send_message(self, msg_type, payload):
        """Send a message over the TCP connection"""
        header = struct.pack('>I', len(payload)) + struct.pack('B', msg_type)
        self.tcp_socket.sendall(header + payload)
        logger.info(f"Sent message: type={msg_type}, length={len(payload)}")
    
    def read_message(self):
        """Read a message from the TCP connection"""
        # Read header
        header = self.tcp_socket.recv(5)
        if not header or len(header) < 5:
            raise ConnectionError("Connection closed or incomplete header")
        
        length = struct.unpack('>I', header[:4])[0]
        msg_type = header[4]
        
        # Read payload
        payload = b''
        while len(payload) < length:
            chunk = self.tcp_socket.recv(length - len(payload))
            if not chunk:
                raise ConnectionError("Connection closed while reading payload")
            payload += chunk
        
        logger.info(f"Received message: type={msg_type}, length={length}")
        return payload
    
    def queue_request(self, handler, request_data):
        """Queue a request for processing"""
        request_item = RequestItem(handler, request_data)
        self.request_queue.put(request_item)
        
        # Wait for response
        request_item.response_event.wait(timeout=30)
        
        if request_item.error:
            raise request_item.error
        
        if request_item.response_data is None:
            raise TimeoutError("Request timed out")
        
        return request_item.response_data
    
    def start_http_proxy(self):
        """Start the HTTP proxy server"""
        class ProxyHandler(BaseHTTPRequestHandler):
            def __init__(self, *args, **kwargs):
                self.proxy_client = None
                super().__init__(*args, **kwargs)
            
            def log_message(self, format, *args):
                logger.info(f"{self.address_string()} - {format % args}")
            
            def do_GET(self):
                self.handle_request()
            
            def do_POST(self):
                self.handle_request()
            
            def do_PUT(self):
                self.handle_request()
            
            def do_DELETE(self):
                self.handle_request()
            
            def do_HEAD(self):
                self.handle_request()
            
            def do_OPTIONS(self):
                self.handle_request()
            
            def do_PATCH(self):
                self.handle_request()
            
            def do_CONNECT(self):
                self.handle_connect()
            
            def handle_request(self):
                """Handle regular HTTP requests"""
                try:
                    # Get the full request
                    request_data = self.get_full_request()
                    
                    # Queue the request
                    response_data = self.proxy_client.queue_request(self, request_data)
                    
                    # Parse and send response
                    self.send_response_data(response_data)
                    
                except Exception as e:
                    logger.error(f"Error handling request: {e}")
                    self.send_error(502, "Bad Gateway")
            
            def handle_connect(self):
                """Handle CONNECT method for HTTPS tunneling"""
                try:
                    # Get the full request
                    request_data = self.get_full_request()
                    
                    # Queue the request
                    response_data = self.proxy_client.queue_request(self, request_data)
                    
                    # Parse response
                    response_str = response_data.decode('utf-8', errors='ignore')
                    lines = response_str.split('\r\n')
                    
                    if lines[0].startswith('HTTP/1.1 200'):
                        # Send 200 response to client
                        self.send_response(200, "Connection Established")
                        self.end_headers()
                        
                        # Start tunneling
                        self.tunnel_data()
                    else:
                        # Send error response
                        self.send_error(502, "Bad Gateway")
                        
                except Exception as e:
                    logger.error(f"Error handling CONNECT: {e}")
                    self.send_error(502, "Bad Gateway")
            
            def get_full_request(self):
                """Get the full raw HTTP request"""
                # Get request line
                request_line = f"{self.command} {self.path} {self.request_version}\r\n"
                
                # Get headers
                headers = ""
                for header, value in self.headers.items():
                    headers += f"{header}: {value}\r\n"
                
                # Get body if present
                content_length = int(self.headers.get('Content-Length', 0))
                body = ""
                if content_length > 0:
                    body = self.rfile.read(content_length).decode('utf-8', errors='ignore')
                
                # Combine all parts
                full_request = request_line + headers + "\r\n" + body
                return full_request.encode('utf-8')
            
            def send_response_data(self, response_data):
                """Send response data to client"""
                try:
                    response_str = response_data.decode('utf-8', errors='ignore')
                    lines = response_str.split('\r\n')
                    
                    # Parse status line
                    status_line = lines[0]
                    parts = status_line.split(' ', 2)
                    if len(parts) >= 3:
                        version = parts[0]
                        status_code = int(parts[1])
                        reason = parts[2]
                        
                        # Send status
                        self.send_response(status_code, reason)
                        
                        # Parse and send headers
                        header_end = 0
                        for i, line in enumerate(lines[1:], 1):
                            if line == '':
                                header_end = i + 1
                                break
                            if ':' in line:
                                key, value = line.split(':', 1)
                                self.send_header(key.strip(), value.strip())
                        
                        self.end_headers()
                        
                        # Send body
                        if header_end < len(lines):
                            body = '\r\n'.join(lines[header_end:])
                            self.wfile.write(body.encode('utf-8'))
                        
                except Exception as e:
                    logger.error(f"Error sending response: {e}")
                    self.send_error(500, "Internal Server Error")
            
            def tunnel_data(self):
                """Tunnel data between client and target server"""
                # This is a simplified implementation
                # In a real implementation, you'd need to handle the bidirectional tunneling
                # For now, we'll just close the connection
                logger.info("Tunneling not fully implemented - closing connection")
        
        # Create handler class with proxy client reference
        class HandlerWithProxy(ProxyHandler):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.proxy_client = self.server.proxy_client
        
        # Create and start server
        server = HTTPServer(('0.0.0.0', self.local_port), HandlerWithProxy)
        server.proxy_client = self
        
        logger.info(f"Ship proxy listening on port {self.local_port}")
        
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            logger.info("Shutting down HTTP proxy server...")
        finally:
            server.shutdown()

def main():
    """Main function to run the ship proxy client"""
    parser = argparse.ArgumentParser(description='Ship Proxy Client')
    parser.add_argument('--offshore-host', required=True, help='Offshore proxy server host')
    parser.add_argument('--offshore-port', type=int, default=9999, help='Offshore proxy server port')
    parser.add_argument('--local-port', type=int, default=8080, help='Local proxy port')
    
    args = parser.parse_args()
    
    client = ShipProxyClient(args.offshore_host, args.offshore_port, args.local_port)
    
    try:
        client.start()
    except KeyboardInterrupt:
        logger.info("Client interrupted by user")
    finally:
        client.stop()

if __name__ == "__main__":
    main()

