#!/usr/bin/env bash
# Read-only redacted evidence. Never display configuration contents or secrets.
set -euo pipefail
id
git rev-parse HEAD
for file in backend/.env .env.local mcps/.env.local; do
  test ! -f "$file" || stat -c '%a %U:%G %n' "$file"
done
sudo -n /usr/sbin/sshd -t
sudo -n /usr/sbin/sshd -T | grep -E 'permitrootlogin|passwordauthentication|kbdinteractiveauthentication'
ss -lnt
sudo -n iptables -nvL TRACKFLOW_IN
sudo -n ip6tables -nvL TRACKFLOW_IN
docker ps --format '{{.Names}} {{.Ports}}'
