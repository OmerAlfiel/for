# Multi-Client Echo Server

# Student: Ahmed Ibrahim

## Overview

Simple echo server that handles multiple clients using threading.

## Requirements Met

- Multiple client handling using threads
- Broadcast messages to all connected clients
- Graceful client disconnections

## Features

- Echo messages back to sender
- Broadcast messages to all clients
- Client management with unique IDs
- System notifications

## Commands

- `/broadcast <message>` - Send to all clients
- `/clients` - List connected clients
- `/quit` - Disconnect

## Usage

Start server:

```bash
python echo_server.py
```

Start clients:

```bash
python echo_client.py
```

Default: localhost:9999
