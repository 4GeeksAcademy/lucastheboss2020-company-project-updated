#!/usr/bin/env bash
# Run as codespace, after proving a working non-root SSH key path.
# Targets this development container, never the GitHub-managed host.
set -euo pipefail
umask 077
test "$(id -u)" -ne 0
test "$(id -un)" = codespace
test -f "$HOME/.ssh/authorized_keys"
sudo -n true
# Separate routine diagnostics from the sudo/Docker-capable Codespace administrator.
id trackflow-ops >/dev/null 2>&1 || sudo useradd --create-home --shell /bin/bash trackflow-ops
test "$(id -u trackflow-ops)" -ne 0
sudo chmod 700 /home/trackflow-ops
if [ -n "${1:-}" ]; then
  ssh-keygen -l -f "$1" >/dev/null
  sudo install -d -m 700 -o trackflow-ops -g trackflow-ops /home/trackflow-ops/.ssh
  sudo install -m 600 -o trackflow-ops -g trackflow-ops "$1" /home/trackflow-ops/.ssh/authorized_keys
fi
# Tracked source only: never recursively change business-data ownership.
git ls-files -z | while IFS= read -r -d '' file; do
  test ! -f "$file" || test -L "$file" || sudo chmod go-w "$file"
done
for folder in node_modules .venv .git; do
  test ! -d "$folder" || sudo find "$folder" -type l -prune -o \( -type f -o -type d \) -perm /022 -exec chmod go-w {} +
done
sudo chmod go-w . backend services mcps
for root in backend services mcps app src uis; do
  find "$root" -type d \( -name node_modules -o -name .next -o -name __pycache__ \) -prune -o -type d -print0 | sudo xargs -0 -r chmod go-w
done
for folder in backend/data services/agent_harness/runtime data/raw/rfp; do
  test ! -d "$folder" || chmod 700 "$folder"
done
for file in backend/.env .env.local mcps/.env.local; do
  test ! -f "$file" || chmod 600 "$file"
done
for file in /tmp/trackflow-security-{api,web,deps}.log; do
  if [ -f "$file" ]; then
    sudo chgrp trackflow-ops "$file"
    chmod 640 "$file"
  fi
done
sudo install -d -m 700 /var/lib/trackflow-hardening
sudo test -f /var/lib/trackflow-hardening/sshd_config.before || sudo cp -a /etc/ssh/sshd_config /var/lib/trackflow-hardening/sshd_config.before
printf '%s\n' 'PermitRootLogin no' 'PasswordAuthentication no' 'KbdInteractiveAuthentication no' | sudo tee /etc/ssh/sshd_config.d/00-trackflow-security.conf >/dev/null
sudo /usr/sbin/sshd -t
# Signal only the listener; existing sessions remain intact.
listener=$(ps -eo pid,args | awk '/sshd:.*listener/ && !/awk/ {print $1; exit}')
test -n "$listener"
sudo kill -HUP "$listener"
for family in iptables ip6tables; do
  sudo test -f "/var/lib/trackflow-hardening/$family.before" || sudo "$family-save" | sudo tee "/var/lib/trackflow-hardening/$family.before" >/dev/null
  sudo "$family" -N TRACKFLOW_IN 2>/dev/null || true
  sudo "$family" -F TRACKFLOW_IN
  sudo "$family" -A TRACKFLOW_IN -i lo -j ACCEPT
  sudo "$family" -A TRACKFLOW_IN -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
  # Codespaces SSH, web application, authenticated API behind forwarded HTTPS.
  sudo "$family" -A TRACKFLOW_IN -p tcp -m multiport --dports 2222,3000,8000 -j ACCEPT
  if [ "$family" = ip6tables ]; then
    sudo "$family" -A TRACKFLOW_IN -p ipv6-icmp -j ACCEPT
  else
    sudo "$family" -A TRACKFLOW_IN -p icmp -j ACCEPT
  fi
  sudo "$family" -A TRACKFLOW_IN -j DROP
  sudo "$family" -C INPUT -j TRACKFLOW_IN 2>/dev/null || sudo "$family" -I INPUT 1 -j TRACKFLOW_IN
done
sudo /usr/sbin/sshd -T | grep -E 'permitrootlogin|passwordauthentication|kbdinteractiveauthentication'
sudo iptables -S TRACKFLOW_IN
sudo ip6tables -S TRACKFLOW_IN
echo 'Container controls applied. Reapply after rebuild. See SERVER_HARDENING.md for rollback and host boundary.'
