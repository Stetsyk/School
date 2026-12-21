#!/usr/bin/env bash
# Install the same Blender version on every classroom PC.
# Blender goes into ~/apps (next to Krita and Thonny), gets a launcher on the
# bottom panel and an entry in the menu. No icon on the desktop.
# Ukrainian interface and light settings for weak PCs.
#
# Run as the student user, from the desktop (not over ssh):
#   bash install-blender.sh         - install Blender 3.6 LTS (default, needs OpenGL 3.3)
#   bash install-blender.sh check   - only show what this PC can run, install nothing
#   bash install-blender.sh 4.0     - install Blender 4.0 instead (needs OpenGL 4.3)
#
# Offline: the archive blender-<version>-linux-x64.tar.xz is looked for next to
# this script. If it isn't there, it is downloaded once and saved here, so copy
# this folder to a USB stick and the other PCs install without internet.
# Safe to run again: an installed version is not unpacked twice, the launcher
# is not added twice, settings are rewritten.
set -e

HERE="$(cd "$(dirname "$0")" && pwd)"
MODE="${1:-3.6}"
APPS="$HOME/apps"

if [ "$EUID" -eq 0 ]; then
  echo "Run as the student user, not with sudo: bash $0 $*"; exit 1
fi

# true if version $1 >= version $2
ver_ge() { [ "$(printf '%s\n%s\n' "$1" "$2" | sort -V | head -1)" = "$2" ]; }

# ---------- 1. What can this PC run? ----------
if ! command -v glxinfo >/dev/null; then
  echo "==> Installing mesa-utils (glxinfo) to read the OpenGL version"
  sudo apt-get install -y mesa-utils >/dev/null || true
fi
GLX="$(glxinfo -B 2>/dev/null || true)"
GL="$(printf '%s\n' "$GLX" | sed -n 's/.*Max core profile version: \([0-9.]*\).*/\1/p' | head -1)"
[ -z "$GL" ] && GL="$(printf '%s\n' "$GLX" | sed -n 's/.*OpenGL core profile version string: \([0-9.]*\).*/\1/p' | head -1)"
[ -z "$GL" ] && GL="$(printf '%s\n' "$GLX" | sed -n 's/.*OpenGL version string: \([0-9.]*\).*/\1/p' | head -1)"
GPU="$(printf '%s\n' "$GLX" | sed -n 's/.*OpenGL renderer string: //p' | head -1)"
RAM_MB=$(awk '/MemTotal/ {print int($2/1024)}' /proc/meminfo)

echo "==> This PC"
echo "    RAM:    ${RAM_MB} MB"
echo "    GPU:    ${GPU:-unknown}"
echo "    OpenGL: ${GL:-unknown (run from the desktop, not over ssh)}"
if [ -n "$GL" ]; then
  if   ver_ge "$GL" 4.3; then echo "    Fits:   Blender 4.0 and 3.6"
  elif ver_ge "$GL" 3.3; then echo "    Fits:   Blender 3.6 only (4.x needs OpenGL 4.3)"
  else                        echo "    Fits:   neither - too old even for 3.6 (only Blender 2.79)"
  fi
fi
if [ "$RAM_MB" -lt 3000 ]; then
  echo "    Note:   under 3 GB RAM - only simple scenes, close Chrome before Blender, zram is a must"
fi

[ "$MODE" = "check" ] && exit 0

VER="$MODE"
case "$VER" in
  3.6) NEED_GL=3.3 ;;
  4.0) NEED_GL=4.3 ;;
  *) echo "Unknown version '$VER'. Use: check | 3.6 | 4.0"; exit 1 ;;
esac
if [ -n "$GL" ] && ! ver_ge "$GL" "$NEED_GL"; then
  echo "This PC has OpenGL $GL, Blender $VER needs $NEED_GL - it would not start. Stopping."
  exit 1
fi

# ---------- 2. Find or download the archive ----------
TAR="$(ls "$HERE"/blender-"$VER".*-linux-x64.tar.xz 2>/dev/null | sort -V | tail -1 || true)"
if [ -z "$TAR" ]; then
  URL="https://download.blender.org/release/Blender$VER/"
  echo "==> Looking for the newest Blender $VER.x on blender.org"
  NAME="$(wget -qO- "$URL" | grep -o "blender-$VER\.[0-9]*-linux-x64\.tar\.xz" | sort -uV | tail -1 || true)"
  if [ -z "$NAME" ]; then
    echo "No internet, and no blender-$VER.x-linux-x64.tar.xz next to this script."
    echo "Download it from $URL and put it here: $HERE"; exit 1
  fi
  echo "==> Downloading $NAME (about 200-300 MB) into $HERE"
  wget -O "$HERE/$NAME.part" "$URL$NAME"
  mv "$HERE/$NAME.part" "$HERE/$NAME"
  TAR="$HERE/$NAME"
fi
FULL="$(basename "$TAR" .tar.xz)"          # e.g. blender-3.6.23-linux-x64
echo "==> Using $FULL"

# ---------- 3. Unpack into ~/apps ----------
mkdir -p "$APPS"
if [ ! -x "$APPS/$FULL/blender" ]; then
  echo "==> Unpacking into $APPS/$FULL (takes a minute)"
  tar -xJf "$TAR" -C "$APPS"
fi
ln -sfn "$FULL" "$APPS/blender"            # ~/apps/blender -> current version
BIN="$APPS/blender/blender"
ICON="$APPS/blender/blender.svg"

# Menu entry (Whisker menu -> Graphics), for this user only
MENU_DIR="$HOME/.local/share/applications"
MENU="$MENU_DIR/blender-school.desktop"
mkdir -p "$MENU_DIR"
write_desktop() {
cat > "$1" <<EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=Blender
GenericName=3D modelling
Comment=Blender $VER
Exec="$BIN" %f
Icon=$ICON
Terminal=false
Categories=Graphics;3DGraphics;
MimeType=application/x-blender;
StartupWMClass=Blender
EOF
}
write_desktop "$MENU"
update-desktop-database "$MENU_DIR" 2>/dev/null || true

# ---------- 4. Remove the desktop icon and the old /opt install ----------
DESK="$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")"
if [ -f "$DESK/blender.desktop" ]; then
  echo "==> Removing the Blender icon from the desktop"
  rm -f "$DESK/blender.desktop"
fi
# An earlier version of this script put Blender into /opt - clean that up
if [ -f /usr/share/applications/blender-school.desktop ] || [ -L /opt/blender ]; then
  echo "==> Removing the old Blender copy in /opt (from the previous version of this script)"
  sudo rm -f /usr/share/applications/blender-school.desktop
  case "$(readlink /usr/local/bin/blender 2>/dev/null)" in
    /opt/blender*) sudo rm -f /usr/local/bin/blender ;;
  esac
  if [ -L /opt/blender ]; then
    OLD="$(readlink -f /opt/blender)"
    case "$OLD" in /opt/blender-*-linux-x64) sudo rm -rf "$OLD" ;; esac
    sudo rm -f /opt/blender
  fi
fi

# ---------- 5. Launcher on the bottom panel (XFCE) ----------
add_panel_launcher() {
  command -v xfconf-query >/dev/null || { echo "    (no XFCE panel found - add Blender to the panel by hand)"; return; }
  local q="xfconf-query -c xfce4-panel"
  local LDIR="$HOME/.config/xfce4/panel"

  # Already have a Blender launcher (made by hand or by this script)? Point it here.
  local existing
  existing="$(grep -lis 'blender' "$LDIR"/launcher-*/*.desktop 2>/dev/null || true)"
  if [ -n "$existing" ]; then
    echo "==> Blender is already on the panel - updating the launcher"
    local f
    for f in $existing; do write_desktop "$f"; done
    return
  fi

  # Bottom panel = the one with the window list (tasklist); otherwise the first panel
  local panels panel="" p id
  panels="$($q -p /panels 2>/dev/null | grep -E '^[0-9]+$' || true)"
  for p in $panels; do
    for id in $($q -p /panels/panel-$p/plugin-ids 2>/dev/null | grep -E '^[0-9]+$'); do
      if [ "$($q -p /plugins/plugin-$id 2>/dev/null)" = "tasklist" ]; then panel="$p"; break 2; fi
    done
  done
  [ -z "$panel" ] && panel="$(printf '%s\n' $panels | head -1)"
  [ -z "$panel" ] && { echo "    (no XFCE panel found - add Blender to the panel by hand)"; return; }

  # New plugin id = biggest existing + 1
  local new
  new=$(( $($q -l | sed -n 's|^/plugins/plugin-\([0-9]*\).*|\1|p' | sort -n | tail -1) + 1 ))

  mkdir -p "$LDIR/launcher-$new"
  write_desktop "$LDIR/launcher-$new/blender-school.desktop"
  $q -p /plugins/plugin-$new -n -t string -s launcher
  $q -p /plugins/plugin-$new/items -n -a -t string -s blender-school.desktop

  # Put it right after the last launcher already on that panel (where Chrome, Krita... are);
  # if the panel has no launchers - at the end
  local ids=() last=-1 i=0 args=()
  for id in $($q -p /panels/panel-$panel/plugin-ids | grep -E '^[0-9]+$'); do
    ids+=("$id")
    [ "$($q -p /plugins/plugin-$id 2>/dev/null)" = "launcher" ] && last=$i
    i=$((i + 1))
  done
  [ "$last" -lt 0 ] && last=$(( ${#ids[@]} - 1 ))
  for i in "${!ids[@]}"; do
    args+=(-t int -s "${ids[$i]}")
    [ "$i" -eq "$last" ] && args+=(-t int -s "$new")
  done
  [ ${#ids[@]} -eq 0 ] && args=(-t int -s "$new")
  $q -p /panels/panel-$panel/plugin-ids -n -a "${args[@]}"

  echo "==> Added Blender to the bottom panel, restarting the panel"
  # "xfce4-panel -r" alone can close the panel and never bring it back
  # (seen on a classroom PC), so make sure a panel is running afterwards.
  xfce4-panel -r >/dev/null 2>&1 || true
  sleep 3
  local t
  for t in 1 2 3 4 5 6 7 8 9 10; do
    pgrep -u "$USER" -x xfce4-panel >/dev/null && return
    sleep 1
  done
  echo "    the panel did not come back - starting it again"
  # setsid: the panel keeps running after this terminal is closed
  setsid -f xfce4-panel >/dev/null 2>&1 < /dev/null || true
}
add_panel_launcher

# ---------- 6. Light settings + Ukrainian interface ----------
# Same language settings as the lesson screenshots (Tools/slides/blendershot.py).
echo "==> Writing Blender settings for $USER"
PREFS_PY="$(mktemp --suffix=.py)"
cat > "$PREFS_PY" <<'PY'
import bpy
p = bpy.context.preferences

def put(obj, name, value):
    if hasattr(obj, name):
        try:
            setattr(obj, name, value)
        except Exception as e:
            print("skip", name, e)

# Ukrainian, as in the presentations ("Куб", "Сфера" for new objects)
put(p.view, "language", "uk_UA")
put(p.view, "use_translate_interface", True)
put(p.view, "use_translate_tooltips", True)
put(p.view, "use_translate_new_dataname", True)
# Lighter viewport for old integrated graphics
put(p.system, "viewport_aa", "OFF")
put(p.system, "anisotropic_filter", "FILTER_0")
put(p.system, "use_edit_mode_smooth_wire", False)
# Fewer undo steps = less RAM on 2-4 GB machines
put(p.edit, "undo_steps", 16)
bpy.ops.wm.save_userpref()

# Startup scene: fewer EEVEE samples (viewport Material Preview and render)
sc = bpy.context.scene
if hasattr(sc, "eevee"):
    put(sc.eevee, "taa_samples", 8)
    put(sc.eevee, "taa_render_samples", 16)
bpy.ops.wm.save_homefile()
PY
"$BIN" -b --python "$PREFS_PY" >/dev/null 2>&1 || echo "    (could not write settings - Blender still works, just with defaults)"
rm -f "$PREFS_PY"

# ---------- 7. Warn about other Blender copies ----------
if dpkg -s blender >/dev/null 2>&1; then
  echo "Note: there is also Blender from apt. To keep one version: sudo apt remove blender"
fi
if command -v flatpak >/dev/null && flatpak list 2>/dev/null | grep -q org.blender.Blender; then
  echo "Note: there is also Blender from Flatpak. To keep one version: flatpak uninstall org.blender.Blender"
fi

echo "Done: Blender $VER in $APPS/$FULL. Start it from the bottom panel or the menu."
echo "Other student accounts on this PC: log in as them and run this script again (no download needed)."
