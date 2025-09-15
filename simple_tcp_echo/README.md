# Simple TCP Echo Server

Simple TCP server

## Overview

Simple TCP server that echoes back whatever clients send. Handles one connection at a time.

## Requirements Met

✅ Written in Python  
✅ Handles one connection at a time  
✅ Properly closes connections  
✅ Echoes back client messages

## Features

- Echo messages back to client
- Simple connection handling
- Clean disconnection
- Basic error handling

## Usage

Start server:

```bash
python echo_server.py
```

Start client:

```bash
python echo_client.py
```

Default: localhost:8888

## Commands

- Type any message to get echo back
- Type 'quit' to disconnect

## Files

- `echo_server.py` - Simple TCP echo server
- `echo_client.py` - Client application
- `README.md` - This file
- `CHALLENGES_REPORT.md` - Challenges faced during development
