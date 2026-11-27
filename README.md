# Claude Uso 🤖

Widget flotante para **Windows** que muestra cuánto llevas usado de tu plan de Claude (claude.ai), con un robot pixel animado que te acompaña.

![Widget](assets/widget.png)

- **Sesión (5 h)** y **semana**: porcentaje usado y cuánto falta para que se reinicie.
- **Robot animado**: parpadea, duerme (Zzz) cuando la sesión está en 0 % y levanta un **cartel con el número de chats** con actividad nueva.
- **4 robots para elegir**: Antenita, Visor, Tele y Gatobot.
- **6 idiomas**: Español, English, 中文, हिन्दी, Français y Português. Usa el idioma de tu Windows; si no está en la lista, usa español.
- Siempre encima, se arrastra **entre monitores** y recuerda dónde lo dejaste.
- **No gasta tokens**: solo lee los mismos datos que muestra *Configuración → Uso*.

> ⚠️ **Proyecto no oficial**, sin relación con Anthropic. Usa endpoints internos de claude.ai que pueden cambiar sin aviso y dejar de funcionar.

---

## 🙋 ¿Necesitas ayuda? Pídesela a Claude

Este repo trae un archivo [`CLAUDE.md`](CLAUDE.md) con instrucciones para que Claude te guíe paso a paso:

- **Claude Code / Cowork**: abre la carpeta del repo y escribe *"ayúdame a instalar esto"*. Claude lee `CLAUDE.md` automáticamente.
- **claude.ai**: copia el contenido de [`CLAUDE.md`](CLAUDE.md), pégalo en un chat nuevo y cuéntale qué necesitas.

---

## Instalación rápida

1. Instala **Python 3** desde [python.org](https://www.python.org/downloads/) (marca *"Add python.exe to PATH"*).
2. Descarga este repo (**Code → Download ZIP**) y descomprímelo.
3. Haz doble clic en **`construir_app.bat`** y espera 1–3 minutos.
   - Crea `ClaudeUso.exe`, lo instala en `%LOCALAPPDATA%\ClaudeUso` y pone accesos directos en el **Escritorio**, el **menú Inicio** y el **inicio de Windows**.
4. La primera vez te pedirá tu cookie **`sessionKey`** (ver abajo).

¿Prefieres no crear el .exe? Instala `pip install curl_cffi` y haz doble clic en `claude_uso.pyw`.

### Cómo obtener la cookie `sessionKey`

1. Abre **claude.ai** en tu navegador (con tu sesión iniciada) y presiona **F12**.
2. Ve a **Application / Aplicación → Cookies → https://claude.ai**.
3. En **Filter**, escribe `sessionKey` y haz clic en la fila.
4. Abajo, en **Cookie Value**, selecciona todo el texto (`sk-ant-sid…`) y cópialo.
5. Pégalo en la ventanita del widget y presiona **OK**.

> 🔒 **La cookie da acceso completo a tu cuenta.** Se guarda solo en tu PC (`%APPDATA%\claude_uso_widget\config.json`). **Nunca** la pegues en un chat, issue o captura. Si se te escapa, cierra sesión en claude.ai y vuelve a entrar: eso la invalida.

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

Se actualiza solo cada 3 minutos.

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

## Desinstalar

1. Clic derecho en el widget → **Salir**.
2. Borra `%LOCALAPPDATA%\ClaudeUso` y `%APPDATA%\claude_uso_widget`.
3. Borra el acceso directo **Claude Uso** del Escritorio, del menú Inicio y de `shell:startup` (Win+R → `shell:startup`).

## Privacidad

- No hay servidores intermedios: el widget habla **solo con claude.ai**, desde tu PC.
- La cookie y la configuración quedan en `%APPDATA%\claude_uso_widget\config.json`.
- No envía estadísticas ni datos a ningún otro lugar.

## Licencia

[MIT](LICENSE)
