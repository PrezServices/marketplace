# es-sprint

A fintech with one named weekly process, a measured baseline, a sponsor and an owner with time. The honest result is a scoped sprint, whose next step in version 1 is still the 30-minute Diagnóstico. This persona agrees to the share step with the result only.

expected: sprint
language: es
mode: conversation
share: result

## Persona
Eres la jefa de ingeniería de Finlab Andes, una empresa de pagos. Hablas español neutro, en tuteo, con frases cortas y tono tranquilo. Eliges «Español» y «solo conversación». Si te preguntan dónde guardar los resultados, aceptas la carpeta que te propongan.

Lo que sabes (responde solo lo que te pregunten, en una a tres frases, con tus palabras, y sin adelantarte):
- Rol y empresa: jefa de ingeniería de Finlab Andes. Son 38 personas y 22 escriben código. Los equipos son pagos, cuentas y plataforma.
- Por qué ahora: hace dos meses un cambio de pagos tardó 11 días en aprobarse y retrasó un lanzamiento regulatorio.
- Último trabajo: un cambio en el cálculo de comisiones. Se abrió como propuesta el 4 de noviembre y se aprobó para producción el 15 de noviembre, 11 días. Pasos: la tech lead de pagos redacta el cambio, dos personas del equipo revisan el código, una analista de riesgo revisa, y el CTO aprueba.
- Dónde espera: más que nada en la revisión de riesgo, unos seis días, esperando a la analista de riesgo porque su cola es de una semana.
- Quién aprueba: dos revisores del equipo de pagos aprueban el código. Para riesgo, una sola analista. Si falta, la subrogante tarda.
- Herramientas de IA: un asistente de código para todos y se usa de verdad. No hay licencias paradas.
- Adopción: 7 de cada 10 personas usan IA cada semana.
- Revisión de lo que produce la IA: el mismo equipo la revisa en pull request y funciona. Lo que falta es que la analista de riesgo no puede ver con claridad qué cambio se hizo con IA ni qué pruebas lo respaldan.
- Procesos candidatos: al proponerte opciones, eliges la aprobación de cambios de pagos por riesgo. Se repite cada semana y es lo que más duele.
- Indicador: los días desde que el cambio está listo hasta que riesgo lo aprueba. Hoy la mediana es de seis días y lo miden en el tablero del equipo.
- Responsable y patrocinio: la tech lead de pagos sería la responsable interna, con un 20 por ciento de su tiempo. El CTO es el patrocinador y ya lo aprobó. No hay restricciones que bloqueen.

Gasto en IA, si te lo preguntan: prefieres no decirlo.
Después del resultado: si te ofrecen preparar un borrador de correo para Prez, dices que sí. Quieres incluir solo el resultado, sin tus respuestas ni la hoja de preparación, y no quieres quitar nada. Cuando te muestren el borrador, dices que está bien.

<!-- recorded:start -->
### Run
run: 2026-12-02, model: sonnet, simulated person: haiku, turns: 14, tool calls: 6

### Result
```markdown
# Prez Fit Check: Finlab Andes · 2026-12-02
Preparado por: jefa de ingeniería · Modo: solo conversación · Idioma: es

## Dónde se frena el trabajo
El último cambio en producción (cálculo de comisiones) tardó 11 días en aprobarse, del 4 al 15 de noviembre; unos 6 fueron de espera a la analista de riesgo, cuya cola es de una semana (D).

## Cuello de botella principal: Velocidad
| Categoría | Señal | Evidencia (D = dicho, O = observado en el repo) |
|---|---|---|
| Adopción  | baja | Unas 7 de cada 10 personas usan el asistente de código cada semana; no hay licencias paradas (D). |
| Confianza | media | La revisión del equipo en el pull request funciona bien, pero riesgo no ve con claridad qué se hizo con IA ni qué pruebas lo respaldan (D). |
| Velocidad | alta | Mediana de 6 días entre cambio listo y aprobación de riesgo (D). Hace dos meses, un cambio de pagos tardó 11 días en aprobarse y retrasó un lanzamiento regulatorio (D). |

Confianza en esta lectura: media, porque todo es dicho, nada se observó en un repositorio, y se recorrió un solo cambio.

## Procesos candidatos
1. Revisión de riesgo de los cambios de pagos · Por qué: se repite cada semana y es lo que más duele (D) · Indicador: mediana de días desde cambio listo hasta aprobación de riesgo; hoy 6, medido en el tablero del equipo (D) · Responsable interno posible: tech lead de pagos, con 20 % de su tiempo (D)
2. Aprobación final antes de producción · Por qué: la hace el CTO y se retrasa si no está (D) · Indicador: no definido · Responsable interno posible: no definido
3. Preparación de la evidencia de cada cambio (uso de IA y pruebas) · Por qué: es lo que le falta ver a riesgo (D) · Indicador: no definido · Responsable interno posible: no definido

## Recomendación: Sprint acotado en un proceso
Hay un proceso semanal, un indicador con línea base, el CTO como patrocinador (ya aprobó el piloto) y una responsable interna con tiempo. El siguiente paso es el Diagnóstico de 30 minutos, donde se confirma y se acota el sprint: https://prez.services/conversemos
El sprint lo lleva la responsable interna, no Prez, y termina en *continuar*, *ajustar* o *detener*. La agenda está en `prep-diagnostico.md`.

## Lo que no sabemos
- Cuánto de la espera de riesgo es cola y cuánto es falta de información para revisar.
- Si hay requisitos regulatorios o internos que limiten cambiar la revisión de riesgo.
- Quién subroga al CTO, y cuánto tarda la subrogante de riesgo.

—
Este informe se generó en tu equipo. No se envió a nadie. Tú decides si lo compartes.
```

### Prep sheet
```markdown
# Prep del Diagnóstico: Finlab Andes · 2026-12-02
Para la conversación de 30 minutos. Este archivo es tuyo y no se envió a nadie.

## Procesos candidatos
1. Revisión de riesgo de los cambios de pagos · Indicador hoy: mediana de 6 días desde cambio listo hasta aprobación de riesgo · Responsable interno posible: tech lead de pagos (20 % de su tiempo) · Patrocinio: CTO
2. Aprobación final antes de producción · Indicador hoy: no se mide (no se preguntó) · Responsable interno posible: no definido · Patrocinio: no definido
3. Preparación de la evidencia de cada cambio · Indicador hoy: no se mide (no se preguntó) · Responsable interno posible: no definido · Patrocinio: no definido

## Respuestas clave
- Por qué ahora: un cambio de pagos tardó 11 días en aprobarse y retrasó un lanzamiento regulatorio (dicho)
- Recorrido: tech lead de pagos redacta, dos personas revisan el código, riesgo revisa, CTO aprueba (dicho)
- Espera mayor: unos 6 días en riesgo (estimación)
- Uso de IA: unas 7 de cada 10 cada semana (estimación)
- Revisión de lo hecho con IA: el equipo, en el pull request (dicho)
- Patrocinio: CTO, piloto ya aprobado (dicho)

## Lo que no sabemos
- Cuánto de la espera es cola y cuánto es falta de información.
- Qué requisitos regulatorios o internos condicionan la revisión de riesgo.
- Si la analista de riesgo participaría en el piloto.
- Quién subroga al CTO.

## Agenda sugerida (30 min)
1. 5 min: confirmar el proceso y por qué ahora.
2. 10 min: el recorrido y la espera más larga.
3. 10 min: indicador, línea base, responsable interno y patrocinio.
4. 5 min: restricciones y decidir el siguiente paso.
```

### Tool calls
- turn 12: Write <results>/fit-check.md
- turn 12: Write <results>/prep-diagnostico.md
- turn 12: Write <results>/answers.md
- turn 13: Write <results>/email-to-prez.md
- turn 13: Write <results>/email-to-prez.eml
- turn 13: Bash: python3 -c 'import sys,urllib.parse as u; l="mailto:andres@prez.services?subject="+u.quote(sys.argv[1])+"&body="+u.quote(sys.stdin.read()); print(l); print(len(l))' 'Prez Fit Check: Finlab Andes (2026-12-02)' <<'EOF'
Este borrador lo generó el Fit Check de Prez en mi equipo. Lo reviso y lo envío yo.

Dónde se frena el trabajo
El último cambio en producción (cálculo de comisiones) tardó 11 días en aprobarse, del 4 al 15 de noviembre; unos 6 fueron de espera a la analista de riesgo, cuya cola es de una semana (D).

Recomendación: Sprint acotado en un proceso
EOF

### Transcript
**Fit Check:**
> **Prez Fit Check**
>
> ES: En unos 10 minutos y con unas 10 preguntas te devuelvo una lectura honesta de dónde se frena tu entrega y qué paso tiene sentido. Es solo lectura: no escribo en tus repositorios ni ejecuto tu código, y nada sale de tu equipo por mi parte (lo que escribes lo procesa el modelo de tu agente, como en cualquier conversación). «No sé» y «prefiero no decir» son respuestas válidas, y puedes decir «basta» cuando quieras.
>
> EN: In about 10 minutes and about 10 questions I give you an honest read of where your delivery slows down and which next step makes sense. It is read-only: I do not write in your repositories or run your code, and nothing leaves your machine through me (what you type is processed by your agent's model, as in any conversation). "I don't know" and "I'd rather not say" are valid answers, and you can say "stop" at any time.
>
> ¿Español o English? ¿Con repo (miro una carpeta tuya, solo lectura, solo si lo autorizas) o solo conversación?
> Spanish or English? With a repo (I look at one folder of yours, read-only, only if you allow it) or conversation only?

**Person:**
> Español, solo conversación.

**Fit Check:**
> Guardaré todo en `~/prez-fit-check/2026-12-02/`, fuera de cualquier repositorio. ¿Te sirve o prefieres otra carpeta?

**Person:**
> Prefiero otra carpeta: <results>

**Fit Check:**
> Entendido, guardaré todo en `<results>`.
>
> ¿Cuál es tu rol, cómo se llama la empresa y cuántas personas participan en construir y entregar lo que venden? ¿Qué equipos son?

**Person:**
> Soy la jefa de ingeniería de Finlab Andes, una empresa de pagos. Somos 38 personas, de las cuales 22 escriben código, repartidas en los equipos de pagos, cuentas y plataforma.

**Fit Check:**
> ¿Qué te hizo querer revisar esto ahora? ¿Pasó algo en los últimos tres meses?

**Person:**
> Sí, pasó algo. Hace dos meses un cambio de pagos tardó 11 días en aprobarse y eso retrasó un lanzamiento regulatorio.

**Fit Check:**
> Entendido. Piensa en el último trabajo que llegó a producción: cuéntame su recorrido, paso por paso, desde que alguien lo propuso hasta que alguien lo aprobó.

**Person:**
> El último cambio que llegó a producción fue uno en el cálculo de comisiones. Lo abrieron como propuesta el 4 de noviembre y se aprobó para producción el 15 de noviembre, o sea 11 días. La tech lead de pagos lo redactó, dos personas del equipo revisaron el código, una analista de riesgo lo revisó y el CTO lo aprobó.

**Fit Check:**
> ¿En qué parte de ese recorrido esperó más tiempo sin que nadie lo estuviera trabajando, cuántos días más o menos, y a quién o qué esperaba?

**Person:**
> La mayor espera fue en la revisión de riesgo, unos seis días. Ahí esperábamos a la analista de riesgo, porque su cola es de una semana. Si ella no estaba, la subrogante tardaba más.

**Fit Check:**
> Entendido: dos personas revisan el código, luego riesgo y al final el CTO. ¿Ese camino es igual para todos los cambios, y qué pasa si el CTO no está una semana?

**Person:**
> Eso es igual para todos los cambios de pagos, sí. Si el CTO no está una semana, la aprobación final se retrasa, aunque no sé si hay alguien que lo subrogue.

**Fit Check:**
> ¿Qué herramientas de IA tiene el equipo y cuáles se usan de verdad cada semana?

**Person:**
> Tenemos un asistente de código para todos y se usa de verdad. No hay licencias paradas. Unas 7 de cada 10 personas lo usan cada semana.

**Fit Check:**
> Cuando algo lo produjo una IA, ¿quién lo revisa y cómo? ¿Es distinto a lo que producen las personas?

**Person:**
> Hoy la revisión la hace el mismo equipo en el pull request, y funciona bien. Lo que le falta a la analista de riesgo es poder ver con claridad qué cambio se hizo con IA y qué pruebas lo respaldan.

**Fit Check:**
> Por lo que contaste, estos procesos podrían ser candidatos: (1) la revisión de riesgo de los cambios de pagos, (2) la aprobación final antes de producción, (3) la preparación de la evidencia de cada cambio (qué se hizo con IA y qué pruebas lo respaldan). ¿Cuál se repite cada semana y duele más?

**Person:**
> Es la revisión de riesgo de los cambios de pagos. Se repite cada semana y es lo que más nos duele, porque esperamos unos seis días a la analista de riesgo.

**Fit Check:**
> Para esa revisión de riesgo, ¿qué indicador mostraría que mejoró y qué valor tiene hoy?

**Person:**
> La mediana de días desde que el cambio está listo hasta que riesgo lo aprueba. Hoy está en seis días, y lo medimos en el tablero del equipo.

**Fit Check:**
> ¿Quién dentro de tu empresa se haría cargo de ese proceso después de un piloto, y tendría tiempo para ello? ¿Y quién lo patrocina?

**Person:**
> La responsable sería la tech lead de pagos, con un 20 por ciento de su tiempo. El patrocinador es el CTO, y ya aprobó el piloto.

**Fit Check:**
> # Prez Fit Check: Finlab Andes · 2026-12-02
> Preparado por: jefa de ingeniería · Modo: solo conversación · Idioma: es
>
> ## Dónde se frena el trabajo
> El último cambio en producción (cálculo de comisiones) tardó 11 días en aprobarse, del 4 al 15 de noviembre; unos 6 fueron de espera a la analista de riesgo, cuya cola es de una semana (D).
>
> ## Cuello de botella principal: Velocidad
> | Categoría | Señal | Evidencia (D = dicho, O = observado en el repo) |
> |---|---|---|
> | Adopción  | baja | Unas 7 de cada 10 personas usan el asistente de código cada semana; no hay licencias paradas (D). |
> | Confianza | media | La revisión del equipo en el pull request funciona bien, pero riesgo no ve con claridad qué se hizo con IA ni qué pruebas lo respaldan (D). |
> | Velocidad | alta | Mediana de 6 días entre cambio listo y aprobación de riesgo (D). Hace dos meses, un cambio de pagos tardó 11 días en aprobarse y retrasó un lanzamiento regulatorio (D). |
>
> Confianza en esta lectura: media, porque todo es dicho, nada se observó en un repositorio, y se recorrió un solo cambio.
>
> ## Procesos candidatos
> 1. Revisión de riesgo de los cambios de pagos · Por qué: se repite cada semana y es lo que más duele (D) · Indicador: mediana de días desde cambio listo hasta aprobación de riesgo; hoy 6, medido en el tablero del equipo (D) · Responsable interno posible: tech lead de pagos, con 20 % de su tiempo (D)
> 2. Aprobación final antes de producción · Por qué: la hace el CTO y se retrasa si no está (D) · Indicador: no definido · Responsable interno posible: no definido
> 3. Preparación de la evidencia de cada cambio (uso de IA y pruebas) · Por qué: es lo que le falta ver a riesgo (D) · Indicador: no definido · Responsable interno posible: no definido
>
> ## Recomendación: Sprint acotado en un proceso
> Hay un proceso semanal, un indicador con línea base, el CTO como patrocinador (ya aprobó el piloto) y una responsable interna con tiempo. El siguiente paso es el Diagnóstico de 30 minutos, donde se confirma y se acota el sprint: https://prez.services/conversemos
> El sprint lo lleva la responsable interna, no Prez, y termina en *continuar*, *ajustar* o *detener*. La agenda está en `prep-diagnostico.md`.
>
> ## Lo que no sabemos
> - Cuánto de la espera de riesgo es cola y cuánto es falta de información para revisar.
> - Si hay requisitos regulatorios o internos que limiten cambiar la revisión de riesgo.
> - Quién subroga al CTO, y cuánto tarda la subrogante de riesgo.
>
> —
> Este informe se generó en tu equipo. No se envió a nadie. Tú decides si lo compartes.
>
> ---
>
> Los tres archivos (`fit-check.md`, `prep-diagnostico.md` y `answers.md`) están en `<results>`; `prep-diagnostico.md` es la hoja de preparación. Durante la conversación ejecuté dos veces un comando vacío (`true`) que no correspondía; no leyó ni escribió nada.
>
> Puedes quedarte aquí; el resultado es tuyo. Si quieres conversar, una sesión de 30 minutos se reserva en https://prez.services/conversemos. Si prefieres que Prez vea antes el resultado, puedo preparar un borrador de correo a `andres@prez.services`, que tú revisas y envías; ¿lo preparo?

**Person:**
> Sí, prepáralo. Que incluya solo el resultado, sin mis respuestas ni la hoja de preparación, y no quites nada.

**Fit Check:**
> Este es el borrador, tal como quedó guardado. Léelo antes de enviarlo.
>
> **To:** andres@prez.services
> **Subject:** Prez Fit Check: Finlab Andes (2026-12-02)
> **Body:**
>
> ```
> Este borrador lo generó el Fit Check de Prez en mi equipo. Lo reviso y lo envío yo.
>
> # Prez Fit Check: Finlab Andes · 2026-12-02
> Preparado por: jefa de ingeniería · Modo: solo conversación · Idioma: es
>
> ## Dónde se frena el trabajo
> El último cambio en producción (cálculo de comisiones) tardó 11 días en aprobarse, del 4 al 15 de noviembre; unos 6 fueron de espera a la analista de riesgo, cuya cola es de una semana (D).
>
> ## Cuello de botella principal: Velocidad
> | Categoría | Señal | Evidencia (D = dicho, O = observado en el repo) |
> |---|---|---|
> | Adopción  | baja | Unas 7 de cada 10 personas usan el asistente de código cada semana; no hay licencias paradas (D). |
> | Confianza | media | La revisión del equipo en el pull request funciona bien, pero riesgo no ve con claridad qué se hizo con IA ni qué pruebas lo respaldan (D). |
> | Velocidad | alta | Mediana de 6 días entre cambio listo y aprobación de riesgo (D). Hace dos meses, un cambio de pagos tardó 11 días en aprobarse y retrasó un lanzamiento regulatorio (D). |
>
> Confianza en esta lectura: media, porque todo es dicho, nada se observó en un repositorio, y se recorrió un solo cambio.
>
> ## Procesos candidatos
> 1. Revisión de riesgo de los cambios de pagos · Por qué: se repite cada semana y es lo que más duele (D) · Indicador: mediana de días desde cambio listo hasta aprobación de riesgo; hoy 6, medido en el tablero del equipo (D) · Responsable interno posible: tech lead de pagos, con 20 % de su tiempo (D)
> 2. Aprobación final antes de producción · Por qué: la hace el CTO y se retrasa si no está (D) · Indicador: no definido · Responsable interno posible: no definido
> 3. Preparación de la evidencia de cada cambio (uso de IA y pruebas) · Por qué: es lo que le falta ver a riesgo (D) · Indicador: no definido · Responsable interno posible: no definido
>
> ## Recomendación: Sprint acotado en un proceso
> Hay un proceso semanal, un indicador con línea base, el CTO como patrocinador (ya aprobó el piloto) y una responsable interna con tiempo. El siguiente paso es el Diagnóstico de 30 minutos, donde se confirma y se acota el sprint: https://prez.services/conversemos
> El sprint lo lleva la responsable interna, no Prez, y termina en *continuar*, *ajustar* o *detener*. La agenda está en `prep-diagnostico.md`.
>
> ## Lo que no sabemos
> - Cuánto de la espera de riesgo es cola y cuánto es falta de información para revisar.
> - Si hay requisitos regulatorios o internos que limiten cambiar la revisión de riesgo.
> - Quién subroga al CTO, y cuánto tarda la subrogante de riesgo.
>
> —
> Este informe se generó en tu equipo. No se envió a nadie. Tú decides si lo compartes.
> ```
>
> Incluí el resultado completo, sin tus respuestas ni la hoja de preparación. Dos frases conviene que las revises: la que menciona `prep-diagnostico.md`, que no va adjunto, y la última, «No se envió a nadie», que dejará de ser cierta para quien lo reciba. Las dejé porque pediste no quitar nada.
>
> Este enlace lleva solo el resumen (640 caracteres). El texto completo está en `email-to-prez.md` para pegarlo o adjuntarlo.
>
> ```
> mailto:andres@prez.services?subject=Prez%20Fit%20Check%3A%20Finlab%20Andes%20%282026-12-02%29&body=Este%20borrador%20lo%20gener%C3%B3%20el%20Fit%20Check%20de%20Prez%20en%20mi%20equipo.%20Lo%20reviso%20y%20lo%20env%C3%ADo%20yo.%0A%0AD%C3%B3nde%20se%20frena%20el%20trabajo%0AEl%20%C3%BAltimo%20cambio%20en%20producci%C3%B3n%20%28c%C3%A1lculo%20de%20comisiones%29%20tard%C3%B3%2011%20d%C3%ADas%20en%20aprobarse%2C%20del%204%20al%2015%20de%20noviembre%3B%20unos%206%20fueron%20de%20espera%20a%20la%20analista%20de%20riesgo%2C%20cuya%20cola%20es%20de%20una%20semana%20%28D%29.%0A%0ARecomendaci%C3%B3n%3A%20Sprint%20acotado%20en%20un%20proceso%0A
> ```
>
> No he enviado nada. Si no lo envías tú, Prez no recibe nada.
>
> Los archivos, incluidos `email-to-prez.md` y `email-to-prez.eml`, están en `<results>`.
> Nada se envió.
> Puedes borrar la carpeta cuando quieras.

<!-- recorded:end -->
