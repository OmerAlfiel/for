# Simple Multi-Client Echo Server
# University Assignment - Network Programming  
# Student: Ahmed Ibrahim

import socket
import threading
import json
from datetime import datetime

# Simple echo server class that handles multiple clients
class EchoServer:
    def __init__(self, host='localhost', port=9999):
        # Basic server setup
        self.host = host
        self.port = port
        
        # Keep track of connected clients
        self.connected_clients = {}
        # Single lock for thread-safe client management
        self.lock = threading.Lock()
        
        print(f"Starting echo server on {self.host}:{self.port}")
    
    def broadcast_to_all(self, message, sender_id):
        """Broadcast message to all connected clients except sender."""
        time_now = datetime.now().strftime("%H:%M:%S")
        full_message = f"[{time_now}] Client-{sender_id}: {message}"
        
        # Get snapshot of clients to avoid holding lock during send
        with self.lock:
            recipients = [(client_id, conn) for client_id, conn in self.connected_clients.items() 
                         if client_id != sender_id]
        
        # Send to all clients outside the lock
        failed_clients = []
        for client_id, connection in recipients:
            try:
                msg_data = {'type': 'broadcast', 'content': full_message}
                connection.send((json.dumps(msg_data) + '\n').encode())
            except Exception:
                failed_clients.append(client_id)
        
        # Remove failed clients
        for client_id in failed_clients:
            self.remove_client(client_id)
        
        # Track the broadcast
        if recipients:
            print(f"Broadcast from Client-{sender_id} to {len(recipients)} clients: {message}")
    
    def echo_to_sender(self, message, connection, client_id):
        """Echo message back to the sender."""
        try:
            echo_msg = f"Echo: {message}"
            msg_data = {'type': 'echo', 'content': echo_msg}
            connection.send((json.dumps(msg_data) + '\n').encode())
            print(f"Echoed to Client-{client_id}: {message}")
        except Exception:
            self.remove_client(client_id)
    
    def add_client(self, client_id, connection, address):
        """Add new client and announce to all."""
        with self.lock:
            self.connected_clients[client_id] = connection
        
        print(f"Client-{client_id} connected from {address}")
        self.send_system_message(f"Client-{client_id} joined the server")
    
    def remove_client(self, client_id):
        """Remove client and announce to others."""
        removed = False
        with self.lock:
            if client_id in self.connected_clients:
                del self.connected_clients[client_id]
                removed = True
        
        if removed:
            print(f"Client-{client_id} disconnected")
            self.send_system_message(f"Client-{client_id} left the server")
    
    def send_system_message(self, message):
        """Send system message to all connected clients."""
        time_now = datetime.now().strftime("%H:%M:%S")
        system_msg = f"[{time_now}] SYSTEM: {message}"
        
        # Get snapshot of all clients
        with self.lock:
            recipients = list(self.connected_clients.items())
        
        # Send to all clients
        failed_clients = []
        for client_id, connection in recipients:
            try:
                msg_data = {'type': 'system', 'content': system_msg}
                connection.send((json.dumps(msg_data) + '\n').encode())
            except Exception:
                failed_clients.append(client_id)
        
        # Clean up failed connections
        for client_id in failed_clients:
            with self.lock:
                if client_id in self.connected_clients:
                    del self.connected_clients[client_id]
    
    def handle_client(self, connection, address, client_id):
        """Handle individual client connection."""
        try:
            print(f"New connection from {address} assigned ID: {client_id}")
            
            # Send welcome message
            welcome = {
                'type': 'welcome', 
                'content': f'Welcome! You are Client-{client_id}. Type messages to echo or broadcast.'
            }
            connection.send((json.dumps(welcome) + '\n').encode())
            
            # Add client to active list
            self.add_client(client_id, connection, address)
            
            # Send usage instructions
            instructions = {
                'type': 'info',
                'content': 'Commands: /broadcast <message> (to all), /clients (list), /quit (exit)'
            }
            connection.send((json.dumps(instructions) + '\n').encode())
            
            # Handle client messages
            while True:
                try:
                    data = connection.recv(1024).decode().strip()
                    if not data:
                        break
                    
                    # Handle quit command
                    if data.lower() == '/quit':
                        break
                    
                    # Handle list clients command
                    elif data.lower() == '/clients':
                        with self.lock:
                            client_list = list(self.connected_clients.keys())
                        clients_msg = {
                            'type': 'clients_list', 
                            'content': f"Connected clients: {', '.join(f'Client-{cid}' for cid in client_list)}"
                        }
                        connection.send((json.dumps(clients_msg) + '\n').encode())
                    
                    # Handle broadcast command
                    elif data.lower().startswith('/broadcast '):
                        broadcast_msg = data[11:]  # Remove '/broadcast ' prefix
                        if broadcast_msg.strip():
                            self.broadcast_to_all(broadcast_msg, client_id)
                    
                    # Regular echo
                    else:
                        if data.strip():
                            self.echo_to_sender(data, connection, client_id)
                
                except Exception:
                    break
        
        except Exception as e:
            print(f"Error with client {client_id} from {address}: {e}")
        
        finally:
            # Clean up client connection
            self.remove_client(client_id)
            try:
                connection.close()
            except Exception:
                pass
            print(f"Connection closed: Client-{client_id} from {address}")
    
    def start_server(self):
        """Start the echo server."""
        try:
            # Create socket
            server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            
            # Bind and listen
            server_socket.bind((self.host, self.port))
            server_socket.listen(10)  # Allow up to 10 pending connections
            
            print(f"Echo server started on {self.host}:{self.port}")
            print("Waiting for connections... (Press Ctrl+C to stop)")
            print("-" * 50)
            
            client_counter = 1  # Simple client ID counter
            
            while True:
                try:
                    # Accept new connection
                    client_socket, address = server_socket.accept()
                    
                    # Assign unique client ID
                    client_id = client_counter
                    client_counter += 1
                    
                    # Handle client in new thread
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_socket, address, client_id),
                        daemon=True
                    )
                    client_thread.start()
                
                except KeyboardInterrupt:
                    print("\nShutting down server...")
                    break
                except Exception as e:
                    print(f"Error accepting connection: {e}")
        
        except Exception as e:
            print(f"Server error: {e}")
        
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean shutdown of server."""
        print("Cleaning up...")
        
        # Notify all clients and close connections
        with self.lock:
            for client_id, connection in self.connected_clients.items():
                try:
                    goodbye = {'type': 'system', 'content': 'Server shutting down!'}
                    connection.send((json.dumps(goodbye) + '\n').encode())
                    connection.close()
                except:
                    pass
            self.connected_clients.clear()
        
        print("Echo server stopped")

def main():
    """Main function - start the echo server."""
    print("=" * 50)
    print("Simple Multi-Client Echo Server")
    print("University Assignment - Ahmed from Sudan")
    print("=" * 50)
    
    # Get server configuration
    host = input("Server host (Enter for localhost): ").strip() or 'localhost'
    
    try:
        port_input = input("Server port (Enter for 9999): ").strip()
        port = int(port_input) if port_input else 9999
    except:
        print("Invalid port, using 9999")
        port = 9999
    
    # Create and start server
    server = EchoServer(host=host, port=port)
    
    try:
        server.start_server()
    except KeyboardInterrupt:
        print("\nServer interrupted by user")
    except Exception as e:
        print(f"Server error: {e}")

if __name__ == "__main__":
    main()
