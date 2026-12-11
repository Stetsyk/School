#!/usr/bin/env bash
# Install the same Blender version on every classroom PC
# (portable build from blender.org into /opt, menu + desktop shortcut,
#  Ukrainian interface and light settings for weak PCs).
#
# Run as the student user (it asks for the sudo password for the system part):
#   bash install-blender.sh check   - only show what this PC can run, install nothing
#   bash install-blender.sh         - install Blender 3.6 LTS (default, needs OpenGL 3.3)
#   bash install-blender.sh 4.0     - install Blender 4.0 (needs OpenGL 4.3)
#
# Offline: the archive blender-<version>-linux-x64.tar.xz is looked for next to
# this script. If it isn't there, it is downloaded once and saved here, so copy
# this folder to a USB stick and the other PCs install without internet.
# Safe to run again: an installed version is not unpacked twice, settings are rewritten.
set -e

HERE="$(cd "$(dirname "$0")" && pwd)"
MODE="${1:-3.6}"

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

# ---------- 3. Unpack into /opt (system part, needs sudo) ----------
if [ ! -x "/opt/$FULL/blender" ]; then
  echo "==> Unpacking into /opt/$FULL"
  sudo tar -xJf "$TAR" -C /opt
fi
sudo ln -sfn "/opt/$FULL" /opt/blender
sudo ln -sf /opt/blender/blender /usr/local/bin/blender

LAUNCHER=/usr/share/applications/blender-school.desktop
sudo tee "$LAUNCHER" >/dev/null <<EOF
[Desktop Entry]
Type=Application
Name=Blender
GenericName=3D modelling
Comment=Blender $VER
Exec=/opt/blender/blender %f
Icon=/opt/blender/blender.svg
Terminal=false
Categories=Graphics;3DGraphics;
MimeType=application/x-blender;
StartupWMClass=Blender
EOF

# ---------- 4. Light settings + Ukrainian interface ----------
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
/opt/blender/blender -b --python "$PREFS_PY" >/dev/null 2>&1 || echo "    (could not write settings - Blender still works, just with defaults)"
rm -f "$PREFS_PY"

CFG="$HOME/.config/blender/$VER/config"
if [ -f "$CFG/userpref.blend" ]; then
  # New user accounts made later get the same settings
  sudo mkdir -p "/etc/skel/.config/blender/$VER/config"
  sudo cp -r "$CFG/." "/etc/skel/.config/blender/$VER/config/"
fi

# ---------- 5. Desktop shortcut for this user ----------
DESK="$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")"
if [ -d "$DESK" ]; then
  cp "$LAUNCHER" "$DESK/blender.desktop"
  chmod +x "$DESK/blender.desktop"
  # XFCE asks "untrusted launcher?" unless the file is marked as trusted
  gio set "$DESK/blender.desktop" metadata::xfce-exe-checksum \
    "$(sha256sum "$DESK/blender.desktop" | cut -d' ' -f1)" 2>/dev/null || true
fi

# ---------- 6. Warn about other Blender copies ----------
if dpkg -s blender >/dev/null 2>&1; then
  echo "Note: there is also Blender from apt. To keep one version: sudo apt remove blender"
fi
if command -v flatpak >/dev/null && flatpak list 2>/dev/null | grep -q org.blender.Blender; then
  echo "Note: there is also Blender from Flatpak. To keep one version: flatpak uninstall org.blender.Blender"
fi

echo "Done: Blender $VER ($FULL). Open it from the menu or the desktop shortcut."
echo "Other student accounts on this PC: log in as them and run this script again (no download needed)."
