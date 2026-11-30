# Sunshine streaming

On Bazzite, Sunshine uses KMS to capture the GPU framebuffer. Its user service is managed by Homebrew and starts after the graphical session. Direct capture requires `cap_sys_admin` on the Sunshine binary; the `just dp` and `just dummy` recipes check and restore it after an upgrade.

`just dp`, `just dummy`, and `just toggle-hdmi-res` stop Sunshine and KDE remote desktop while changing the display, then start them again. Active KDE remote desktop sessions disconnect.

## Black screen or no KMS monitors

Check the service log with `journalctl --user -u sunshine.service -b`. An empty KMS monitor list can occur if KWin loses its active login session, for example after a display manager failure. Other capture or permission problems can have similar symptoms.

If `kscreen-doctor` reports that the session is not active, a fresh login may restore it. **This ends all of your running sessions and applications:**

```bash
loginctl terminate-user "$USER"
```

Alternatively, reboot the machine.
