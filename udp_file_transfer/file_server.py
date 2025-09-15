# Simple UDP File Transfer Server
# University Assignment - Network Programming
# Student: Ahmed Ibrahim

import socket
import os
import time
import json

# Simple UDP file transfer server class
class UDPFileServer:
    def __init__(self, host='localhost', port=7777):
        # Basic server setup
        self.host = host
        self.port = port
        self.socket = None
        self.chunk_size = 1024  # Size of each packet
        
        print(f"Starting UDP file transfer server on {self.host}:{self.port}")
    
    def send_file(self, filename, client_address):
        """Send file to client with reliability."""
        try:
            # Check if file exists
            if not os.path.exists(filename):
                error_msg = json.dumps({'type': 'error', 'message': f'File {filename} not found'})
                self.socket.sendto(error_msg.encode(), client_address)
                return
            
            # Get file size
            file_size = os.path.getsize(filename)
            total_chunks = (file_size + self.chunk_size - 1) // self.chunk_size
            
            print(f"Sending {filename} ({file_size} bytes, {total_chunks} chunks) to {client_address}")
            
            # Send file info first
            file_info = json.dumps({
                'type': 'file_info',
                'filename': filename,
                'size': file_size,
                'total_chunks': total_chunks
            })
            self.socket.sendto(file_info.encode(), client_address)
            
            # Wait for ready signal
            data, addr = self.socket.recvfrom(1024)
            if data.decode() != 'READY':
                print("Client not ready")
                return
            
            # Send file chunks
            with open(filename, 'rb') as f:
                sequence_num = 0
                
                for chunk_num in range(total_chunks):
                    # Read chunk
                    chunk_data = f.read(self.chunk_size)
                    
                    # Create packet with sequence number
                    packet = {
                        'type': 'data',
                        'seq_num': sequence_num,
                        'chunk_num': chunk_num,
                        'total_chunks': total_chunks,
                        'data': chunk_data.hex()  # Convert to hex for JSON
                    }
                    
                    # Send packet with retries
                    ack_received = False
                    retries = 0
                    max_retries = 3
                    
                    while not ack_received and retries < max_retries:
                        # Send packet
                        packet_json = json.dumps(packet)
                        self.socket.sendto(packet_json.encode(), client_address)
                        print(f"Sent chunk {chunk_num + 1}/{total_chunks} (seq: {sequence_num})")
                        
                        # Wait for ACK with timeout
                        self.socket.settimeout(2.0)  # 2 second timeout
                        try:
                            ack_data, ack_addr = self.socket.recvfrom(1024)
                            ack_msg = json.loads(ack_data.decode())
                            
                            if (ack_msg.get('type') == 'ack' and 
                                ack_msg.get('seq_num') == sequence_num):
                                ack_received = True
                                print(f"ACK received for chunk {chunk_num + 1}")
                            else:
                                print(f"Wrong ACK received, retrying...")
                                retries += 1
                        
                        except socket.timeout:
                            print(f"Timeout for chunk {chunk_num + 1}, retrying...")
                            retries += 1
                        except Exception as e:
                            print(f"Error receiving ACK: {e}")
                            retries += 1
                    
                    if not ack_received:
                        print(f"Failed to send chunk {chunk_num + 1} after {max_retries} retries")
                        return
                    
                    sequence_num += 1
                    time.sleep(0.1)  # Small delay to simulate network
            
            # Send completion signal
            completion = json.dumps({'type': 'complete'})
            self.socket.sendto(completion.encode(), client_address)
            print(f"File {filename} sent successfully!")
        
        except Exception as e:
            print(f"Error sending file: {e}")
    
    def start_server(self):
        """Start the UDP file server."""
        try:
            # Create UDP socket
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.socket.bind((self.host, self.port))
            
            print(f"UDP file server started on {self.host}:{self.port}")
            print("Waiting for file requests... (Press Ctrl+C to stop)")
            print("-" * 50)
            
            while True:
                try:
                    # Receive request
                    data, client_address = self.socket.recvfrom(1024)
                    request = json.loads(data.decode())
                    
                    if request.get('type') == 'request':
                        filename = request.get('filename')
                        print(f"File request from {client_address}: {filename}")
                        
                        # Send the requested file
                        self.send_file(filename, client_address)
                    
                except KeyboardInterrupt:
                    print("\nShutting down server...")
                    break
                except Exception as e:
                    print(f"Error handling request: {e}")
        
        except Exception as e:
            print(f"Server error: {e}")
        
        finally:
            if self.socket:
                self.socket.close()
            print("UDP file server stopped")

def main():
    """Main function - start the server."""
    print("=" * 50)
    print("Simple UDP File Transfer Server")
    print("University Assignment - Ahmed from Sudan")
    print("=" * 50)
    
    # Get server configuration
    host = input("Server host (Enter for localhost): ").strip() or 'localhost'
    
    try:
        port_input = input("Server port (Enter for 7777): ").strip()
        port = int(port_input) if port_input else 7777
    except:
        print("Invalid port, using 7777")
        port = 7777
    
    # Create and start server
    server = UDPFileServer(host=host, port=port)
    
    try:
        server.start_server()
    except KeyboardInterrupt:
        print("\nServer interrupted by user")
    except Exception as e:
        print(f"Server error: {e}")

if __name__ == "__main__":
    main()
