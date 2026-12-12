import os, sys, time, socket, subprocess, urllib.request
from concurrent.futures import ThreadPoolExecutor

def clear():
    os.system('clear')

def pause():
    input("\n\033[38;5;244mTekan [Enter] untuk kembali ke menu...\033[0m")

def get_net_info():
    local_ip = "127.0.0.1"
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
    except Exception:
        pass
    pub_ip = "Offline"
    try:
        pub_ip = urllib.request.urlopen("https://api.ipify.org", timeout=4).read().decode().strip()
    except Exception:
        pass
    return local_ip, pub_ip

def scan_lan():
    clear()
    local_ip, _ = get_net_info()
    print("\033[1;38;5;51m=== LAN DEVICE SCANNER (DETEKSI PERANGKAT WI-FI) ===\033[0m\n")
    if local_ip == "127.0.0.1":
        print("\033[38;5;196m[✘] HP tidak terhubung ke jaringan Wi-Fi.\033[0m"); pause(); return

    prefix = ".".join(local_ip.split(".")[:3])
    print(f"IP HP Kamu : \033[1;38;5;46m{local_ip}\033[0m")
    print(f"Memindai   : \033[38;5;51m{prefix}.1 - {prefix}.254\033[0m (Mohon tunggu ~5 detik)...\n")

    def probe(ip):
        # Cek ping singkat & port umum agar non-root tetap akurat
        res = subprocess.run(["ping", "-c", "1", "-W", "1", ip], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        alive = (res.returncode == 0)
        if not alive:
            for p in (80, 443, 8080, 5555, 445, 53):
                try:
                    with socket.create_connection((ip, p), timeout=0.35):
                        alive = True
                        break
                except Exception:
                    pass
        if alive:
            try:
                host = socket.gethostbyaddr(ip)[0]
            except Exception:
                host = "Perangkat Tidak Dikenal"
            return (ip, host)
        return None

    ips = [f"{prefix}.{i}" for i in range(1, 255)]
    active = []
    with ThreadPoolExecutor(max_workers=60) as ex:
        for item in ex.map(probe, ips):
            if item:
                active.append(item)

    print(f"\033[1;38;5;46m[✔] Ditemukan {len(active)} perangkat aktif di Wi-Fi ini:\033[0m\n")
    for ip, host in active:
        tag = ""
        if ip.endswith(".1"): tag = " \033[38;5;213m[Router / Gateway]\033[0m"
        elif ip == local_ip: tag = " \033[38;5;46m[HP Redmi Note 14 Kamu]\033[0m"
        print(f"  • \033[1;38;5;51m{ip:<15}\033[0m — {host}{tag}")
    pause()

def check_ports():
    clear()
    print("\033[1;38;5;51m=== PORT & SERVICE CHECKER ===\033[0m\n")
    local_ip, _ = get_net_info()
    target = input(f"Masukkan IP target (Enter = {local_ip}): ").strip() or local_ip
    ports = {
        21: "FTP", 22: "SSH", 53: "DNS", 80: "HTTP Web", 443: "HTTPS",
        445: "SMB File Sharing", 3306: "MySQL", 5555: "ADB Wireless", 8080: "Termux Share / Proxy"
    }
    print(f"\nMemeriksa port populer pada \033[38;5;51m{target}\033[0m...\n")
    for port, desc in ports.items():
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.6)
        st = s.connect_ex((target, port))
        s.close()
        if st == 0:
            print(f"  \033[1;38;5;46m[TERBUKA]\033[0m Port {port:<5} ({desc})")
        else:
            print(f"  \033[38;5;244m[tutup]   Port {port:<5} ({desc})\033[0m")
    pause()

def ping_stability():
    clear()
    print("\033[1;38;5;51m=== TEST STABILITAS PING & JITTER ===\033[0m\n")
    host = input("Target server (Enter = 8.8.8.8 Google DNS): ").strip() or "8.8.8.8"
    print(f"\nMengirim 10 paket ping ke \033[38;5;51m{host}\033[0m...\n")
    rtts = []
    for i in range(1, 11):
        t0 = time.time()
        res = subprocess.run(["ping", "-c", "1", "-W", "2", host], capture_output=True, text=True)
        if res.returncode == 0:
            ms = (time.time() - t0) * 1000
            for tok in res.stdout.split():
                if tok.startswith("time="):
                    ms = float(tok.split("=")[1])
            rtts.append(ms)
            bar = "█" * min(int(ms // 5) + 1, 30)
            color = "\033[38;5;46m" if ms < 50 else ("\033[38;5;213m" if ms < 120 else "\033[38;5;196m")
            print(f"  Paket #{i:02d}: {color}{ms:6.1f} ms {bar}\033[0m")
        else:
            print(f"  Paket #{i:02d}: \033[38;5;196mRequest Timed Out (RTO)\033[0m")
        time.sleep(0.3)

    if rtts:
        avg = sum(rtts) / len(rtts)
        jitter = max(rtts) - min(rtts)
        loss = ((10 - len(rtts)) / 10) * 100
        print(f"\n\033[1;38;5;51mRingkasan:\033[0m Rata-rata: \033[1m{avg:.1f} ms\033[0m | Jitter: \033[1m{jitter:.1f} ms\033[0m | Packet Loss: \033[1m{loss:.0f}%\033[0m")
    pause()

def speed_test():
    clear()
    print("\033[1;38;5;51m=== QUICK DOWNLOAD SPEEDTEST ===\033[0m\n")
    url = "https://speed.cloudflare.com/__down?bytes=10000000"
    print("\033[38;5;213m[⏳] Mengunduh sampel 10 MB dari server Cloudflare terdekat...\033[0m\n")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Termux-NetGuard"})
        t0 = time.time()
        total = 0
        with urllib.request.urlopen(req, timeout=20) as resp:
            while True:
                chunk = resp.read(65536)
                if not chunk: break
                total += len(chunk)
        dur = max(time.time() - t0, 0.01)
        mbps = (total * 8) / (dur * 1_000_000)
        mbytes = (total / (1024 * 1024)) / dur
        print(f"\033[1;38;5;46m[✔] Kecepatan Download : {mbps:.2f} Mbps ({mbytes:.2f} MB/s)\033[0m")
        print(f"    Waktu unduh 10 MB   : {dur:.2f} detik")
    except Exception as e:
        print(f"\033[38;5;196m[✘] Speedtest gagal (cek koneksi internet): {e}\033[0m")
    pause()

while True:
    clear()
    lip, pip = get_net_info()
    print("\033[1;38;5;51m╔══════════════════════════════════════════════════╗\033[0m")
    print("\033[1;38;5;51m║        ⚡ WI-FI & NETWORK AUDIT (NETGUARD) ⚡    ║\033[0m")
    print("\033[1;38;5;51m╚══════════════════════════════════════════════════╝\033[0m")
    print(f"  IP Lokal: \033[1;38;5;46m{lip}\033[0m   •   IP Publik: \033[38;5;213m{pip}\033[0m\n")

    print("  \033[38;5;46m[1]\033[0m Scan Semua Perangkat di Wi-Fi (LAN Scanner)")
    print("  \033[38;5;46m[2]\033[0m Cek Port Terbuka (HTTP, SMB, ADB, Share)")
    print("  \033[38;5;46m[3]\033[0m Test Stabilitas Ping, Jitter & Packet Loss")
    print("  \033[38;5;46m[4]\033[0m Speedtest Kecepatan Download Internet")
    print("  \033[38;5;196m[0]\033[0m Keluar\n")

    opt = input("\033[1;38;5;51mPilih menu [0-4]: \033[0m").strip()
    if opt == "1": scan_lan()
    elif opt == "2": check_ports()
    elif opt == "3": ping_stability()
    elif opt == "4": speed_test()
    elif opt == "0": clear(); sys.exit(0)
