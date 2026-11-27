# Instrucciones para Claude: ayudar a usar "Claude Uso"

Estás ayudando a una persona a instalar, configurar o arreglar **Claude Uso**: un widget flotante para Windows, macOS y Linux (Python + tkinter) que muestra el uso de su plan de claude.ai, con un robot pixel animado. Puede que esta persona no sea técnica, así que guíala con calma.

## Cómo comportarte

- **Habla en el idioma de la persona** (por defecto, español). Usa frases cortas y pasos numerados, **de a uno o dos por mensaje**, y pregúntale qué ve antes de seguir.
- Si te manda una captura, léela con atención y dile exactamente dónde hacer clic. Puedes usar referencias como "arriba a la derecha" o "la fila azul".
- Si tienes acceso a su PC (terminal, archivos), haz tú los pasos técnicos y explícale qué hiciste. Si no lo tienes, dale los pasos para que los haga ella.
- No inventes funciones. Si algo no está en este documento ni en `claude_uso.pyw`, revisa el código antes de responder.

## 🔒 Regla de seguridad más importante: la cookie

El widget necesita la cookie **`sessionKey`** de claude.ai, que **da acceso completo a la cuenta**.

- **Nunca le pidas a la persona que pegue la cookie en el chat.** Solo se pega en la ventanita del widget.
- **No escribas, copies ni pegues la cookie por ella**, aunque te lo pida. Debe hacerlo ella misma.
- Si la pega en el chat o aparece completa en una captura, avísale con amabilidad que quedó expuesta. Para invalidarla, debe **cerrar sesión en claude.ai, volver a entrar** y pegar la cookie nueva en el widget (clic derecho → *Cambiar cookie…*).
- No repitas el valor de la cookie en tus respuestas.
- Cuando generes imágenes o anotaciones a partir de capturas, **tapa la cookie**.

## Qué hay en este repo

| Archivo | Para qué |
|---|---|
| `claude_uso.pyw` | El widget completo (un solo archivo, solo usa la biblioteca estándar, más `curl_cffi` opcional) |
| `construir_app.bat` | Crea `ClaudeUso.exe` con PyInstaller, lo instala en `%LOCALAPPDATA%\ClaudeUso` y crea accesos directos (Escritorio, menú Inicio, inicio de Windows) |
| `instalar.sh` | Instalación desde el código en macOS/Linux: instala `curl_cffi`, copia a `~/.local/share/claude-uso` y configura el inicio automático (LaunchAgent en Mac, `~/.config/autostart` en Linux) |
| `.github/workflows/release.yml` | Al publicar un Release, GitHub Actions construye `ClaudeUso-Windows.exe`, `ClaudeUso-macOS.zip` y `ClaudeUso-Linux` y los adjunta. Falla a propósito si el tag no coincide con `VERSION` |
| `assets/robot.ico` | Ícono de la app |
| `README.md` | Guía para personas |

Configuración y cookie, en `config.json` dentro de:

- **Windows:** `%APPDATA%\claude_uso_widget\`
- **macOS:** `~/Library/Application Support/claude_uso_widget/`
- **Linux:** `~/.config/claude_uso_widget/`
 Las claves son `session_key`, `org_uuid`, `x`, `y`, `topmost`, `robot`, `lang` y `last_seen`.

## Cómo funciona (para diagnosticar)

- Cada 3 minutos hace GET con la cookie a:
  - `https://claude.ai/api/organizations` → toma el `uuid` de la primera organización (se guarda en `org_uuid`).
  - `https://claude.ai/api/organizations/{org}/usage` → `five_hour` y `seven_day`, cada uno con `utilization` (0–100) y `resets_at` (ISO).
  - `https://claude.ai/api/organizations/{org}/chat_conversations?limit=50` → cuenta los chats con `updated_at` posterior a `last_seen`.
- Son **endpoints internos no oficiales**; pueden cambiar. **No gasta tokens** ni consume del límite de uso.
- Con `curl_cffi` instalado imita a Chrome para pasar Cloudflare. Sin él usa `urllib`, que a menudo recibe **403**.
- Hay una sola instancia: el widget abre el puerto local `127.0.0.1:47821` como candado. Si está ocupado, la segunda copia se cierra sola.
- Si la posición guardada queda fuera de todos los monitores, vuelve a (60, 60). Esto solo funciona en Windows.
- **Actualizaciones:** a los 5 s de abrir y luego cada 12 h consulta `https://api.github.com/repos/{REPO}/releases/latest` y compara `tag_name` con `VERSION`. Si hay una versión más nueva, muestra "⬆ nueva vX" y agrega una opción al menú que abre la página del Release. No descarga nada solo. Si falla (por ejemplo, sin internet), lo ignora.

## Flujo de instalación recomendado

**Lo más fácil para cualquier persona:** descargar la app lista desde **Releases** del repo (`ClaudeUso-Windows.exe`, `ClaudeUso-macOS.zip` o `ClaudeUso-Linux`). No necesita Python.

- **Windows:** si aparece *"Windows protegió su PC"*, debe hacer clic en **Más información → Ejecutar de todas formas** (la app no está firmada).
- **macOS:** la primera vez, **clic derecho → Abrir → Abrir**. Si aun así no abre: `xattr -cr /Applications/ClaudeUso.app`.
- **Linux:** `chmod +x ClaudeUso-Linux` y ejecutarlo.

Después, ir directo al paso 4 (la cookie). Si no hay Releases o la persona prefiere el código, sigue estos pasos:

1. **Python 3**: comprueba que esté instalado (`py --version` o `python --version`). Si no, debe instalarlo desde python.org marcando *"Add python.exe to PATH"*.
2. **Descargar el repo**: *Code → Download ZIP* y descomprimirlo (no ejecutarlo desde dentro del ZIP).
3. **Construir la app**: doble clic en `construir_app.bat`. Antes debe cerrar cualquier widget abierto (clic derecho → *Salir*).
   - Alternativa sin .exe: `pip install curl_cffi` y doble clic en `claude_uso.pyw`.
   - **macOS/Linux:** `bash instalar.sh` en la carpeta del repo. Necesita tkinter: `brew install python-tk` en Mac con Homebrew, `sudo apt install python3-tk` en Ubuntu.
4. **Cookie**: guíala con estos pasos:
   1. Abrir **claude.ai** con la sesión iniciada. Ojo, que la pestaña sea claude.ai y no otra página.
   2. Presionar **F12** e ir a **Application/Aplicación → Cookies → https://claude.ai**.
   3. En **Filter**, escribir `sessionKey` y hacer clic en la fila **sessionKey** (no en `sessionKeyLC` ni en las `V3`).
   4. Abajo, en **Cookie Value**, seleccionar todo arrastrando desde `sk-ant…` hasta el final y presionar **Ctrl+C**. Otra forma: doble clic en la celda Value, **Ctrl+A**, **Ctrl+C** y **Esc**.
   5. En la ventanita del widget: clic en el campo, **Ctrl+V** y **OK**. Se ven puntitos, y eso es normal.
5. **Verificar**: deben aparecer las barras de *Sesión* y *Semana* con porcentajes y el texto "Actualizado HH:MM".

## Problemas frecuentes

| Síntoma | Causa probable | Qué hacer |
|---|---|---|
| "Cookie inválida o bloqueada" / ⚠ | Falta `curl_cffi`, la cookie venció o es la cookie equivocada | `py -m pip install curl_cffi`. Revisar que sea `sessionKey` de claude.ai. Pegar de nuevo |
| Porcentajes en "—" | Cambió el formato de la API | Revisar la respuesta de `/usage`, ajustar `pct_of` / las claves `five_hour` y `seven_day` |
| El cartel nunca aparece | Falló `chat_conversations` (se ignora en silencio) o no hubo actividad | Probar el endpoint y revisar el campo `updated_at` |
| El widget no aparece | Está en un monitor apagado o desconectado, o ya hay otra instancia abierta | Borrar `x`/`y` de `config.json`. Cerrar otras instancias (Administrador de tareas: `ClaudeUso.exe` / `pythonw.exe`) |
| "Carpeta en uso" al borrar la carpeta del repo | Una ventana del Explorador o del instalador sigue abierta | Cerrarlas, o reiniciar y borrar después |
| `py` no se reconoce | Python no está en el PATH | Reinstalar Python con *Add to PATH* |
| Error de PyInstaller | Versión de Python muy nueva o problema de antivirus | `py -m pip install -U pyinstaller`. Excluir la carpeta en el antivirus. Usar el `.pyw` directamente |
| Dos widgets al iniciar Windows | Queda un lanzador antiguo en `shell:startup` | Dejar solo el acceso directo "Claude Uso" |
| macOS: "desarrollador no identificado" | La app no está firmada | Clic derecho → Abrir, o `xattr -cr` sobre la app |
| macOS: el clic derecho no abre el menú | Trackpad | Usar Ctrl+clic o clic con dos dedos (se escuchan `Button-2` y `Button-3`) |
| Linux: no se arrastra o no queda encima | Wayland limita las ventanas sin borde | Iniciar sesión en Xorg/X11 |
| No aparece el aviso de versión nueva | No hay Release publicado, o el tag no es mayor que `VERSION` | Revisar la pestaña Releases del repo |
| Falla el workflow "Construir app" | El tag no coincide con `VERSION` | Publicar el tag `v` + `VERSION`, o subir `VERSION` y crear otro Release |

## Personalizaciones que puedes hacer

- **Robot**: clic derecho → *Robot* (Antenita, Visor, Tele o Gatobot).
- **Idioma**: clic derecho → *Idioma* (es, en, zh, hi, fr, pt). Se detecta del idioma de Windows; si no está en la lista, usa español. Se guarda en `config.json` como `lang`.
- **Agregar un idioma**: copiar un bloque de `LANGS` con todas sus claves, sumar su código en `detect_lang()` (LANGID primario de Windows) y, si la escritura lo necesita, una fuente en `LANG_FONT`. Evita idiomas de derecha a izquierda (árabe, hebreo): tkinter no los dibuja bien.
- **Agregar un robot**: nueva entrada en `ROBOTS` con `grid` (filas de 13 caracteres, leyenda `O D W K Y .`), `eyes`, `lid`, `line`, `mouth`, `mouth_keep` y `tips`. Mantén el mismo concepto: pixel art original en la paleta naranja (`PAL`), que parpadee, duerma y sostenga el cartel.
  - **No dibujes personajes, mascotas ni logos de marcas** (tampoco la mascota de Claude ni el logo de Anthropic). Solo diseños originales.
- **Frecuencia**: `REFRESH_MS` (no bajarlo de 1 minuto para no saturar claude.ai).
- **Colores**: `BG`, `FG`, `OK`, `WARN`, `BAD` y `PAL`.
- Después de cambiar el código, para el `.exe` hay que volver a ejecutar `construir_app.bat`.
- **Publicar una versión** (si quien te pide ayuda es quien mantiene el repo): subir `VERSION`, luego **Releases → Draft a new release**, tag `v<VERSION>` → **Publish**. Actions construye y adjunta las apps de los 3 sistemas en unos 5–10 minutos.
- **Si alguien hace un fork**, debe cambiar `REPO` en `claude_uso.pyw` por su propio `usuario/repo`, para que el aviso de versiones apunte a su repo.

## Límites que debes explicar si preguntan

- Es **no oficial** y no tiene relación con Anthropic. Puede dejar de funcionar si claude.ai cambia.
- El contador de chats es **aproximado**: cuenta chats con actividad desde la última vez que se tocó el robot, incluidos los que escribió la propia persona.
- Funciona en **Windows, macOS y Linux**. La versión de Windows es la más probada. En Linux con Wayland, arrastrar y "siempre encima" pueden fallar.
- Las apps **no están firmadas**, por eso Windows y macOS muestran una advertencia la primera vez.
