# Ghost blog deployment architecture
_Exported on 8/25/2026 at 08:54:55 GMT+2 from Cursor (3.17.8)_

---

**User**

Okay, we have an infrastructure task, so from what I understand, we need to provide an abstract solution because using some of the required tools would involve costs. For example, a Hetzner VPS is not free.

Anyway, let's create a Markdown file with a name like `TASK-Infrastructure.md` and put the abstract explanation there.

I think the architecture would look something like this: we have public internet traffic on ports `80/443`, which goes through the cloud firewall and then enters the VPS, where it is routed to the Ghost platform. On the administration side, we use Tailscale for SSH access. Tailscale creates a secure tunnel between my laptop and the VPS, so SSH is not publicly exposed.

The deployment script could look something like this:

```bash
./deploy.sh \
  --domain blog.example.com \
  --location fsn1 \
  --server-type cx23 \
  --tailscale-auth-key "$TAILSCALE_AUTH_KEY" \
  --hetzner-token "$HCLOUD_TOKEN"
```

The script would:

* create the VPS;
* apply the firewall rules;
* configure Ubuntu through `cloud-init`, so we do not need public SSH access during setup;
* install Docker;
* install Tailscale;
* connect the VPS to the Tailscale network using the authentication key;
* enable SSH access through Tailscale;
* generate secure database passwords;
* deploy Ghost and its database using Docker Compose.

The main idea is that the Ghost website is publicly accessible over ports `80/443`, while SSH access is available only through the Tailscale tunnel.

task: 2 - infrastructure question task - Develop one click script to deploy ghost blog platform at a Hetzner VPS with no public SSH access, only through tunnels (any provider/app)

---

**Cursor**

I'll review the existing task docs and project context so the infrastructure write-up matches the same style and scope.

The original assignment likely defines the infrastructure task more precisely — I’ll pull that next so the write-up matches what they’re grading.

The assignment is a design write-up, not a live Hetzner provision. I’ll outline `TASK-Infrastructure.md` around your Tailscale + public 80/443 architecture, in the same style as the RBAC task notes.

---

**User**

Implement the plan as specified, it is attached for your reference. Do NOT edit the plan file itself.

To-do's from the plan have already been created. Do not create them again. Mark them as in_progress as you work, starting with the first one. Don't stop until you have completed all the to-dos.

---

**Cursor**

Created [`TASK-Infrastructure.md`](TASK-Infrastructure.md) as an abstract design write-up in the same style as the RBAC notes.

It covers:

- **Why it is abstract:** a real CX23, DNS, Let’s Encrypt, and Tailscale would cost money or change cloud accounts, so nothing was provisioned.
- **Decision:** public `80/443` through the Hetzner firewall to Caddy → Ghost; SSH only on Tailscale; bootstrap via `cloud-init` so port 22 never needs to be public.
- **Mermaid diagrams** for traffic split and the `deploy.sh` flow.
- **The script contract** you specified, plus firewall, Compose (Caddy + Ghost + MySQL), observability, and resilience.
- **Out of scope:** no `deploy.sh` in the repo, no README change, no live `hcloud` run.

---

**User**

Please remove wire guard because we are using the tail scale and remove this section later if we simplify, right? I guess it was fine for the previous task, but for this pr task, I don't think so.

---

**Cursor**

WireGuard is out of the options and decision text. Tailscale is the only tunnel described.

The **Later (if we simplify)** section is gone. That backlog fit the RBAC write-up; this infrastructure note stays on the chosen design. The DNS step no longer says “unless a token is added later” either.
