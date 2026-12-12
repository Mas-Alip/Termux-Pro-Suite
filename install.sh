#!/data/data/com.termux/files/usr/bin/bash
set -e
pkg update -y && pkg install -y python ffmpeg yt-dlp libjpeg-turbo zlib htop fastfetch git
pip install --break-system-packages pypdf pillow qrcode || pip install pypdf pillow qrcode
mkdir -p ~/bin
cp -f bin/* ~/bin/
chmod +x ~/bin/hub ~/bin/ttdl ~/bin/syspro ~/bin/share ~/bin/pdfkit ~/bin/mediakit ~/bin/qrkit ~/bin/gitbox 2>/dev/null || true
RC_FILE="$HOME/.zshrc"; [ ! -f "$RC_FILE" ] && RC_FILE="$HOME/.bashrc"
for cmd in hub ttdl syspro share pdfkit mediakit qrkit gitbox; do
  sed -i "/alias $cmd=/d" "$RC_FILE" 2>/dev/null || true
  printf '\nalias %s="~/bin/%s"\n' "$cmd" "$cmd" >> "$RC_FILE"
done
printf "\n\e[1;38;5;46m[✔] Instalasi selesai! Ketik 'hub' untuk membuka Command Center.\e[0m\n"
