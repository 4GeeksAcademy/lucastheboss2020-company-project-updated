#!/usr/bin/env bash
# Container-only rollback; does not weaken permissions on secret files.
set -euo pipefail
for family in iptables ip6tables; do
  sudo "$family" -C INPUT -j TRACKFLOW_IN 2>/dev/null && sudo "$family" -D INPUT -j TRACKFLOW_IN || true
  sudo "$family" -F TRACKFLOW_IN 2>/dev/null || true
  sudo "$family" -X TRACKFLOW_IN 2>/dev/null || true
done
sudo rm -f /etc/ssh/sshd_config.d/00-trackflow-security.conf
sudo /usr/sbin/sshd -t
listener=$(ps -eo pid,args | awk '/sshd:.*listener/ && !/awk/ {print $1; exit}')
test -n "$listener"
sudo kill -HUP "$listener"
