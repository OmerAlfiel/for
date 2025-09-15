# Simple TCP Echo Server
# University Assignment - Network Programming  
# Student: Ahmed Ibrahim

import socket

# Simple echo server class
class SimpleTCPEcho:
    def __init__(self, host='localhost', port=8888):
        # Basic server setup
        self.host = host
        self.port = port
        
        print(f"Starting TCP echo server on {self.host}:{self.port}")
    
    def handle_client(self, connection, address):
        # Handle single client connection
        print(f"New connection from {address}")
        
        try:
            # Send welcome message
            welcome_msg = "Welcome to Simple TCP Echo Server!\nType messages to echo back, 'quit' to exit.\n"
            connection.send(welcome_msg.encode())
            
            # Handle client messages
            while True:
                try:
                    # Receive data from client
                    data = connection.recv(1024).decode().strip()
                    
                    if not data:
                        print("Client disconnected (no data)")
                        break
                    
                    # Check for quit command
                    if data.lower() == 'quit':
                        print("Client requested to quit")
                        goodbye_msg = "Goodbye!\n"
                        connection.send(goodbye_msg.encode())
                        break
                    
                    # Echo the message back
                    echo_msg = f"Echo: {data}\n"
                    connection.send(echo_msg.encode())
                    print(f"Echoed: {data}")
                
                except Exception as e:
                    print(f"Error receiving data: {e}")
                    break
        
        except Exception as e:
            print(f"Error with client {address}: {e}")
        
        finally:
            # Clean up connection
            try:
                connection.close()
            except:
                pass
            print(f"Connection closed: {address}")
    
    def start_server(self):
        # Start the echo server
        try:
            # Create socket
            server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            
            # Bind and listen
            server_socket.bind((self.host, self.port))
            server_socket.listen(1)  # Only 1 connection at a time
            
            print(f"TCP echo server started on {self.host}:{self.port}")
            print("Waiting for connection... (Press Ctrl+C to stop)")
            print("-" * 40)
            
            while True:
                try:
                    # Accept connection (blocks until client connects)
                    client_socket, address = server_socket.accept()
                    
                    # Handle this client (one at a time)
                    self.handle_client(client_socket, address)
                    
                    print("Ready for next connection...")
                
                except KeyboardInterrupt:
                    print("\nShutting down server...")
                    break
                except Exception as e:
                    print(f"Error accepting connection: {e}")
        
        except Exception as e:
            print(f"Server error: {e}")
        
        finally:
            # Clean shutdown
            try:
                server_socket.close()
            except:
                pass
            print("TCP echo server stopped")

def main():
    # Main function - start the server
    print("=" * 40)
    print("Simple TCP Echo Server")
    print("University Assignment - Ahmed from Sudan")
    print("=" * 40)
    
    # Get server configuration
    host = input("Server host (Enter for localhost): ").strip() or 'localhost'
    
    try:
        port_input = input("Server port (Enter for 8888): ").strip()
        port = int(port_input) if port_input else 8888
    except:
        print("Invalid port, using 8888")
        port = 8888
    
    # Create and start server
    server = SimpleTCPEcho(host=host, port=port)
    
    try:
        server.start_server()
    except KeyboardInterrupt:
        print("\nServer interrupted by user")
    except Exception as e:
        print(f"Server error: {e}")

if __name__ == "__main__":
    main()
