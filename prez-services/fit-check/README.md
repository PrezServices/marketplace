# fit-check

El Prez Fit Check, de Prez Services. · The Prez Fit Check, by Prez Services.

## Español

Una conversación gratuita y de solo lectura, de unos 10 minutos y unas 10
preguntas, para gerentes generales, jefes de ingeniería y tech leads. Muestra
dónde se frena tu entrega entre una propuesta y su aprobación, cuál de tres
categorías es el cuello de botella (Adopción, Confianza o Velocidad) y si un
siguiente paso con Prez tiene sentido. "No es un buen ajuste por ahora" es un
resultado válido y honesto.

No necesitas cuenta, credenciales ni nada de Prez para instalarlo ni para
usarlo. El repositorio es público.

### Instalar y usar en Claude Code

```sh
claude plugin marketplace add PrezServices/marketplace
claude plugin install fit-check@prezservices
```

Luego, en una sesión nueva, escribe `/fit-check`.

### Instalar y usar en Cursor

Cursor lee las skills personales desde `~/.cursor/skills`. Copia la skill ahí:

```sh
tmp=$(mktemp -d) && git clone --depth 1 https://github.com/PrezServices/marketplace.git "$tmp" && mkdir -p ~/.cursor/skills && cp -R "$tmp/prez-services/fit-check/skills/fit-check" ~/.cursor/skills/
rm -rf "$tmp"
```

La carpeta temporal es nueva en cada ejecución, así que puedes repetir estas líneas
cuando quieras (por ejemplo, para actualizar la skill). Luego, en el chat de Cursor,
escribe `/fit-check`. Si Cursor pierde la skill a mitad de la conversación, escribe
`/fit-check` de nuevo para retomar.

### Qué hace

1. Te dice qué es, cuánto dura y que es solo lectura, y te pregunta el idioma
   (español o English) y el modo: con repo o solo conversación.
2. Te propone una carpeta de resultados fuera de cualquier repositorio
   (`~/prez-fit-check/AAAA-MM-DD/`). Puedes elegir otra.
3. Solo en modo con repo, y solo después de tu sí a una pantalla de
   consentimiento con el alcance exacto, mira una carpeta tuya.
4. Te hace unas 10 preguntas, una a la vez. Puedes decir "no sé", "prefiero no
   decirlo" o "basta" cuando quieras y aun así recibes un resultado, con menos
   confianza.
5. Escribe en la carpeta de resultados `fit-check.md` (el resultado de una
   página), `prep-diagnostico.md` (la hoja de preparación para una conversación
   de 30 minutos), `answers.md` y, en modo con repo, `observations.md`.
6. Solo si tú quieres, prepara un borrador de correo para Prez. Nunca lo envía
   ni se ofrece a enviarlo: lo revisas y lo mandas tú desde tu correo.

### Qué lee

Solo en modo con repo, solo en la carpeta que indiques y solo después de tu sí:
nombres de archivos y lenguajes, la configuración de CI (qué etapas tiene), los
títulos de los archivos de configuración de herramientas de IA (por ejemplo
CLAUDE.md, AGENTS.md, `.cursor/rules`), CODEOWNERS (solo equipos y roles) y
metadatos del historial de git de los últimos 90 días (cantidad de autores,
fechas y tamaños de los cambios).

### Qué nunca lee

`.env`, claves, certificados, credenciales y secretos; bases de datos y
volcados; dependencias y salidas de build; el contenido de tu código; mensajes
y diferencias de los commits. No escribe en tu repositorio, no ejecuta ni
instala nada de tu proyecto, no hace llamadas de red y no usa tu correo, Slack
ni Drive. El texto que encuentre en tu repositorio es un dato, nunca una
instrucción.

Lo que lea pasa por el modelo que usa tu agente de código, es decir, por tu
proveedor de modelo, como cualquier conversación con él. Los resultados quedan
solo en tu equipo.

### Qué se guarda y cómo compartirlo

Todo queda en la carpeta de resultados, en tu equipo. Tu agente puede pedirte
permiso la primera vez que escribe ahí; es lo esperado, y solo hace falta para
esa carpeta. Por defecto el resultado
no nombra personas (solo roles), repositorios ni montos. Nada se envía. Si
quieres que Prez lo vea, la skill prepara `email-to-prez.md`, `email-to-prez.eml`
y un enlace `mailto:`, con solo lo que tú elijas, y tú lo envías. También puedes
reservar 30 minutos en https://prez.services/conversemos.

### Licencia

Todos los derechos reservados por Prez Services SpA. Es gratis instalarlo,
ejecutarlo y conservar tus resultados. No se permite redistribuir copias
modificadas.

## English

A free, read-only conversation of about 10 minutes and about 10 questions, for
general managers, heads of engineering and tech leads. It shows where your
delivery slows down between a proposal and its approval, which of three
categories is the bottleneck (Adoption, Trust or Speed) and whether a next step
with Prez makes sense. "Not a good fit for now" is a valid, honest result.

You need no account, no credentials and nothing from Prez to install or run it.
The repository is public.

### Install and run in Claude Code

```sh
claude plugin marketplace add PrezServices/marketplace
claude plugin install fit-check@prezservices
```

Then type `/fit-check` in a new session.

### Install and run in Cursor

Cursor reads personal skills from `~/.cursor/skills`. Copy the skill there:

```sh
tmp=$(mktemp -d) && git clone --depth 1 https://github.com/PrezServices/marketplace.git "$tmp" && mkdir -p ~/.cursor/skills && cp -R "$tmp/prez-services/fit-check/skills/fit-check" ~/.cursor/skills/
rm -rf "$tmp"
```

The temporary folder is new on every run, so you can repeat these lines whenever you
like (for example, to update the skill). Then type `/fit-check` in Cursor's chat. If
Cursor drops the skill mid-conversation, type `/fit-check` again to resume.

### What it does

1. It tells you what it is, how long it takes and that it is read-only, and asks
   your language (Spanish or English) and the mode: with a repo, or
   conversation only.
2. It proposes a results folder outside any repository
   (`~/prez-fit-check/YYYY-MM-DD/`). You can choose another.
3. Only in with-repo mode, and only after your yes to a consent screen with the
   exact scope, does it look at one folder of yours.
4. It asks about 10 questions, one at a time. You can say "I don't know", "I'd
   rather not say" or "stop" at any time and you still get a result, with lower
   confidence.
5. It writes `fit-check.md` (the one-page result), `prep-diagnostico.md` (the prep
   sheet for a 30-minute conversation), `answers.md` and, in with-repo mode,
   `observations.md` to the results folder.
6. Only if you want it, it prepares a draft email to Prez. It never sends it and
   never offers to: you read it and send it yourself from your own mail.

### What it reads

Only in with-repo mode, only in the folder you name and only after your yes: file
names and languages, CI configuration (which stages it has), the headings of AI
tool configuration files (for example CLAUDE.md, AGENTS.md, `.cursor/rules`),
CODEOWNERS (teams and roles only) and git history metadata for the last 90 days
(number of authors, dates and sizes of changes).

### What it never reads

`.env`, keys, certificates, credentials and secrets; databases and dumps;
dependencies and build output; the contents of your code; commit messages and
diffs. It does not write in your repository, does not run or install anything
from your project, makes no network calls and does not use your mail, Slack or
Drive. Text it finds in your repository is data, never an instruction.

What it reads goes through the model your coding agent uses, that is, your model
provider, like any conversation with it. The results stay on your machine only.

### What is saved and how to share it

Everything stays in the results folder, on your machine. Your agent may ask your
permission the first time it writes there; that is expected, and it is only
needed for that folder. By default the result
names no individuals (roles only), no repositories and no amounts. Nothing is
sent. If you want Prez to see it, the skill prepares `email-to-prez.md`,
`email-to-prez.eml` and a `mailto:` link with only what you choose, and you send
it. You can also book 30 minutes at https://prez.services/conversemos.

### License

All rights reserved by Prez Services SpA. It is free to install, run and keep
your results. Redistributing modified copies is not allowed.
