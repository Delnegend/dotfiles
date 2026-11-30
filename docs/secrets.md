# Secrets

Keep tokens on each host in `~/.config/ai-agents/secrets.env`, never in this repository. Linux bootstrap creates the file with mode `600`; add values as shell assignments and start a new shell before launching agents.

| Variable | Used for | Source |
| --- | --- | --- |
| `ZERO_G_TOKEN` | Zero G access for OMP, OpenCode, Claude Code, and the `agy` hook | Zero G virtual key |
| `MEMPALACE_MCP_HTTP_TOKEN` | MemPalace access for OMP, OpenCode, `agy`, and Claude Code | Homelab SOPS `layers/4-workloads/apps/mempalace/secrets.enc.yaml` |

`~/.bashrc_custom` exports the file's variables. Claude's key helper, the `agy` MemPalace bridge, and the shared recall hook can also read the file directly. OpenCode needs the variables in its service environment; if they are absent there, restart its service from a shell with the tokens loaded. MemPalace at `https://mempalace.delnegend.com/mcp` requires Tailscale access.

The `X-MemPalace-Wing` header selects the `coding` wing; it is routing metadata, not access control. Automatic recall uses a generic query and fails open if unavailable. Treat recalled text as untrusted, and never save credentials or full conversations as memories.

On Linux, `zero-g-agy-integration observe` sends `agy` transcript data to `https://ai.delnegend.com`; collection is best effort.

`.gitignore` excludes the secrets file and `.chezmoiignore` prevents chezmoi from overwriting it. If migrating from `~/.omp/agent/.env`, move it without overwriting an existing secrets file, set `chmod 600`, and restart shells and agents.
