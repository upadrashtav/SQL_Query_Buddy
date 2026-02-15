#!/usr/bin/env python3
"""
Wait for MySQL to be ready before starting the application
"""
import time
import socket
import sys

def wait_for_mysql(host='localhost', port=3306, max_attempts=60):
    """Wait for MySQL to accept connections"""
    print("Waiting for MySQL to be ready...", flush=True)
    
    for attempt in range(1, max_attempts + 1):
        try:
            # Try to connect to MySQL port
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(2)
            result = sock.connect_ex((host, port))
            sock.close()
            
            if result == 0:
                print(f"MySQL port {port} is open! Waiting 15 seconds for database initialization...", flush=True)
                time.sleep(15)
                print("MySQL is ready! Starting application...", flush=True)
                return True
                
        except Exception as e:
            print(f"Attempt {attempt}/{max_attempts}: Error checking MySQL - {e}", flush=True)
        
        print(f"Attempt {attempt}/{max_attempts}: MySQL not ready yet...", flush=True)
        time.sleep(2)
    
    print("ERROR: MySQL did not become ready in time", flush=True)
    return False

if __name__ == "__main__":
    if wait_for_mysql():
        # Start the app by running it as a module
        import subprocess
        import sys
        sys.exit(subprocess.call([sys.executable, "app.py"]))
    else:
        sys.exit(1)
