# Simple UDP File Transfer Client
# University Assignment - Network Programming
# Student: Ahmed Ibrahim

import socket
import os
import json

class UDPFileClient:
    def __init__(self, host='localhost', port=7777):
        """Initialize UDP file client."""
        self.host = host
        self.port = port
        self.socket = None
        
        print(f"Connecting to UDP file server at {self.host}:{self.port}")
    
    def request_file(self, filename, save_as=None):
        """Request file from server."""
        try:
            # Create UDP socket
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            
            # Send file request
            request = json.dumps({
                'type': 'request',
                'filename': filename
            })
            self.socket.sendto(request.encode(), (self.host, self.port))
            print(f"Requesting file: {filename}")
            
            # Receive file info
            data, server_addr = self.socket.recvfrom(2048)
            file_info = json.loads(data.decode())
            
            if file_info.get('type') == 'error':
                print(f"Error: {file_info.get('message')}")
                return False
            
            if file_info.get('type') != 'file_info':
                print("Invalid response from server")
                return False
            
            # Extract file information
            file_size = file_info.get('size')
            total_chunks = file_info.get('total_chunks')
            original_filename = file_info.get('filename')
            
            print(f"File info: {original_filename} ({file_size} bytes, {total_chunks} chunks)")
            
            # Determine save filename
            if not save_as:
                save_as = f"received_{original_filename}"
            
            # Send ready signal
            self.socket.sendto('READY'.encode(), server_addr)
            
            # Receive file chunks
            received_chunks = {}
            expected_seq = 0
            
            print("Receiving file...")
            print("-" * 40)
            
            while len(received_chunks) < total_chunks:
                try:
                    # Receive packet
                    self.socket.settimeout(5.0)  # 5 second timeout
                    data, addr = self.socket.recvfrom(4096)
                    
                    # Parse packet
                    packet = json.loads(data.decode())
                    
                    if packet.get('type') == 'complete':
                        print("Transfer completed!")
                        break
                    
                    if packet.get('type') != 'data':
                        continue
                    
                    seq_num = packet.get('seq_num')
                    chunk_num = packet.get('chunk_num')
                    chunk_data_hex = packet.get('data')
                    
                    # Convert hex back to bytes
                    chunk_data = bytes.fromhex(chunk_data_hex)
                    
                    # Store chunk
                    received_chunks[chunk_num] = chunk_data
                    
                    # Send ACK
                    ack = json.dumps({
                        'type': 'ack',
                        'seq_num': seq_num,
                        'chunk_num': chunk_num
                    })
                    self.socket.sendto(ack.encode(), addr)
                    
                    # Progress reporting
                    progress = (len(received_chunks) / total_chunks) * 100
                    print(f"Progress: {len(received_chunks)}/{total_chunks} chunks ({progress:.1f}%)")
                    
                    # Simulate packet loss (10% chance)
                    import random
                    if random.random() < 0.1:
                        print(f"Simulated packet loss for chunk {chunk_num}")
                        del received_chunks[chunk_num]  # Remove to simulate loss
                
                except socket.timeout:
                    print("Timeout waiting for packet")
                    continue
                except Exception as e:
                    print(f"Error receiving packet: {e}")
                    continue
            
            # Write file
            try:
                with open(save_as, 'wb') as f:
                    for i in range(total_chunks):
                        if i in received_chunks:
                            f.write(received_chunks[i])
                        else:
                            print(f"Warning: Missing chunk {i}")
                            return False
                
                print(f"File saved as: {save_as}")
                print(f"File size: {os.path.getsize(save_as)} bytes")
                return True
            
            except Exception as e:
                print(f"Error writing file: {e}")
                return False
        
        except Exception as e:
            print(f"Transfer error: {e}")
            return False
        
        finally:
            if self.socket:
                self.socket.close()
    
    def start(self):
        """Start the file client."""
        try:
            print("\n" + "=" * 40)
            print("UDP File Transfer Client")
            print("=" * 40)
            
            while True:
                filename = input("\nEnter filename to download (or 'quit' to exit): ").strip()
                
                if filename.lower() == 'quit':
                    break
                
                if not filename:
                    continue
                
                save_as = input("Save as (Enter for auto-name): ").strip() or None
                
                print("\nStarting transfer...")
                success = self.request_file(filename, save_as)
                
                if success:
                    print("✓ Transfer completed successfully!")
                else:
                    print("✗ Transfer failed!")
        
        except KeyboardInterrupt:
            print("\nInterrupted by user")
        except Exception as e:
            print(f"Client error: {e}")

def main():
    """Main function."""
    print("=" * 40)
    print("Simple UDP File Transfer Client")
    print("University Assignment - Ahmed from Sudan")
    print("=" * 40)
    
    # Get server info
    host = input("Server host (Enter for localhost): ").strip() or 'localhost'
    
    try:
        port_input = input("Server port (Enter for 7777): ").strip()
        port = int(port_input) if port_input else 7777
    except:
        print("Invalid port, using 7777")
        port = 7777
    
    # Start client
    client = UDPFileClient(host=host, port=port)
    client.start()

if __name__ == "__main__":
    main()
