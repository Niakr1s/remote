# iPhone 4 (iOS 6) Web Remote for Neutron Music Player

A zero-compile, lightweight Python 2.5 web remote that runs directly on a jailbroken iPhone 4 (iOS 6) and lets you control playback, hardware volume, Neutron's internal volume slider, mute state, and view the currently playing track from any browser on your local network.

## Prerequisites on the iPhone

1. **Jailbreak** (untethered iOS 6.1.x recommended so the daemon survives reboots).
2. **Cydia Packages:**
   - **OpenSSH** (for terminal access and file deployment)
3. **Neutron Music Player:**
   - Open Neutron -> **Settings -> Network** (or **Connections and Controls**) and enable **UPnP/DLNA Renderer**.

---

## Installing

### Connect to your iPhone over SSH (replace `<IPHONE_IP>` with your device's local IP address):

```bash
ssh -oHostKeyAlgorithms=+ssh-rsa -oPubkeyAcceptedAlgorithms=+ssh-rsa root@<IPHONE_IP>
```

From now on the commands will for inside iphone.

### Install needed packages

```bash
# preparing the system and cloning the repo
apt-get update
apt-get install libactivator python git
```

### Cloning this repo and installing the daemon
```bash
git clone <this repo> /var/mobile/remote
cd /var/mobile/remote

# enabling autostart this daemon
cp ./com.user.remote.plist /Library/LaunchDaemons/
chown root:wheel /Library/LaunchDaemons/com.user.remote.plist
chmod 644 /Library/LaunchDaemons/com.user.remote.plist
launchctl load /Library/LaunchDaemons/com.user.remote.plist
```

### Verify it's running
```bash
ps aux | grep remote.py
```

### Using the web interface

From now on - open in your browser `http://<your.iphone.ip>:8080` and use it.
