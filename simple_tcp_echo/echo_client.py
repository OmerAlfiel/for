# Simple TCP Echo Client
# University Assignment - Network Programming  
# Student: Ahmed Ibrahim

import socket

class SimpleTCPClient:
    def __init__(self, host='localhost', port=8888):
        # Initialize client
        self.host = host
        self.port = port
        self.socket = None
        
        print(f"Connecting to TCP echo server at {self.host}:{self.port}")
    
    def connect(self):
        # Connect to the server
        try:
            print("Connecting...")
            
            # Create and connect socket
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            
            print("Connected to echo server!")
            return True
            
        except Exception as e:
            print(f"Connection failed: {e}")
            return False
    
    def start_chat(self):
        # Start chatting with server
        try:
            # Get welcome message
            welcome = self.socket.recv(1024).decode()
            print(welcome)
            
            print("You can now type messages. Type 'quit' to exit.")
            print("-" * 40)
            
            # Chat loop
            while True:
                # Get user input
                message = input("You: ").strip()
                
                if not message:
                    continue
                
                # Send message to server
                self.socket.send(message.encode())
                
                # Check if quitting
                if message.lower() == 'quit':
                    # Get goodbye message
                    response = self.socket.recv(1024).decode()
                    print(f"Server: {response.strip()}")
                    break
                
                # Get echo response
                response = self.socket.recv(1024).decode()
                print(f"Server: {response.strip()}")
        
        except Exception as e:
            print(f"Chat error: {e}")
        
        finally:
            self.disconnect()
    
    def disconnect(self):
        # Clean disconnect
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        
        print("Disconnected from server")
    
    def start(self):
        # Start the client
        try:
            # Connect to server
            if not self.connect():
                return False
            
            # Start chatting
            self.start_chat()
            
            return True
        
        except Exception as e:
            print(f"Client error: {e}")
            return False

def main():
    # Main function
    print("=" * 40)
    print("Simple TCP Echo Client")
    print("University Assignment - Ahmed from Sudan")
    print("=" * 40)
    
    # Get server info
    host = input("Server host (Enter for localhost): ").strip() or 'localhost'
    
    try:
        port_input = input("Server port (Enter for 8888): ").strip()
        port = int(port_input) if port_input else 8888
    except:
        print("Invalid port, using 8888")
        port = 8888
    
    # Start client
    client = SimpleTCPClient(host=host, port=port)
    
    try:
        if client.start():
            print("Chat session ended")
        else:
            print("Failed to connect to server")
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
