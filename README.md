# iPhone 4 (iOS 6) Web Remote for Neutron Music Player

A zero-compile, lightweight Python 2.5 web remote that runs directly on a jailbroken iPhone 4 (iOS 6) and lets you control playback, hardware volume, Neutron's internal volume slider, mute state, and view the currently playing track from any browser on your local network.

## Prerequisites on the iPhone

1. **Jailbreak** (untethered iOS 6.1.x recommended so the daemon survives reboots).
2. **Cydia Packages:**
   - **OpenSSH** (for terminal access and file deployment)
   - **Python** (for the server)
3. (optional) **Neutron Music Player:**
   - You actually can control any player playback with this, but if you want now playing song showing - you must use neutron player.
   - For now playing to fork: open Neutron -> **Settings -> Network** (or **Connections and Controls**) and enable **UPnP/DLNA Renderer**.

## Installing

### Set your IPHONE_IP env variable
```bash
export IPHONE_IP=your.local.iphone.ip
```

### Cloning this repo on your host pc and copy the directory to iphone

We are cloning the repo on the host machine because of old sertificates on iphone.

```bash
git clone https://github.com/Niakr1s/remote /tmp/remote
scp -O -r -oHostKeyAlgorithms=+ssh-rsa -oPubkeyAcceptedAlgorithms=+ssh-rsa /tmp/remote mobile@"$IPHONE_IP":/var/mobile/remote
```

### Connect to your iPhone over SSH as root

```bash
ssh -oHostKeyAlgorithms=+ssh-rsa -oPubkeyAcceptedAlgorithms=+ssh-rsa root@"$IPHONE_IP"
```

From now on we will run the commands inside ssh session.

### Install needed packages into iphone

```bash
# preparing the system and cloning the repo
apt-get update
apt-get install libactivator python
```

### Install the daemon into iphone
```bash
cp /var/mobile/remote/com.user.remote.plist /Library/LaunchDaemons/
chown root:wheel /Library/LaunchDaemons/com.user.remote.plist
chmod 644 /Library/LaunchDaemons/com.user.remote.plist
launchctl unload /Library/LaunchDaemons/com.user.remote.plist
launchctl load /Library/LaunchDaemons/com.user.remote.plist
```

### Verify it's running
```bash
ps aux | grep remote.py
```

### Using the web interface

From now on - open in your browser `http://<your.local.iphone.ip>:8080` from any device in your local network and control your music!
