import ctypes
import locale
import math
import platform
import re
import subprocess
import sys
import threading
import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk

DEFAULT_TIMEOUT = 6
DEVICE_NAME = platform.node() or "WINDOWS-PC"

BG_MAIN = "#121212"
BG_BOX = "#1e1e1e"
FG_WHITE = "#ffffff"
FG_GRAY = "#b0b0b0"
FG_GREEN = "#2ecc71"
FG_RED = "#e74c3c"
FG_CYAN = "#3498db"


@dataclass
class WifiNetwork:
    ssid: str
    signal: int
    status: str
    password: str
    security: str
    channel: str
    is_saved: bool


def get_lang() -> str:
    try:
        lang_id = ctypes.windll.kernel32.GetUserDefaultUILanguage()
        code = locale.windows_locale.get(lang_id, "")
        if code.lower().startswith("fr"):
            return "fr"
    except Exception:
        pass
    return "en"


def decode_netsh(data: bytes) -> list[str]:
    for enc in ("cp850", "cp1252", "utf-8"):
        try:
            return data.decode(enc).splitlines()
        except UnicodeDecodeError:
            continue
    return data.decode("cp850", errors="replace").splitlines()


def val_after_colon(line: str) -> str:
    return line.split(":", 1)[1].strip() if ":" in line else ""


def run_netsh(args: list[str]) -> list[str]:
    raw = subprocess.check_output(
        ["netsh", *args],
        stderr=subprocess.STDOUT,
        timeout=DEFAULT_TIMEOUT,
        creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0,
    )
    return decode_netsh(raw)


def parse_pct(text: str) -> int:
    m = re.search(r"(\d{1,3})\s*%", text)
    return max(0, min(100, int(m.group(1)))) if m else -1


def copy_to_clipboard_win(text: str) -> bool:
    try:
        proc = subprocess.run(
            ["clip"],
            input=text.encode("utf-16le"),
            check=True,
            creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0,
        )
        return proc.returncode == 0
    except Exception:
        return False


def fetch_profiles(lang: str) -> dict[str, tuple[str, str]]:
    prof_lbl = "Profil Tous les utilisateurs" if lang == "fr" else "All User Profile"
    auth_lbl = "Authentification" if lang == "fr" else "Authentication"
    names: list[str] = []
    for ln in run_netsh(["wlan", "show", "profiles"]):
        if prof_lbl in ln or "All User Profile" in ln:
            n = val_after_colon(ln)
            if n and n not in names:
                names.append(n)

    saved: dict[str, tuple[str, str]] = {}
    for name in names:
        pwd = "Réseau ouvert"
        auth = "Inconnu"
        try:
            for ln in run_netsh(["wlan", "show", "profile", f"name={name}", "key=clear"]):
                s = ln.strip()
                v = val_after_colon(s)
                if not v:
                    continue
                if "Contenu de la cl" in s or "Contenu de la clé" in s or "Key Content" in s:
                    pwd = v
                elif auth_lbl in s or "Authentication" in s:
                    if auth == "Inconnu":
                        auth = v
        except Exception:
            pwd = "Erreur"
        saved[name] = (pwd, auth)
    return saved


def fetch_nearby(lang: str) -> dict[str, tuple[int, str, str]]:
    nearby: dict[str, tuple[int, str, str]] = {}
    try:
        lines = run_netsh(["wlan", "show", "networks", "mode=bssid"])
    except Exception:
        return nearby

    ssid = ""
    has_ssid = False
    auth = "Inconnu"
    best_sig = -1
    best_ch = "N/A"
    cur_ch = "N/A"

    def commit() -> None:
        nonlocal ssid, has_ssid, auth, best_sig, best_ch
        if has_ssid:
            label = ssid if ssid else "[SSID masqué]"
            prev = nearby.get(label, (-1, "Inconnu", "N/A"))
            sig = max(prev[0], best_sig)
            ch = best_ch if best_sig >= prev[0] and best_ch != "N/A" else prev[2]
            sec = auth if auth != "Inconnu" else prev[1]
            nearby[label] = (sig, sec, ch)

    for ln in lines:
        s = ln.strip()
        if re.match(r"^SSID\s+\d+\s*:", s, re.I):
            commit()
            ssid = val_after_colon(s)
            has_ssid = True
            auth = "Inconnu"
            best_sig = -1
            best_ch = "N/A"
            cur_ch = "N/A"
        elif "authentification" in s.lower() or "authentication" in s.lower():
            v = val_after_colon(s)
            if v:
                auth = v
        elif s.lower().startswith(("canal", "channel")) and ":" in s:
            v = val_after_colon(s)
            if v:
                cur_ch = v
        elif "signal" in s.lower() and "%" in s and ":" in s:
            pct = parse_pct(val_after_colon(s))
            if pct >= best_sig:
                best_sig = pct
                best_ch = cur_ch

    commit()
    return nearby


def collect_networks(lang: str) -> list[WifiNetwork]:
    saved = fetch_profiles(lang)
    nearby = fetch_nearby(lang)
    items: list[WifiNetwork] = []
    seen: set[str] = set()

    for ssid, (sig, sec, ch) in nearby.items():
        seen.add(ssid)
        is_saved = ssid in saved
        pwd = saved[ssid][0] if is_saved else "Non enregistré"
        auth = saved[ssid][1] if (is_saved and saved[ssid][1] != "Inconnu") else sec
        items.append(
            WifiNetwork(
                ssid=ssid,
                signal=sig,
                status="Enregistré" if is_saved else "À proximité",
                password=pwd,
                security=auth,
                channel=ch,
                is_saved=is_saved,
            )
        )

    for ssid, (pwd, auth) in saved.items():
        if ssid not in seen:
            items.append(
                WifiNetwork(
                    ssid=ssid,
                    signal=-1,
                    status="Hors portée",
                    password=pwd,
                    security=auth,
                    channel="N/A",
                    is_saved=True,
                )
            )

    items.sort(key=lambda x: (-x.signal, 0 if x.is_saved else 1, x.ssid.lower()))
    return items


def format_signal_bar(sig: int) -> str:
    if sig < 0:
        return "---------- Hors portée"
    blocks = max(1, min(10, int(round((sig / 100.0) * 10))))
    return f"{'#' * blocks}{'-' * (10 - blocks)} {sig:3d}%"


class WifiRadarApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(f"{DEVICE_NAME} - Wi-Fi Scanner")
        self.root.geometry("1020x620")
        self.root.minsize(800, 480)
        self.root.configure(bg=BG_MAIN)

        self.lang = get_lang()
        self.all_networks: list[WifiNetwork] = []
        self.visible_networks: list[WifiNetwork] = []
        self.scanning = False
        self.reveal_job: str | None = None
        self.watch_active = tk.BooleanVar(value=False)
        self.mask_pass = tk.BooleanVar(value=False)
        self.filter_var = tk.StringVar(value="")
        self.status_var = tk.StringVar(value="Prêt")
        self.angle = 0.0
        self.wave_phase = 0.0

        self._configure_styles()
        self._build_ui()
        self._animate_canvas()
        self._watch_loop()
        self.start_scan()

    def _configure_styles(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")

        style.configure(
            "Simple.Treeview",
            background=BG_BOX,
            foreground=FG_WHITE,
            fieldbackground=BG_BOX,
            bordercolor="#333333",
            rowheight=26,
            font=("Consolas", 10),
        )
        style.configure(
            "Simple.Treeview.Heading",
            background="#2c2c2c",
            foreground=FG_WHITE,
            font=("Consolas", 10, "bold"),
            relief="flat",
        )
        style.map(
            "Simple.Treeview",
            background=[("selected", "#3a3a3a")],
            foreground=[("selected", FG_WHITE)],
        )

    def _build_ui(self) -> None:
        top_bar = tk.Frame(self.root, bg=BG_BOX, padx=10, pady=8)
        top_bar.pack(fill="x", padx=10, pady=(10, 6))

        tk.Label(
            top_bar,
            text=f"{DEVICE_NAME} - Wi-Fi Scanner",
            bg=BG_BOX,
            fg=FG_WHITE,
            font=("Consolas", 13, "bold"),
        ).pack(side="left")

        self.radar_canvas = tk.Canvas(
            top_bar,
            width=240,
            height=46,
            bg=BG_MAIN,
            highlightthickness=1,
            highlightbackground="#444444",
        )
        self.radar_canvas.pack(side="right")

        controls = tk.Frame(self.root, bg=BG_MAIN)
        controls.pack(fill="x", padx=10, pady=(0, 6))

        self.scan_btn = tk.Button(
            controls,
            text="Scanner",
            command=self.start_scan,
            bg="#2c2c2c",
            fg=FG_WHITE,
            activebackground="#444444",
            activeforeground=FG_WHITE,
            relief="flat",
            font=("Consolas", 10, "bold"),
            padx=12,
            pady=4,
        )
        self.scan_btn.pack(side="left", padx=(0, 6))

        self.copy_btn = tk.Button(
            controls,
            text="Copier le code",
            command=self.copy_selected_password,
            bg="#2c2c2c",
            fg=FG_GREEN,
            activebackground="#444444",
            activeforeground=FG_GREEN,
            relief="flat",
            font=("Consolas", 10, "bold"),
            padx=12,
            pady=4,
        )
        self.copy_btn.pack(side="left", padx=(0, 12))

        tk.Label(
            controls,
            text="Filtre :",
            bg=BG_MAIN,
            fg=FG_GRAY,
            font=("Consolas", 10),
        ).pack(side="left")

        tk.Entry(
            controls,
            textvariable=self.filter_var,
            bg=BG_BOX,
            fg=FG_WHITE,
            insertbackground=FG_WHITE,
            relief="flat",
            font=("Consolas", 10),
            width=20,
        ).pack(side="left", padx=(6, 12), ipady=3)
        self.filter_var.trace_add("write", lambda *_: self.apply_filter())

        tk.Checkbutton(
            controls,
            text="Watch auto",
            variable=self.watch_active,
            bg=BG_MAIN,
            fg=FG_WHITE,
            selectcolor=BG_BOX,
            activebackground=BG_MAIN,
            activeforeground=FG_WHITE,
            font=("Consolas", 10),
        ).pack(side="left", padx=(0, 10))

        tk.Checkbutton(
            controls,
            text="Masquer clés",
            variable=self.mask_pass,
            command=lambda: self.refresh_table(animate=False),
            bg=BG_MAIN,
            fg=FG_WHITE,
            selectcolor=BG_BOX,
            activebackground=BG_MAIN,
            activeforeground=FG_WHITE,
            font=("Consolas", 10),
        ).pack(side="left")

        table_frame = tk.Frame(self.root, bg=BG_BOX)
        table_frame.pack(fill="both", expand=True, padx=10, pady=(0, 6))

        columns = ("num", "ssid", "signal", "channel", "status", "password", "security")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", style="Simple.Treeview")

        headings = {
            "num": ("#", 45, "center"),
            "ssid": ("SSID", 210, "w"),
            "signal": ("Signal", 180, "w"),
            "channel": ("Canal", 70, "center"),
            "status": ("État", 125, "center"),
            "password": ("Mot de passe", 185, "w"),
            "security": ("Sécurité", 150, "w"),
        }
        for col, (label, width, anchor) in headings.items():
            self.tree.heading(col, text=label)
            self.tree.column(col, width=width, anchor=anchor)

        self.tree.tag_configure("strong", foreground=FG_GREEN)
        self.tree.tag_configure("weak", foreground=FG_RED)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<Double-1>", lambda _e: self.copy_selected_password())

        footer = tk.Frame(self.root, bg=BG_BOX, padx=10, pady=6)
        footer.pack(fill="x", padx=10, pady=(0, 10))

        tk.Label(
            footer,
            textvariable=self.status_var,
            bg=BG_BOX,
            fg=FG_WHITE,
            font=("Consolas", 10),
        ).pack(side="left")

        tk.Label(
            footer,
            text="Double-clic pour copier le code",
            bg=BG_BOX,
            fg=FG_GRAY,
            font=("Consolas", 9),
        ).pack(side="right")

    def _animate_canvas(self) -> None:
        c = self.radar_canvas
        c.delete("all")

        cx, cy, r = 24, 23, 18
        c.create_oval(cx - r, cy - r, cx + r, cy + r, outline=FG_GRAY, width=1)

        rad = math.radians(self.angle)
        x2 = cx + r * math.cos(rad)
        y2 = cy + r * math.sin(rad)
        c.create_line(cx, cy, x2, y2, fill=FG_GREEN, width=2)

        wave_x0 = 56
        wave_w = 172
        pts: list[float] = []
        for i in range(0, wave_w + 1, 6):
            x = wave_x0 + i
            y = cy + math.sin((i * 0.08) + self.wave_phase) * 11
            pts.extend([x, y])
        if len(pts) >= 4:
            c.create_line(pts, fill=FG_RED if self.scanning else FG_CYAN, width=2, smooth=True)

        self.angle = (self.angle + 8.0) % 360.0
        self.wave_phase += 0.25
        self.root.after(45, self._animate_canvas)

    def start_scan(self) -> None:
        if self.scanning:
            return
        self.scanning = True
        self.scan_btn.config(state="disabled", text="Scan...")
        self.status_var.set("Scan en cours...")

        def worker() -> None:
            try:
                nets = collect_networks(self.lang)
                self.root.after(0, lambda: self._on_scan_done(nets))
            except Exception as exc:
                self.root.after(0, lambda err=exc: self._on_scan_error(err))

        threading.Thread(target=worker, daemon=True).start()

    def _on_scan_done(self, nets: list[WifiNetwork]) -> None:
        self.scanning = False
        self.scan_btn.config(state="normal", text="Scanner")
        self.all_networks = nets
        self.apply_filter(animate=True)

    def _on_scan_error(self, err: Exception) -> None:
        self.scanning = False
        self.scan_btn.config(state="normal", text="Scanner")
        self.status_var.set(f"Erreur : {err}")

    def apply_filter(self, animate: bool = False) -> None:
        kw = self.filter_var.get().strip().lower()
        if not kw:
            self.visible_networks = list(self.all_networks)
        else:
            self.visible_networks = [n for n in self.all_networks if kw in n.ssid.lower()]
        self.refresh_table(animate=animate)

    def _insert_network_row(self, idx: int, net: WifiNetwork, hide: bool) -> None:
        pwd_display = net.password
        if hide and net.password not in ("Réseau ouvert", "Non enregistré", "Erreur"):
            pwd_display = "*" * max(4, min(12, len(net.password)))

        tag = "strong" if net.signal >= 50 else "weak"
        self.tree.insert(
            "",
            "end",
            iid=str(idx),
            values=(
                idx + 1,
                f"> {net.ssid}",
                format_signal_bar(net.signal),
                net.channel,
                net.status,
                pwd_display,
                net.security,
            ),
            tags=(tag,),
        )

    def refresh_table(self, animate: bool = False) -> None:
        if self.reveal_job is not None:
            self.root.after_cancel(self.reveal_job)
            self.reveal_job = None

        for row_id in self.tree.get_children():
            self.tree.delete(row_id)

        hide = self.mask_pass.get()
        total = len(self.visible_networks)
        if total == 0:
            self.status_var.set(f"0 réseau trouvé - {DEVICE_NAME}")
            return

        if not animate:
            for idx, net in enumerate(self.visible_networks):
                self._insert_network_row(idx, net, hide)
            self.status_var.set(f"{total} réseau(x) affiché(s) - {DEVICE_NAME}")
            return

        def step(idx: int = 0) -> None:
            if idx < total:
                self._insert_network_row(idx, self.visible_networks[idx], hide)
                self.status_var.set(f"Affichage des Wi-Fi... {idx + 1}/{total} - {DEVICE_NAME}")
                self.reveal_job = self.root.after(45, lambda: step(idx + 1))
            else:
                self.reveal_job = None
                self.status_var.set(f"{total} réseau(x) trouvé(s) - {DEVICE_NAME}")

        step(0)

    def copy_selected_password(self) -> None:
        sel = self.tree.selection()
        if not sel:
            self.status_var.set("Sélectionne un réseau d'abord.")
            return
        idx = int(sel[0])
        if idx < 0 or idx >= len(self.visible_networks):
            return
        net = self.visible_networks[idx]
        if not net.is_saved or net.password in ("Non enregistré", "Erreur"):
            self.status_var.set(f"Pas de code enregistré pour {net.ssid}.")
            return
        if copy_to_clipboard_win(net.password):
            self.status_var.set(f"Code de {net.ssid} copié.")
        else:
            self.status_var.set("Erreur lors de la copie.")

    def _watch_loop(self) -> None:
        if self.watch_active.get() and not self.scanning:
            self.start_scan()
        self.root.after(5000, self._watch_loop)


def main() -> int:
    if platform.system().lower() != "windows":
        print("Prévu pour Windows.")
        return 1
    root = tk.Tk()
    WifiRadarApp(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())