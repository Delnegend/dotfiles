# Setup

The public dotfiles repository is managed by [chezmoi](https://www.chezmoi.io/) at `~/.local/share/chezmoi`. You need Git and chezmoi 2.40 or newer; Windows also needs OpenSSH.

## Linux

If chezmoi is not installed:

```bash
sh -c "$(curl -fsLS https://get.chezmoi.io)" -- -b "$HOME/.local/bin" init --apply Delnegend
```

The `-b` option installs chezmoi under your home directory rather than the current directory. If chezmoi is already installed:

```bash
chezmoi init --apply Delnegend
```

The setup scripts install and configure host-specific tools. Add a branch to `dot_bashrc_custom.tmpl` if a new host needs its own shell settings. See [Secrets](secrets.md) for agent tokens.

## Windows

```powershell
winget install Git.Git twpayne.chezmoi -e
chezmoi init --apply Delnegend
```

Linux and Bazzite-only files are excluded by `.chezmoiignore`. To verify GitHub SSH access after adding a key, run `ssh -T github.com`.

## Daily use

```bash
chezmoi status              # show pending changes
chezmoi diff                # inspect them before applying
chezmoi apply -v            # apply changes and run pending scripts
chezmoi edit ~/.gitconfig   # edit a managed file
chezmoi add ~/.config/newapp/config
```

For TypeScript development in the source directory, run `bun install` followed by `bun run typecheck`. These development dependencies are not applied to the home directory.
