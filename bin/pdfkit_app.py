import os, sys, glob
from pypdf import PdfReader, PdfWriter
from PIL import Image

OUT_DIR = "/storage/emulated/0/Download/PDF-Kit"
os.makedirs(OUT_DIR, exist_ok=True)

def clear():
    os.system('clear')

def pause():
    input("\n\033[38;5;244mTekan [Enter] untuk kembali ke menu...\033[0m")

def list_pdfs(folder):
    return sorted(glob.glob(os.path.join(folder, "*.pdf")) + glob.glob(os.path.join(folder, "*.PDF")))

def choose_folder():
    print("\n\033[38;5;213mPilih folder sumber file:\033[0m")
    print("  [1] Download (/storage/emulated/0/Download)")
    print("  [2] Documents (/storage/emulated/0/Documents)")
    print("  [3] Download/PDF-Kit")
    c = input("Pilih [1-3] (Default 1): ").strip()
    if c == "2": return "/storage/emulated/0/Documents"
    if c == "3": return OUT_DIR
    return "/storage/emulated/0/Download"

while True:
    clear()
    print("\033[1;38;5;51m╔══════════════════════════════════════════════════╗\033[0m")
    print("\033[1;38;5;51m║       ⚡ OFFLINE PDF & DOCUMENT TOOLKIT ⚡       ║\033[0m")
    print("\033[1;38;5;51m╚══════════════════════════════════════════════════╝\033[0m")
    print("\033[38;5;213m  Output Folder: Download/PDF-Kit  •  100% Offline\033[0m\n")
    print("  \033[38;5;46m[1]\033[0m Gabung (Merge) Banyak PDF Jadi Satu")
    print("  \033[38;5;46m[2]\033[0m Pisah / Ambil Halaman Tertentu (Split PDF)")
    print("  \033[38;5;46m[3]\033[0m Kompres Ukuran File PDF (Kecilkan MB)")
    print("  \033[38;5;46m[4]\033[0m Ubah Kumpulan Foto/Struk Jadi Satu PDF")
    print("  \033[38;5;196m[0]\033[0m Keluar\n")

    opt = input("\033[1;38;5;51mPilih menu [0-4]: \033[0m").strip()

    if opt == "1":
        clear()
        print("\033[1;38;5;51m=== GABUNG (MERGE) BANYAK PDF ===\033[0m")
        folder = choose_folder()
        pdfs = list_pdfs(folder)
        if len(pdfs) < 2:
            print(f"\n\033[38;5;196m[!] Minimal butuh 2 file PDF di {folder}.\033[0m")
            pause()
            continue
        print("\nDaftar PDF ditemukan:")
        for idx, f in enumerate(pdfs, 1):
            print(f"  [{idx}] {os.path.basename(f)}")
        sel = input("\nMasukkan urutan nomor dipisah koma (contoh: 1,3,2): ").strip()
        out_name = input("Nama file hasil (tanpa .pdf, default: Gabungan): ").strip() or "Gabungan"
        try:
            indices = [int(x.strip()) - 1 for x in sel.split(",") if x.strip()]
            writer = PdfWriter()
            for i in indices:
                writer.append(pdfs[i])
            out_path = os.path.join(OUT_DIR, f"{out_name}.pdf")
            with open(out_path, "wb") as f_out:
                writer.write(f_out)
            print(f"\n\033[1;38;5;46m[✔] Berhasil digabung -> Download/PDF-Kit/{out_name}.pdf\033[0m")
        except Exception as e:
            print(f"\n\033[38;5;196m[✘] Error: {e}\033[0m")
        pause()

    elif opt == "2":
        clear()
        print("\033[1;38;5;51m=== PISAH / AMBIL HALAMAN PDF (SPLIT) ===\033[0m")
        folder = choose_folder()
        pdfs = list_pdfs(folder)
        if not pdfs:
            print(f"\n\033[38;5;196m[!] Tidak ada file PDF di {folder}.\033[0m")
            pause()
            continue
        for idx, f in enumerate(pdfs, 1):
            print(f"  [{idx}] {os.path.basename(f)}")
        try:
            choice = int(input("\nPilih nomor file PDF: ").strip()) - 1
            reader = PdfReader(pdfs[choice])
            total = len(reader.pages)
            print(f"Total halaman: {total}")
            rng = input("Masukkan halaman yang diambil (contoh: 1-3 atau 1,4,5): ").strip()
            out_name = input("Nama file hasil (tanpa .pdf, default: Potongan): ").strip() or "Potongan"
            pages_to_keep = []
            for part in rng.split(","):
                part = part.strip()
                if "-" in part:
                    a, b = map(int, part.split("-"))
                    pages_to_keep.extend(range(a - 1, b))
                elif part:
                    pages_to_keep.append(int(part) - 1)
            writer = PdfWriter()
            for p in pages_to_keep:
                if 0 <= p < total:
                    writer.add_page(reader.pages[p])
            out_path = os.path.join(OUT_DIR, f"{out_name}.pdf")
            with open(out_path, "wb") as f_out:
                writer.write(f_out)
            print(f"\n\033[1;38;5;46m[✔] Berhasil disimpan -> Download/PDF-Kit/{out_name}.pdf\033[0m")
        except Exception as e:
            print(f"\n\033[38;5;196m[✘] Error: {e}\033[0m")
        pause()

    elif opt == "3":
        clear()
        print("\033[1;38;5;51m=== KOMPRES UKURAN FILE PDF ===\033[0m")
        folder = choose_folder()
        pdfs = list_pdfs(folder)
        if not pdfs:
            print(f"\n\033[38;5;196m[!] Tidak ada file PDF di {folder}.\033[0m")
            pause()
            continue
        for idx, f in enumerate(pdfs, 1):
            sz_mb = os.path.getsize(f) / (1024 * 1024)
            print(f"  [{idx}] {os.path.basename(f)} ({sz_mb:.2f} MB)")
        try:
            choice = int(input("\nPilih nomor file PDF yang mau dikompres: ").strip()) - 1
            src = pdfs[choice]
            reader = PdfReader(src)
            writer = PdfWriter()
            for page in reader.pages:
                writer.add_page(page)
            for page in writer.pages:
                page.compress_content_streams()
            base = os.path.splitext(os.path.basename(src))[0]
            out_path = os.path.join(OUT_DIR, f"{base}_compressed.pdf")
            with open(out_path, "wb") as f_out:
                writer.write(f_out)
            old_mb = os.path.getsize(src) / (1024 * 1024)
            new_mb = os.path.getsize(out_path) / (1024 * 1024)
            print(f"\n\033[1;38;5;46m[✔] Selesai! {old_mb:.2f} MB -> {new_mb:.2f} MB\033[0m")
            print(f"Lokasi: Download/PDF-Kit/{base}_compressed.pdf")
        except Exception as e:
            print(f"\n\033[38;5;196m[✘] Error: {e}\033[0m")
        pause()

    elif opt == "4":
        clear()
        print("\033[1;38;5;51m=== UBAH KUMPULAN FOTO / GAMBAR JADI PDF ===\033[0m")
        print("  [1] Ambil dari Download (/storage/emulated/0/Download)")
        print("  [2] Ambil dari Galeri Kamera (/storage/emulated/0/DCIM/Camera)")
        print("  [3] Ambil dari Screenshot (/storage/emulated/0/DCIM/Screenshots)")
        fc = input("Pilih folder foto [1-3] (Default 1): ").strip()
        img_dir = "/storage/emulated/0/Download"
        if fc == "2": img_dir = "/storage/emulated/0/DCIM/Camera"
        elif fc == "3": img_dir = "/storage/emulated/0/DCIM/Screenshots"

        exts = ("*.jpg", "*.jpeg", "*.png", "*.webp", "*.JPG", "*.JPEG", "*.PNG")
        imgs = []
        for e in exts:
            imgs.extend(glob.glob(os.path.join(img_dir, e)))
        imgs = sorted(imgs, key=os.path.getmtime, reverse=True)[:25]
        if not imgs:
            print(f"\n\033[38;5;196m[!] Tidak ada gambar ditemukan di {img_dir}.\033[0m")
            pause()
            continue
        print("\n25 Foto terbaru ditemukan:")
        for idx, f in enumerate(imgs, 1):
            print(f"  [{idx}] {os.path.basename(f)}")
        sel = input("\nMasukkan nomor foto urut (contoh: 1,2,3 atau ketik 'all'): ").strip()
        out_name = input("Nama file PDF hasil (tanpa .pdf, default: Dokumen_Foto): ").strip() or "Dokumen_Foto"
        try:
            if sel.lower() == "all":
                chosen = imgs
            else:
                chosen = [imgs[int(x.strip()) - 1] for x in sel.split(",") if x.strip()]
            pil_images = [Image.open(p).convert("RGB") for p in chosen]
            out_path = os.path.join(OUT_DIR, f"{out_name}.pdf")
            pil_images[0].save(out_path, save_all=True, append_images=pil_images[1:], quality=85)
            print(f"\n\033[1;38;5;46m[✔] Berhasil! {len(pil_images)} foto digabung -> Download/PDF-Kit/{out_name}.pdf\033[0m")
        except Exception as e:
            print(f"\n\033[38;5;196m[✘] Error: {e}\033[0m")
        pause()

    elif opt == "0":
        clear()
        sys.exit(0)
