#!/usr/bin/env bash
# Speed up Linux Mint XFCE and Google Chrome on old classroom PCs.
# Run as the student user (asks for the sudo password for the system part):
#   bash speedup-mint.sh
# Safe to run again. What it does and how to undo it:
# «Швидкодія Chrome і Linux Mint на старих ПК.md» in this folder.
set -e

if [ "$EUID" -eq 0 ]; then
  echo "Run as the student user, not with sudo: bash $0"; exit 1
fi

echo "==> 1/4 zram (compressed memory instead of the slow disk)"
if swapon --show 2>/dev/null | grep -q zram; then
  echo "    already on"
else
  sudo apt-get install -y zram-tools >/dev/null
  printf "ALGO=zstd\nPERCENT=50\n" | sudo tee /etc/default/zramswap >/dev/null
  sudo systemctl restart zramswap || echo "    will start after reboot"
fi
echo "vm.swappiness=100" | sudo tee /etc/sysctl.d/99-zram.conf >/dev/null
sudo sysctl -q -p /etc/sysctl.d/99-zram.conf || true

echo "==> 2/4 Background services nobody uses in a classroom"
# ModemManager: 3G/4G modems. cups-browsed: hunts for network printers
# (printing to a printer that is already set up keeps working).
for svc in ModemManager cups-browsed kerneloops; do
  if systemctl list-unit-files "$svc.service" 2>/dev/null | grep -q "$svc"; then
    sudo systemctl disable --now "$svc" >/dev/null 2>&1 && echo "    off: $svc" || true
  fi
done
# Bluetooth only if this PC has no Bluetooth adapter at all
if [ -z "$(ls /sys/class/bluetooth 2>/dev/null)" ]; then
  NO_BT=1
  if systemctl list-unit-files bluetooth.service 2>/dev/null | grep -q bluetooth; then
    sudo systemctl disable --now bluetooth >/dev/null 2>&1 && echo "    off: bluetooth (no adapter)" || true
  fi
fi

echo "==> 3/4 Programs that start with the desktop (for this user and new users)"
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

echo "==> 4/4 Google Chrome settings for every user (policies)"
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
# extension always installed (needed for offline Docs/Sheets).
sudo tee "$POL/school-speed.json" >/dev/null <<'JSON'
{
  "NetworkPredictionOptions": 2,
  "SearchSuggestEnabled": false,
  "PromotionalTabsEnabled": false,
  "DefaultBrowserSettingEnabled": false,
  "MetricsReportingEnabled": false,
  "ExtensionInstallForcelist": [
    "ghbmnnjooekpmoecnnnilnnbdlolhkhi;https://clients2.google.com/service/update2/crx"
  ]
}
JSON

echo
echo "Done. Restart the PC. Check: 'swapon --show' lists /dev/zram0, chrome://policy shows the policies."
