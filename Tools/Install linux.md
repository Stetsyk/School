sudo dd if=~/Downloads/ubuntu-24.04.1-desktop-amd64.iso of=/dev/rdisk3 bs=4m && sync && diskutil eject /dev/disk3
diskutil unmountDisk /dev/disk3 && sudo dd if=$HOME/Desktop/linuxmint-22.3-xfce-64bit.iso of=/dev/rdisk3 bs=4m && sync && diskutil eject /dev/disk3

