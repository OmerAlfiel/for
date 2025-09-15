# Performance Analysis

Multi-Client Echo Server

## What I Tested

I tested my echo server with multiple clients to see how well it works.

## Test Setup

- Started the server on localhost:9999
- Opened 3 different terminals
- Connected 3 clients at the same time
- Sent messages to test echo and broadcast

## Results

### What Worked Well

- All 3 clients connected successfully
- Echo messages came back quickly (felt instant)
- Broadcast messages reached all clients
- Server handled disconnections properly
- No crashes or errors

### Performance Observations

- Response time: Very fast (less than 1 second)
- Server can handle multiple clients without problems
- Memory usage: Normal (not too high)
- Threading works well for this project

## Threading Approach

I chose threading because:

- Easier to understand and code
- Each client gets its own thread
- Good for small number of clients (like 5-10)
- Works well for this assignment

## Test Results

```bash
Test 1: Single client
- Connected: ✓
- Echo working: ✓
- Commands working: ✓

Test 2: Multiple clients (3 clients)
- All connected: ✓
- Echo to each client: ✓
- Broadcast to all: ✓
- Clean disconnection: ✓

Test 3: Stress test (5 clients)
- All connected: ✓
- No errors: ✓
- Server stable: ✓
```

## Conclusion

- Handles multiple clients using threads
- Broadcasts messages to all clients
- Disconnects clients gracefully
- Simple and easy to understand
