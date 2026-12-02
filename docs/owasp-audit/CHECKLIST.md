# Course completion checklist

Scope for server controls: **the running Codespace container**. Hosting-owner controls and production rollout remain separately bounded in SERVER_HARDENING. These checkboxes are repository evidence, not a 4Geeks submission or tech-lead sign-off.

## Nine work items

- [x] Dedicated non-root operations identity: `trackflow-ops`, distinct from the sudo/Docker-capable Codespace administrator; applied identity/access evidence.
- [x] Direct SSH root login disabled: validated effective configuration, rejected root connection, working non-root key login.
- [x] Explicit code/log/configuration permissions: source/dependencies not other-writable, restricted group-readable logs, owner-only secrets/data.
- [x] Effective minimal container firewall: IPv4/IPv6 required ports, terminal deny, nine isolated-peer probes and actual DROP counters; private forwarding checked.
- [x] Ten categories evaluated separately for frontend, backend and agent: 30 rows in OWASP_REPORT.
- [x] Applicability, endpoint/file/function/line evidence: report, SOURCE_EVIDENCE and reproducible tests.
- [x] Agent access, key protection and least privilege reviewed independently: model/tool/resource/OAuth boundaries and explicit absent integrations.
- [x] Every confirmed critical application finding fixed: F01 anonymous supplier administration; F02 public automatic staff admission.
- [x] Reproducible before/after evidence: retained baseline observations/failing tests, regression tests, successful CI and live verification.

## Six evaluation items

- [x] Tested server rejects direct root SSH login.
- [x] Dedicated non-root operations user exists with explicit, separated permissions.
- [x] Tested firewall permits only necessary new inbound service ports and denies other ports in both address families.
- [x] All ten categories have explicit findings/control outcomes and evidence.
- [x] Agent audited as a separate component.
- [x] Critical findings remediated and demonstrated, including normal authorized positive controls.

## Review and deployment boundaries

- The private forwarded development application remains operational. Business data was preserved; destructive mutation checks used fixtures.
- The managed GitHub host and a production server have not been independently certified. The unprivileged production API image recipe has not been built/applied here; reapply container controls after rebuild and validate production separately.
- General public-endpoint abuse controls, strict script CSP/HttpOnly session design, central alert delivery/retention and live customer/brand/carrier integrations remain the explicit noncritical residuals in FINDINGS.
- No PR, merge, reviewer request or 4Geeks submission performed. Final sign-off remains with the user/tech lead.
