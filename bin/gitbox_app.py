import os, sys, json, base64, subprocess, urllib.request, urllib.parse, urllib.error

TOKEN_FILE = os.path.expanduser("~/.gitbox_token")
OUT_DIR = "/storage/emulated/0/Download/GitBox"
os.makedirs(OUT_DIR, exist_ok=True)

def clear():
    os.system('clear')

def pause():
    input("\n\033[38;5;244mTekan [Enter] untuk lanjut...\033[0m")

def load_token():
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, "r") as f:
            return f.read().strip()
    return ""

def save_token(tok):
    with open(TOKEN_FILE, "w") as f:
        f.write(tok.strip())
    os.chmod(TOKEN_FILE, 0o600)

def gh_api(endpoint, token="", method="GET", payload=None):
    url = endpoint if endpoint.startswith("http") else f"https://api.github.com{endpoint}"
    data_bytes = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data_bytes, method=method)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "Termux-GitBox-Client")
    if data_bytes is not None:
        req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=20) as resp:
        raw = resp.read().decode("utf-8")
        return json.loads(raw) if raw else {}

def gh_download(url, dest_path, token=""):
    req = urllib.request.Request(url)
    req.add_header("User-Agent", "Termux-GitBox-Client")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as resp, open(dest_path, "wb") as out:
        while True:
            chunk = resp.read(65536)
            if not chunk:
                break
            out.write(chunk)

def check_user(token):
    if not token:
        return None
    try:
        return gh_api("/user", token).get("login")
    except Exception:
        return None

def connect_account():
    clear()
    print("\033[1;38;5;51m=== HUBUNGKAN AKUN GITHUB (TOKEN) ===\033[0m\n")
    print("  1. Buka: \033[38;5;51mhttps://github.com/settings/tokens\033[0m")
    print("  2. Klik \033[1mGenerate new token (classic)\033[0m -> centang \033[1;38;5;46mrepo\033[0m")
    print("  3. Salin kode \033[38;5;213mghp_...\033[0m dan tempel di bawah\n")
    tok = input("Tempel Token GitHub (atau 'hapus' untuk logout): ").strip()
    if tok.lower() == "hapus":
        if os.path.exists(TOKEN_FILE): os.remove(TOKEN_FILE)
        print("\n\033[38;5;213m[!] Token dihapus.\033[0m"); pause(); return
    if not tok: return
    user = check_user(tok)
    if user:
        save_token(tok)
        print(f"\n\033[1;38;5;46m[✔] Terhubung sebagai: @{user}\033[0m")
    else:
        print("\n\033[38;5;196m[✘] Token tidak valid.\033[0m")
    pause()

def push_project(username, token):
    clear()
    print("\033[1;38;5;51m=== UPLOAD / PUSH PROYEK KE GITHUB ===\033[0m\n")
    default_dir = os.path.expanduser("~/Termux-Pro-Suite")
    print(f"Folder default: \033[38;5;46m{default_dir}\033[0m")
    src_dir = input("Tekan [Enter] untuk pakai folder di atas, atau ketik path lain: ").strip() or default_dir
    src_dir = os.path.expanduser(src_dir)
    if not os.path.isdir(src_dir):
        print(f"\n\033[38;5;196m[✘] Folder tidak ditemukan: {src_dir}\033[0m"); pause(); return

    default_repo = os.path.basename(src_dir.rstrip("/"))
    repo_name = input(f"Nama Repositori di GitHub (default: {default_repo}): ").strip() or default_repo
    desc = input("Deskripsi singkat repo (opsional): ").strip() or "Termux Pro Suite CLI Toolkit"
    priv_in = input("Jadikan repo PRIVAT? [y/N] (Default Publik): ").strip().lower()
    is_private = (priv_in == "y")

    print("\n\033[38;5;51m[⏳] Mengecek / membuat repositori di GitHub...\033[0m")
    try:
        gh_api("/user/repos", token, method="POST", payload={
            "name": repo_name, "description": desc, "private": is_private, "auto_init": False
        })
        print(f"\033[1;38;5;46m[✔] Repositori baru '{username}/{repo_name}' berhasil dibuat!\033[0m")
    except urllib.error.HTTPError as e:
        if e.code == 422:
            print(f"\033[38;5;213m[i] Repositori '{repo_name}' sudah ada di GitHub, lanjut push update...\033[0m")
        else:
            print(f"\033[38;5;196m[✘] Gagal akses API GitHub (HTTP {e.code})\033[0m"); pause(); return

    print("\033[38;5;51m[⏳] Mengunggah seluruh file ke GitHub...\033[0m")
    remote_url = f"https://{username}:{token}@github.com/{username}/{repo_name}.git"
    cmds = [
        ["git", "init"],
        ["git", "branch", "-M", "main"],
        ["git", "config", "user.name", username],
        ["git", "config", "user.email", f"{username}@users.noreply.github.com"],
        ["git", "add", "."],
        ["git", "commit", "-m", "feat: deploy project via Termux GitBox"],
    ]
    for c in cmds:
        subprocess.run(c, cwd=src_dir, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    subprocess.run(["git", "remote", "remove", "origin"], cwd=src_dir, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["git", "remote", "add", "origin", remote_url], cwd=src_dir, check=True)
    res = subprocess.run(["git", "push", "-u", "origin", "main", "--force"], cwd=src_dir, capture_output=True, text=True)
    # Bersihkan token dari git remote config demi keamanan
    subprocess.run(["git", "remote", "set-url", "origin", f"https://github.com/{username}/{repo_name}.git"], cwd=src_dir)

    if res.returncode == 0:
        print(f"\n\033[1;38;5;46m[✔] SUKSES BESAR! Proyek sudah tayang di:\033[0m")
        print(f"    \033[1;38;5;51mhttps://github.com/{username}/{repo_name}\033[0m")
    else:
        print(f"\n\033[38;5;196m[✘] Gagal push:\n{res.stderr}\033[0m")
    pause()

def browse_repo(owner, repo_name, default_branch, token):
    path = ""
    while True:
        clear()
        loc = f"/{path}" if path else "/"
        print("\033[1;38;5;51m╔══════════════════════════════════════════════════╗\033[0m")
        print(f"\033[1;38;5;51m║  📦 {owner}/{repo_name}\033[0m")
        print("\033[1;38;5;51m╚══════════════════════════════════════════════════╝\033[0m")
        print(f"\033[38;5;213m  Lokasi: {loc}  •  Branch: {default_branch}\033[0m\n")
        try:
            items = gh_api(f"/repos/{owner}/{repo_name}/contents/{urllib.parse.quote(path)}", token)
            if isinstance(items, dict): items = [items]
        except Exception as e:
            print(f"\033[38;5;196m[✘] Gagal memuat folder: {e}\033[0m"); pause(); return

        items.sort(key=lambda x: (x.get("type") != "dir", x.get("name", "").lower()))
        for idx, it in enumerate(items, 1):
            icon = "📁" if it["type"] == "dir" else "📄"
            sz = "" if it["type"] == "dir" else f" ({it.get('size', 0)/1024:.1f} KB)"
            print(f"  \033[38;5;46m[{idx}]\033[0m {icon} {it['name']}{sz}")

        print("\n  \033[38;5;51m[Z]\033[0m Download Seluruh Repo (.ZIP ke Download/GitBox)")
        if path: print("  \033[38;5;213m[B]\033[0m Kembali ke Folder Sebelumnya")
        print("  \033[38;5;196m[0]\033[0m Tutup Repo\n")
        cmd = input("\033[1;38;5;51mPilih nomor atau [Z/B/0]: \033[0m").strip()

        if cmd == "0": return
        elif cmd.lower() == "b" and path: path = "/".join(path.split("/")[:-1])
        elif cmd.lower() == "z":
            dest = os.path.join(OUT_DIR, f"{repo_name}-{default_branch}.zip")
            try:
                gh_download(f"https://api.github.com/repos/{owner}/{repo_name}/zipball/{default_branch}", dest, token)
                print(f"\033[1;38;5;46m[✔] Tersimpan -> Download/GitBox/{repo_name}-{default_branch}.zip\033[0m")
            except Exception as e:
                print(f"\033[38;5;196m[✘] Error: {e}\033[0m")
            pause()
        elif cmd.isdigit() and 1 <= int(cmd) <= len(items):
            target = items[int(cmd) - 1]
            if target["type"] == "dir": path = target["path"]
            else:
                clear()
                print(f"\033[1;38;5;51m=== FILE: {target['name']} ===\033[0m\n")
                print("  [1] Download ke Download/GitBox")
                print("  [2] Lihat Isi File di Terminal")
                print("  [0] Batal")
                act = input("\nPilih [0-2]: ").strip()
                if act == "1":
                    dest = os.path.join(OUT_DIR, target["name"])
                    try:
                        gh_download(target.get("download_url") or target.get("url"), dest, token)
                        print(f"\n\033[1;38;5;46m[✔] Tersimpan -> Download/GitBox/{target['name']}\033[0m")
                    except Exception as e:
                        print(f"\n\033[38;5;196m[✘] Error: {e}\033[0m")
                    pause()
                elif act == "2" and target.get("download_url"):
                    try:
                        req = urllib.request.Request(target["download_url"], headers={"User-Agent": "Termux-GitBox"})
                        if token: req.add_header("Authorization", f"Bearer {token}")
                        txt = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", errors="replace")
                        print("\n" + "─"*50 + "\n" + txt[:4000] + "\n" + "─"*50)
                    except Exception as e:
                        print(f"\n\033[38;5;196m[✘] Error: {e}\033[0m")
                    pause()

while True:
    clear()
    token = load_token()
    username = check_user(token) if token else None
    status = f"\033[1;38;5;46mTerhubung (@{username})\033[0m" if username else "\033[38;5;196mBelum Terhubung\033[0m"

    print("\033[1;38;5;51m╔══════════════════════════════════════════════════╗\033[0m")
    print("\033[1;38;5;51m║        ⚡ GITHUB EXPLORER & BOX (GITBOX) ⚡      ║\033[0m")
    print("\033[1;38;5;51m╚══════════════════════════════════════════════════╝\033[0m")
    print(f"  Status Akun  : {status}")
    print("  Folder Simpan: \033[38;5;213mDownload/GitBox\033[0m\n")

    print("  \033[38;5;46m[1]\033[0m Lihat Daftar Repositori Akun Saya (Publik & Privat)")
    print("  \033[38;5;46m[2]\033[0m Buka / Download Repo Publik (Ketik user/repo)")
    print("  \033[38;5;51m[3]\033[0m Hubungkan / Ganti Token Akun GitHub")
    print("  \033[1;38;5;213m[4]\033[0m Buat Repo & Push Folder Proyek ke GitHub")
    print("  \033[38;5;196m[0]\033[0m Keluar\n")

    opt = input("\033[1;38;5;51mPilih menu [0-4]: \033[0m").strip()

    if opt == "1":
        if not username:
            print("\n\033[38;5;196m[!] Hubungkan akun dulu di menu [3].\033[0m"); pause(); continue
        clear()
        print(f"\033[1;38;5;51m=== REPOSITORI MILIK @{username} ===\033[0m\n")
        try:
            repos = gh_api("/user/repos?per_page=50&sort=updated", token)
            for idx, r in enumerate(repos, 1):
                vis = "\033[38;5;213m[PRIVAT]\033[0m" if r["private"] else "\033[38;5;46m[PUBLIK]\033[0m"
                print(f"  [{idx}] {vis} \033[1m{r['name']}\033[0m ({r.get('language') or '-'})")
            sel = input("\nPilih nomor repo untuk dibuka (0 batal): ").strip()
            if sel.isdigit() and 1 <= int(sel) <= len(repos):
                c = repos[int(sel) - 1]
                browse_repo(c["owner"]["login"], c["name"], c["default_branch"], token)
        except Exception as e:
            print(f"\n\033[38;5;196m[✘] Error: {e}\033[0m"); pause()
    elif opt == "2":
        clear()
        target_repo = input("Masukkan pemilik/repo (contoh: Mas-Alip/CV-Alif): ").strip()
        if "/" in target_repo:
            try:
                info = gh_api(f"/repos/{target_repo}", token)
                browse_repo(info["owner"]["login"], info["name"], info["default_branch"], token)
            except Exception as e:
                print(f"\n\033[38;5;196m[✘] Gagal: {e}\033[0m"); pause()
    elif opt == "3":
        connect_account()
    elif opt == "4":
        if not username:
            print("\n\033[38;5;196m[!] Hubungkan akun dulu di menu [3].\033[0m"); pause()
        else:
            push_project(username, token)
    elif opt == "0":
        clear(); sys.exit(0)
