# Simple UDP File Transfer Protocol

University Assignment

## Overview

Simple reliable file transfer protocol over UDP with sequence numbers, acknowledgments, and packet loss handling.

## Requirements Met

- UDP-based file transfer protocol
- Sequence numbers and acknowledgments
- Packet loss handling (simulated)
- Basic progress reporting

## Features

- Reliable file transfer over UDP
- Sequence numbering for packet ordering
- ACK/timeout mechanism for reliability
- Progress reporting during transfer
- Packet loss simulation (10% chance)
- Simple error handling

## Usage

Start server:

```bash
python file_server.py
```

Start client:

```bash
python file_client.py
```

Default: localhost:7777

## Protocol Specification

See `PROTOCOL_SPECIFICATION.md` for detailed protocol design.

## Files

- `file_server.py` - UDP file transfer server
- `file_client.py` - File transfer client
- `PROTOCOL_SPECIFICATION.md` - Protocol specification
- `README.md` - This file

## Testing

1. Start the server
2. Place test files in server directory
3. Run client and request files
4. Monitor progress and reliability features
