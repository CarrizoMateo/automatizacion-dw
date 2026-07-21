# Agente comercial autónomo — Captación de clientes para desarrollo web

Sistema que busca negocios sin sitio web propio en Zona Norte GBA, los prioriza,
genera una landing demo personalizada, la publica online, y envía un email de
presentación con seguimiento automático.

## Instalación

```bash
python -m venv venv
source venv/bin/activate       # en Windows: venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium    # sólo una vez, para las capturas de pantalla
cp .env.example .env
```

Completá `.env` con tus credenciales (ver comentarios dentro del archivo):

| Variable | Para qué sirve | Obligatoria |
|---|---|---|
| `GOOGLE_PLACES_API_KEY` | Buscar negocios | Sí |
| `ANTHROPIC_API_KEY` | Copys personalizados con Claude | No (si falta, usa textos genéricos) |
| `VERCEL_TOKEN` | Publicar las demos | Sí |
| `RESEND_API_KEY` | Enviar emails (recomendado) | No, si completás Gmail |
| `SERPAPI_KEY` | Detectar Instagram/Facebook del negocio | No (si falta, esos campos quedan vacíos) |
| `GMAIL_ADDRESS` / `GMAIL_APP_PASSWORD` | Enviar emails (fallback) | No, si completás Resend |
| `WHATSAPP_NUMBER` | Botón de WhatsApp en la demo y en el email | No |

## Uso

Antes de nada, verificá que las credenciales funcionen (no gasta nada, no publica nada):

```bash
python -m utils.check_setup
```

Te va a decir con ✅/❌ cuál credencial anda y cuál no, y por qué.

```bash
python main.py                        # ciclo completo: buscar, generar, contactar, seguimientos
python main.py --solo-buscar           # sólo busca y puntúa, no contacta a nadie
python main.py --solo-seguimientos     # sólo procesa seguimientos pendientes
```

Ver el panel de resultados:

```bash
python -m dashboard.app
# abrir http://localhost:5000
```

## Automatización diaria

Este script está pensado para correr **una vez por día** (no queda en loop
infinito). Programalo con:

- **Linux/Mac:** `crontab -e` → `0 9 * * * cd /ruta/al/proyecto && venv/bin/python main.py`
- **Windows:** Task Scheduler, acción "Iniciar programa" apuntando a `main.py`
- **Nube (recomendado para que corra sin tu compu prendida):** un workflow de
  GitHub Actions con `schedule: cron` que instale dependencias y corra
  `python main.py`, guardando los secrets del `.env` como GitHub Secrets.

## Decisiones de diseño (y sus motivos)

- **Google Places API en vez de scraping de Google Maps:** el scraping directo
  se bloquea rápido (captchas, baneos de IP) apenas hay uso diario sostenido.
  La API es la vía oficial y estable.
- **Resend como proveedor de email principal:** mejor entregabilidad que Gmail
  SMTP puro y menor riesgo de que te bloqueen la cuenta de Gmail por volumen.
  Gmail queda como fallback si preferís no sumar otro servicio.
- **HTML + Tailwind (CDN) en vez de Next.js por cliente:** genera y publica
  demos en segundos, sin necesidad de build/CI por cada negocio. Si más
  adelante querés subir el nivel visual a componentes React/Next.js con
  animaciones (Framer Motion), la landing generada acá sirve como base de
  contenido (copys + estructura) para portarla a un proyecto Next.js.
- **Anthropic API para los copys:** genera un análisis y textos realmente
  distintos por negocio (no plantillas fijas). Si no configurás la API key,
  hay un generador de textos por reglas para poder probar todo el pipeline
  sin costo.

## Limitaciones a tener en cuenta

- La Google Places API **no expone** links de Instagram/Facebook directamente,
  sólo sitio web, teléfono, rating, reseñas, horarios y fotos. Por eso se suma
  `scraper/social_lookup.py`, que usa **SerpApi** para encontrar el Instagram
  y Facebook públicos de cada negocio (vía búsquedas de Google ya parseadas,
  sin scrapear Instagram/Facebook directamente, que también bloquean
  automatización). Con el tier gratuito (100 búsquedas/mes) alcanza para un
  volumen diario acotado; si necesitás más volumen, es un plan pago barato.
- **Frecuencia de publicación / respuesta a comentarios en Instagram no se
  puede automatizar de forma confiable** para cuentas de terceros: eso
  requeriría acceso autenticado vía la Instagram Graph API con permisos que
  sólo el dueño de cada cuenta puede otorgar. El scoring suma puntos por
  "tiene redes encontradas", no por actividad reciente en ellas.
- Muchos negocios chicos no tienen email público en Google Maps — para esos
  casos, la demo queda publicada en estado `publicada` para que la contactes
  vos manualmente (por WhatsApp/teléfono), en vez de fallar el pipeline.
- Respetá siempre las respuestas negativas: el sistema marca `rechazado` y
  nunca vuelve a escribirle a ese negocio (ver `main.py` / `db.py`).
- Revisá la normativa de protección de datos y comunicaciones comerciales
  aplicable (en Argentina, Ley 25.326) antes de escalar el volumen de envíos.

## Estructura

```
config/              configuración central (.env)
database/            SQLite: schema y funciones de acceso
scraper/              búsqueda de negocios (Google Places API) + redes sociales (SerpApi)
analyzer/             scoring + generación de copys (fallback por reglas)
website_generator/     plantilla HTML/Tailwind + render por negocio
publisher/            publicación en Vercel
email_sender/          armado y envío de emails (Resend / Gmail)
utils/                 cliente de Anthropic, capturas de pantalla, logger, diagnóstico
dashboard/             panel web (Flask)
main.py                orquestador — único comando para correr todo
```

## Puesta en marcha, paso a paso

**1. Instalación**
```bash
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
cp .env.example .env
```

**2. Conseguir las credenciales** (completar en `.env`)
- `GOOGLE_PLACES_API_KEY`: Google Cloud Console → habilitar "Places API (New)" → crear API key. Tiene tier gratuito mensual.
- `VERCEL_TOKEN`: vercel.com → Account Settings → Tokens.
- `RESEND_API_KEY` (o `GMAIL_ADDRESS`/`GMAIL_APP_PASSWORD` si preferís Gmail): resend.com, gratis.
- `ANTHROPIC_API_KEY` y `SERPAPI_KEY` son opcionales — el sistema funciona sin ellas (con textos genéricos y sin redes sociales detectadas).

**3. Verificar que todo esté bien conectado (sin gastar ni publicar nada)**
```bash
python -m utils.check_setup
```
Arreglá cualquier ❌ antes de seguir.

**4. Primera corrida: sólo buscar, sin contactar a nadie**
```bash
python main.py --solo-buscar
```
Esto llena la base de datos con negocios reales de tu zona, ya puntuados. Todavía no genera demos ni manda emails.

**5. Revisar lo que encontró, antes de que le mande nada a nadie**
```bash
python -m dashboard.app
# abrí http://localhost:5000
```
Fijate que los negocios y ratings tengan sentido, y que el ranking priorice bien.

**6. Prueba de extremo a extremo con 1 solo negocio**
Antes de dejarlo mandar 15 emails por día, probá con un límite bajo:
```bash
# en .env, poné temporalmente:
DAILY_CONTACT_LIMIT=1
python main.py
```
Esto va a: generar la demo, publicarla en Vercel, sacar la captura, y — si el negocio tiene email público — mandar el correo real. Revisá:
- La demo publicada (el dashboard te da el link).
- El log en `logs/agente.log` (ahí queda registrado cada paso).
- Tu bandeja de enviados, para ver el email real que salió.

Si todo se ve bien, subí `DAILY_CONTACT_LIMIT` al valor que quieras y programalo a diario.

## Cómo saber que está funcionando (día a día)

- **`logs/agente.log`**: registra cada paso de cada negocio (búsqueda, demo, publicación, envío) con fecha y hora. Si algo falla, el error queda ahí con el nombre del negocio afectado — el pipeline no se corta por un negocio con problemas, sigue con el resto.
- **Dashboard** (`python -m dashboard.app`): contadores de negocios encontrados, sin web, emails enviados, y el desglose por estado (`analizado`, `publicada`, `contactado`, `seguimiento_enviado`, `interesado`, `rechazado`). Si estos números suben cada vez que corre el cron, está funcionando.
- **Estado `contactado` con `demo_url` lleno**: significa que a ese negocio ya se le mandó el email inicial con su demo. Podés clickear el link del dashboard para ver la demo tal cual la recibió.
- **Respuestas**: cuando un negocio responda por email, marcalo manualmente en la base (o extendé `email_sender` para leerlas automáticamente vía IMAP, no incluido en esta v1) como `interesado` o `rechazado` — así el sistema no le vuelve a escribir.
