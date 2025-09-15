# UDP File Transfer Protocol

Simple File Transfer

## How It Works

My UDP file transfer protocol sends files in small chunks and makes sure they arrive safely.

## Basic Steps

1. Client asks for a file
2. Server sends file info (size, number of chunks)
3. Server sends file data in chunks
4. Client confirms each chunk received
5. Server resends if chunk gets lost

## Message Types

- **REQUEST** - "I want this file"
- **FILE_INFO** - "Here's the file details"
- **DATA** - "Here's a chunk of the file"
- **ACK** - "I got that chunk"
- **ERROR** - "Something went wrong"

## How Reliability Works

### Sequence Numbers

Each chunk gets a number (0, 1, 2, 3...) so we know the order.

### Acknowledgments

Client says "got chunk 5" so server knows it arrived.

### Retries

If server doesn't get "got it" message, it sends the chunk again (up to 3 times).

### Packet Loss

Client randomly "loses" 10% of packets to test if the system works.

## What Happens

```
1. Client: "Can I have test.txt?"
2. Server: "Yes, it's 2048 bytes, 2 chunks"
3. Client: "Ready!"
4. Server: "Here's chunk 1"
5. Client: "Got chunk 1"
6. Server: "Here's chunk 2"
7. Client: "Got chunk 2"
8. Server: "All done!"
```

## Simple Design Choices

- Used JSON messages (easy to debug)
- 1024 bytes per chunk (not too big, not too small)
- 2 second timeout (enough time but not too slow)
- Basic error handling (good for learning)

This protocol is simple but shows the main ideas of reliable file transfer over UDP.
