from scapy.all import *
from scapy.layers.inet import TCP, IP
import socket
import threading
import signal
import sys
import argparse
import os
import ctypes
import random

# Global flag for graceful shutdown
server_running = True

def is_admin():
    """Checks if the script is running with Administrator privileges."""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def handle_client(client_socket, target_host, target_port, source_ip):
    """
    Handles a client connection: receives data, sends a spoofed packet to the target,
    and sends a fake response back to the client.
    """
    try:
        # Receive request from the client (e.g., HTTP GET)
        data = client_socket.recv(4096)
        if not data:
            return

        print(f"[*] Received {len(data)} bytes from client. Spoofing packet...")

        # Craft the spoofed packet
        # We use a random source port for realism
        source_port = random.randint(1025, 65535)
        
        # Construct IP/TCP Packet
        # Flags="PA" (Push, Ack) simulates data transmission
        packet = IP(src=source_ip, dst=target_host) / \
                 TCP(sport=source_port, dport=target_port, flags="PA") / \
                 Raw(load=data)

        # Send the packet
        try:
            send(packet, verbose=False)
            print(f"[+] Spoofed packet sent to {target_host}:{target_port} as {source_ip}")
        except Exception as e:
            if "native L3 Raw sockets" in str(e) or "Permission denied" in str(e):
                 print(f"\n[CRITICAL ERROR] Permission Denied: {e}")
                 print("-> Please run this script as Administrator.")
                 print("-> Alternatively, install Npcap (https://npcap.com/) with 'WinPcap API-compatible Mode' enabled.")
            else:
                 print(f"[!] Scapy send error: {e}")
            return

        # Send a fake response to the client so it doesn't hang
        # Since we spoofed the IP, the real server's response goes to the spoofed IP, not us.
        response = (
            "HTTP/1.1 200 OK\r\n"
            "Content-Type: text/plain\r\n"
            "Connection: close\r\n"
            "\r\n"
            f"Proxy: Packet spoofed successfully!\n"
            f"Spoofed Source: {source_ip}\n"
            f"Target: {target_host}:{target_port}\n"
        )
        client_socket.sendall(response.encode())

    except Exception as e:
        print(f"[!] Error handling client: {e}")
    finally:
        client_socket.close()

def start_proxy(proxy_port, target_host, target_port, source_ip):
    global server_running

    # Admin check
    if os.name == 'nt' and not is_admin():
        print("WARNING: You are not running as Administrator.")
        print("Scapy requires Administrator privileges or Npcap to spoof packets.")
        
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        server.bind(("0.0.0.0", proxy_port))
        server.listen(5)
        print(f"[*] Proxy listening on 0.0.0.0:{proxy_port}")
        print(f"[*] Forwarding to {target_host}:{target_port} with spoofed IP {source_ip}")
        print("[*] Press Ctrl+C to stop.")

        while server_running:
            try:
                server.settimeout(1.0) # check for shutdown signal every second
                client, addr = server.accept()
                print(f"[*] Connection from {addr[0]}:{addr[1]}")
                
                t = threading.Thread(target=handle_client, args=(client, target_host, target_port, source_ip))
                t.daemon = True
                t.start()
            except socket.timeout:
                continue
            except Exception as e:
                print(f"[!] Accept error: {e}")

    except KeyboardInterrupt:
        pass
    finally:
        print("\n[*] Shutting down proxy...")
        server_running = False
        server.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="IP Spoofing Proxy Lab")
    parser.add_argument("--proxy-port", type=int, default=8888, help="Port to listen on (default: 8888)")
    parser.add_argument("-t", "--target", default="127.0.0.1", help="Target IP address")
    parser.add_argument("-p", "--port", type=int, default=80, help="Target port")
    parser.add_argument("-s", "--source", default="10.0.0.3", help="Spoofed Source IP")

    args = parser.parse_args()
    
    # Handle Ctrl+C gracefully
    def signal_handler(sig, frame):
        global server_running
        server_running = False
    
    signal.signal(signal.SIGINT, signal_handler)

    start_proxy(args.proxy_port, args.target, args.port, args.source)
