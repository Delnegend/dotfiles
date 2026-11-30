---
name: openwrt-wireless
description: Configure, audit, or troubleshoot OpenWrt Wi-Fi, DAWN, roaming, WPA security, Apple clients, and mesh networks.
---

# OpenWrt wireless

Inspect the actual OpenWrt version, devices, wireless drivers, `wpad` variant, topology, client mix, and existing UCI and DAWN configuration before recommending changes. Features and defaults vary by release and hardware. Treat earlier device-specific observations as leads, not universal facts; consult current OpenWrt, hostapd, DAWN, or vendor documentation when compatibility is uncertain.

## Safety

- Preserve remote access: identify a wired or out-of-band recovery path, back up affected configuration, and tell the owner that wireless or network reloads can disconnect clients. Obtain authorization before changing a live device.
- Do not disclose Wi-Fi passwords or other secrets in output. Avoid deleting mesh, interfaces, networks, or firewall settings without understanding their use and receiving permission.
- Apply changes one access point at a time and verify connectivity before proceeding. Do not assume `wifi down && wifi up` is safe for remote access.

## Investigation

- **Security:** Check client and hardware compatibility before choosing WPA2, WPA3, or transition mode. WPA3 and fast transition can work together on supported implementations; do not assume all clients or drivers support them.
- **Roaming:** Check matching SSID, security, mobility domain, keys, and supported 802.11k/v/r features across access points. Fast transition and steering are optional and can cause compatibility issues; test actual clients before enabling them broadly.
- **DAWN:** Inspect installed version and existing `/etc/config/dawn`, peer discovery, neighbor reports, and logs before changing settings. Verify version-specific options against documentation. Do not enable kicking solely because a sample configuration does.
- **Mesh:** Check radio concurrency and driver capabilities. Sharing an AP radio with 802.11s can fail on some hardware; prefer wired backhaul when practical, but do not assume mesh is always broken.
- **Apple clients:** Client capabilities and roaming behavior vary by model and OS. Use client and AP logs to investigate rather than applying fixed thresholds or universal compatibility claims.

### Specific troubleshooting leads

- An AP reporting `Channel: 0` alongside `handle_probe_req` failures may be off-air. Investigate driver and radio state, including AP/mesh concurrency if both share a radio; these symptoms do not prove the cause.
- If DAWN beacon measurements or neighbor reports are missing, inspect `duration` and `set_hostapd_nr` against the installed DAWN version's documentation. Compare effective settings in `/tmp/run/hostapd-phy*.conf` where present and check DAWN logs for peer discovery.
- For sleeping clients that disconnect or fail to roam, compare hostapd inactivity and management-frame protection settings with client logs and the installed versions' documentation before changing them.

## Read-only checks

- `iwinfo` and `iw dev`: radios, interfaces, and channels; `iwinfo <interface> assoclist` shows associated clients.
- `ubus call network.wireless status`: wireless state and pending operations.
- `logread | grep -e dawn -e hostapd -e handle_probe_req`: steering and wireless errors.
- `uci show wireless` and `uci show dawn`: persisted configuration; redact secrets before sharing.

After any approved change, confirm radios are up, clients can associate, and roaming works between the relevant access points. Report what remains untested and how to recover if connectivity is lost.
