# Credenciales de prueba – WhatsApp Cloud API (Meta)

> Los nombres de menús pueden variar ligeramente en el portal de Meta.

## A. Crear la app (Fase 0)
1. Entrar a https://developers.facebook.com → **My Apps → Create App**.
2. Caso de uso: **Connect with customers through WhatsApp** (o tipo *Business*).
   - En el panel nuevo, WhatsApp está en **Casos de uso → Personalizar → Configuración de la API**.
3. Asociar o crear un **Business Portfolio** (Meta Business Suite).
4. En la app: **WhatsApp → API Setup**. Meta crea automáticamente:
   - Un **número de prueba** (test number).
   - Un **WhatsApp Business Account (WABA)** de prueba.
5. Anotar:
   - `PHONE_NUMBER_ID`
   - `WABA_ID`
6. En **To**, agregar tu número personal como destinatario de prueba (máx. 5) y verificarlo con el código que llega por WhatsApp.
7. Probar con el botón **Send message** (plantilla `hello_world`).

## B. Token permanente (System User)
El token temporal de *API Setup* expira en ~24 h; para el demo usar uno de System User:
1. https://business.facebook.com → **Settings → Users → System users → Add** (rol *Admin*).
2. **Add assets** → asignar la **app** (control total) y la **WABA**.
3. **Generate token** → seleccionar la app, expiración *Never*, permisos:
   - `whatsapp_business_messaging`
   - `whatsapp_business_management`
4. Guardar como `WHATSAPP_TOKEN` (no se vuelve a mostrar).

## C. App Secret y Verify Token
- **App Secret:** App → **App settings → Basic → App secret** → `WHATSAPP_APP_SECRET` (valida `X-Hub-Signature-256`).
- **Verify Token:** cadena aleatoria inventada por nosotros → `WHATSAPP_VERIFY_TOKEN`:
  ```bash
  openssl rand -hex 24
  ```

## D. Webhook (Fase 2, requiere gateway desplegado)
1. App → **WhatsApp → Configuration → Webhook → Edit**.
2. Callback URL: `https://whatsapp-gateway-826874368445.us-central1.run.app/webhook` · Verify token: `gcloud secrets versions access latest --secret=WHATSAPP_VERIFY_TOKEN --project=citas-medicas-516517`.
   - Ruta en el panel nuevo: **Casos de uso → Personalizar → Configuración → Webhook**.
3. **Webhook fields → Subscribe** a `messages`.

## F. Agregar otro número de prueba
**Configuración de la API → Para → Administrar lista de números de teléfono** → agregar y verificar con el código (máx. 5).

## Notas
- El paciente escribe primero → se abre la ventana de 24 h y el agente puede responder texto libre (no requiere plantillas).
- Con número de prueba solo se puede conversar con los destinatarios registrados en el paso A.6.
- **No** pegar tokens en el repo ni en el chat; se cargan a Secret Manager en Fase 2.

## Datos a registrar (sin secretos)
| Dato | Valor |
|---|---|
| App ID | 1647928223468551 |
| PHONE_NUMBER_ID | 1476385995555572 |
| WABA_ID | 1473116627482444 |
| Número de prueba | +1 555 141 0769 |

## Secretos creados (Secret Manager, `citas-medicas-516517`)
`WHATSAPP_TOKEN`, `WHATSAPP_APP_SECRET`, `WHATSAPP_VERIFY_TOKEN` (creados por el usuario 2026-12-02).

## E. (Opcional) Prueba local (agente local + gateway local + túnel)
> No usado en el demo: se probó directo contra lo desplegado.
Tres terminales:
```bash
# 1) Agente (puerto 8000)
cd agent && export UV_PROJECT_ENVIRONMENT=$HOME/.venvs/agente-citas-agent
uv run uvicorn app.fast_api_app:app --port 8000

# 2) Gateway (puerto 8080, AGENT_MODE=local en gateway/.env)
cd gateway && export UV_PROJECT_ENVIRONMENT=$HOME/.venvs/agente-citas-gateway
uv run uvicorn app.main:app --port 8080 --env-file .env

# 3) Túnel público temporal
cloudflared tunnel --url http://localhost:8080
```
En Meta (paso D): Callback URL `https://<subdominio>.trycloudflare.com/webhook`, verify token:
`gcloud secrets versions access latest --secret=WHATSAPP_VERIFY_TOKEN --project=citas-medicas-516517`.
La URL de cloudflared cambia en cada arranque → actualizar el webhook en Meta.
