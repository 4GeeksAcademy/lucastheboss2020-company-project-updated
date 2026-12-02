"""Temporary isolated network-peer probe; run with sudo after firewall setup.

No external scanning. Synthetic sockets return no repository or customer data.
Refuses to reuse existing namespace/interface names and cleans up its own names.
"""
import json
import socket
import subprocess
import sys
import threading

NS = "tf-owasp-probe"
HOST = "tfowasp-host"
PEER = "tfowasp-peer"
V4 = "198.18.254.1"
V6 = "fd00:4e4f:5741::1"


def run(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout


def listener(address, port):
    sock = socket.socket(socket.AF_INET6 if ":" in address else socket.AF_INET)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    if ":" in address:
        sock.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 1)
    sock.bind((address, port))
    sock.listen()
    def accept():
        while True:
            try:
                client, _ = sock.accept()
                client.close()
            except OSError:
                return
    threading.Thread(target=accept, daemon=True).start()
    return sock


def main():
    if NS in run("ip", "netns", "list") or HOST in run("ip", "-o", "link", "show"):
        raise RuntimeError("Probe names already exist; inspect before retrying")
    sockets = []
    run("ip", "netns", "add", NS)
    try:
        run("ip", "link", "add", HOST, "type", "veth", "peer", "name", PEER)
        run("ip", "link", "set", PEER, "netns", NS)
        run("ip", "addr", "add", V4 + "/30", "dev", HOST)
        run("ip", "-6", "addr", "add", V6 + "/64", "dev", HOST, "nodad")
        run("ip", "link", "set", HOST, "up")
        run("ip", "netns", "exec", NS, "ip", "addr", "add", "198.18.254.2/30", "dev", PEER)
        run("ip", "netns", "exec", NS, "ip", "-6", "addr", "add", "fd00:4e4f:5741::2/64", "dev", PEER, "nodad")
        run("ip", "netns", "exec", NS, "ip", "link", "set", PEER, "up")
        run("ip", "netns", "exec", NS, "ip", "link", "set", "lo", "up")
        # Reachable local controls prove a real listener exists on the denied port.
        for address, port in [(V4, 8099), (V6, 8099), (V6, 3000)]:
            sockets.append(listener(address, port))
            with socket.create_connection((address, port), timeout=2):
                pass
        checks = [(V4, 2222, "connected"), (V4, 3000, "connected"),
                  (V4, 8000, "connected"), (V4, 8099, "timeout"),
                  (V4, 6379, "timeout"), (V4, 6333, "timeout"),
                  (V4, 5555, "timeout"), (V6, 3000, "connected"),
                  (V6, 8099, "timeout")]
        code = """import json,socket,sys
rows=[]
for address,port,expected in json.loads(sys.argv[1]):
 try:
  with socket.create_connection((address,port),timeout=2): pass
  result='connected'
 except TimeoutError: result='timeout'
 except OSError: result='refused_or_unreachable'
 rows.append(dict(address=address,port=port,expected=expected,actual=result,passed=result==expected))
print(json.dumps(rows,indent=2))
sys.exit(0 if all(r['passed'] for r in rows) else 1)
"""
        result = subprocess.run(["ip", "netns", "exec", NS, sys.executable, "-c", code, json.dumps(checks)], capture_output=True, text=True)
        print(result.stdout)
        if result.returncode:
            raise RuntimeError("Network probe failed: " + result.stderr)
    finally:
        for sock in sockets:
            sock.close()
        subprocess.run(["ip", "link", "del", HOST], capture_output=True)
        subprocess.run(["ip", "netns", "del", NS], capture_output=True)


if __name__ == "__main__":
    main()
