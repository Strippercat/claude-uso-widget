#!/usr/bin/env bash
# Instala Claude Uso en macOS o Linux desde el codigo (sin .exe).
# Uso:  bash instalar.sh
set -e
cd "$(dirname "$0")"

PY=python3
command -v $PY >/dev/null || { echo "Falta Python 3. Instalalo desde https://www.python.org/downloads/"; exit 1; }
$PY -c "import tkinter" 2>/dev/null || {
  echo "Falta tkinter."
  echo "  macOS (Homebrew):  brew install python-tk"
  echo "  Ubuntu/Debian:     sudo apt install python3-tk"
  echo "  Fedora:            sudo dnf install python3-tkinter"
  exit 1; }

echo "[1/3] Instalando curl_cffi..."
$PY -m pip install --user --upgrade curl_cffi 2>/dev/null || \
$PY -m pip install --user --upgrade --break-system-packages curl_cffi || \
echo "  (no se pudo instalar curl_cffi; el widget funcionara, pero Cloudflare podria bloquearlo)"

DEST="$HOME/.local/share/claude-uso"
echo "[2/3] Copiando a $DEST ..."
mkdir -p "$DEST"
cp claude_uso.pyw "$DEST/claude_uso.py"
PYPATH="$(command -v $PY)"

echo "[3/3] Configurando inicio automatico..."
if [ "$(uname)" = "Darwin" ]; then
  PLIST="$HOME/Library/LaunchAgents/com.claudeuso.widget.plist"
  mkdir -p "$HOME/Library/LaunchAgents"
  cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.claudeuso.widget</string>
  <key>ProgramArguments</key><array><string>$PYPATH</string><string>$DEST/claude_uso.py</string></array>
  <key>RunAtLoad</key><true/>
</dict></plist>
EOF
  launchctl unload "$PLIST" 2>/dev/null || true
  launchctl load "$PLIST"
  echo "Listo. Se abre solo al iniciar sesion. Para quitarlo: launchctl unload \"$PLIST\" && rm \"$PLIST\""
else
  mkdir -p "$HOME/.config/autostart"
  cat > "$HOME/.config/autostart/claude-uso.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Claude Uso
Exec=$PYPATH $DEST/claude_uso.py
X-GNOME-Autostart-enabled=true
EOF
  nohup "$PYPATH" "$DEST/claude_uso.py" >/dev/null 2>&1 &
  echo "Listo. Se abre solo al iniciar sesion. Para quitarlo: rm ~/.config/autostart/claude-uso.desktop"
fi
