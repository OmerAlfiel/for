# Challenges Report

Simple TCP Echo Server

## Development Challenges

### Challenge 1: Socket Programming Basics

**Problem**: First time working with TCP sockets in Python  
**Solution**: Read Python socket documentation and tested basic examples  
**What I learned**: Understanding socket.socket(), bind(), listen(), accept()

### Challenge 2: Connection Handling

**Problem**: Server would crash when client disconnected unexpectedly  
**Solution**: Added try-except blocks around recv() calls  
**What I learned**: Need to handle empty data from recv() properly

### Challenge 3: Data Encoding/Decoding

**Problem**: Got errors when sending strings over sockets  
**Solution**: Used .encode() when sending and .decode() when receiving  
**What I learned**: Sockets work with bytes, not strings

### Challenge 4: Server Shutdown

**Problem**: Server socket wouldn't restart after stopping  
**Solution**: Added SO_REUSEADDR option to socket  
**What I learned**: Need to set socket options for proper cleanup

### Challenge 5: Client Input Handling

**Problem**: Client would hang if server closed connection  
**Solution**: Added error handling in client receive loop  
**What I learned**: Both client and server need proper error handling

## Simple Solutions Used

1. **Basic error handling** - try-except blocks for common issues
2. **Proper cleanup** - finally blocks to close connections
3. **Clear messages** - simple print statements for debugging
4. **One client at a time** - keeps it simple as required

## What Worked Well

- Socket programming is straightforward once you understand basics
- Python makes network programming easier than other languages
- Echo functionality is simple - just send back what you receive
- Testing with localhost makes development easy

## What I Would Improve

- Better error messages for users
- Add logging instead of just print statements
- Handle different message sizes better
- Add connection timeout handling

## Conclusion

This project helped me learn basic TCP socket programming. The single-client requirement made it much simpler than multi-client servers. Python's socket library is easy to use once you understand the encode/decode requirements.
