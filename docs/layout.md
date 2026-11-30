# Layout

The chezmoi source is `~/.local/share/chezmoi`. In source names, `dot_` maps to a leading dot in `$HOME`, `private_` sets restrictive permissions, and `.tmpl` marks a template. `.chezmoiignore` limits files to the relevant OS or host.

| Source | Purpose |
| --- | --- |
| `dot_bashrc_custom.tmpl`, `dot_gitconfig.tmpl`, `dot_tmux.conf` | Shell, Git, and tmux configuration |
| `private_dot_ssh/` | SSH configuration and public keys |
| `dot_config/zed/` | Zed settings and themes (Bazzite and Windows) |
| `dot_config/opencode/` | OpenCode configuration and shared guidance; plugins are installed from GitHub |
| `dot_config/systemd/user/` | Linux user services and timers |
| `dot_config/` desktop files, `dot_var/`, `dot_local/share/` | Bazzite desktop, Flatpak, and launcher settings |
| `dot_agents/`, `dot_claude/`, `dot_gemini/`, `dot_omp/` | Agent configuration, shared skills, and MemPalace integrations |
| `.chezmoitemplates/agent-guidance.md` | Shared agent reply guidance |
| `dot_justfile.tmpl`, `scripts/` | Bazzite recipes and helper scripts |

`run_once_*` scripts handle initial bootstrap and the Windows Zed junction. `run_onchange_*` scripts update fonts, systemd units, KDE settings, udev, modprobe, journald, and Claude Code's MemPalace registration when their inputs change. Linux scripts are OS-gated.

The repository's documentation, development files, and static inputs for modify templates are not copied into the home directory. See `.chezmoiignore` for the exact exclusions.
