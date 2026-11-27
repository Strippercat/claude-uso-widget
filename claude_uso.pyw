"""
Claude Uso - widget flotante (Windows, macOS y Linux) con un robot pixel animado.

- Muestra el % usado de la sesion (ventana de 5 h) y de la semana de tu cuenta claude.ai,
  y cuanto falta para que cada una se reinicie.
- El robot parpadea; duerme (Zzz) cuando la sesion esta en 0 %; y levanta un cartel con
  el numero de chats que tuvieron actividad desde la ultima vez que lo tocaste.
- 4 robots para elegir (clic derecho > Robot) y 6 idiomas (clic derecho > Idioma).
- Clic en el robot: marca los chats como revisados y abre claude.ai/recents.
- Arrastra para moverlo (funciona entre monitores). Doble clic: actualizar.
- Avisa cuando hay una version nueva publicada en GitHub.

Requisitos: Python 3 (incluye tkinter). Recomendado: pip install curl_cffi
Proyecto no oficial, sin relacion con Anthropic. Usa endpoints internos de claude.ai
que podrian cambiar en cualquier momento.
"""
import json
import math
import os
import random
import sys
import threading
import time
import webbrowser
import tkinter as tk
from tkinter import simpledialog
from datetime import datetime, timezone

VERSION = "1.3.0"
REPO = "Strippercat/claude-uso-widget"
REFRESH_MS = 3 * 60 * 1000
UPDATE_CHECK_MS = 12 * 60 * 60 * 1000     # busca versiones nuevas cada 12 h
FRAME_MS = 120
BASE = "https://claude.ai/api"

IS_WIN = sys.platform.startswith("win")
IS_MAC = sys.platform == "darwin"
if IS_WIN:
    CONF_DIR = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "claude_uso_widget")
    UI_FONT = "Segoe UI"
elif IS_MAC:
    CONF_DIR = os.path.expanduser("~/Library/Application Support/claude_uso_widget")
    UI_FONT = "Helvetica Neue"
else:
    CONF_DIR = os.path.join(os.environ.get("XDG_CONFIG_HOME", os.path.expanduser("~/.config")),
                            "claude_uso_widget")
    UI_FONT = "DejaVu Sans"
CONF_FILE = os.path.join(CONF_DIR, "config.json")

BG, FG, MUTED, TRACK = "#1b1b1f", "#f2f2f2", "#9a9aa3", "#34343b"
OK, WARN, BAD = "#4caf7d", "#e6a23c", "#e5534b"
PAL = {"O": "#d97757", "D": "#a8553a", "W": "#ffffff", "K": "#1b1b1f", "Y": "#f3c34b"}

# ---------------------------------------------------------------------------
# Robots (pixel art original). Leyenda: O naranjo, D naranjo oscuro, W blanco,
# K oscuro, Y amarillo, "." vacio.
#   eyes  : celdas (fila, col) de los ojos
#   lid   : color con que se "tapan" los ojos al cerrarlos
#   line  : color de la rayita del ojo cerrado
#   mouth : celdas de la boca; dormido solo queda mouth_keep
#   tips  : celdas que parpadean en rojo cuando hay aviso (antenas/orejas)
# Para agregar un robot nuevo basta con sumar una entrada a este diccionario.
# ---------------------------------------------------------------------------
ROBOTS = {
    "antenita": {
        "name": "Antenita",
        "grid": [
            "......Y......",
            "......D......",
            "...OOOOOOO...",
            "..OOOOOOOOO..",
            "..OKKKKKKKO..",
            "..OKWKKKWKO..",
            "..OKKKKKKKO..",
            "..OOOWWWOOO..",
            "...OOOOOOO...",
            ".D.DDDDDDD.D.",
            ".DODOOOOODOD.",
            "...DOOOOOD...",
            "...DD...DD...",
        ],
        "eyes": [(5, 4), (5, 8)], "lid": "K", "line": "W",
        "mouth": [(7, 5), (7, 6), (7, 7)], "mouth_keep": [(7, 6)],
        "tips": [(0, 6)],
    },
    "visor": {
        "name": "Visor",
        "grid": [
            ".............",
            "..DD.....DD..",
            "..DOOOOOOOD..",
            "..OOOOOOOOO..",
            ".OOKKKKKKKOO.",
            ".OOKYYKYYKOO.",
            ".OOKKKKKKKOO.",
            "..OOOOOOOOO..",
            "..OOWOWOWOO..",
            "...OOOOOOO...",
            "....DO.OD....",
            "....DD.DD....",
        ],
        "eyes": [(5, 4), (5, 5), (5, 7), (5, 8)], "lid": "K", "line": "Y",
        "mouth": [(8, 4), (8, 6), (8, 8)], "mouth_keep": [(8, 6)],
        "tips": [(1, 2), (1, 3), (1, 9), (1, 10)],
    },
    "tele": {
        "name": "Tele",
        "grid": [
            "...Y.....Y...",
            "....D...D....",
            ".....D.D.....",
            "..DDDDDDDDD..",
            "..DOOOOOOOD..",
            "..DOKOOOKOD..",
            "..DOOOOOOOD..",
            "..DOOKKKOOD..",
            "..DOOOOOOOD..",
            "..DDDDDDDDD..",
            "....OO.OO....",
            "...OOO.OOO...",
        ],
        "eyes": [(5, 4), (5, 8)], "lid": "O", "line": "K",
        "mouth": [(7, 5), (7, 6), (7, 7)], "mouth_keep": [(7, 6)],
        "tips": [(0, 3), (0, 9)],
    },
    "gatobot": {
        "name": "Gatobot",
        "grid": [
            ".............",
            "..O.......O..",
            "..OO.....OO..",
            "..OOOOOOOOO..",
            ".OOOOOOOOOOO.",
            ".OOWKOOOWKOO.",
            ".OOKKOOOKKOO.",
            ".OOOOODOOOOO.",
            "..OOODODOOO..",
            "...OOOOOOO...",
            "...D.D.D.D...",
        ],
        "eyes": [(5, 3), (5, 4), (6, 3), (6, 4), (5, 8), (5, 9), (6, 8), (6, 9)],
        "lid": "O", "line": "K",
        "mouth": [(8, 5), (8, 7)], "mouth_keep": [],
        "tips": [(1, 2), (1, 10)],
    },
}
DEFAULT_ROBOT = "tele"

# ---------------------------------------------------------------------------
# Idiomas. El idioma se detecta del sistema; si no esta en la lista, se usa espanol.
# Se cambia con clic derecho > Idioma. Para agregar uno, copia un bloque y traducelo.
# (Arabe/hebreo no se incluyen: tkinter no dibuja bien texto de derecha a izquierda.)
# ---------------------------------------------------------------------------
LANGS = {
    "es": {
        "lang_name": "Español",
        "m_update": "⬆ Descargar versión {v}…", "upd_tag": "nueva v{v}",
        "title": "Claude · uso", "session": "Sesión · reinicia en {t}", "week": "Semana · reinicia en {t}",
        "updated": "Actualizado {hm}", "pending1": "1 chat sin revisar", "pendingN": "{n} chats sin revisar",
        "loading": "Cargando…", "bad_cookie": "Cookie inválida o bloqueada",
        "need_cookie": "Clic derecho > Cambiar cookie", "resetting": "reiniciando…",
        "m_refresh": "Actualizar ahora", "m_seen": "Marcar chats como revisados", "m_robot": "Robot",
        "m_lang": "Idioma", "m_cookie": "Cambiar cookie…", "m_top": "Siempre encima (on/off)", "m_quit": "Salir",
        "dlg_title": "Cookie de claude.ai",
        "dlg_text": "Pega el valor de la cookie 'sessionKey' de claude.ai\n"
                    "(navegador > F12 > Aplicación > Cookies > https://claude.ai > sessionKey).\n"
                    "Se guarda solo en tu PC. No la compartas con nadie.",
    },
    "en": {
        "lang_name": "English",
        "m_update": "⬆ Download version {v}…", "upd_tag": "new v{v}",
        "title": "Claude · usage", "session": "Session · resets in {t}", "week": "Week · resets in {t}",
        "updated": "Updated {hm}", "pending1": "1 unreviewed chat", "pendingN": "{n} unreviewed chats",
        "loading": "Loading…", "bad_cookie": "Invalid or blocked cookie",
        "need_cookie": "Right-click > Change cookie", "resetting": "resetting…",
        "m_refresh": "Refresh now", "m_seen": "Mark chats as reviewed", "m_robot": "Robot",
        "m_lang": "Language", "m_cookie": "Change cookie…", "m_top": "Always on top (on/off)", "m_quit": "Quit",
        "dlg_title": "claude.ai cookie",
        "dlg_text": "Paste the value of the claude.ai 'sessionKey' cookie\n"
                    "(browser > F12 > Application > Cookies > https://claude.ai > sessionKey).\n"
                    "It is stored only on your PC. Never share it.",
    },
    "zh": {
        "lang_name": "中文",
        "m_update": "⬆ 下载新版本 {v}…", "upd_tag": "新版 v{v}",
        "title": "Claude · 用量", "session": "会话 · {t}后重置", "week": "本周 · {t}后重置",
        "updated": "更新于 {hm}", "pending1": "1 个未查看的对话", "pendingN": "{n} 个未查看的对话",
        "loading": "加载中…", "bad_cookie": "Cookie 无效或被拦截",
        "need_cookie": "右键 > 更换 Cookie", "resetting": "正在重置…",
        "m_refresh": "立即刷新", "m_seen": "将对话标记为已查看", "m_robot": "机器人",
        "m_lang": "语言", "m_cookie": "更换 Cookie…", "m_top": "始终置顶（开/关）", "m_quit": "退出",
        "dlg_title": "claude.ai Cookie",
        "dlg_text": "请粘贴 claude.ai 的 “sessionKey” Cookie 的值\n"
                    "（浏览器 > F12 > Application > Cookies > https://claude.ai > sessionKey）。\n"
                    "仅保存在你的电脑上，请勿与任何人分享。",
    },
    "hi": {
        "lang_name": "हिन्दी",
        "m_update": "⬆ नया संस्करण {v} डाउनलोड करें…", "upd_tag": "नया v{v}",
        "title": "Claude · उपयोग", "session": "सत्र · {t} में रीसेट", "week": "सप्ताह · {t} में रीसेट",
        "updated": "अपडेट {hm}", "pending1": "1 चैट अनदेखी", "pendingN": "{n} चैट अनदेखी",
        "loading": "लोड हो रहा है…", "bad_cookie": "कुकी अमान्य या ब्लॉक है",
        "need_cookie": "राइट-क्लिक > कुकी बदलें", "resetting": "रीसेट हो रहा है…",
        "m_refresh": "अभी रीफ़्रेश करें", "m_seen": "चैट को देखा हुआ मानें", "m_robot": "रोबोट",
        "m_lang": "भाषा", "m_cookie": "कुकी बदलें…", "m_top": "हमेशा ऊपर (चालू/बंद)", "m_quit": "बंद करें",
        "dlg_title": "claude.ai कुकी",
        "dlg_text": "claude.ai की 'sessionKey' कुकी का मान यहाँ पेस्ट करें\n"
                    "(ब्राउज़र > F12 > Application > Cookies > https://claude.ai > sessionKey)।\n"
                    "यह केवल आपके पीसी पर सहेजी जाती है। इसे किसी से साझा न करें।",
    },
    "fr": {
        "lang_name": "Français",
        "m_update": "⬆ Télécharger la version {v}…", "upd_tag": "nouv. v{v}",
        "title": "Claude · usage", "session": "Session · réinit. dans {t}", "week": "Semaine · réinit. dans {t}",
        "updated": "Mis à jour {hm}", "pending1": "1 chat non consulté", "pendingN": "{n} chats non consultés",
        "loading": "Chargement…", "bad_cookie": "Cookie invalide ou bloqué",
        "need_cookie": "Clic droit > Changer le cookie", "resetting": "réinitialisation…",
        "m_refresh": "Actualiser", "m_seen": "Marquer les chats comme consultés", "m_robot": "Robot",
        "m_lang": "Langue", "m_cookie": "Changer le cookie…", "m_top": "Toujours au premier plan (on/off)",
        "m_quit": "Quitter",
        "dlg_title": "Cookie claude.ai",
        "dlg_text": "Collez la valeur du cookie « sessionKey » de claude.ai\n"
                    "(navigateur > F12 > Application > Cookies > https://claude.ai > sessionKey).\n"
                    "Il est enregistré uniquement sur votre PC. Ne le partagez jamais.",
    },
    "pt": {
        "lang_name": "Português",
        "m_update": "⬆ Baixar versão {v}…", "upd_tag": "nova v{v}",
        "title": "Claude · uso", "session": "Sessão · reinicia em {t}", "week": "Semana · reinicia em {t}",
        "updated": "Atualizado {hm}", "pending1": "1 chat não revisado", "pendingN": "{n} chats não revisados",
        "loading": "Carregando…", "bad_cookie": "Cookie inválido ou bloqueado",
        "need_cookie": "Clique direito > Trocar cookie", "resetting": "reiniciando…",
        "m_refresh": "Atualizar agora", "m_seen": "Marcar chats como revisados", "m_robot": "Robô",
        "m_lang": "Idioma", "m_cookie": "Trocar cookie…", "m_top": "Sempre no topo (on/off)", "m_quit": "Sair",
        "dlg_title": "Cookie do claude.ai",
        "dlg_text": "Cole o valor do cookie 'sessionKey' do claude.ai\n"
                    "(navegador > F12 > Aplicativo > Cookies > https://claude.ai > sessionKey).\n"
                    "Fica salvo só no seu PC. Nunca o compartilhe.",
    },
}
DEFAULT_LANG = "es"
# Fuentes de Windows con buen soporte para cada escritura
LANG_FONT = {"zh": "Microsoft YaHei UI", "hi": "Nirmala UI"} if IS_WIN else {}


def detect_lang():
    try:
        import ctypes
        primary = ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF
        code = {0x0A: "es", 0x09: "en", 0x04: "zh", 0x39: "hi", 0x0C: "fr", 0x16: "pt"}.get(primary)
        if code:
            return code
    except Exception:
        pass
    try:
        import locale
        loc = (os.environ.get("LC_ALL") or os.environ.get("LANG") or
               locale.getlocale()[0] or "").lower()
        for code in LANGS:
            if loc.startswith(code):
                return code
    except Exception:
        pass
    return DEFAULT_LANG


# ---------- configuracion ----------
def load_conf():
    try:
        with open(CONF_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_conf(conf):
    os.makedirs(CONF_DIR, exist_ok=True)
    with open(CONF_FILE, "w", encoding="utf-8") as f:
        json.dump(conf, f)


def virtual_screen():
    """Rectangulo que cubre todos los monitores (x, y, ancho, alto)."""
    try:
        import ctypes
        m = ctypes.windll.user32.GetSystemMetrics
        return m(76), m(77), m(78), m(79)
    except Exception:
        return None


# ---------- red ----------
def http_get(url, session_key):
    headers = {
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/130.0 Safari/537.36",
        "Referer": "https://claude.ai/",
    }
    try:
        from curl_cffi import requests as creq
        r = creq.get(url, headers=headers, cookies={"sessionKey": session_key},
                     impersonate="chrome", timeout=20)
        if r.status_code != 200:
            raise RuntimeError(f"HTTP {r.status_code}")
        return r.json()
    except ImportError:
        import urllib.request
        headers["Cookie"] = f"sessionKey={session_key}"
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))


def get_org(conf):
    org = conf.get("org_uuid")
    if not org:
        orgs = http_get(f"{BASE}/organizations", conf["session_key"])
        if not orgs:
            raise RuntimeError("Sin organizaciones")
        org = orgs[0]["uuid"]
        conf["org_uuid"] = org
        save_conf(conf)
    return org


def fetch_all(conf):
    key = conf["session_key"]
    org = get_org(conf)
    usage = http_get(f"{BASE}/organizations/{org}/usage", key)
    chats = None
    try:
        res = http_get(f"{BASE}/organizations/{org}/chat_conversations?limit=50", key)
        chats = res.get("data", res) if isinstance(res, dict) else res
    except Exception:
        pass  # si falla, el contador simplemente no se muestra
    return usage, chats


def ver_tuple(v):
    out = []
    for part in str(v).lstrip("vV").split("."):
        num = "".join(ch for ch in part if ch.isdigit())
        out.append(int(num) if num else 0)
    return tuple(out)


def check_update():
    """Devuelve (version, url) si hay una version mas nueva en GitHub; si no, None."""
    import urllib.request
    req = urllib.request.Request(
        f"https://api.github.com/repos/{REPO}/releases/latest",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "claude-uso-widget"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    tag = data.get("tag_name", "")
    if tag and ver_tuple(tag) > ver_tuple(VERSION):
        return tag.lstrip("vV"), data.get("html_url") or f"https://github.com/{REPO}/releases/latest"
    return None


# ---------- utilidades ----------
def pct_of(block):
    if not block or block.get("utilization") is None:
        return None
    return float(block["utilization"])


def parse_time(s):
    if not s:
        return None
    try:
        return datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except Exception:
        return None


def fmt_left(dt, resetting="…"):
    if not dt:
        return "—"
    secs = int((dt - datetime.now(timezone.utc)).total_seconds())
    if secs <= 0:
        return resetting
    h, m = secs // 3600, (secs % 3600) // 60
    if h >= 24:
        return f"{h // 24}d {h % 24}h"
    return f"{h}h {m:02d}m" if h else f"{m} min"


def color_for(p):
    if p is None:
        return MUTED
    return OK if p < 60 else WARN if p < 85 else BAD


# ---------- ventana ----------
class Widget:
    RW = 78                       # ancho del panel del robot
    W, H = 78 + 230, 104
    PX = 5                        # tamano de cada pixel del robot

    def __init__(self):
        self.conf = load_conf()
        self.usage = None
        self.pending = 0
        self.error = None
        self.loading = False
        self.updated = None
        self.frame = 0
        self.next_blink = time.time() + 3
        self.blink_until = 0
        self.sign_t = 0.0
        self.update_info = None      # (version, url) si hay version nueva
        if self.conf.get("robot") not in ROBOTS:
            self.conf["robot"] = DEFAULT_ROBOT
        if self.conf.get("lang") not in LANGS:
            self.conf["lang"] = detect_lang()

        if "last_seen" not in self.conf:
            self.conf["last_seen"] = datetime.now(timezone.utc).isoformat()
            save_conf(self.conf)

        self.root = tk.Tk()
        self.root.title("Claude Uso")
        self.root.overrideredirect(True)
        self.root.configure(bg=BG)
        self.topmost = self.conf.get("topmost", True)
        self.root.attributes("-topmost", self.topmost)
        try:
            self.root.attributes("-alpha", 0.95)
        except tk.TclError:
            pass
        x, y = self.safe_pos(self.conf.get("x", 60), self.conf.get("y", 60))
        self.root.geometry(f"{self.W}x{self.H}+{x}+{y}")

        c = self.c = tk.Canvas(self.root, width=self.W, height=self.H, bg=BG,
                               highlightthickness=1, highlightbackground="#3a3a42")
        c.pack(fill="both", expand=True)
        c.bind("<ButtonPress-1>", self.start_drag)
        c.bind("<B1-Motion>", self.on_drag)
        c.bind("<ButtonRelease-1>", self.end_drag)
        c.bind("<Double-Button-1>", lambda e: self.refresh())
        c.bind("<Button-3>", lambda e: self.menu.tk_popup(e.x_root, e.y_root))
        if IS_MAC:   # en Mac el clic derecho puede llegar como Button-2
            c.bind("<Button-2>", lambda e: self.menu.tk_popup(e.x_root, e.y_root))

        self.robot_var = tk.StringVar(value=self.conf["robot"])
        self.lang_var = tk.StringVar(value=self.conf["lang"])
        self.build_menu()

        if not self.conf.get("session_key"):
            self.root.after(200, self.ask_key)
        else:
            self.refresh()
        self.root.after(REFRESH_MS, self.loop_refresh)
        self.root.after(5000, self.loop_update)
        self.animate()

    # --- posicion ---
    def safe_pos(self, x, y):
        vs = virtual_screen()
        if vs:
            vx, vy, vw, vh = vs
            if not (vx <= x <= vx + vw - 40 and vy <= y <= vy + vh - 40):
                return 60, 60        # el monitor donde estaba ya no existe
        return x, y

    # --- arrastre / clic ---
    def start_drag(self, e):
        self._dx, self._dy = e.x_root - self.root.winfo_x(), e.y_root - self.root.winfo_y()
        self._press = (e.x_root, e.y_root, e.x)

    def on_drag(self, e):
        self.root.geometry(f"+{e.x_root - self._dx}+{e.y_root - self._dy}")

    def end_drag(self, e):
        px, py, lx = getattr(self, "_press", (0, 0, 999))
        if e is not None and abs(e.x_root - px) < 4 and abs(e.y_root - py) < 4 and lx < self.RW:
            if self.pending:
                self.mark_seen()
                webbrowser.open("https://claude.ai/recents")
            return
        self.conf["x"], self.conf["y"] = self.root.winfo_x(), self.root.winfo_y()
        save_conf(self.conf)

    # --- idioma ---
    @property
    def T(self):
        return LANGS[self.conf.get("lang", DEFAULT_LANG)]

    def font(self, size, bold=False):
        fam = LANG_FONT.get(self.conf.get("lang"), UI_FONT)
        return (fam, size, "bold") if bold else (fam, size)

    def set_lang(self):
        self.conf["lang"] = self.lang_var.get()
        save_conf(self.conf)
        self.build_menu()

    # --- menu ---
    def build_menu(self):
        T = self.T
        robot_menu = tk.Menu(self.root, tearoff=0)
        for key, r in ROBOTS.items():
            robot_menu.add_radiobutton(label=r["name"], value=key, variable=self.robot_var,
                                       command=self.set_robot)
        lang_menu = tk.Menu(self.root, tearoff=0)
        for code, L in LANGS.items():
            lang_menu.add_radiobutton(label=L["lang_name"], value=code, variable=self.lang_var,
                                      command=self.set_lang)
        self.menu = tk.Menu(self.root, tearoff=0)
        if self.update_info:
            v, url = self.update_info
            self.menu.add_command(label=T["m_update"].format(v=v),
                                  command=lambda: webbrowser.open(url))
            self.menu.add_separator()
        self.menu.add_command(label=T["m_refresh"], command=self.refresh)
        self.menu.add_command(label=T["m_seen"], command=self.mark_seen)
        self.menu.add_cascade(label=T["m_robot"], menu=robot_menu)
        self.menu.add_cascade(label=T["m_lang"], menu=lang_menu)
        self.menu.add_command(label=T["m_cookie"], command=self.ask_key)
        self.menu.add_command(label=T["m_top"], command=self.toggle_top)
        self.menu.add_separator()
        self.menu.add_command(label=f"Claude Uso v{VERSION}", state="disabled")
        self.menu.add_command(label=T["m_quit"], command=self.quit)

    def set_robot(self):
        self.conf["robot"] = self.robot_var.get()
        save_conf(self.conf)

    def toggle_top(self):
        self.topmost = not self.topmost
        self.root.attributes("-topmost", self.topmost)
        self.conf["topmost"] = self.topmost
        save_conf(self.conf)

    def mark_seen(self):
        self.conf["last_seen"] = datetime.now(timezone.utc).isoformat()
        save_conf(self.conf)
        self.pending = 0

    def ask_key(self):
        self.root.attributes("-topmost", False)
        key = simpledialog.askstring(self.T["dlg_title"], self.T["dlg_text"],
                                     parent=self.root, show="•")
        self.root.attributes("-topmost", self.topmost)
        if key:
            self.conf["session_key"] = key.strip()
            self.conf.pop("org_uuid", None)
            save_conf(self.conf)
            self.refresh()

    def quit(self):
        self.conf["x"], self.conf["y"] = self.root.winfo_x(), self.root.winfo_y()
        save_conf(self.conf)
        self.root.destroy()

    # --- datos ---
    def refresh(self):
        if not self.conf.get("session_key") or self.loading:
            return
        self.loading, self.error = True, None

        def work():
            try:
                res = fetch_all(self.conf)
                self.root.after(0, self.got, res, None)
            except Exception as ex:
                self.root.after(0, self.got, None, ex)
        threading.Thread(target=work, daemon=True).start()

    def got(self, res, ex):
        self.loading = False
        if ex:
            msg = str(ex)
            self.error = "bad_cookie" if ("401" in msg or "403" in msg) else msg[:40]
            return
        usage, chats = res
        self.usage = usage
        self.updated = datetime.now()
        if chats is not None:
            seen = parse_time(self.conf.get("last_seen"))
            n = 0
            for ch in chats:
                t = parse_time(ch.get("updated_at")) if isinstance(ch, dict) else None
                if t and seen and t > seen:
                    n += 1
            self.pending = n

    def loop_update(self):
        def work():
            try:
                info = check_update()
            except Exception:
                info = None          # sin internet o GitHub no responde: no pasa nada
            self.root.after(0, self.got_update, info)
        threading.Thread(target=work, daemon=True).start()
        self.root.after(UPDATE_CHECK_MS, self.loop_update)

    def got_update(self, info):
        if info != self.update_info:
            self.update_info = info
            self.build_menu()

    def loop_refresh(self):
        self.refresh()
        self.root.after(REFRESH_MS, self.loop_refresh)

    # --- animacion ---
    def session_pct(self):
        return pct_of((self.usage or {}).get("five_hour"))

    def animate(self):
        self.frame += 1
        now = time.time()
        if now > self.next_blink:
            self.blink_until = now + 0.18
            self.next_blink = now + random.uniform(2.5, 5.5)
        target = 1.0 if self.pending else 0.0
        self.sign_t += (target - self.sign_t) * 0.25
        self.draw()
        self.root.after(FRAME_MS, self.animate)

    def draw_robot(self):
        c, P = self.c, self.PX
        rb = ROBOTS[self.conf.get("robot", DEFAULT_ROBOT)]
        grid = rb["grid"]
        sp = self.session_pct()
        sleeping = (sp is not None and sp == 0) and not self.pending
        alert = self.pending > 0
        t = self.frame * FRAME_MS / 1000

        if sleeping:
            dy = round(math.sin(t * 1.5) * 1.5)       # respira lento
        elif alert:
            dy = -abs(round(math.sin(t * 6) * 3))     # saltitos
        else:
            dy = round(math.sin(t * 2) * 1)           # vaiven suave

        cols = len(grid[0])
        x0 = (self.RW - cols * P) // 2
        y0 = self.H - len(grid) * P - 6 + dy
        eyes_closed = sleeping or time.time() < self.blink_until
        eyes = set(rb["eyes"])
        eye_bottom = {}
        for r, col in eyes:
            eye_bottom[col] = max(eye_bottom.get(col, -1), r)
        mouth_off = set(rb["mouth"]) - set(rb["mouth_keep"]) if sleeping else set()
        tips = set(rb["tips"])

        def px(r, col, color):
            c.create_rectangle(x0 + col * P, y0 + r * P, x0 + col * P + P,
                               y0 + r * P + P, fill=color, outline="")

        for r, row in enumerate(grid):
            for col, ch in enumerate(row):
                if ch == ".":
                    continue
                color = PAL[ch]
                if (r, col) in tips:
                    if alert:
                        color = BAD if (self.frame // 3) % 2 else PAL["Y"]
                    elif sleeping:
                        color = PAL["D"]
                if (r, col) in eyes and eyes_closed:
                    px(r, col, PAL[rb["lid"]])
                    if eye_bottom[col] == r:   # rayita del parpado
                        c.create_rectangle(x0 + col * P - 1, y0 + r * P + P - 2,
                                           x0 + col * P + P + 1, y0 + r * P + P,
                                           fill=PAL[rb["line"]], outline="")
                    continue
                if (r, col) in mouth_off:
                    color = PAL["O"]
                px(r, col, color)

        if sleeping:
            for i, size in enumerate((7, 9, 11)):
                ph = (t * 0.6 + i / 3) % 1.0
                c.create_text(x0 + cols * P - 6 + ph * 10, y0 + 6 - ph * 22, text="z",
                              fill=MUTED, font=(UI_FONT, size, "bold"))

        if self.sign_t > 0.05:
            mid = cols // 2
            head = next((r for r, row in enumerate(grid) if row[mid] != "."), 3)
            sx = x0 + mid * P + P / 2
            top = y0 - 4 - self.sign_t * 22
            c.create_line(sx, top + 18, sx, y0 + head * P, fill=PAL["D"], width=2)
            w = 26 if self.pending < 10 else 34
            c.create_rectangle(sx - w / 2, top, sx + w / 2, top + 18,
                               fill="#fff7e6", outline=PAL["D"], width=2)
            c.create_text(sx, top + 9, text=str(min(self.pending, 99)),
                          fill="#1b1b1f", font=(UI_FONT, 9, "bold"))

    def bar(self, y, label, p, right):
        c, x0, x1 = self.c, self.RW + 8, self.W - 12
        c.create_text(x0, y, text=label, anchor="w", fill=MUTED, font=self.font(8))
        c.create_text(x1, y, text=right, anchor="e", fill=FG, font=(UI_FONT, 9, "bold"))
        c.create_rectangle(x0, y + 10, x1, y + 16, fill=TRACK, outline="")
        if p is not None:
            w = (x1 - x0) * max(0, min(p, 100)) / 100
            c.create_rectangle(x0, y + 10, x0 + w, y + 16, fill=color_for(p), outline="")

    def draw(self):
        c = self.c
        c.delete("all")
        self.draw_robot()
        X = self.RW + 8
        T = self.T
        c.create_text(X, 12, text=T["title"], anchor="w", fill=FG, font=self.font(9, True))
        status = "…" if self.loading else ("⚠" if self.error else "")
        if not status and self.update_info:
            status = "⬆ " + T["upd_tag"].format(v=self.update_info[0])
            c.create_text(self.W - 12, 12, text=status, anchor="e", fill=OK, font=self.font(7, True))
        else:
            c.create_text(self.W - 12, 12, text=status, anchor="e", fill=WARN, font=(UI_FONT, 9))

        if not self.conf.get("session_key"):
            c.create_text(X, 50, text=T["need_cookie"], anchor="w", fill=MUTED, font=self.font(8))
            return

        d = self.usage or {}
        s, w = d.get("five_hour"), d.get("seven_day")
        sp, wp = pct_of(s), pct_of(w)
        rs = T["resetting"]
        self.bar(32, T["session"].format(t=fmt_left(parse_time((s or {}).get("resets_at")), rs)),
                 sp, "—" if sp is None else f"{sp:.0f}%")
        self.bar(64, T["week"].format(t=fmt_left(parse_time((w or {}).get("resets_at")), rs)),
                 wp, "—" if wp is None else f"{wp:.0f}%")

        if self.error:
            foot, col = T.get(self.error, self.error), WARN
        elif self.updated:
            foot, col = T["updated"].format(hm=f"{self.updated:%H:%M}"), MUTED
            if self.pending:
                foot += " · " + (T["pending1"] if self.pending == 1
                                 else T["pendingN"].format(n=self.pending))
        else:
            foot, col = T["loading"], MUTED
        c.create_text(X, self.H - 9, text=foot, anchor="w", fill=col, font=self.font(7))


if __name__ == "__main__":
    import socket
    _lock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        _lock.bind(("127.0.0.1", 47821))   # evita abrir dos widgets a la vez
    except OSError:
        sys.exit(0)
    Widget().root.mainloop()
