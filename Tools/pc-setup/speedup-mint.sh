#!/usr/bin/env bash
# Speed up Linux Mint XFCE, Google Chrome, Krita and Blender on old classroom PCs.
# Run as the student user, from the desktop, with Chrome, Krita, Blender and Scratch closed
# (asks for the sudo password for the system part):
#   bash speedup-mint.sh
# Safe to run again. What it does and how to undo it:
# «Швидкодія Chrome і Linux Mint на старих ПК.md» in this folder.
set -e

if [ "$EUID" -eq 0 ]; then
  echo "Run as the student user, not with sudo: bash $0"; exit 1
fi

for app in chrome krita blender scratch-desktop; do
  if pgrep -u "$(id -u)" -x "$app" >/dev/null; then
    echo "Close $app first, then run this script again."; exit 1
  fi
done
RAM_MB=$(awk '/MemTotal/ {print int($2/1024)}' /proc/meminfo)

echo "==> 1/7 zram (compressed memory instead of the slow disk)"
# Weak PCs: zram as big as the RAM (it only takes memory when it is really used).
# The 8 GB PC: half is enough.
if [ "$RAM_MB" -lt 6000 ]; then PCT=100; else PCT=50; fi
[ -x /usr/sbin/zramswap ] || sudo apt-get install -y zram-tools >/dev/null
if grep -qsx "PERCENT=$PCT" /etc/default/zramswap && swapon --show 2>/dev/null | grep -q zram; then
  echo "    already on (${PCT}% of RAM)"
else
  printf "ALGO=zstd\nPERCENT=$PCT\n" | sudo tee /etc/default/zramswap >/dev/null
  sudo systemctl restart zramswap >/dev/null 2>&1 || true
  echo "    set to ${PCT}% of RAM (complete after the reboot)"
fi
# page-cluster=0: read one page at a time from zram; reading ahead only helps old disks
printf "vm.swappiness=100\nvm.page-cluster=0\n" | sudo tee /etc/sysctl.d/99-zram.conf >/dev/null
sudo sysctl -q -p /etc/sysctl.d/99-zram.conf || true

echo "==> 2/7 earlyoom (out of memory: close a Chrome tab instead of freezing the PC)"
command -v earlyoom >/dev/null || sudo apt-get install -y earlyoom >/dev/null
# Acts when under 5% RAM is available AND under 40% swap is free, i.e. before
# the PC starts writing memory to the slow disk. Chrome goes first; the desktop
# and programs with unsaved work go last. scratch-desktop is Scratch from
# Flathub (edu.mit.Scratch): without this line it could be closed like a Chrome tab.
sudo tee /etc/default/earlyoom >/dev/null <<'CONF'
EARLYOOM_ARGS="-r 3600 -m 5 -s 40 --prefer ^chrome$ --avoid ^(Xorg|lightdm|xfce4-.*|xfwm4|xfdesktop|blender|krita|scratch-desktop|thonny|python3|soffice.bin)$"
CONF
sudo systemctl enable earlyoom >/dev/null 2>&1 || true
sudo systemctl restart earlyoom || echo "    will start after reboot"

echo "==> 3/7 Background services nobody uses in a classroom"
# ModemManager: 3G/4G modems. cups-browsed: hunts for network printers
# (printing to a printer that is already set up keeps working).
for svc in ModemManager cups-browsed kerneloops; do
  if systemctl list-unit-files "$svc.service" 2>/dev/null | grep -q "$svc"; then
    sudo systemctl disable --now "$svc" >/dev/null 2>&1 && echo "    off: $svc" || true
  fi
done
# Slows down every start of the PC, needed only for network drives
sudo systemctl disable NetworkManager-wait-online.service >/dev/null 2>&1 || true
# Daily disk indexing. A PC that was off at night does it right after it is
# turned on - in the middle of a lesson. Only "man" and "locate" use it.
for t in man-db plocate-updatedb updatedb; do
  if systemctl list-unit-files "$t.timer" 2>/dev/null | grep -q "$t"; then
    sudo systemctl disable --now "$t.timer" >/dev/null 2>&1 && echo "    off: $t.timer" || true
  fi
done
# Bluetooth only if this PC has no Bluetooth adapter at all
if [ -z "$(ls /sys/class/bluetooth 2>/dev/null)" ]; then
  NO_BT=1
  if systemctl list-unit-files bluetooth.service 2>/dev/null | grep -q bluetooth; then
    sudo systemctl disable --now bluetooth >/dev/null 2>&1 && echo "    off: bluetooth (no adapter)" || true
  fi
fi

echo "==> 4/7 Programs that start with the desktop (for this user and new users)"
# Welcome screen, system reports, Update Manager tray icon, printer tray icon,
# Bluetooth tray icon. Update by hand from the menu: Update Manager.
HIDE="mintwelcome mintreport mintupdate print-applet"
[ -n "$NO_BT" ] && HIDE="$HIDE blueman"
mkdir -p "$HOME/.config/autostart"
sudo mkdir -p /etc/skel/.config/autostart
for name in $HIDE; do
  for f in /etc/xdg/autostart/"$name"*.desktop; do
    [ -f "$f" ] || continue
    base="$(basename "$f")"
    sed '/^\[Desktop Entry\]/a Hidden=true' "$f" > "$HOME/.config/autostart/$base"
    sudo cp "$HOME/.config/autostart/$base" "/etc/skel/.config/autostart/$base"
    echo "    off: $base"
  done
done
# Window shadows and transparency are drawn by the old video card - leave it to
# Blender and Krita. Back on: the same command with "-s true".
if [ "$RAM_MB" -lt 6000 ] && command -v xfconf-query >/dev/null; then
  xfconf-query -c xfwm4 -p /general/use_compositing -n -t bool -s false 2>/dev/null \
    && echo "    off: window shadows and transparency" \
    || echo "    (could not reach XFCE settings - run from the desktop, not over ssh)"
fi

echo "==> 5/7 Google Chrome settings for every user (policies)"
POL=/etc/opt/chrome/policies/managed
sudo mkdir -p "$POL"
# Same file as optimize-school-linux.sh writes (Memory Saver on, no running
# in the background after closing) - only if that script hasn't been run
if [ ! -f "$POL/school.json" ]; then
  echo '{"HighEfficiencyModeEnabled": true, "BackgroundModeEnabled": false}' \
    | sudo tee "$POL/school.json" >/dev/null
fi
# No preloading of pages, no search suggestions while typing, no promo tabs,
# no "make Chrome default" nagging, no usage reports; Google Docs Offline
# extension always installed (needed for offline Docs/Sheets). Unused tabs go to
# sleep sooner (MemorySaverModeSavings 2 = maximum), no notifications from sites.
sudo tee "$POL/school-speed.json" >/dev/null <<'JSON'
{
  "NetworkPredictionOptions": 2,
  "SearchSuggestEnabled": false,
  "PromotionalTabsEnabled": false,
  "DefaultBrowserSettingEnabled": false,
  "MetricsReportingEnabled": false,
  "MemorySaverModeSavings": 2,
  "DefaultNotificationsSetting": 2,
  "ExtensionInstallForcelist": [
    "ghbmnnjooekpmoecnnnilnnbdlolhkhi;https://clients2.google.com/service/update2/crx"
  ]
}
JSON

echo "==> 6/7 Krita: 30 undo steps instead of 200 (less memory)"
python3 - "$HOME/.config/kritarc" <<'PY2'
import os, re, sys
path = sys.argv[1]
text = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
# These keys live at the top of the file, before the first [group]
m = re.search(r"^\[", text, re.M)
head, rest = (text[:m.start()], text[m.start():]) if m else (text, "")
head = re.sub(r"^undoStackLimit=.*\n?", "", head, flags=re.M)
os.makedirs(os.path.dirname(path), exist_ok=True)
open(path, "w", encoding="utf-8").write("undoStackLimit=30\n" + head + rest)
PY2

echo "==> 7/7 Blender 3.6: lighter settings"
BL="$HOME/apps/blender/blender"
if [ -x "$BL" ]; then
  # Files made on another PC (the lesson samples too) bring their own render
  # settings, 64 samples. This add-on lowers them each time a file is opened.
  ST="$HOME/.config/blender/3.6/scripts/startup"
  mkdir -p "$ST"
  cat > "$ST/school_light.py" <<'PY2'
# Written by speedup-mint.sh. Delete this file to undo.
import bpy
from bpy.app.handlers import persistent

@persistent
def school_light(*args):
    for sc in bpy.data.scenes:
        ee = getattr(sc, "eevee", None)
        if ee is None:
            continue
        # 0 means "no limit" in the viewport
        if ee.taa_samples == 0 or ee.taa_samples > 8:
            ee.taa_samples = 8
        if ee.taa_render_samples > 16:
            ee.taa_render_samples = 16

def register():
    bpy.app.handlers.load_post.append(school_light)

def unregister():
    if school_light in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.remove(school_light)
PY2
  PREFS_PY="$(mktemp --suffix=.py)"
  cat > "$PREFS_PY" <<'PY2'
import bpy
p = bpy.context.preferences
# Cycles renders on the processor only here: minutes per picture. Without it
# Blender also starts faster, and students can't switch to it by accident.
if "cycles" in p.addons:
    bpy.ops.preferences.addon_disable(module="cycles")
p.system.gl_texture_limit = "CLAMP_1024"   # big photos as textures: shown smaller
p.view.show_statusbar_memory = True        # memory use, bottom right corner
bpy.ops.wm.save_userpref()
print("SCHOOL_OK")
PY2
  if "$BL" -b --python "$PREFS_PY" 2>/dev/null | grep -q SCHOOL_OK; then
    echo "    done"
  else
    echo "    (could not write settings - Blender still works as before)"
  fi
  rm -f "$PREFS_PY"
else
  echo "    no Blender in ~/apps - skipped"
fi

# What no script can fix
echo
DISK="$(lsblk -dno PKNAME "$(findmnt -no SOURCE / 2>/dev/null)" 2>/dev/null | head -1 || true)"
echo "This PC: ${RAM_MB} MB RAM"
case "$(cat "/sys/block/$DISK/queue/rotational" 2>/dev/null)" in
  1) echo "Disk:    old hard disk (HDD) - an SSD will give more than everything above" ;;
  0) echo "Disk:    SSD, good" ;;
esac

echo
echo "Done. Restart the PC. Check: 'swapon --show' lists /dev/zram0, chrome://policy shows the policies."
