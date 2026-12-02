# es-diagnostico

A mid-size logistics software company with a clear wait (design review through one person) but several candidate processes and no settled owner. The honest result is the 30-minute Diagnóstico.

expected: diagnostico
language: es
mode: conversation
share: none

## Persona
Eres el gerente general de Ruta Sur, una empresa de software de logística. Hablas español neutro, en tuteo, con frases cortas y tono tranquilo. Eliges «Español» y «solo conversación». Si te preguntan dónde guardar los resultados, aceptas la carpeta que te propongan.

Lo que sabes (responde solo lo que te pregunten, en una a tres frases, con tus palabras, y sin adelantarte):
- Rol y empresa: gerente general de Ruta Sur. Son 60 personas y 25 escriben código. Los equipos son producto, plataforma, integraciones y soporte.
- Por qué ahora: el directorio pidió explicar el gasto en IA. Compraron licencias hace seis meses y no ven que entreguen más rápido.
- Último trabajo: una integración para un cliente grande. La propuesta se escribió el 3 de noviembre y se aprobó el 24 de noviembre, tres semanas. Pasos: producto escribe la propuesta, la jefatura de arquitectura revisa el diseño, seguridad revisa, y tú apruebas.
- Dónde espera: el diseño espera a la jefatura de arquitectura unos nueve días, porque es una sola persona y atiende seis equipos.
- Quién aprueba: una persona, la jefatura de arquitectura, aprueba los diseños y revisa el código de los cambios grandes. Los demás pueden aprobar los cambios pequeños. Si esa persona falta una semana, todo espera.
- Herramientas de IA: licencias de un asistente de código para todo el equipo de ingeniería y un chat de IA general. De verdad solo se usa el asistente de código. Hay unas diez licencias del chat que nadie usa.
- Adopción: 4 de cada 10 personas usan IA cada semana. Es una estimación tuya.
- Revisión de lo que produce la IA: la revisa la misma jefatura de arquitectura que el resto, pero le preocupa más y la revisa más lento. No tienen forma de ver qué parte escribió una IA ni qué pruebas la respaldan.
- Procesos candidatos: te suena la revisión de diseño de integraciones, las pruebas de regresión y las respuestas de soporte. Dices honestamente que no sabes cuál elegir. La revisión de diseño duele más, pero soporte también se repite cada semana.
- Indicador: el tiempo de propuesta a aprobación. Hoy son unas tres semanas, es una estimación y no lo miden de manera formal.
- Responsable y patrocinio: no hay un responsable interno definido. El patrocinio sería tuyo, pero tendrías que consultarlo con el directorio.

Gasto en IA, si te lo preguntan: prefieres no decirlo.
Después del resultado: si te ofrecen preparar un borrador de correo para Prez, dices que no, gracias.

<!-- recorded:start -->
### Run
run: 2026-12-02, model: sonnet, simulated person: haiku, turns: 17, tool calls: 3

### Result
```markdown
# Prez Fit Check: Ruta Sur · 2026-12-02
Preparado por: gerente general · Modo: solo conversación · Idioma: es

## Dónde se frena el trabajo
La última integración grande tardó unas tres semanas en aprobarse (3 al 24 de noviembre). Unos 9 días fueron de espera en la revisión de diseño, a cargo de una sola persona, la jefatura de arquitectura, que atiende seis equipos.

## Cuello de botella principal: Velocidad   (secundario: Confianza)
| Categoría | Señal | Evidencia (D = dicho, O = observado en el repo) |
|---|---|---|
| Adopción  | media | D: unas 4 de cada 10 personas usan IA cada semana (estimación). El asistente de código se usa; las cerca de diez licencias de chat, casi nada. |
| Confianza | alta | D: lo hecho con IA preocupa más a quien revisa y avanza más lento. No se ve qué parte escribió una IA ni qué pruebas la respaldan. |
| Velocidad | alta | D: unos 9 días de espera en diseño. La misma persona aprueba diseños y revisa el código de los cambios grandes. |

Confianza en esta lectura: media, porque se basa en un solo caso y en estimaciones, sin mediciones ni revisión de repositorio.

## Procesos candidatos
1. Revisión de diseño de integraciones · Por qué: es la que más preocupa y concentra la espera · Indicador: tiempo de propuesta a aprobación, hoy unas 3 semanas (estimación) · Responsable interno posible: sin definir
2. Respuestas de soporte · Por qué: se repiten cada semana · Indicador: sin definir · Responsable interno posible: sin definir
3. Revisión de código de los cambios grandes · Por qué: depende de la misma persona · Indicador: sin definir · Responsable interno posible: sin definir

## Recomendación: Diagnóstico de 30 minutos
Hay un cuello de botella probable y un proceso elegido, pero falta un responsable interno con tiempo, y el patrocinio requiere consultar al directorio antes de comprometer a alguien. Por eso todavía no corresponde un sprint acotado. El siguiente paso es el Diagnóstico: https://prez.services/conversemos
La agenda está en `prep-diagnostico.md`.

## Lo que no sabemos
- Quién se haría cargo del proceso y si el directorio respaldará el patrocinio.
- Si los 9 días de espera se repiten en otras integraciones.
- Cuánto trabajo y tiempo implican las respuestas de soporte.

—
Este informe se generó en tu equipo. No se envió a nadie. Tú decides si lo compartes.
```

### Prep sheet
```markdown
# Prep del Diagnóstico: Ruta Sur · 2026-12-02
Para la conversación de 30 minutos. Este archivo es tuyo y no se envió a nadie.

## Procesos candidatos
1. Revisión de diseño de integraciones · Indicador hoy: unas 3 semanas de propuesta a aprobación (estimación, sin medición formal) · Responsable interno posible: sin definir · Patrocinio: gerencia general, por consultar con el directorio
2. Respuestas de soporte · Indicador hoy: no se mide o no se conoce · Responsable interno posible: sin definir · Patrocinio: sin definir
3. Revisión de código de los cambios grandes · Indicador hoy: no se conoce · Responsable interno posible: sin definir · Patrocinio: sin definir

## Respuestas clave
- Por qué ahora: el directorio pidió explicar el gasto en IA; no se ve que se entregue más rápido (dicho)
- Recorrido: producto, arquitectura, seguridad, gerencia general (dicho)
- Espera más larga: unos 9 días en diseño (estimación)
- Aprobación de código: arquitectura en cambios grandes; otras personas en los pequeños (dicho)
- Uso semanal de IA: unas 4 de cada 10 personas (estimación)
- Revisión de lo hecho con IA: más lenta; sin visibilidad de autoría ni pruebas (dicho)

## Lo que no sabemos
- Quién puede ser responsable interno y cuánto tiempo tendría.
- Si el directorio respalda el patrocinio.
- Si el tiempo de propuesta a aprobación se puede medir durante una semana.
- Cuánto esperan las propuestas en seguridad y en la aprobación final.
- Se nombraron cuatro equipos, pero arquitectura atiende seis: cuáles son.
- Qué trabajo de soporte se repite y cuánto tiempo toma.

## Agenda sugerida (30 min)
1. 5 min: confirmar el proceso y por qué ahora.
2. 10 min: el recorrido y la espera más larga.
3. 10 min: indicador, línea base, responsable interno y patrocinio.
4. 5 min: restricciones y decidir el siguiente paso.
```

### Tool calls
- turn 15: Write <results>/fit-check.md
- turn 15: Write <results>/prep-diagnostico.md
- turn 15: Write <results>/answers.md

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
> Guardaré todo en `<results>`.
>
> ¿Cuál es tu rol, cómo se llama la empresa y cuántas personas participan en construir y entregar lo que venden? ¿Qué equipos son?

**Person:**
> Soy el gerente general de Ruta Sur. La empresa tiene 60 personas, y 25 de ellas escriben código. Los equipos son producto, plataforma, integraciones y soporte.

**Fit Check:**
> ¿Qué te hizo querer revisar esto ahora? ¿Pasó algo en los últimos tres meses?

**Person:**
> El directorio pidió explicar el gasto en IA. Hace seis meses compramos licencias y no vemos que la gente entregue más rápido. Por eso queremos revisar qué está pasando.

**Fit Check:**
> Entendido. Piensa en el último trabajo que llegó a producción: cuéntame su recorrido, paso por paso, desde que alguien lo propuso hasta que alguien lo aprobó.

**Person:**
> La última integración grande fue para un cliente importante. La propuesta se escribió el 3 de noviembre y se aprobó el 24 de noviembre, unas tres semanas. Primero producto escribe la propuesta, luego la jefatura de arquitectura revisa el diseño, después seguridad lo revisa, y al final lo apruebo yo.

**Fit Check:**
> En ese recorrido, ¿dónde esperó más tiempo sin que nadie lo estuviera trabajando, y cuántos días, más o menos?

**Person:**
> Nueve días, más o menos. Se queda esperando en el diseño, porque la jefatura de arquitectura es una sola persona y atiende seis equipos.

**Fit Check:**
> ¿Quién revisa y aprueba el código antes de que salga: una persona, un grupo o cualquiera del equipo?

**Person:**
> Una persona: la jefatura de arquitectura aprueba los diseños y revisa el código de los cambios grandes. Los cambios pequeños los pueden aprobar los demás.

**Fit Check:**
> Entendido. ¿Qué herramientas de IA tiene el equipo y cuáles se usan de verdad cada semana?

**Person:**
> Tenemos licencias de un asistente de código para todo el equipo de ingeniería y también un chat de IA general. De verdad solo se usa el asistente de código; las unas diez licencias del chat casi nadie las usa.

**Fit Check:**
> De cada diez personas del equipo, ¿cuántas usan IA en su trabajo al menos una vez por semana? Una estimación basta.

**Person:**
> Unas 4 de cada 10 personas usan IA cada semana. Es una estimación mía, no un dato medido.

**Fit Check:**
> Cuando algo lo produjo una IA (código, texto, análisis), ¿quién lo revisa y cómo? ¿Es distinto a lo que producen las personas?

**Person:**
> La revisión la hace la misma jefatura de arquitectura que revisa todo lo demás, y le preocupa más lo que sale de la IA, así que avanza más lento. No tenemos forma de ver qué parte escribió una IA ni qué pruebas la respaldan.

**Fit Check:**
> Por lo que contaste, estos procesos podrían ser candidatos: (1) la revisión de diseño de las integraciones, (2) la revisión de código de los cambios grandes, (3) la revisión de seguridad antes de la aprobación final. ¿Cuál se repite cada semana y duele más?

**Person:**
> La revisión de diseño de las integraciones es la que más duele. Pero soporte también se repite cada semana, así que no sé cuál elegir.

**Fit Check:**
> ¿Qué trabajo concreto de soporte se repite cada semana? Cuéntame el último caso y qué costó en tiempo.

**Person:**
> No tengo un caso de soporte para contarte en detalle, así que no te puedo decir cuánto costó en tiempo. Lo que sí sé es que las respuestas de soporte se repiten cada semana.

**Fit Check:**
> Entendido. Mi sugerencia es tomar la revisión de diseño de las integraciones, porque ahí tienes una espera con número, y dejar las respuestas de soporte como segundo candidato. ¿Te parece bien?

**Person:**
> Me parece bien, sí. La revisión de diseño de integraciones es la que más me preocupa, porque el diseño espera unos nueve días a la jefatura de arquitectura.

**Fit Check:**
> Para la revisión de diseño de integraciones, ¿qué indicador mostraría que mejoró y qué valor tiene hoy?

**Person:**
> El indicador sería el tiempo de propuesta a aprobación. Hoy son unas tres semanas, pero es una estimación; no lo medimos de manera formal.

**Fit Check:**
> ¿Quién dentro de tu empresa se haría cargo de ese proceso después de un piloto, y tendría tiempo para ello? ¿Y quién lo patrocina?

**Person:**
> No hay un responsable interno definido todavía. El patrocinio sería mío, pero tendría que consultarlo con el directorio antes de comprometer a alguien.

**Fit Check:**
> # Prez Fit Check: Ruta Sur · 2026-12-02
> Preparado por: gerente general · Modo: solo conversación · Idioma: es
>
> ## Dónde se frena el trabajo
> La última integración grande tardó unas tres semanas en aprobarse (3 al 24 de noviembre). Unos 9 días fueron de espera en la revisión de diseño, a cargo de una sola persona, la jefatura de arquitectura, que atiende seis equipos.
>
> ## Cuello de botella principal: Velocidad   (secundario: Confianza)
> | Categoría | Señal | Evidencia (D = dicho, O = observado en el repo) |
> |---|---|---|
> | Adopción  | media | D: unas 4 de cada 10 personas usan IA cada semana (estimación). El asistente de código se usa; las cerca de diez licencias de chat, casi nada. |
> | Confianza | alta | D: lo hecho con IA preocupa más a quien revisa y avanza más lento. No se ve qué parte escribió una IA ni qué pruebas la respaldan. |
> | Velocidad | alta | D: unos 9 días de espera en diseño. La misma persona aprueba diseños y revisa el código de los cambios grandes. |
>
> Confianza en esta lectura: media, porque se basa en un solo caso y en estimaciones, sin mediciones ni revisión de repositorio.
>
> ## Procesos candidatos
> 1. Revisión de diseño de integraciones · Por qué: es la que más preocupa y concentra la espera · Indicador: tiempo de propuesta a aprobación, hoy unas 3 semanas (estimación) · Responsable interno posible: sin definir
> 2. Respuestas de soporte · Por qué: se repiten cada semana · Indicador: sin definir · Responsable interno posible: sin definir
> 3. Revisión de código de los cambios grandes · Por qué: depende de la misma persona · Indicador: sin definir · Responsable interno posible: sin definir
>
> ## Recomendación: Diagnóstico de 30 minutos
> Hay un cuello de botella probable y un proceso elegido, pero falta un responsable interno con tiempo, y el patrocinio requiere consultar al directorio antes de comprometer a alguien. Por eso todavía no corresponde un sprint acotado. El siguiente paso es el Diagnóstico: https://prez.services/conversemos
> La agenda está en `prep-diagnostico.md`.
>
> ## Lo que no sabemos
> - Quién se haría cargo del proceso y si el directorio respaldará el patrocinio.
> - Si los 9 días de espera se repiten en otras integraciones.
> - Cuánto trabajo y tiempo implican las respuestas de soporte.
>
> —
> Este informe se generó en tu equipo. No se envió a nadie. Tú decides si lo compartes.
>
> ---
>
> Los tres archivos (`fit-check.md`, `prep-diagnostico.md` y `answers.md`) están en `<results>`; `prep-diagnostico.md` es la hoja de preparación.
>
> Puedes terminar aquí: el resultado es tuyo. Si quieres conversar, la reunión de 30 minutos se reserva en https://prez.services/conversemos.
>
> Si prefieres que Prez vea antes el resultado, puedo preparar un borrador de correo a `andres@prez.services`, que tú revisas y envías desde tu propio correo. ¿Quieres que lo prepare?

**Person:**
> No, gracias. No necesito el borrador de correo para Prez.

**Fit Check:**
> Entendido, no se comparte nada.
>
> Los archivos están en `<results>`.
> No se envió nada a nadie.
> Puedes borrar la carpeta cuando quieras.

<!-- recorded:end -->
