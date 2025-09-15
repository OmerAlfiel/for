# Simple Secure Chat Server
# University Assignment - Network Programming  
# Student: Ahmed Ibrahim

import socket
import ssl
import threading
import json
from datetime import datetime

# Simple chat server class
class ChatServer:
    def __init__(self, host='localhost', port=8443):
        # Basic server setup
        self.host = host
        self.port = port
        
        # Simple mocked user list
        self.users = {
            "ahmed": "1234",
            "mohammed": "5678", 
            "student": "university",
            "admin": "password123"
        }

        # Keep track of connected users
        self.connected_users = {}
        # Single lock guarding connected_users. Avoid nested acquisition during sends.
        self.lock = threading.Lock()

        print(f"Starting server on {self.host}:{self.port}")
    
    def setup_ssl(self):
        # Setup SSL encryption
        print("Setting up SSL...")
        context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
        
        try:
            context.load_cert_chain('server-cert.pem', 'server-key.pem')
            print("SSL certificates loaded!")
            return context
        except FileNotFoundError:
            print("Error: SSL certificate files not found!")
            print("Run 'python generate_cert.py' first")
            return None
    
    def check_login(self, username, password):
        # Simple login check
        return username in self.users and self.users[username] == password
    
    def send_to_all(self, message, sender):
        """Send chat message to everyone except sender (non-blocking lock usage)."""
        time_now = datetime.now().strftime("%H:%M:%S")
        full_message = f"[{time_now}] {sender}: {message}"

        with self.lock:
            recipients = [item for item in self.connected_users.items() if item[0] != sender]

        failed = []
        for username, (conn, addr) in recipients:
            try:
                msg_data = {'type': 'message', 'content': full_message}
                conn.send((json.dumps(msg_data) + '\n').encode())
            except Exception:
                failed.append(username)

        for user in failed:
            self.remove_user(user)
    
    def add_user(self, username, connection, address):
        # Add user and announce outside lock to avoid nested locking via send_system_message
        with self.lock:
            self.connected_users[username] = (connection, address)
        print(f"{username} joined from {address}")
        self.send_system_message(f"{username} joined the chat")
    
    def remove_user(self, username):
        # Remove user and announce outside lock
        removed = False
        with self.lock:
            if username in self.connected_users:
                del self.connected_users[username]
                removed = True
        if removed:
            print(f"{username} left the chat")
            self.send_system_message(f"{username} left the chat")
    
    def send_system_message(self, message):
        # Send system message; snapshot connections while locked, then send
        time_now = datetime.now().strftime("%H:%M:%S")
        system_msg = f"[{time_now}] SYSTEM: {message}"

        with self.lock:
            recipients = list(self.connected_users.items())

        failed = []
        for username, (conn, addr) in recipients:
            try:
                msg_data = {'type': 'system', 'content': system_msg}
                conn.send((json.dumps(msg_data) + '\n').encode())
            except Exception:
                failed.append(username)

        for user in failed:
            with self.lock:
                if user in self.connected_users:
                    del self.connected_users[user]
    
    def handle_client(self, connection, address):
        # Handle each client connection
        username = None  # Will be set only after successful authentication

        try:
            print(f"New connection from {address}")

            # Send welcome message
            welcome = {'type': 'welcome', 'content': 'Welcome! Please login.'}
            connection.send((json.dumps(welcome) + '\n').encode())

            MAX_ATTEMPTS = 3
            attempts = 0
            authed = False

            while attempts < MAX_ATTEMPTS and not authed:
                attempts += 1

                login_raw = connection.recv(1024).decode().strip()
                if not login_raw:
                    break

                # Parse credentials
                try:
                    login_info = json.loads(login_raw)
                    temp_username = login_info.get('username', '')
                    password = login_info.get('password', '')
                except Exception:
                    if ':' in login_raw:
                        temp_username, password = login_raw.split(':', 1)
                    else:
                        err = {'type': 'auth_error_format', 'content': 'Invalid login format.'}
                        connection.send((json.dumps(err) + '\n').encode())
                        continue

                # Unknown user
                if temp_username not in self.users:
                    remaining = MAX_ATTEMPTS - attempts
                    error = {
                        'type': 'auth_error_no_user',
                        'content': f"Unknown username '{temp_username}'. {remaining} attempt(s) left." if remaining else "Unknown username. No attempts left."
                    }
                    connection.send((json.dumps(error) + '\n').encode())
                    continue

                # Already logged in
                with self.lock:
                    if temp_username in self.connected_users:
                        remaining = MAX_ATTEMPTS - attempts
                        error = {
                            'type': 'auth_error_in_use',
                            'content': f"User '{temp_username}' is already logged in. {remaining} attempt(s) left." if remaining else "User in use. No attempts left."
                        }
                        connection.send((json.dumps(error) + '\n').encode())
                        continue

                # Password check
                if self.check_login(temp_username, password):
                    username = temp_username
                    success = {'type': 'auth_success', 'content': f'Welcome {username}!'}
                    connection.send((json.dumps(success) + '\n').encode())
                    self.add_user(username, connection, address)
                    authed = True
                else:
                    remaining = MAX_ATTEMPTS - attempts
                    error = {
                        'type': 'auth_error_bad_password',
                        'content': f"Incorrect password. {remaining} attempt(s) left." if remaining else "Incorrect password. No attempts left."
                    }
                    connection.send((json.dumps(error) + '\n').encode())

            if not authed:
                print(f"Authentication failed from {address} after {attempts} attempt(s)")
                return

            # Authenticated: handle chat messages
            while True:
                try:
                    data = connection.recv(1024).decode().strip()
                    if not data:
                        break
                    if data.lower() == '/quit':
                        break
                    if data.lower() == '/users':
                        with self.lock:
                            user_list = list(self.connected_users.keys())
                        users_msg = {'type': 'users_list', 'content': f"Online: {', '.join(user_list)}"}
                        connection.send((json.dumps(users_msg) + '\n').encode())
                    else:
                        if data.strip():
                            self.send_to_all(data, username)
                except Exception:
                    break

        except Exception as e:
            print(f"Error with client {address}: {e}")
        finally:
            if username:
                self.remove_user(username)
            try:
                connection.close()
            except Exception:
                pass
            print(f"Connection closed: {address}")
    
    def start_server(self):
        # Start the chat server
        try:
            # Setup SSL
            ssl_context = self.setup_ssl()
            if not ssl_context:
                return
            
            # Create socket
            server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            
            # Bind and listen
            server_socket.bind((self.host, self.port))
            server_socket.listen(5)
            
            print(f"Chat server started on {self.host}:{self.port}")
            print(f"Users: {', '.join(self.users.keys())}")
            print("Waiting for connections... (Press Ctrl+C to stop)")
            print("-" * 40)
            
            while True:
                try:
                    # Accept connection
                    client_socket, address = server_socket.accept()
                    
                    # Wrap with SSL
                    ssl_client = ssl_context.wrap_socket(client_socket, server_side=True)
                    
                    # Handle client in new thread
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(ssl_client, address),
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
        # Clean shutdown
        print("Cleaning up...")
        
        with self.lock:
            for username, (conn, addr) in self.connected_users.items():
                try:
                    goodbye = {'type': 'system', 'content': 'Server shutting down!'}
                    conn.send((json.dumps(goodbye) + '\n').encode())
                    conn.close()
                except:
                    pass
            self.connected_users.clear()
        
        print("Server stopped")

def main():
    # Main function - start the server
    print("=" * 50)
    print("Simple Secure Chat Server")
    print("University Assignment - Ahmed from Sudan")
    print("=" * 50)
    
    # Create and start server
    server = ChatServer(host='localhost', port=8443)
    server.start_server()

if __name__ == "__main__":
    main()
