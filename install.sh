#!/bin/bash
# install.sh - pasang DikNom Printer untuk pengguna saat ini (tanpa root).
set -e

SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="$HOME/.local/share/diknom-printer"
BIN="$HOME/.local/bin"

mkdir -p "$DEST" "$BIN" "$HOME/.local/share/applications"

install -m 755 "$SRC/app/diknom-printer" "$DEST/diknom-printer"
install -m 755 "$SRC/tools/portstatus.py" "$DEST/portstatus.py"
install -m 755 "$SRC/tools/setorder.sh" "$DEST/setorder.sh"

install -m 755 "$SRC/tools/cekcetak" "$BIN/cekcetak"
install -m 755 "$SRC/tools/cetakfix" "$BIN/cetakfix"
install -m 755 "$SRC/tools/cetakfix-root" "$BIN/cetakfix-root"

cat > "$BIN/diknom-printer" <<EOF
#!/bin/sh
exec "/usr/bin/python3" "$DEST/diknom-printer" "\$@"
EOF
chmod 755 "$BIN/diknom-printer"

sed "s|^Exec=.*|Exec=$BIN/diknom-printer|" \
    "$SRC/desktop/diknom-printer.desktop" \
    > "$HOME/.local/share/applications/diknom-printer.desktop"

echo "Terpasang:"
echo "  $DEST/diknom-printer"
echo "  $BIN/diknom-printer"
echo "  $BIN/cekcetak"
echo "  $BIN/cetakfix"
echo "  entri menu: DikNom Printer"
echo
echo "Aturan udev (opsional, butuh sudo):"
echo "  sudo cp $SRC/udev/99-epson-l360.rules /etc/udev/rules.d/"
echo "  sudo udevadm control --reload-rules"
echo "  sudo udevadm trigger --subsystem-match=usbmisc"
