# Task infrastructure

Assignment write-up: one-click Ghost on a Hetzner VPS, no public SSH, admin access only through a tunnel. This file is the deliverable. A CX23, a real domain, Let’s Encrypt, and a Tailscale auth key all cost money or mutate cloud accounts, so nothing here was applied.

Planning conversation: [TASK-Infrastructure-AI-CONVERSATION.md](TASK-Infrastructure-AI-CONVERSATION.md).

## Architectural decision

**Status:** accepted.

**Problem:** deploy Ghost with a single script. The blog must be on the public internet. SSH must not be. Bootstrap must not open port 22 “just for install.”

**Options:** public SSH on 22; Cloudflare Tunnel for every protocol (HTTP and SSH); Hetzner firewall allowing only `80/443` plus Tailscale for SSH, with `cloud-init` as the first-boot installer.

**Decision:** the last option. Public HTTP(S) hits the cloud firewall, then Caddy, then Ghost. SSH exists only on the Tailscale overlay. The script never attaches an inbound `22` rule. Ubuntu is configured through `cloud-init`, so the laptop does not need public SSH during setup.

Cloudflare Tunnel for *all* traffic would hide Ghost as well. The task wants a public site and a private admin path. Tailscale is the tunnel.

## What we would follow

- Hetzner Cloud Firewall: default deny inbound; only the rules you add. No `22` rule means no public SSH.
- [Tailscale auth keys](https://tailscale.com/kb/1085/auth-keys) and `tailscale up` from `cloud-init`, so the node joins the tailnet on first boot.
- Official Ghost Docker image plus MySQL 8. Caddy in the same Compose file for automatic HTTPS.
- Host `ufw` and `sshd` listening on the Tailscale IP only. The cloud firewall is not the only gate.

## Main flowchart

```mermaid
flowchart LR
  users[PublicInternet]
  fw[HetznerFirewall]
  vps[UbuntuVPS]
  caddy[Caddy]
  ghost[Ghost]
  mysql[MySQL]
  laptop[AdminLaptop]
  ts[Tailscale]
  sshd[sshd]
  users -->|"80/443"| fw
  fw -->|allow HTTPS| vps
  vps --> caddy
  caddy --> ghost
  ghost --> mysql
  laptop --> ts
  ts --> sshd
```

Internet traffic on `80/443` is the only inbound path on the cloud firewall. MySQL is not published. The laptop reaches `sshd` through Tailscale. Ghost admin stays at `https://<domain>/ghost/` on the public site; server shell access does not.

```mermaid
flowchart TD
  script[deploy.sh]
  script --> fwCreate[Create firewall 80/443 only]
  script --> userdata[Render cloud-init]
  userdata --> packages[Install Docker and Tailscale]
  userdata --> join[tailscale up with auth key]
  userdata --> sshLock[SSH on Tailscale IP only]
  userdata --> secrets[Generate DB passwords]
  userdata --> compose[Write Compose and Caddyfile]
  userdata --> up[docker compose up]
  fwCreate --> server[hcloud server create]
  userdata --> server
  server --> ipv4[Print public IPv4]
  ipv4 --> dns[Operator A/AAAA for domain]
  dns --> acme[Caddy retries Let's Encrypt]
```

## Firewall

Inbound TCP `80` and `443` from `0.0.0.0/0` and `::/0`. No inbound `22`. Outbound stays open so Docker can pull images, Tailscale can join, and Caddy can complete ACME.

On the host: `ufw` matches that policy. `sshd` binds to the Tailscale address, password auth off.

## One-click contract

```bash
./deploy.sh \
  --domain blog.example.com \
  --location fsn1 \
  --server-type cx23 \
  --tailscale-auth-key "$TAILSCALE_AUTH_KEY" \
  --hetzner-token "$HCLOUD_TOKEN"
```

The script would:

1. Create the Hetzner firewall (`hcloud firewall`) with the inbound rules above.
2. Render `cloud-init` for Ubuntu 24.04: install Docker and Tailscale; `tailscale up --auth-key …`; lock SSH to the tailnet; generate database passwords; write Compose and a Caddyfile; `docker compose up -d`.
3. `hcloud server create` with that user-data, type `cx23`, location `fsn1`, firewall attached. No SSH key is required for bootstrap.
4. Print the public IPv4. DNS A/AAAA for `--domain` is a remaining operator step. Caddy retries Let’s Encrypt until the name resolves.
5. After Tailscale is up: `ssh` via the tailnet (or Tailscale SSH). Ghost is at `https://<domain>/`.

Sketch of the create call:

```bash
hcloud server create \
  --name ghost-blog \
  --type cx23 \
  --location fsn1 \
  --image ubuntu-24.04 \
  --firewall ghost-public \
  --user-data-from-file cloud-init.yaml
```

`cloud-init` would install packages, join Tailscale, write `/opt/ghost/compose.yml` and `/opt/ghost/.env`, then start the stack. Database passwords come from `openssl rand`. File mode `600` on `.env`. Ghost `url` is `https://<domain>`.

Compose on the VPS: Caddy (ports `80/443`, ACME), official Ghost image (not published), MySQL 8 (not published). Named volumes for Ghost content and MySQL data.

## Why this meets the task

Ghost is reachable on the public internet. Port `22` is never in the cloud firewall. Setup does not open SSH for install. Admin SSH is Tailscale only.

## Observability

Health is `docker compose ps` and Caddy access logs. No Prometheus or extra exporters. Let’s Encrypt failures show up in the Caddy container log until DNS is correct.

## Resilience

Public Ghost does not depend on Tailscale. A Tailscale outage blocks admin SSH, not the blog. Persistence is local volumes; a disk loss is a blog loss until snapshots or off-site backups exist. Caddy retries ACME; Compose `restart: unless-stopped` covers process crashes.
