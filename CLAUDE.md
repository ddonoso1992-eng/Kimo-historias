# KIMO – reglas para las tareas automáticas

Estas tareas corren de madrugada para que Diego despierte con las artes LISTAS.
**No te rindas ante un problema técnico:** usa los respaldos de abajo y termina el trabajo.
Avisa de un bloqueo solo si también fallaron los respaldos.

## Herramientas (antes de diseñar)
- Pillow: `python3 -m pip install -q pillow` (usa `python3 -m pip`, no `pip` a secas: instala en otro Python).
- Fuentes: si falta `/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf`, crea la carpeta y descarga
  Bold, Medium, Regular, SemiBold, ExtraBold y Black desde
  `https://raw.githubusercontent.com/google/fonts/main/ofl/poppins/Poppins-<Peso>.ttf`.

## Fotos de Shopify bloqueadas (cdn.shopify.com da 403 / "CONNECT tunnel failed")
Respaldo probado el 2026-10-13:
1. Por cada foto, en Zapier `execute_zapier_write_action`: selected_api `GoogleDriveCLIAPI`, action `file`,
   tool_name `google_drive_upload_file`, connection_id `020cf089-43f4-8e93-b9eb-68bfcebf94b3`, params
   `{"file": "<URL de cdn.shopify.com>", "folder": "1tAIHx9aXpbkva97R4qTTUcBiKUtILDWq", "new_name": "tmp_foto_<handle>", "new_extension": "png", "convert": "false"}`.
2. Bájala con `mcp__Google_Drive__download_file_content` (fileId = id que devolvió Zapier). El resultado se
   guarda en un archivo JSON: `jq -r .content <archivo> | base64 -d > FOTO.png`. Compara el md5 con el
   `md5Checksum` de Zapier.
3. Al terminar, manda las `tmp_foto_*` a la papelera con `mcp__Google_Drive__trash_file`.

No uses proxies de imágenes de terceros.

## Variedad de productos (pedido de Diego, 2026-10-16)
**PROHIBIDO peluches brainrot (handles "peluches-brainrot-...", Tung Tung, Lirili, Burlaloni, Chimpancini, Boneca Ambalabu,
Capuccino Assassino, etc.) en todas las artes nuevas desde 2026-10-17 hasta 2026-10-31.** Se puede volver a usarlos desde
2026-11-01, y entonces como máximo 1 de cada 4 historias y nunca dos el mismo día.
Prioriza variedad: bisutería, accesorios, útiles/esferos, juegos de mesa, Lego, blind boxes, charms, otros peluches que
no sean brainrot, etc. En domingo ("Peluches y juguetes") y lunes ("Novedades") busca alternativas que no sean brainrot.
Excepción ya aprobada: las artes del 2026-10-19 (ya programadas) quedan como están.

## Más juguetes (pedido de Diego, 2026-10-20)
Ahora hay más juguetes en Shopify: en las próximas artes, revisa el catálogo completo (ordena por fecha de creación, más recientes primero) y prioriza juguetes nuevos, no solo bisutería y papelería.

## Más spinners (pedido de Diego, 2026-10-26)
La próxima tanda de artes (la siguiente fecha objetivo libre después del 2026-10-29) debe incluir más spinners de fútbol (sets de 2 spinners y sets con cancha, handles "set-football-spinners-..." / "set-completo-con-cancha-football-spinner-..."), con piezas distintas a las ya usadas (ver registro.csv). Sigue siendo obligatorio que la historia 1 y la 2 sean productos distintos.

## Anti-duplicados en Metricool (pedido de Diego, 2026-11-07)
El 6-nov salió dos veces el reel de la pulsera Mano de Fátima (dos tandas lo programaron). Para cualquier tarea que publique:
1. **Antes de cada `createScheduledPost`**, consulta `getScheduledPosts` (brandId 7355030, timezone America/Guayaquil,
   rango = el día de publicación completo, `extendedRange: true`).
2. Si ya existe (programado o publicado) un post de la misma red y tipo para ese día con el mismo producto o el mismo
   archivo/tema, **no programes otro**. Avisa a Diego qué ya existe. Para cambiar algo ya programado usa
   `updateScheduledPost`, nunca un post nuevo.
3. Una sola `createScheduledPost` por pieza. Si da error, vuelve a consultar `getScheduledPosts` antes de reintentar
   (a veces sí quedó creada).

## Historias de Instagram con el publicador propio (pedido de Diego, 2026-11-08)
**PRIORIDAD:** esta sección MANDA sobre cualquier prompt que diga publicar historias con Metricool. Probado el 2026-11-08: gratis y sin tope de Metricool.
- En cada tarea "Publicar historias KIMO <F>", después de revisar el stock, crea un archivo por pieza en `programados/`: `F_story_1.json`, `F_story_2.json`, `F_story_3.json`... (se publican en ese orden), con `{"fecha": "<hora actual, AAAA-MM-DDTHH:MM:00-05:00>", "tipo": "STORY", "archivo": "historias/<archivo>"}`. Un solo commit y push: eso dispara el workflow "Publicar en Instagram".
- Anti-duplicados: si ese archivo ya existe en `programados/`, `en_proceso/`, `publicados/` o `errores/`, no crees otro.
- Espera con `git pull` cada 30 s, hasta 15 min, a que todos estén en `programados/publicados/` (trae el enlace) o `programados/errores/` (trae el error). Si una pieza cae en `errores/`, reintenta UNA sola vez (autorizado por Diego, 2026-11-09): crea `F_story_N_reintento.json` solo después de ver el error, y solo si no existe ya un `_reintento` de esa pieza. Si el reintento también falla, no hagas más y avisa.
- Respaldo solo si no hay acceso de escritura a GitHub: Windsor (`mcp__Windsor_ai__execute_action`, connector `instagram`, action `create_story`, account `17841467127423464`). Las imágenes con raw.githubusercontent.com y el video con `https://cdn.jsdelivr.net/gh/ddonoso1992-eng/Kimo-historias@main/historias/F_video.mp4`.

## Cómo programar "Publicar historias KIMO <F>" (pedido de Diego, 2026-12-27)
**PRIORIDAD:** esta sección MANDA sobre el paso 7 de "Kimo tareas para 2 dias". Diego no quiere agregar accesos a mano.
- **Causa del fallo:** desde la tarea del 25-dic se crearon sesiones nuevas con `connectors` = solo Shopify y Google Drive. Sin
  Claude_Code_Remote no pueden usar `add_repo`, y arrancan sin el repo.
- **Qué hacer:** cuando Diego apruebe, prográmala **en la MISMA sesión que hizo las artes** (ya tiene repo, Shopify, Windsor y
  Metricool): `create_trigger` con `run_once_at` = F a las 10:52 Ecuador, `initiation: human_request`, SIN
  `create_new_session_on_fire`, SIN `persistent_session_id`, SIN `connectors` y SIN `notifications` (ahí se rechaza).
  El prompt lleva los pasos completos y termina siempre con PushNotification.
- **Antes de programar**, comprueba en esa sesión: `git push --dry-run origin HEAD:main`, Shopify y Windsor, y Metricool si toca TikTok.
- **Después de crearla**, comprueba con `get_trigger` que esté activa, con la fecha correcta y `persistent_session_id` = esa sesión.
- **Si falta un acceso o la comprobación falla**, avisa a Diego ese mismo día con PushNotification, sin esperar a F.
- Una sola tarea activa por fecha. No crees tareas de fechas que Diego no aprobó.
- No archives esa sesión hasta que haya publicado.

## Purga semanal de videos (pedido de Diego, 2026-11-09)
Cada domingo, `tools/purgar_videos.py` pasa a Releases (`respaldo-videos`) los videos con más de 7 días y los saca del repo, para no pasar los 50 MB de jsDelivr. No toca lo programado ni lo que no tenga fecha al inicio del nombre: nombra siempre los videos `AAAA-MM-DD_...`. No vuelvas a subir al repo videos ya purgados.

## TikTok sigue en Metricool
Cuenta para el tope de 20 publicaciones al mes del plan gratis. Antes de programar, cuenta los publicados del mes con `getScheduledPosts` (cada publicación por red suma una); si ya van 20, no programes y avisa a Diego.

## Reels de Instagram con el publicador propio, no con Metricool (pedido de Diego, 2026-11-08)
**Gratis y sin tope.** El workflow "Publicar en Instagram" corre cada 10 min y publica lo que esté en `programados/` cuando llega su hora (`tools/ig_publicar.py` explica el formato). Usa el secreto `IG_TOKEN` (KIMO bot, app kimo ventas).
- Para programar un reel: crea `programados/F_reel.json` con `fecha`, `tipo: "REEL"`, `archivo` (ruta en el repo), `texto`, `audio_id` o `cancion`, `volumen_musica`, `volumen_video`, y haz push. Sale con unos minutos de atraso.
- Para buscar la canción sin publicar: sube `programados/comprobar.json` con `{"busquedas": ["título"]}` y lee `programados/estado/ultima_comprobacion.json` (el campo `cuando` debe ser nuevo). Usa el `audio_id` que coincida; nunca publiques mudo.
- Anti-duplicados: si `F_reel.json` ya existe en `programados/` o en `en_proceso/`, `publicados/` o `errores/`, no crees otro; para cambiarlo edita el archivo mientras siga pendiente. No programes el mismo reel en Metricool.
- Resultado: `programados/publicados/` trae el enlace; `programados/errores/` trae el error exacto. No reintenta solo una publicación fallida.
- **Despertador obligatorio (pedido de Diego, 2026-11-11):** GitHub retrasa o se salta el cron de cada 10 min (el 11-nov el reel de las 19:00 no salió). Al programar un reel, deja también con `mcp__claude-code-remote__send_later` un recordatorio para F a la hora del reel + 3 min que: haga `git pull`; si `F_reel.json` sigue en `programados/`, lance el workflow con `mcp__github__actions_run_trigger` (method `run_workflow`, owner `ddonoso1992-eng`, repo `kimo-historias`, workflow_id `publicar-instagram.yml`, ref `main`); espere hasta 15 min y avise a Diego con el enlace o el error. Un solo lanzamiento por reel.

## Reels con voz (= voz + música)
Si Diego aprueba "con voz", el reel lleva **voz Y música**, nunca solo una de las dos:
- Se programa SOLO el archivo `*_voz.mp4`, con la canción en tendencia,
  `volumen_musica: 25` (música de fondo) y `volumen_video: 100` (la voz).
- Antes de programar, confirma con `ffprobe -show_streams` que el archivo tiene pista de audio.
- Si Instagram no tiene la canción, NO lo publiques solo con voz: déjalo sin programar y avisa a Diego.

## Estilo editorial para TODAS las historias (pedido de Diego, 2026-11-07)
**PRIORIDAD:** esta sección MANDA sobre cualquier instrucción de diseño del prompt de la tarea "Kimo tareas para 2 dias" (pasos 3 y 4: plantillas kimo_historias.py producto/cta, botón de WhatsApp, "¡Última unidad!", alternar foto realista/fantasía). Lo demás del prompt (fecha objetivo, temas por día, GitHub, Drive, aprobación, publicación con Metricool) sigue igual.
- Las 2 historias van con foto de OpenAI (una por producto, primero A y luego B): selected_api `ChatGPTCLIAPI`, action `create_image_edit`, tool_name `chatgpt_openai_create_image_edit`, connection_id `02729133-591d-8a12-9e30-b6058483be5e`, params `{"image": "<foto Shopify>", "model": "gpt-image-1", "size": "1024x1536", "output_format": "jpeg", "results_number": 1, "prompt": "..."}`. Si el error dice que el modelo no existe (no se cobra), una vez con `gpt-image-1.5`. Guarda la imagen en `fotos_ia/F_<handle>_persona.jpg` (con persona) o `_escena.jpg`. La historia 1 lleva persona (manos/muñeca) cuando el producto lo permita.
Desde las artes del 2026-11-11, las 2 historias del día van en estilo **editorial, serio y elegante** (tipo Pandora/Mejuri), sin desesperación:
- Foto: una generación de OpenAI (create_image_edit) partiendo de la foto real de Shopify, producto en contexto real
  (muñeca/mano, cama, escritorio, mesa), luz natural cálida, tonos crema/neutros, tercio inferior despejado para texto.
  El producto debe quedar IDÉNTICO y a su TAMAÑO REAL (cuidado con las escalas).
- Arte: `python3 tools/historia_editorial.py FOTO salida.jpg "ETIQUETA" "Titular" "Producto  ·  $precio" "Respóndenos para separarlo/a"`.
  La plantilla trae fuentes (tools/fonts), logo y el aviso obligatorio en letra pequeña:
  "Imagen referencial. Antes de comprar, solicita una foto real del producto: el tamaño y las proporciones pueden variar según el ángulo de la fotografía."
- PROHIBIDO lenguaje de urgencia agresiva ("¡Última unidad!", "¡Apúrate!", "corre", contadores, precios tachados).
  Titulares cortos y tranquilos (máx. 5 palabras): "Un detalle que se queda", "Nuevo en KIMO", "Para regalar esta Navidad".
- Costo: UNA sola generación por imagen, nunca en paralelo, sin reintentos (~$0,02 c/u). Si falla, usa la foto de Shopify con
  `kimo_historias.py producto` y avísale a Diego qué falló.

## Imágenes generadas con IA en Shopify (pedido de Diego, 2026-11-08)
- Toda imagen generada con IA (OpenAI) que se suba a un producto de Shopify va como **2.ª foto** (la foto real queda 1.ª).
  Súbela con `productUpdate(product:{id}, media:[{originalSource:<URL raw de GitHub fotos_ia/...>, mediaContentType: IMAGE, alt}])`
  (usa la foto limpia, sin textos de la historia) y luego `productReorderMedia` para dejarla en posición 1 (índice, la 2.ª).
- En la descripción del producto agrega (si no está ya) al final la MISMA nota que llevan las historias, exacta: `<p><em>Imagen referencial. Antes de comprar, solicita una foto real del producto: el tamaño y las proporciones pueden variar según el ángulo de la fotografía.</em></p>`
- Cuando el producto sea pulsera/joya italiana, genera la imagen con la foto real de la pulsera y del charm como referencia: eslabones cuadrados (~9x9 mm), pegados, y el charm como un eslabón más.

## Música sin repetir (pedido de Diego, 2026-11-30)
Todos los reels salían con «BbY WOW» (audio_id 2385329925545043). **No repitas canción:** antes de proponer una, junta los
`audio_id` de `programados/publicados/*reel*.json` y de `programados/*reel*.json`; no uses ninguno de los últimos 5 reels.
«BbY WOW» queda vetada hasta que Diego diga lo contrario. Prioriza la lista `tendencia` que trae
`programados/estado/ultima_comprobacion.json` (es lo que Instagram marca como tendencia y ya trae audio_id confirmado).

## Spinners de fútbol: cómo se mueven (pedido de Diego, 2026-11-30)
En los videos de IA los spinners salían movidos de pie; así NO funcionan. Cada muñeco está montado en un eje horizontal
que pasa por sus brazos (los extremos descansan en los postes negros); se le da un toque en la cabeza y GIRA de cabeza a
pies 360° alrededor de ese eje, como un muñeco de futbolín, y con los pies patea el balón. En todo prompt de video con
spinners describe esa mecánica y aclara que los muñecos no caminan, no se deslizan ni se paran: solo giran en su sitio.
Revisa los cuadros: si no giran así, no lo mandes como listo.

## Pulseras italianas con varios charms (pedido de Diego, 2026-12-28)
Desde la próxima historia con charm o pulsera italiana, muestra la pulsera con MUCHOS charms italianos distintos, no con uno solo.
- Arma la imagen de referencia con la foto real de la pulsera y las fotos reales de varios charms en stock (handles charm-italiano-...).
- El texto dice qué producto es el del precio, para que no parezca que la pulsera armada cuesta eso; revisa el stock de los charms que se ven.
