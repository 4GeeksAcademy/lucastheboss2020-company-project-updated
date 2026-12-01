# Applied server hardening and boundary

Target: the running TrackFlow **Codespace container**, not the underlying GitHub-managed host. This container has its own reachable SSH daemon and effective network rules, so the course controls are demonstrated here with real connections. GitHub's host SSH/firewall/TLS policy is outside this access. Rebuilds replace container users/config/rules; reapply and verify before presenting a rebuilt target.

## Identity and permissions

- `codespace` (UID 1000) runs Next.js and Uvicorn without root. It remains the Codespace administrator with sudo/Docker access.
- `trackflow-ops` is a separate dedicated routine-operations identity, with no sudo/Docker group membership. Its SSH home/key directories are 700 and authorized key file 600. It can read source and service logs but cannot read configuration secrets or write source/dependencies.
- Tracked source files retain owner write access; group/other write permissions are removed. Source directories, installed dependencies, virtual environment and Git metadata are not other-writable. Source samples are 644/755.
- `backend/.env`, `.env.local`, `mcps/.env.local`: **600**, readable only by the application/admin owner. No values collected.
- Application logs: **640**, owner `codespace`, group `trackflow-ops`; routine operators can inspect logs without editing them. Business-data/upload/runtime directories are **700**. No recursive ownership changes or data deletion.
- The hardened API image recipe uses service UID/GID **10001**, a non-login account with no sudo. It is separate from the currently running development deployment; no fresh image build is claimed.

## Effective SSH

Port 2222 is the existing Codespaces SSH port. `/etc/ssh/sshd_config.d/00-trackflow-security.conf` is included before the existing permissive main-file setting and supplies:

```text
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication no
```

Configuration was validated with `sshd -t` before signaling only the listener. A non-root key connection was proven before restrictions; it remained working afterward. Root connection was rejected with exit 255; `sshd -T` proves the effective root-deny setting independently of the test key's authorization. A rejected root attempt alone would not prove this policy.

The evaluation key is local to this container, stored privately under `/tmp/trackflow-owasp/probe`; only its public half was installed. It is never committed or printed. For long-term operations, replace the evaluation public key with a trusted operator's public key and remove the evaluation authorization/key afterward. Do not copy the private key into documentation or chat.

## Effective firewall

An IPv4 and IPv6 `TRACKFLOW_IN` chain is the first INPUT jump. It permits loopback, established/related traffic, required ICMP/IPv6 neighbor discovery and TCP **2222, 3000, 8000**, then **drops every other new inbound connection**. The base INPUT policy can still print ACCEPT: the first referenced chain's terminal DROP enforces the restriction. Inspect rule order and counters, not the base policy alone.

The accepted ports are container-side SSH, frontend and authenticated API. Browser ingress uses GitHub forwarded HTTPS; no new public exposure was enabled. All ten observed forwarded entries were **Private**. Redis and Qdrant remain localhost-bound; Flower was not running. Docker forwarding is a separate boundary: this INPUT chain does not certify the managed host or Docker FORWARD rules. Keep dependency-service publication on loopback/internal networks and never make their forwards public.

Nine isolated-peer connection tests verify actual behavior:

| Address family | Destination | Result |
| --- | --- | --- |
| IPv4 | SSH 2222, frontend 3000, API 8000 | Connection succeeds |
| IPv4 | Redis 6379, Qdrant 6333, Flower 5555 | Timeout / dropped |
| IPv4 | Temporary real synthetic listener 8099 | Timeout / dropped |
| IPv6 | Synthetic listener on allowed 3000 | Connection succeeds |
| IPv6 | Temporary real synthetic listener 8099 | Timeout / dropped |

The denied 8099 listeners accept host-local positive-control connections first, proving the negative result is caused by network policy rather than an absent listener. Firewall DROP counters increased in both families. The temporary namespace/interfaces/listeners are removed by `finally`; no external scanning is performed.

## Reproduce safely

Run from the repository in the Codespace terminal. First verify your existing non-root SSH key path and keep the browser terminal open:

```bash
# Optional argument is an operator public key, never a private key.
bash scripts/harden_codespace.sh /path/to/operator.pub
bash scripts/verify_hardening.sh
sudo python3 scripts/probe_hardening.py
```

The script is specific to this `codespace` administration environment; it refuses a root caller. It creates/reuses the routine account, preserves configuration/rule baselines, validates SSH before reload, and leaves existing sessions/loopback/service traffic intact. Private-key handling and trust verification are administrator responsibilities. If rerunning with no key argument, an existing operations authorization is retained.

Rollback, from the existing administrative browser terminal:

```bash
bash scripts/rollback_hardening.sh
```

Rollback removes only this audit's INPUT jump/chain and SSH drop-in, validates/reloads the listener, and retains safer file permissions and the operations account. Original settings/rules are preserved under root-only `/var/lib/trackflow-hardening/`. The Codespace access backend remains a recovery path; no blanket firewall flush or Docker shutdown is used.

For future development starts, use `umask 077`, preserve the configured backend environment and run services as the non-root application owner. After dependency reinstalls or a container rebuild, rerun permission/hardening verification. Production deployment needs an unprivileged service account, TLS ingress, restricted admin source addresses, persistent firewall management, image scanning and host-owner sign-off; the development proof is not production certification.

The final walkthrough also verified a real Codespace stop/start: user/SSH/files survived, while running processes and network rules needed restoration. From the restored existing container, use `bash scripts/start_codespace_secure.sh` to apply hardening first, start the existing Redis/Qdrant containers and non-root web/API processes, restrict their logs and verify readiness. An optional public-key path provisions the routine operator's SSH authorization. This is an explicit development startup command, not a claim that the managed platform runs a persistent host service. It preserves business volumes and does not seed/reset data.
