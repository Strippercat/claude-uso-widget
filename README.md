# Claude Uso 🤖

Widget flotante para **Windows, macOS y Linux** que muestra cuánto llevas usado de tu plan de Claude (claude.ai), con un robot pixel animado que te acompaña.

![Widget](assets/widget.png)

- **Sesión (5 h)** y **semana**: porcentaje usado y cuánto falta para que se reinicie.
- **Robot animado**: parpadea, duerme (Zzz) cuando la sesión está en 0 % y levanta un **cartel con el número de chats** con actividad nueva.
- **4 robots para elegir**: Antenita, Visor, Tele y Gatobot.
- **6 idiomas**: Español, English, 中文, हिन्दी, Français y Português. Usa el idioma de tu Windows; si no está en la lista, usa español.
- Siempre encima, se arrastra **entre monitores** y recuerda dónde lo dejaste.
- **Te avisa cuando hay una versión nueva** (⬆ arriba a la derecha y en el menú).
- **No gasta tokens**: solo lee los mismos datos que muestra *Configuración → Uso*.

> ⚠️ **Proyecto no oficial**, sin relación con Anthropic. Usa endpoints internos de claude.ai que pueden cambiar sin aviso y dejar de funcionar.

---

## 🙋 ¿Necesitas ayuda? Pídesela a Claude

Este repo trae un archivo [`CLAUDE.md`](CLAUDE.md) con instrucciones para que Claude te guíe paso a paso:

- **Claude Code / Cowork**: abre la carpeta del repo y escribe *"ayúdame a instalar esto"*. Claude lee `CLAUDE.md` automáticamente.
- **claude.ai**: copia el contenido de [`CLAUDE.md`](CLAUDE.md), pégalo en un chat nuevo y cuéntale qué necesitas.

---

## Instalación

### ⭐ Opción fácil: descargar la app lista

Ve a **[Releases](../../releases/latest)** y descarga la versión para tu sistema. No hace falta instalar Python.

| Sistema | Archivo | Cómo abrirlo |
|---|---|---|
| Windows | `ClaudeUso-Windows.exe` | Doble clic. Si Windows muestra *"Windows protegió su PC"*: **Más información → Ejecutar de todas formas** (la app no está firmada) |
| macOS | `ClaudeUso-macOS.zip` | Descomprime y mueve **ClaudeUso** a Aplicaciones. La primera vez: **clic derecho → Abrir → Abrir** (la app no está firmada) |
| Linux | `ClaudeUso-Linux` | `chmod +x ClaudeUso-Linux && ./ClaudeUso-Linux` |

La primera vez te pedirá tu cookie **`sessionKey`** (ver abajo).

Para que se abra solo al prender el PC:

- **Windows:** Win+R → `shell:startup` y pon ahí un acceso directo al .exe.
- **macOS:** Configuración del sistema → General → Ítems de inicio → **+** → ClaudeUso.
- **Linux:** agrégalo a las aplicaciones de inicio de tu escritorio.

### Opción desde el código

- **Windows:** instala [Python 3](https://www.python.org/downloads/) (marca *"Add python.exe to PATH"*), descarga el repo (**Code → Download ZIP**), descomprímelo y haz doble clic en **`construir_app.bat`**. Crea `ClaudeUso.exe` con accesos directos en el Escritorio, el menú Inicio y el inicio de Windows.
- **macOS / Linux:** descarga el repo, abre una terminal en la carpeta y ejecuta `bash instalar.sh`. Instala lo necesario, lo copia a `~/.local/share/claude-uso` y lo configura para que se abra al iniciar sesión.
- **Sin instalar nada:** `pip install curl_cffi` y luego `python claude_uso.pyw`.

### Cómo obtener la cookie `sessionKey`

1. Abre **claude.ai** en tu navegador (con tu sesión iniciada) y presiona **F12**.
2. Ve a **Application / Aplicación → Cookies → https://claude.ai**.
3. En **Filter**, escribe `sessionKey` y haz clic en la fila.
4. Abajo, en **Cookie Value**, selecciona todo el texto (`sk-ant-sid…`) y cópialo.
5. Pégalo en la ventanita del widget y presiona **OK**.

> 🔒 **La cookie da acceso completo a tu cuenta.** Se guarda solo en tu PC: en Windows en `%APPDATA%\claude_uso_widget\config.json`, en macOS en `~/Library/Application Support/claude_uso_widget/` y en Linux en `~/.config/claude_uso_widget/`. **Nunca** la pegues en un chat, issue o captura. Si se te escapa, cierra sesión en claude.ai y vuelve a entrar: eso la invalida.

---

## Uso

| Acción | Qué hace |
|---|---|
| Arrastrar | Mover el widget (también entre monitores) |
| Doble clic | Actualizar ahora |
| Clic en el robot (con cartel) | Marca los chats como revisados y abre claude.ai/recents |
| Clic derecho → **Robot** | Elegir Antenita, Visor, Tele o Gatobot |
| Clic derecho → **Idioma** | Cambiar el idioma del widget |
| Clic derecho → **Cambiar cookie…** | Pegar una cookie nueva |
| Clic derecho → **Siempre encima** | Activar o desactivar que flote sobre todo |

Se actualiza solo cada 3 minutos. En Mac, el clic derecho también funciona con Ctrl+clic o con dos dedos.

### Actualizaciones

Cada 12 horas el widget revisa si hay una versión nueva en Releases. Si la hay, aparece **⬆ nueva vX.Y.Z** arriba a la derecha y, en el clic derecho, la opción **⬆ Descargar versión…**. No se actualiza solo: tú decides cuándo descargarla. Tu cookie y tus preferencias se mantienen.

### Los robots

![Robots](assets/robots.png)

| Estado | Cuándo |
|---|---|
| Normal | Se balancea suave y parpadea |
| Durmiendo | La sesión de 5 h está en 0 % |
| Aviso | Hay chats con actividad desde la última vez que tocaste el robot |

> El contador de chats es **aproximado**: claude.ai no expone "no leído", así que cuenta los chats que cambiaron desde que tocaste el robot (también los que escribiste tú).

### Idiomas

![Idiomas](assets/idiomas.png)

¿Falta tu idioma? Copia un bloque del diccionario `LANGS` en `claude_uso.pyw`, tradúcelo y envía un pull request. (Árabe y hebreo no están incluidos porque tkinter no dibuja bien el texto de derecha a izquierda.)

¿Quieres crear tu propio robot? Agrega una entrada al diccionario `ROBOTS` en `claude_uso.pyw` (una grilla de texto de 13 columnas más las posiciones de los ojos, la boca y las antenas).

---

## Problemas comunes

| Síntoma | Solución |
|---|---|
| ⚠ *"Cookie inválida o bloqueada"* | Ejecuta `pip install curl_cffi` (Cloudflare bloquea la consulta sin eso) o pega una cookie nueva |
| El widget no aparece | Puede estar en un monitor desconectado: borra `"x"` e `"y"` de `config.json` y vuelve a abrirlo |
| `py` / `python` no se reconoce | Reinstala Python marcando *"Add python.exe to PATH"* |
| Se abren dos widgets | Cierra el antiguo (`.pyw`) y deja solo el acceso directo "Claude Uso" en `shell:startup` |
| Los porcentajes muestran "—" | Puede que claude.ai haya cambiado su API. Abre un issue (¡sin tu cookie!) |
| macOS: *"no se puede abrir porque es de un desarrollador no identificado"* | Clic derecho en la app → **Abrir** → **Abrir**. Si sigue sin abrir: `xattr -cr /Applications/ClaudeUso.app` |
| Linux: `No module named tkinter` | `sudo apt install python3-tk` (Ubuntu/Debian) o `sudo dnf install python3-tkinter` (Fedora) |
| Linux con Wayland: no se puede arrastrar o no queda encima | Limitación de Wayland con ventanas sin borde. Prueba iniciar sesión en "Xorg" / "X11" |

## Desinstalar

**Windows**

1. Clic derecho en el widget → **Salir**.
2. Borra `%LOCALAPPDATA%\ClaudeUso` y `%APPDATA%\claude_uso_widget`.
3. Borra el acceso directo **Claude Uso** del Escritorio, del menú Inicio y de `shell:startup` (Win+R → `shell:startup`).

**macOS**

1. Clic derecho en el widget → **Salir**.
2. Borra la app y `~/Library/Application Support/claude_uso_widget`.
3. Si usaste `instalar.sh`, ejecuta `launchctl unload ~/Library/LaunchAgents/com.claudeuso.widget.plist` y borra ese archivo.

**Linux**

1. Clic derecho en el widget → **Salir**.
2. Borra `~/.local/share/claude-uso`, `~/.config/claude_uso_widget` y `~/.config/autostart/claude-uso.desktop`.

## Privacidad

- No hay servidores intermedios: el widget habla **solo con claude.ai**, desde tu PC. Además consulta GitHub para ver si hay versiones nuevas, pero no envía datos tuyos.
- La cookie y la configuración quedan solo en tu equipo (ver las rutas más arriba).
- No envía estadísticas ni datos a ningún otro lugar.

## Para el mantenedor: publicar una versión nueva

1. Sube el `VERSION` en `claude_uso.pyw` (por ejemplo, `"1.3.0"` → `"1.4.0"`) y súbelo al repo.
2. En GitHub: **Releases → Draft a new release → Choose a tag**, escribe `v1.4.0` (igual que `VERSION`, con una `v` delante) → **Create new tag**.
3. Escribe un título y qué cambió, y haz clic en **Publish release**.
4. GitHub Actions construye solo las apps de Windows, macOS y Linux (unos 5–10 minutos) y las adjunta al Release. El progreso se ve en la pestaña **Actions**.
5. Los widgets que ya estén instalados avisarán de la versión nueva en las 12 horas siguientes.

Si el tag no coincide con `VERSION`, la construcción falla a propósito para avisarte.

## Licencia

[MIT](LICENSE)
