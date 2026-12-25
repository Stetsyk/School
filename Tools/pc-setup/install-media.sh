#!/usr/bin/env bash
# Install Audacity (sound) and OpenShot (video) for grade 7 lessons II-07 ... II-15.
# Linux Mint / Ubuntu, needs internet and the admin password.
#
#   bash install-media.sh          - install both
#   bash install-media.sh check    - only show what is installed
set -e

if [ "${1:-}" != "check" ]; then
  sudo apt-get update
  sudo apt-get install -y audacity openshot-qt language-pack-uk
fi

for P in audacity openshot-qt; do
  V="$(dpkg-query -W -f='${Version}' "$P" 2>/dev/null || true)"
  echo "$P: ${V:-not installed}"
done
echo "RAM: $(awk '/MemTotal/ {printf "%.1f GB", $2/1048576}' /proc/meminfo) (OpenShot wants 4 GB or more)"
