# Simple Secure Chat Client
# University Assignment - Network Programming  
# Student: Ahmed Ibrahim

import socket
import ssl
import threading
import json

class ChatClient:
    def __init__(self, host='localhost', port=8443):
        """Initialize chat client state."""
        self.host = host
        self.port = port
        self.socket = None
        self.ssl_socket = None
        self.connected = False
        self.username = ""
        self.prompt = "You: "
        print(f"Connecting to {self.host}:{self.port}")
    
    def connect(self):
        # Setup SSL connection
        try:
            print("Connecting...")
            
            # Create socket
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            
            # Setup SSL
            context = ssl.create_default_context()
            context.check_hostname = False  # For self-signed certs
            context.verify_mode = ssl.CERT_NONE
            
            self.ssl_socket = context.wrap_socket(self.socket, server_hostname=self.host)
            self.connected = True
            print("Connected with SSL!")
            return True
            
        except Exception as e:
            print(f"Connection failed: {e}")
            return False
    
    def login(self):
        # Login to the server
        try:
            # Get welcome or prior message (may include JSON)
            welcome_raw = self.ssl_socket.recv(1024).decode()
            for line in welcome_raw.split('\n'):
                line = line.strip()
                if not line:
                    continue
                try:
                    msg = json.loads(line)
                    print(f"Server: {msg.get('content', 'Connected')}")
                except:
                    print(f"Server: {line}")

            print("\nLogin Required:")
            print("Users: ahmed/1234, mohammed/5678, student/university, admin/password123")

            # Allow up to 3 attempts with specific warnings
            for attempt in range(1, 4):
                self.username = input("Username: ").strip()
                password = input("Password: ").strip()

                login_data = {'username': self.username, 'password': password}
                self.ssl_socket.send((json.dumps(login_data) + '\n').encode())

                # Wait for server response (single line expected)
                response = self.ssl_socket.recv(1024).decode().strip()
                if not response:
                    print("No response from server (connection closed).")
                    return False

                # Handle multiple lines if they arrive together
                for line in response.split('\n'):
                    line = line.strip()
                    if not line:
                        continue
                    
                    try:
                        resp_data = json.loads(line)
                        msg_type = resp_data.get('type', '')
                        content = resp_data.get('content', '')

                        if msg_type == 'auth_success':
                            print(f"Success: {content}")
                            return True

                        # Handle auth errors
                        elif msg_type.startswith('auth_error_'):
                            if msg_type == 'auth_error_no_user':
                                print(f"Warning: {content}")
                            elif msg_type == 'auth_error_in_use':
                                print(f"Warning: {content}")
                                return False  # No point retrying same user
                            elif msg_type == 'auth_error_bad_password':
                                print(f"Warning: {content}")
                            elif msg_type == 'auth_error_format':
                                print(f"Warning: {content}")
                            else:
                                print(f"Login failed: {content}")
                            
                            if attempt < 3:
                                print("Try again...\n")
                            break
                        else:
                            # Handle any other message types
                            print(f"Server: {content}")
                    except Exception:
                        print(f"Server: {line}")

            return False
        except Exception as e:
            print(f"Login error: {e}")
            return False
    
    def receive_messages(self):
        # Receive messages from server (avoid double prompt)
        while self.connected:
            try:
                data = self.ssl_socket.recv(1024).decode().strip()
                if not data:
                    print("\nConnection lost!")
                    self.connected = False
                    break

                for line in data.split('\n'):
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        msg_data = json.loads(line)
                        content = msg_data.get('content', '')
                        print(f"\r{content}")
                    except Exception:
                        print(f"\r{line}")
            except Exception as e:
                if self.connected:
                    print(f"\nError receiving: {e}")
                break
    
    def send_messages(self):
        # Handle user input
        print("\n" + "=" * 40)
        print("Welcome to Secure Chat!")
        print("Commands: /users (show users), /quit (exit)")
        print("=" * 40)
        while self.connected:
            try:
                message = input(self.prompt).strip()

                if not message:
                    continue

                if message.lower() == '/quit':
                    print("Leaving chat...")
                    break

                # Send message
                self.ssl_socket.send(message.encode())

            except KeyboardInterrupt:
                print("\nExiting...")
                break
            except Exception as e:
                print(f"Send error: {e}")
                break
        
        self.disconnect()
    
    def disconnect(self):
        # Clean disconnect
        self.connected = False
        
        if self.ssl_socket:
            try:
                self.ssl_socket.send('/quit'.encode())
                self.ssl_socket.close()
            except:
                pass
        
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        
        print("Disconnected")
    
    def start(self):
        # Start the client
        try:
            # Connect
            if not self.connect():
                return False
            
            # Login
            if not self.login():
                self.disconnect()
                return False
            
            # Start receiving messages
            receive_thread = threading.Thread(target=self.receive_messages, daemon=True)
            receive_thread.start()
            
            # Handle user input
            self.send_messages()
            
            return True
            
        except Exception as e:
            print(f"Client error: {e}")
            return False
        
        finally:
            self.disconnect()

def main():
    # Main function
    print("=" * 40)
    print("Simple Secure Chat Client")
    print("University Assignment - Ahmed from Sudan")
    print("=" * 40)
    
    # Get server info
    host = input("Server host (Enter for localhost): ").strip() or 'localhost'
    
    try:
        port_input = input("Server port (Enter for 8443): ").strip()
        port = int(port_input) if port_input else 8443
    except:
        print("Invalid port, using 8443")
        port = 8443
    
    # Start client
    client = ChatClient(host=host, port=port)
    
    try:
        if client.start():
            print("Chat session ended")
        else:
            print("Failed to connect")
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
