import os, sys, socket, subprocess, qrcode
from PIL import Image

OUT_DIR = "/storage/emulated/0/DCIM/QR-Kit"
RISH = os.path.expanduser("~/rish")
os.makedirs(OUT_DIR, exist_ok=True)

def clear():
    os.system('clear')

def pause():
    input("\n\033[38;5;244mTekan [Enter] untuk kembali ke menu...\033[0m")

def scan_media(filepath):
    if os.path.exists(RISH) and os.access(RISH, os.X_OK):
        cmd = f'content insert --uri content://media/external/images/media --bind _data:s:"{filepath}" --bind mime_type:s:"image/png"'
        subprocess.run([RISH, "-c", cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

def render_qr(data, save_name=None):
    qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=10, border=2)
    qr.add_data(data)
    qr.make(fit=True)
    print("\n\033[1;38;5;46m[✔] QR Code Berhasil Dibuat (Arahkan kamera HP lain ke layar):\033[0m\n")
    qr.print_ascii(invert=True)
    if save_name:
        safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in save_name)
        out_path = os.path.join(OUT_DIR, f"{safe}.png")
        img = qr.make_image(fill_color="black", back_color="white")
        img.save(out_path)
        scan_media(out_path)
        print(f"\n\033[1;38;5;51m[💾] Tersimpan di Galeri: DCIM/QR-Kit/{safe}.png\033[0m")

while True:
    clear()
    print("\033[1;38;5;51m╔══════════════════════════════════════════════════╗\e[0m")
    print("\033[1;38;5;51m║        ⚡ OFFLINE QR CODE STUDIO (QRKIT) ⚡      ║\e[0m")
    print("\033[1;38;5;51m╚══════════════════════════════════════════════════╝\e[0m")
    print("\033[38;5;213m  Output Galeri: DCIM/QR-Kit  •  100% Offline\033[0m\n")
    print("  \033[38;5;46m[1]\033[0m Tampilkan QR Code di Terminal (Cepat / Tanpa Simpan)")
    print("  \033[38;5;46m[2]\033[0m Buat QR Code & Simpan ke Galeri (PNG HD)")
    print("  \033[38;5;46m[3]\033[0m QR Code Wi-Fi Auto-Connect (Scan Langsung Nyambung)")
    print("  \033[38;5;46m[4]\033[0m QR Code Server Transfer File (share) Instan")
    print("  \033[38;5;196m[0]\033[0m Keluar\n")

    opt = input("\033[1;38;5;51mPilih menu [0-4]: \033[0m").strip()

    if opt == "1":
        clear()
        print("\033[1;38;5;51m=== QR CODE TERMINAL CEPAT ===\033[0m\n")
        txt = input("Masukkan teks atau link URL: ").strip()
        if txt:
            render_qr(txt, save_name=None)
        pause()

    elif opt == "2":
        clear()
        print("\033[1;38;5;51m=== BUAT & SIMPAN QR CODE KE GALERI ===\033[0m\n")
        txt = input("Masukkan teks atau link URL: ").strip()
        fname = input("Nama file gambar (tanpa .png, default: QR_Code): ").strip() or "QR_Code"
        if txt:
            render_qr(txt, save_name=fname)
        pause()

    elif opt == "3":
        clear()
        print("\033[1;38;5;51m=== QR CODE WI-FI AUTO-CONNECT ===\033[0m\n")
        ssid = input("Nama Wi-Fi (SSID): ").strip()
        pwd = input("Password Wi-Fi (kosongkan jika tanpa password): ").strip()
        sec = "nopass" if not pwd else "WPA"
        wifi_payload = f"WIFI:T:{sec};S:{ssid};P:{pwd};;"
        save_q = input("Simpan gambar ke Galeri juga? [y/N]: ").strip().lower()
        render_qr(wifi_payload, save_name=f"WiFi_{ssid}" if save_q == "y" else None)
        pause()

    elif opt == "4":
        clear()
        ip = get_local_ip()
        url = f"http://{ip}:8080"
        print("\033[1;38;5;51m=== QR CODE SERVER TRANSFER FILE (SHARE) ===\033[0m\n")
        print(f"Alamat Server Lokal: \033[1;38;5;46m{url}\033[0m")
        render_qr(url, save_name=None)
        pause()

    elif opt == "0":
        clear()
        sys.exit(0)
