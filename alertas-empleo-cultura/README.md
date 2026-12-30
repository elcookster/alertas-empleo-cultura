# 🎨 Sistema de Alertas de Empleo Cultural (Barcelona y Cataluña)

Sistema automatizado y gratuito en **Python + GitHub Actions** diseñado para el perfil de **Historia del Arte, Análisis y Gestión del Patrimonio Artístico y Mediación Cultural**.

Cada mañana a las **08:00/09:00 (hora de Barcelona)** revisa automáticamente portales de museos, empresas culturales y convocatorias públicas, filtra las ofertas por relevancia, evita duplicados y envía un resumen por **correo electrónico**.

---

## 🔍 Qué vigila automáticamente

- **Asociaciones y empresas culturales:** APGCC (Borsa de Treball), MagmaCultura, Ciut'art.
- **Museos y Fundaciones de Barcelona:** MNAC, MACBA, CCCB, Fundació Joan Miró, Museu Picasso.
- **Sector público y convocatorias:** CIDO (Diputació de Barcelona) y alertas web en catalán y castellano sobre empleo en museos, patrimonio, mediación y gestión cultural.

Puedes añadir o quitar webs y palabras clave en cualquier momento editando `config.py`.

---

## 🚀 Puesta en marcha en GitHub (5 minutos, 100 % gratis)

### Paso 1: Crear un repositorio en GitHub
1. Entra en [github.com/new](https://github.com/new) y crea un repositorio (recomendado: **Privado**), por ejemplo `alertas-empleo-cultura`.
2. Sube el contenido de esta carpeta a ese repositorio:
   ```powershell
   git init
   git add .
   git commit -m "feat: sistema inicial de alertas de empleo cultural"
   git branch -M main
   git remote add origin https://github.com/TU_USUARIO/alertas-empleo-cultura.git
   git push -u origin main
   ```

### Paso 2: Crear una Contraseña de Aplicación en Gmail
Gmail no permite usar tu contraseña normal desde scripts; hay que crear una contraseña de aplicación:
1. Activa la **Verificación en 2 pasos** en tu cuenta de Google (si no la tienes activa).
2. Ve a [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords).
3. Escribe un nombre como `Alertas Empleo GitHub` y pulsa **Crear**.
4. Copia la contraseña de **16 letras** que te mostrará (sin espacios).

### Paso 3: Añadir los Secrets en GitHub
En tu repositorio de GitHub, ve a **Settings → Secrets and variables → Actions → New repository secret** y crea estos 3 secretos:

| Nombre del Secret | Valor |
|---|---|
| `SMTP_USER` | Tu correo de Gmail desde el que se enviarán las alertas (ej. `tucorreo@gmail.com`) |
| `SMTP_PASSWORD` | La contraseña de aplicación de 16 caracteres del Paso 2 |
| `EMAIL_TO` | El correo donde quieres recibir las alertas (puede ser el mismo o el de Carla; admite varios separados por coma) |

*(Opcional: si usas Outlook/otro servidor en vez de Gmail, añade también `SMTP_HOST` y `SMTP_PORT`.)*

### Paso 4: Probarlo ahora mismo
1. Ve a la pestaña **Actions** de tu repositorio en GitHub.
2. En el menú izquierdo selecciona **Alertas Diarias de Empleo Cultural**.
3. Pulsa **Run workflow**, marca la casilla `force_email` en `true` para la primera prueba y pulsa **Run workflow**.
4. En ~1 minuto recibirás tu primer correo con las ofertas detectadas.

A partir de ese momento se ejecutará **solo cada mañana** y solo te enviará correo cuando aparezcan **ofertas nuevas**.

---

## 💡 Complemento recomendado (Alertas nativas)

Portales como LinkedIn, InfoJobs o Indeed bloquean robots automáticos, por lo que al final de cada correo recibirás los enlaces directos a las búsquedas filtradas. Te recomiendo entrar una sola vez y pulsar **"Crear alerta"** en cada uno:

- **LinkedIn (Museos y Mediación):** abre el enlace del correo y activa la alerta diaria.
- **InfoJobs (Cultura y Museos Barcelona):** activa la alerta por correo.
- **Nexus UAB:** revisa el portal de prácticas y empleo de la UAB mientras cursas el Máster.

---

## 🛠️ Probar en local (opcional)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py --dry-run
```
