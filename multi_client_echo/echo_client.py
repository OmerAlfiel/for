# Simple Multi-Client Echo Client
# University Assignment - Network Programming  
# Student: Ahmed Ibrahim

import socket
import threading
import json

class EchoClient:
    def __init__(self, host='localhost', port=9999):
        """Initialize echo client state."""
        self.host = host
        self.port = port
        self.socket = None
        self.connected = False
        self.client_id = ""
        print(f"Connecting to echo server at {self.host}:{self.port}")
    
    def connect(self):
        """Connect to the echo server."""
        try:
            print("Connecting...")
            
            # Create and connect socket
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            self.connected = True
            
            print("Connected to echo server!")
            return True
            
        except Exception as e:
            print(f"Connection failed: {e}")
            return False
    
    def receive_messages(self):
        """Receive messages from server."""
        while self.connected:
            try:
                data = self.socket.recv(1024).decode().strip()
                if not data:
                    print("\nConnection lost!")
                    self.connected = False
                    break
                
                # Handle multiple lines if received together
                for line in data.split('\n'):
                    line = line.strip()
                    if not line:
                        continue
                    
                    try:
                        msg_data = json.loads(line)
                        msg_type = msg_data.get('type', '')
                        content = msg_data.get('content', '')
                        
                        # Handle welcome message to extract client ID
                        if msg_type == 'welcome' and 'Client-' in content:
                            # Extract client ID from welcome message
                            import re
                            match = re.search(r'Client-(\d+)', content)
                            if match:
                                self.client_id = match.group(1)
                        
                        # Display message with appropriate formatting
                        if msg_type == 'system':
                            print(f"\n{content}")
                        elif msg_type == 'echo':
                            print(f"\n{content}")
                        elif msg_type == 'broadcast':
                            print(f"\n{content}")
                        elif msg_type == 'clients_list':
                            print(f"\n{content}")
                        elif msg_type == 'info':
                            print(f"\n{content}")
                        else:
                            print(f"\n{content}")
                    
                    except json.JSONDecodeError:
                        # Handle non-JSON messages
                        print(f"\nServer: {line}")
            
            except Exception as e:
                if self.connected:
                    print(f"\nError receiving: {e}")
                break
    
    def send_messages(self):
        """Handle user input and send messages."""
        # Wait a moment for welcome messages to arrive
        import time
        time.sleep(0.5)
        
        print("\n" + "=" * 40)
        print("Ready to chat!")
        print("=" * 40)
        
        while self.connected:
            try:
                # Create prompt with client ID if available
                prompt = f"\nClient-{self.client_id}: " if self.client_id else "\nYou: "
                message = input(prompt).strip()
                
                if not message:
                    continue
                
                if message.lower() == '/quit':
                    print("Leaving server...")
                    break
                
                # Send message to server
                self.socket.send(message.encode())
            
            except KeyboardInterrupt:
                print("\nExiting...")
                break
            except Exception as e:
                print(f"Send error: {e}")
                break
        
        self.disconnect()
    
    def disconnect(self):
        """Clean disconnect from server."""
        self.connected = False
        
        if self.socket:
            try:
                self.socket.send('/quit'.encode())
                self.socket.close()
            except:
                pass
        
        print("Disconnected from echo server")
    
    def start(self):
        """Start the echo client."""
        try:
            # Connect to server
            if not self.connect():
                return False
            
            # Start receiving messages in background thread
            receive_thread = threading.Thread(target=self.receive_messages, daemon=True)
            receive_thread.start()
            
            # Handle user input in main thread
            self.send_messages()
            
            return True
        
        except Exception as e:
            print(f"Client error: {e}")
            return False
        
        finally:
            self.disconnect()

def main():
    """Main function - start the echo client."""
    print("=" * 50)
    print("Simple Multi-Client Echo Client")
    print("University Assignment - Ahmed from Sudan")
    print("=" * 50)
    
    # Get server information
    host = input("Server host (Enter for localhost): ").strip() or 'localhost'
    
    try:
        port_input = input("Server port (Enter for 9999): ").strip()
        port = int(port_input) if port_input else 9999
    except:
        print("Invalid port, using 9999")
        port = 9999
    
    # Start client
    client = EchoClient(host=host, port=port)
    
    try:
        if client.start():
            print("Echo session ended")
        else:
            print("Failed to connect to server")
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
