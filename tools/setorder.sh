#!/bin/bash
# setorder.sh - atur urutan cetak antrean EPSON-L360.
# Pemakaian: setorder.sh normal|reverse
PRINTER=EPSON-L360

case "$1" in
  normal|Normal)   NILAI=Normal ;;
  reverse|Reverse) NILAI=Reverse ;;
  *)
    echo "Pemakaian: $0 normal|reverse" >&2
    exit 2
    ;;
esac

lpadmin -p "$PRINTER" -o OutputOrder="$NILAI" 2>/tmp/setorder.err
if [ $? -ne 0 ]; then
  { echo "GAKAL"; cat /tmp/setorder.err; } > /tmp/diknom-printer-order.txt
  chmod 644 /tmp/diknom-printer-order.txt
  exit 1
fi

echo "$NILAI" > /tmp/diknom-printer-order.txt
chmod 644 /tmp/diknom-printer-order.txt
