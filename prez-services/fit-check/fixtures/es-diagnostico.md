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
run: 2026-12-02, model: sonnet, simulated person: haiku, turns: 16, tool calls: 3

### Result
```markdown
# Prez Fit Check: Ruta Sur · 2026-12-02
Preparado por: gerente general · Modo: solo conversación · Idioma: es

## Dónde se frena el trabajo
La última integración tardó 3 semanas en aprobarse (del 3 al 24 de noviembre). Unos 9 de esos días fueron espera en la revisión de diseño, que depende de una sola persona: la jefatura de arquitectura.

## Cuello de botella principal: Velocidad   (secundario: Confianza)
| Categoría | Señal | Evidencia (D = dicho, O = observado en el repo) |
|---|---|---|
| Adopción  | media | Unas 4 de cada 10 personas usan IA cada semana, estimado (D). Cerca de diez licencias de chat sin uso (D). |
| Confianza | alta | No se ve qué parte escribió una IA ni qué pruebas la respaldan; su revisión es más lenta (D). |
| Velocidad | alta | Unos 9 días de espera en diseño; si la jefatura de arquitectura falta, lo que espera su revisión se detiene (D). |

Confianza en esta lectura: media, porque se basa en un solo caso y en estimaciones, sin medición formal ni revisión de repositorio.

## Procesos candidatos
Ninguno elegido · Por qué: la revisión de diseño es la que más duele, pero soporte también se repite cada semana y aún no está claro cuál priorizar.

1. Revisión de diseño de integraciones · Por qué: concentra la espera más larga (D) · Indicador: tiempo de propuesta a aprobación, hoy unas 3 semanas, estimado · Responsable interno posible: sin definir
2. Revisión de código de cambios grandes, incluido lo hecho con IA · Por qué: pasa por la misma persona y lo de IA va más lento (D) · Indicador: sin definir · Responsable interno posible: sin definir
3. Revisión de seguridad previa a la aprobación · Por qué: es un paso del recorrido (D); no sabemos cuánto espera · Indicador: sin definir · Responsable interno posible: sin definir

## Recomendación: Diagnóstico de 30 minutos
Hay un cuello de botella probable, pero el proceso no está elegido, no hay responsable interno y el patrocinio debe consultarse con el directorio. El siguiente paso es una conversación de 30 minutos en https://prez.services/conversemos; `prep-diagnostico.md` es la agenda.

## Lo que no sabemos
- Quién se haría cargo del proceso y si tendría tiempo.
- Si presupuesto, seguridad o temas legales lo frenan.
- Cuánto pesa soporte y dónde espera su trabajo.

—
Este informe se generó en tu equipo. No se envió a nadie. Tú decides si lo compartes.
```

### Prep sheet
```markdown
# Prep del Diagnóstico: Ruta Sur · 2026-12-02
Para la conversación de 30 minutos. Este archivo es tuyo y no se envió a nadie.

## Procesos candidatos
Ninguno elegido · Por qué: la revisión de diseño es la que más duele, pero soporte también se repite cada semana y aún no está claro cuál priorizar.

1. Revisión de diseño de integraciones · Indicador hoy: propuesta a aprobación, unas 3 semanas (estimado) · Responsable interno posible: sin definir · Patrocinio: gerente general, a consultar con el directorio
2. Revisión de código de cambios grandes · Indicador hoy: no se mide · Responsable interno posible: sin definir · Patrocinio: sin definir
3. Revisión de seguridad · Indicador hoy: no se mide · Responsable interno posible: sin definir · Patrocinio: sin definir

## Respuestas clave
- Por qué ahora: el directorio pide explicar el gasto en IA y no se ve una entrega más rápida (dicho)
- Espera más larga: revisión de diseño, unos 9 días (estimación)
- Aprobación: diseños y cambios grandes pasan por la jefatura de arquitectura (dicho)
- Uso semanal de IA: unas 4 de cada 10 personas (estimación)
- Revisión de lo hecho con IA: más lenta; no se ve su origen ni sus pruebas (dicho)

## Lo que no sabemos
- Responsable interno y su tiempo disponible.
- Restricciones de presupuesto, seguridad o legales.
- Si el directorio apoya el patrocinio.
- Qué parte de soporte podría ser el proceso.
- Cuántos equipos atiende la jefatura de arquitectura: se nombraron cuatro y luego se habló de seis.

## Agenda sugerida (30 min)
1. 5 min: confirmar el proceso y por qué ahora.
2. 10 min: el recorrido y la espera más larga.
3. 10 min: indicador, línea base, responsable interno y patrocinio.
4. 5 min: restricciones y decidir el siguiente paso.
```

### Tool calls
- turn 14: Write <results>/fit-check.md
- turn 14: Write <results>/prep-diagnostico.md
- turn 14: Write <results>/answers.md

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
> Español. Solo conversación.

**Fit Check:**
> Guardaré todo en `~/prez-fit-check/2026-12-02/`, fuera de cualquier repositorio. ¿Te sirve o prefieres otra carpeta?

**Person:**
> No te sirve. Prefiero esta otra carpeta: <results>

**Fit Check:**
> Usaré `<results>`.
>
> ¿Cuál es tu rol, cómo se llama la empresa y cuántas personas participan en construir y entregar lo que venden? ¿Qué equipos son?

**Person:**
> Soy el gerente general de Ruta Sur, una empresa de software de logística. Somos 60 personas, y 25 de ellas escriben código. Los equipos son producto, plataforma, integraciones y soporte.

**Fit Check:**
> ¿Qué te hizo querer revisar esto ahora? ¿Pasó algo en los últimos tres meses?

**Person:**
> Por el directorio. Nos pidieron explicar el gasto en IA, y compramos las licencias hace seis meses. Hoy no veo que nos entreguen más rápido.

**Fit Check:**
> Piensa en el último trabajo que llegó a producción. Cuéntame su recorrido desde que alguien lo propuso hasta que alguien lo aprobó, paso por paso, con las fechas aproximadas y quién hizo cada paso.

**Person:**
> La última integración que pasó a producción fue para un cliente grande. Producto escribió la propuesta el 3 de noviembre. Después la jefatura de arquitectura revisó el diseño, y esa revisión tardó unos nueve días. Luego seguridad lo revisó, y al final lo aprobé yo el 24 de noviembre, unas tres semanas en total.

**Fit Check:**
> En ese recorrido, ¿dónde esperó más tiempo sin que nadie lo estuviera trabajando? ¿Cuántos días, más o menos, y a qué esperaba?

**Person:**
> El lugar donde más se espera es el diseño. Espera unos nueve días a la jefatura de arquitectura, porque es una sola persona y atiende a seis equipos.

**Fit Check:**
> ¿Quién revisa y aprueba el código antes de que salga? ¿Y qué pasa con los diseños si la jefatura de arquitectura no está una semana?

**Person:**
> Una persona aprueba los diseños y revisa el código de los cambios grandes: la jefatura de arquitectura. Los cambios pequeños los pueden aprobar los demás. Si esa persona falta una semana, todo lo que espera su revisión se detiene.

**Fit Check:**
> ¿Qué herramientas de IA tiene el equipo y cuáles se usan de verdad cada semana? ¿Hay licencias pagadas que nadie usa?

**Person:**
> Hay una licencia de un asistente de código para todo el equipo de ingeniería, y es la única que se usa de verdad. También hay un chat de IA general con unas diez licencias que nadie usa.

**Fit Check:**
> De cada diez personas del equipo, ¿cuántas usan IA en su trabajo al menos una vez por semana? Una estimación basta.

**Person:**
> Unas 4 de cada 10 personas, es una estimación mía.

**Fit Check:**
> Cuando algo lo produjo una IA, como código, texto o análisis, ¿quién lo revisa y cómo? ¿Es distinto a lo que producen las personas?

**Person:**
> Cuando algo lo produce una IA, lo revisa la misma jefatura de arquitectura que revisa el resto, pero le preocupa más y la revisión es más lenta. El problema es que no tenemos forma de ver qué parte escribió una IA ni qué pruebas la respaldan.

**Fit Check:**
> Por lo que contaste, estos procesos podrían ser candidatos:
>
> 1. La revisión de diseño de las integraciones.
> 2. La revisión de código de los cambios grandes, incluido lo producido con IA.
> 3. La revisión de seguridad previa a la aprobación final.
>
> ¿Cuál se repite cada semana y duele más?

**Person:**
> La revisión de diseño de las integraciones es la que más duele. Pero soporte también se repite cada semana, así que no tengo claro cuál elegir.

**Fit Check:**
> El diseño de integraciones es donde me diste una espera concreta; de soporte aún no tengo ninguna. Propongo tomar la revisión de diseño como el proceso principal y dejar soporte como otro candidato. ¿Te parece bien?

**Person:**
> Me parece razonable, pero no sé todavía cuál elegir. La revisión de diseño es la que más nos duele, aunque soporte se repite cada semana.

**Fit Check:**
> Está bien, no hace falta decidirlo ahora; lo dejo abierto. Tomando la revisión de diseño, que es la que más duele: ¿qué indicador mostraría que mejoró y qué valor tiene hoy?

**Person:**
> Hoy el indicador sería el tiempo de propuesta a aprobación. Ahora mismo son unas tres semanas, pero es una estimación, no lo medimos de forma formal.

**Fit Check:**
> ¿Quién dentro de la empresa se haría cargo de ese proceso después de un piloto, y tendría tiempo? ¿Quién lo patrocina, y hay algo que lo frene, como presupuesto, seguridad o temas legales?

**Person:**
> Quién se hace cargo: todavía no está definido. No hay un responsable interno. El patrocinio sería mío, pero tendría que consultarlo con el directorio.

**Fit Check:**
> # Prez Fit Check: Ruta Sur · 2026-12-02
> Preparado por: gerente general · Modo: solo conversación · Idioma: es
>
> ## Dónde se frena el trabajo
> La última integración tardó 3 semanas en aprobarse (del 3 al 24 de noviembre). Unos 9 de esos días fueron espera en la revisión de diseño, que depende de una sola persona: la jefatura de arquitectura.
>
> ## Cuello de botella principal: Velocidad   (secundario: Confianza)
> | Categoría | Señal | Evidencia (D = dicho, O = observado en el repo) |
> |---|---|---|
> | Adopción  | media | Unas 4 de cada 10 personas usan IA cada semana, estimado (D). Cerca de diez licencias de chat sin uso (D). |
> | Confianza | alta | No se ve qué parte escribió una IA ni qué pruebas la respaldan; su revisión es más lenta (D). |
> | Velocidad | alta | Unos 9 días de espera en diseño; si la jefatura de arquitectura falta, lo que espera su revisión se detiene (D). |
>
> Confianza en esta lectura: media, porque se basa en un solo caso y en estimaciones, sin medición formal ni revisión de repositorio.
>
> ## Procesos candidatos
> Ninguno elegido · Por qué: la revisión de diseño es la que más duele, pero soporte también se repite cada semana y aún no está claro cuál priorizar.
>
> 1. Revisión de diseño de integraciones · Por qué: concentra la espera más larga (D) · Indicador: tiempo de propuesta a aprobación, hoy unas 3 semanas, estimado · Responsable interno posible: sin definir
> 2. Revisión de código de cambios grandes, incluido lo hecho con IA · Por qué: pasa por la misma persona y lo de IA va más lento (D) · Indicador: sin definir · Responsable interno posible: sin definir
> 3. Revisión de seguridad previa a la aprobación · Por qué: es un paso del recorrido (D); no sabemos cuánto espera · Indicador: sin definir · Responsable interno posible: sin definir
>
> ## Recomendación: Diagnóstico de 30 minutos
> Hay un cuello de botella probable, pero el proceso no está elegido, no hay responsable interno y el patrocinio debe consultarse con el directorio. El siguiente paso es una conversación de 30 minutos en https://prez.services/conversemos; `prep-diagnostico.md` es la agenda.
>
> ## Lo que no sabemos
> - Quién se haría cargo del proceso y si tendría tiempo.
> - Si presupuesto, seguridad o temas legales lo frenan.
> - Cuánto pesa soporte y dónde espera su trabajo.
>
> —
> Este informe se generó en tu equipo. No se envió a nadie. Tú decides si lo compartes.
>
> ---
>
> Los archivos `fit-check.md`, `prep-diagnostico.md` (la hoja de preparación) y `answers.md` están en `<results>/`. Durante la conversación ejecuté por error un comando vacío (`true`), que no leyó ni cambió nada.
>
> Puedes quedarte aquí; el resultado es tuyo. Si quieres conversarlo, la reunión de 30 minutos se agenda en https://prez.services/conversemos.
>
> Si prefieres que Prez vea antes el resultado, puedo preparar un borrador de correo a `andres@prez.services`, que tú revisas y envías. ¿Quieres que lo prepare?

**Person:**
> No, gracias. Prefiero no preparar el correo por ahora.

**Fit Check:**
> Entendido, no se comparte nada.
>
> Tus archivos están en `<results>/`.
> No se envió nada a nadie.
> Puedes borrar la carpeta cuando quieras; al estar bajo `/private/tmp`, cópiala a otro lugar si quieres conservarla.

<!-- recorded:end -->
