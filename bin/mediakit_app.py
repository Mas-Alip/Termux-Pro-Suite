import os, sys, glob, subprocess
from PIL import Image

OUT_VID = "/storage/emulated/0/DCIM/MediaKit"
OUT_AUD = "/storage/emulated/0/Music/MediaKit"
RISH = os.path.expanduser("~/rish")
os.makedirs(OUT_VID, exist_ok=True)
os.makedirs(OUT_AUD, exist_ok=True)

def clear():
    os.system('clear')

def pause():
    input("\n\033[38;5;244mTekan [Enter] untuk kembali ke menu...\033[0m")

def scan_media(filepath, mime):
    if os.path.exists(RISH) and os.access(RISH, os.X_OK):
        cmd = f'content insert --uri content://media/external/video/media --bind _data:s:"{filepath}" --bind mime_type:s:"{mime}"'
        if mime.startswith("image/"):
            cmd = f'content insert --uri content://media/external/images/media --bind _data:s:"{filepath}" --bind mime_type:s:"{mime}"'
        elif mime.startswith("audio/"):
            cmd = f'content insert --uri content://media/external/audio/media --bind _data:s:"{filepath}" --bind mime_type:s:"{mime}"'
        subprocess.run([RISH, "-c", cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def pick_folder(media_type="video"):
    print(f"\n\033[38;5;213mPilih folder sumber {media_type}:\033[0m")
    print("  [1] Galeri Kamera (/storage/emulated/0/DCIM/Camera)")
    print("  [2] Download (/storage/emulated/0/Download)")
    if media_type == "image":
        print("  [3] Screenshots (/storage/emulated/0/DCIM/Screenshots)")
    else:
        print("  [3] Movies (/storage/emulated/0/Movies)")
    c = input("Pilih [1-3] (Default 1): ").strip()
    if c == "2": return "/storage/emulated/0/Download"
    if c == "3":
        return "/storage/emulated/0/DCIM/Screenshots" if media_type == "image" else "/storage/emulated/0/Movies"
    return "/storage/emulated/0/DCIM/Camera"

def list_media(folder, exts):
    files = []
    for e in exts:
        files.extend(glob.glob(os.path.join(folder, e)))
    return sorted(files, key=os.path.getmtime, reverse=True)[:20]

while True:
    clear()
    print("\033[1;38;5;51m╔══════════════════════════════════════════════════╗\033[0m")
    print("\033[1;38;5;51m║     ⚡ FFMPEG MEDIA & BATCH COMPRESSOR PRO ⚡    ║\033[0m")
    print("\033[1;38;5;51m╚══════════════════════════════════════════════════╝\033[0m")
    print("\033[38;5;213m  Output Galeri: DCIM/MediaKit  •  Engine: FFmpeg\033[0m\n")
    print("  \033[38;5;46m[1]\033[0m Kompres Video Berat -> Ringan Siap WhatsApp")
    print("  \033[38;5;46m[2]\033[0m Ekstrak Audio MP3 dari Video (192 kbps)")
    print("  \033[38;5;46m[3]\033[0m Potong / Trim Durasi Video (Instan Tanpa Render Ulang)")
    print("  \033[38;5;46m[4]\033[0m Kompres & Ubah Foto Massal (JPG Ringan / WebP)")
    print("  \033[1;38;5;46m[5]\033[0m Upscale & Pertajam Gambar (AI Real-ESRGAN)")
    print("  \033[38;5;196m[0]\033[0m Keluar\n")

    opt = input("\033[1;38;5;51mPilih menu [0-5]: \033[0m").strip()

    if opt == "5":
        import subprocess
        subprocess.run([os.path.expanduser("~/bin/hd_upscale")])
    elif opt == "1":
        clear()
        print("\033[1;38;5;51m=== KOMPRES VIDEO SIAP WHATSAPP ===\033[0m")
        folder = pick_folder("video")
        vids = list_media(folder, ("*.mp4", "*.mkv", "*.mov", "*.MP4"))
        if not vids:
            print(f"\n\033[38;5;196m[!] Tidak ada video ditemukan di {folder}.\033[0m")
            pause(); continue
        print("\n20 Video terbaru:")
        for idx, f in enumerate(vids, 1):
            mb = os.path.getsize(f) / (1024 * 1024)
            print(f"  [{idx}] {os.path.basename(f)} ({mb:.1f} MB)")
        try:
            idx = int(input("\nPilih nomor video: ").strip()) - 1
            src = vids[idx]
            print("\nPilih tingkat kompresi:")
            print("  [1] Seimbang (720p, Jernih & Hemat Kuota - Rekomendasi)")
            print("  [2] Ultra Ringan (480p, Super Kecil untuk Grup WA)")
            lvl = input("Pilih [1-2] (Default 1): ").strip()
            scale = "scale=-2:480" if lvl == "2" else "scale=-2:720"
            crf = "30" if lvl == "2" else "27"
            base = os.path.splitext(os.path.basename(src))[0]
            out_path = os.path.join(OUT_VID, f"{base}_kompres.mp4")
            print("\n\033[38;5;51m[⏳] Memproses video dengan FFmpeg...\033[0m\n")
            subprocess.run([
                "ffmpeg", "-y", "-i", src,
                "-vf", scale, "-c:v", "libx264", "-crf", crf, "-preset", "veryfast",
                "-c:a", "aac", "-b:a", "96k", out_path
            ], check=True)
            scan_media(out_path, "video/mp4")
            old_mb = os.path.getsize(src) / (1024 * 1024)
            new_mb = os.path.getsize(out_path) / (1024 * 1024)
            print(f"\n\033[1;38;5;46m[✔] SELESAI! {old_mb:.1f} MB -> {new_mb:.1f} MB\033[0m")
            print(f"Tersimpan di Galeri: DCIM/MediaKit/{base}_kompres.mp4")
        except Exception as e:
            print(f"\n\033[38;5;196m[✘] Error: {e}\033[0m")
        pause()

    elif opt == "2":
        clear()
        print("\033[1;38;5;51m=== EKSTRAK AUDIO MP3 DARI VIDEO ===\033[0m")
        folder = pick_folder("video")
        vids = list_media(folder, ("*.mp4", "*.mkv", "*.mov", "*.MP4"))
        if not vids:
            print(f"\n\033[38;5;196m[!] Tidak ada video ditemukan di {folder}.\033[0m")
            pause(); continue
        for idx, f in enumerate(vids, 1):
            print(f"  [{idx}] {os.path.basename(f)}")
        try:
            idx = int(input("\nPilih nomor video: ").strip()) - 1
            src = vids[idx]
            base = os.path.splitext(os.path.basename(src))[0]
            out_path = os.path.join(OUT_AUD, f"{base}.mp3")
            print("\n\033[38;5;51m[⏳] Mengekstrak audio MP3...\033[0m\n")
            subprocess.run([
                "ffmpeg", "-y", "-i", src, "-vn", "-c:a", "libmp3lame", "-b:a", "192k", out_path
            ], check=True)
            scan_media(out_path, "audio/mpeg")
            print(f"\n\033[1;38;5;46m[✔] Berhasil! Tersimpan di Music/MediaKit/{base}.mp3\033[0m")
        except Exception as e:
            print(f"\n\033[38;5;196m[✘] Error: {e}\033[0m")
        pause()

    elif opt == "3":
        clear()
        print("\033[1;38;5;51m=== POTONG / TRIM DURASI VIDEO ===\033[0m")
        folder = pick_folder("video")
        vids = list_media(folder, ("*.mp4", "*.mkv", "*.mov", "*.MP4"))
        if not vids:
            print(f"\n\033[38;5;196m[!] Tidak ada video ditemukan di {folder}.\033[0m")
            pause(); continue
        for idx, f in enumerate(vids, 1):
            print(f"  [{idx}] {os.path.basename(f)}")
        try:
            idx = int(input("\nPilih nomor video: ").strip()) - 1
            src = vids[idx]
            start_t = input("Waktu mulai (contoh 00:00:05 atau detik 5): ").strip() or "0"
            end_t = input("Waktu selesai (contoh 00:00:30 atau detik 30): ").strip()
            base = os.path.splitext(os.path.basename(src))[0]
            out_path = os.path.join(OUT_VID, f"{base}_trim.mp4")
            subprocess.run([
                "ffmpeg", "-y", "-ss", start_t, "-to", end_t, "-i", src, "-c", "copy", out_path
            ], check=True)
            scan_media(out_path, "video/mp4")
            print(f"\n\033[1;38;5;46m[✔] Video terpotong instan -> DCIM/MediaKit/{base}_trim.mp4\033[0m")
        except Exception as e:
            print(f"\n\033[38;5;196m[✘] Error: {e}\033[0m")
        pause()

    elif opt == "4":
        clear()
        print("\033[1;38;5;51m=== KOMPRES & KONVERSI FOTO MASSAL ===\033[0m")
        folder = pick_folder("image")
        imgs = list_media(folder, ("*.jpg", "*.jpeg", "*.png", "*.JPG", "*.JPEG", "*.PNG"))
        if not imgs:
            print(f"\n\033[38;5;196m[!] Tidak ada foto ditemukan di {folder}.\033[0m")
            pause(); continue
        print("\n20 Foto terbaru:")
        for idx, f in enumerate(imgs, 1):
            kb = os.path.getsize(f) / 1024
            print(f"  [{idx}] {os.path.basename(f)} ({kb:.0f} KB)")
        sel = input("\nPilih nomor foto (contoh: 1,2,3 atau ketik 'all'): ").strip()
        fmt = input("Format output [1] JPG Kompres (75%)  [2] WebP Super Ringan (Default 1): ").strip()
        ext_out = "webp" if fmt == "2" else "jpg"
        mime_out = "image/webp" if fmt == "2" else "image/jpeg"
        try:
            chosen = imgs if sel.lower() == "all" else [imgs[int(x.strip()) - 1] for x in sel.split(",") if x.strip()]
            for p in chosen:
                im = Image.open(p).convert("RGB")
                base = os.path.splitext(os.path.basename(p))[0]
                out_path = os.path.join(OUT_VID, f"{base}_opt.{ext_out}")
                im.save(out_path, quality=75, optimize=True)
                scan_media(out_path, mime_out)
            print(f"\n\033[1;38;5;46m[✔] Berhasil mengoptimasi {len(chosen)} foto -> Galeri DCIM/MediaKit\033[0m")
        except Exception as e:
            print(f"\n\033[38;5;196m[✘] Error: {e}\033[0m")
        pause()

    elif opt == "0":
        clear()
        sys.exit(0)
