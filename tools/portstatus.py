#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""Baca status kertas/error printer Epson lewat USB (butuh root).

Hasil ditulis ke /tmp/diknom-printer-kertas.txt supaya bisa dibaca
aplikasi DikNom Printer setelah pkexec selesai.
"""
import os
import io
import fcntl
import struct
import ctypes

OUT = "/tmp/diknom-printer-kertas.txt"
CLAIM = 0x8004550F
RELEASE = 0x80045510
CONTROL = 0xC0185500


def tulis(teks):
    with open(OUT, "w") as f:
        f.write(teks)
    os.chmod(OUT, 0o644)


def cari_device():
    base = "/sys/bus/usb/devices"
    for nama in sorted(os.listdir(base)):
        p = os.path.join(base, nama)
        try:
            vid = open(p + "/idVendor").read().strip()
            pid = open(p + "/idProduct").read().strip()
            bus = int(open(p + "/busnum").read())
            dev = int(open(p + "/devnum").read())
        except Exception:
            continue
        if vid == "04b8":
            return f"/dev/bus/usb/{bus:03d}/{dev:03d}", nama, pid
    return None, None, None


def main():
    path, nama, pid = cari_device()
    if not path:
        tulis("Printer Epson tidak terdeteksi di USB.\n"
              "Periksa kabel dan tombol power printer.")
        return
    try:
        fd = os.open(path, os.O_RDWR)
    except OSError as exc:
        tulis(f"Tidak bisa membuka {path}: {exc}")
        return

    hasil = [f"Perangkat : {nama} ({path})"]
    try:
        fcntl.ioctl(fd, CLAIM, struct.pack("I", 1))
    except OSError as exc:
        hasil.append(f"Interface sedang dipakai proses lain: {exc}")
        hasil.append("Coba lagi saat printer tidak sedang mencetak.")
        tulis("\n".join(hasil))
        os.close(fd)
        return

    try:
        buf = ctypes.create_string_buffer(2)
        # struct usbdevfs_ctrltransfer: 4 biner + 2 u16 + u32 + padding + pointer 8 byte
        pkt = struct.pack("BBHHHI4xQ", 0xA1, 0x01, 0, 1, 1, 2000,
                          ctypes.addressof(buf))
        fcntl.ioctl(fd, CONTROL, bytearray(pkt))
        b = buf.raw[0]
        hasil.append(f"Status byte: 0x{b:02x} ({b:08b})")
        hasil.append("Error      : " + ("ADA MASALAH" if not (b & 0x08) else "tidak ada"))
        hasil.append("Terpilih   : " + ("ya" if b & 0x10 else "tidak"))
        hasil.append("Kertas     : " + ("KERTAS HABIS" if b & 0x20 else "ada"))
    except OSError as exc:
        hasil.append(f"Gagal membaca status: {exc}")
    finally:
        try:
            fcntl.ioctl(fd, RELEASE, struct.pack("I", 1))
        except OSError:
            pass
        os.close(fd)

    tulis("\n".join(hasil))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:                       # noqa: BLE001
        tulis(f"Terjadi kesalahan: {exc}")
