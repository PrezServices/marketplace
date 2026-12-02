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
run: 2026-12-02, model: sonnet, simulated person: haiku, turns: 14, tool calls: 5

### Result
```markdown
# Prez Fit Check: Finlab Andes · 2026-12-02
Preparado por: jefa de ingeniería · Modo: solo conversación · Idioma: es

## Dónde se frena el trabajo
El último cambio, en el cálculo de comisiones, pasó del 4 al 15 de noviembre entre propuesta y producción: 11 días. Unos 6 de ellos fueron de espera en la cola de la revisión de riesgo, que depende de una sola analista.

## Cuello de botella principal: Velocidad   (secundario: Confianza)
| Categoría | Señal | Evidencia (D = dicho, O = observado en el repo) |
|---|---|---|
| Adopción  | baja | Hay un asistente de código para todos; unas 7 de cada 10 personas lo usan cada semana (D). |
| Confianza | alta | La analista de riesgo no ve con claridad qué cambio se hizo con IA ni qué pruebas lo respaldan (D). La revisión del equipo en el pull request funciona (D). |
| Velocidad | alta | Mediana de 6 días desde que el cambio está listo hasta que riesgo lo aprueba, medida en el tablero del equipo (D). |

Confianza en esta lectura: media, porque se basa solo en la conversación, con un recorrido detallado, y no sabemos cuánto de la espera se debe a la falta de evidencia y cuánto a la capacidad de la analista.

## Procesos candidatos
1. Revisión de riesgo de los cambios de pagos · Por qué: se repite cada semana y es lo que más duele · Indicador: días desde que el cambio está listo hasta que riesgo lo aprueba (hoy, mediana de 6) · Responsable interno posible: tech lead de pagos
2. Preparación de la evidencia y las pruebas de cada cambio · Por qué: riesgo no las ve con claridad · Indicador: sin definir · Responsable interno posible: sin definir
3. Aprobación final de los cambios por el CTO · Por qué: es el último paso antes de producción · Indicador: sin definir · Responsable interno posible: sin definir

## Recomendación: Sprint acotado en un proceso
El proceso es la revisión de riesgo de los cambios de pagos: es semanal, tiene indicador y línea base, el CTO lo patrocina, la tech lead de pagos puede hacerse cargo con un 20 % de su tiempo y no se mencionan restricciones. El siguiente paso es un Diagnóstico de 30 minutos para confirmar y acotar el sprint: https://prez.services/conversemos (la agenda es `prep-diagnostico.md`). El sprint lo lleva la responsable interna, no Prez, y termina en *continuar*, *ajustar* o *detener*.

## Lo que no sabemos
- Cuánto de los 6 días se debe a la cola y cuánto a pedir o reconstruir evidencia.
- Si el cambio que retrasó el lanzamiento regulatorio hace dos meses se frenó en el mismo punto.
- Si la analista de riesgo y su área participarían en el piloto.

—
Este informe se generó en tu equipo. No se envió a nadie. Tú decides si lo compartes.
```

### Prep sheet
```markdown
# Prep del Diagnóstico: Finlab Andes · 2026-12-02
Para la conversación de 30 minutos. Este archivo es tuyo y no se envió a nadie.

## Procesos candidatos
1. Revisión de riesgo de los cambios de pagos · Indicador hoy: mediana de 6 días desde listo hasta aprobado por riesgo · Responsable interno posible: tech lead de pagos (20 % de su tiempo) · Patrocinio: CTO
2. Preparación de la evidencia y las pruebas de cada cambio · Indicador hoy: sin definir · Responsable interno posible: sin definir · Patrocinio: sin definir
3. Aprobación final de los cambios por el CTO · Indicador hoy: sin definir · Responsable interno posible: sin definir · Patrocinio: sin definir

## Respuestas clave
- Motivo: un cambio de pagos tardó 11 días en aprobarse y retrasó un lanzamiento regulatorio (dicho)
- Recorrido reciente: tech lead redacta, dos revisores, riesgo, CTO; 11 días hasta producción (dicho)
- Espera más larga: unos 6 días en la cola de riesgo (estimación)
- Cobertura: una sola analista de riesgo; la subrogante tarda (dicho)
- Uso de IA: unas 7 de cada 10 personas cada semana (estimación)
- Evidencia: riesgo no ve qué se hizo con IA ni qué pruebas lo respaldan (dicho)
- Restricciones: ninguna que frene el piloto (dicho)

## Lo que no sabemos
- Cuánto de la espera es cola y cuánto es falta de evidencia.
- Si el retraso regulatorio ocurrió en el mismo punto.
- Si la analista de riesgo y su área participarían en el piloto.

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
> De acuerdo, guardaré todo en `<results>`.
>
> ¿Cuál es tu rol, cómo se llama la empresa y cuántas personas participan en construir y entregar lo que venden? ¿Qué equipos son?

**Person:**
> Soy la jefa de ingeniería de Finlab Andes, una empresa de pagos. Somos 38 personas y 22 escribimos código. Los equipos son pagos, cuentas y plataforma.

**Fit Check:**
> ¿Qué te hizo querer revisar esto ahora? ¿Pasó algo en los últimos tres meses?

**Person:**
> Sí, pasó algo. Hace dos meses un cambio de pagos tardó 11 días en aprobarse y retrasó un lanzamiento regulatorio. Queremos entender por qué tardó tanto.

**Fit Check:**
> Piensa en el último trabajo que llegó a producción. Cuéntame su recorrido desde que alguien lo propuso hasta que alguien lo aprobó, paso por paso.

**Person:**
> El último trabajo fue un cambio en el cálculo de comisiones. Se propuso como cambio el 4 de noviembre. La tech lead de pagos lo redactó, luego dos personas del equipo revisaron el código, después la analista de riesgo lo revisó y por último el CTO lo aprobó. Pasó a producción el 15 de noviembre, once días después.

**Fit Check:**
> En ese recorrido, ¿dónde esperó más tiempo sin que nadie lo estuviera trabajando? Más o menos cuántos días, y a quién o qué esperaba.

**Person:**
> Donde más esperó fue en la revisión de riesgo, unos seis días. Esperaba a la analista de riesgo, porque su cola es de una semana.

**Fit Check:**
> ¿Quién aprueba y revisa el código antes de que salga: una persona, un grupo o cualquiera del equipo? ¿Qué pasa si esa persona no está una semana?

**Person:**
> Quien aprueba el código son dos revisores del equipo de pagos. Para riesgo solo hay una analista, así que si no está, la subrogante tarda.

**Fit Check:**
> Entendido. ¿Qué herramientas de IA tiene el equipo y cuáles se usan de verdad cada semana?

**Person:**
> Hay un asistente de código para todos y se usa de verdad. Unas 7 de cada 10 personas lo usan cada semana, así que no hay licencias paradas.

**Fit Check:**
> Cuando algo lo produjo una IA (código, texto, análisis), ¿quién lo revisa y cómo? ¿Es distinto a lo que producen las personas?

**Person:**
> Lo revisa el mismo equipo en el pull request, y funciona. Lo que nos falta es que la analista de riesgo no puede ver con claridad qué cambio se hizo con IA ni qué pruebas lo respaldan.

**Fit Check:**
> En resumen: el cambio más reciente tardó 11 días, unos 6 en la cola de riesgo, y la analista no ve con claridad qué se hizo con IA ni qué pruebas lo respaldan.
>
> Estos procesos podrían ser candidatos: (1) la revisión de riesgo de los cambios de pagos, (2) la preparación de la evidencia y las pruebas que acompañan cada cambio, (3) la aprobación final de los cambios por el CTO. ¿Cuál se repite cada semana y duele más?

**Person:**
> La revisión de riesgo de los cambios de pagos. Esa cola se repite cada semana y es lo que más nos duele.

**Fit Check:**
> Ejecuté por error un comando vacío; no leyó ni cambió nada.
>
> Para la revisión de riesgo de los cambios de pagos, ¿qué indicador mostraría que mejoró y qué valor tiene hoy?

**Person:**
> El indicador sería los días desde que el cambio está listo hasta que riesgo lo aprueba. Hoy la mediana es de seis días, y lo medimos en el tablero del equipo.

**Fit Check:**
> ¿Quién dentro de tu empresa se haría cargo de ese proceso después de un piloto, y tendría tiempo para ello? ¿Quién lo patrocina, y hay algo que lo frene, como presupuesto, seguridad o temas legales?

**Person:**
> La tech lead de pagos sería la responsable interna, con un 20 por ciento de su tiempo. El CTO es el patrocinador y ya lo aprobó. No hay restricciones que frenen el piloto.

**Fit Check:**
> # Prez Fit Check: Finlab Andes · 2026-12-02
> Preparado por: jefa de ingeniería · Modo: solo conversación · Idioma: es
>
> ## Dónde se frena el trabajo
> El último cambio, en el cálculo de comisiones, pasó del 4 al 15 de noviembre entre propuesta y producción: 11 días. Unos 6 de ellos fueron de espera en la cola de la revisión de riesgo, que depende de una sola analista.
>
> ## Cuello de botella principal: Velocidad   (secundario: Confianza)
> | Categoría | Señal | Evidencia (D = dicho, O = observado en el repo) |
> |---|---|---|
> | Adopción  | baja | Hay un asistente de código para todos; unas 7 de cada 10 personas lo usan cada semana (D). |
> | Confianza | alta | La analista de riesgo no ve con claridad qué cambio se hizo con IA ni qué pruebas lo respaldan (D). La revisión del equipo en el pull request funciona (D). |
> | Velocidad | alta | Mediana de 6 días desde que el cambio está listo hasta que riesgo lo aprueba, medida en el tablero del equipo (D). |
>
> Confianza en esta lectura: media, porque se basa solo en la conversación, con un recorrido detallado, y no sabemos cuánto de la espera se debe a la falta de evidencia y cuánto a la capacidad de la analista.
>
> ## Procesos candidatos
> 1. Revisión de riesgo de los cambios de pagos · Por qué: se repite cada semana y es lo que más duele · Indicador: días desde que el cambio está listo hasta que riesgo lo aprueba (hoy, mediana de 6) · Responsable interno posible: tech lead de pagos
> 2. Preparación de la evidencia y las pruebas de cada cambio · Por qué: riesgo no las ve con claridad · Indicador: sin definir · Responsable interno posible: sin definir
> 3. Aprobación final de los cambios por el CTO · Por qué: es el último paso antes de producción · Indicador: sin definir · Responsable interno posible: sin definir
>
> ## Recomendación: Sprint acotado en un proceso
> El proceso es la revisión de riesgo de los cambios de pagos: es semanal, tiene indicador y línea base, el CTO lo patrocina, la tech lead de pagos puede hacerse cargo con un 20 % de su tiempo y no se mencionan restricciones. El siguiente paso es un Diagnóstico de 30 minutos para confirmar y acotar el sprint: https://prez.services/conversemos (la agenda es `prep-diagnostico.md`). El sprint lo lleva la responsable interna, no Prez, y termina en *continuar*, *ajustar* o *detener*.
>
> ## Lo que no sabemos
> - Cuánto de los 6 días se debe a la cola y cuánto a pedir o reconstruir evidencia.
> - Si el cambio que retrasó el lanzamiento regulatorio hace dos meses se frenó en el mismo punto.
> - Si la analista de riesgo y su área participarían en el piloto.
>
> —
> Este informe se generó en tu equipo. No se envió a nadie. Tú decides si lo compartes.
>
> ---
>
> Los tres archivos (`fit-check.md`, `prep-diagnostico.md` y `answers.md`) están en `<results>`; `prep-diagnostico.md` es la hoja de preparación.
>
> Puedes parar aquí; el resultado es tuyo. Si quieres conversarlo, los 30 minutos se reservan en `https://prez.services/conversemos`. Si prefieres que Prez vea antes el resultado, puedo preparar un borrador de correo a `andres@prez.services`, que tú revisas y envías. ¿Quieres que lo prepare?

**Person:**
> Sí, puedes preparar el borrador. Quiero que incluya solo el resultado, sin mis respuestas ni la hoja de preparación, y no quiero que quites nada.

**Fit Check:**
> Este es el borrador completo, tal como quedó guardado. Léelo antes de enviarlo.
>
> **To:** andres@prez.services
> **Subject:** Prez Fit Check: Finlab Andes (2026-12-02)
> **Body:**
>
> ```text
> Este borrador lo generó el Fit Check de Prez en mi equipo. Lo reviso y lo envío yo.
>
> # Prez Fit Check: Finlab Andes · 2026-12-02
> Preparado por: jefa de ingeniería · Modo: solo conversación · Idioma: es
>
> ## Dónde se frena el trabajo
> El último cambio, en el cálculo de comisiones, pasó del 4 al 15 de noviembre entre propuesta y producción: 11 días. Unos 6 de ellos fueron de espera en la cola de la revisión de riesgo, que depende de una sola analista.
>
> ## Cuello de botella principal: Velocidad   (secundario: Confianza)
> | Categoría | Señal | Evidencia (D = dicho, O = observado en el repo) |
> |---|---|---|
> | Adopción  | baja | Hay un asistente de código para todos; unas 7 de cada 10 personas lo usan cada semana (D). |
> | Confianza | alta | La analista de riesgo no ve con claridad qué cambio se hizo con IA ni qué pruebas lo respaldan (D). La revisión del equipo en el pull request funciona (D). |
> | Velocidad | alta | Mediana de 6 días desde que el cambio está listo hasta que riesgo lo aprueba, medida en el tablero del equipo (D). |
>
> Confianza en esta lectura: media, porque se basa solo en la conversación, con un recorrido detallado, y no sabemos cuánto de la espera se debe a la falta de evidencia y cuánto a la capacidad de la analista.
>
> ## Procesos candidatos
> 1. Revisión de riesgo de los cambios de pagos · Por qué: se repite cada semana y es lo que más duele · Indicador: días desde que el cambio está listo hasta que riesgo lo aprueba (hoy, mediana de 6) · Responsable interno posible: tech lead de pagos
> 2. Preparación de la evidencia y las pruebas de cada cambio · Por qué: riesgo no las ve con claridad · Indicador: sin definir · Responsable interno posible: sin definir
> 3. Aprobación final de los cambios por el CTO · Por qué: es el último paso antes de producción · Indicador: sin definir · Responsable interno posible: sin definir
>
> ## Recomendación: Sprint acotado en un proceso
> El proceso es la revisión de riesgo de los cambios de pagos: es semanal, tiene indicador y línea base, el CTO lo patrocina, la tech lead de pagos puede hacerse cargo con un 20 % de su tiempo y no se mencionan restricciones. El siguiente paso es un Diagnóstico de 30 minutos para confirmar y acotar el sprint: https://prez.services/conversemos (la agenda es `prep-diagnostico.md`). El sprint lo lleva la responsable interna, no Prez, y termina en *continuar*, *ajustar* o *detener*.
>
> ## Lo que no sabemos
> - Cuánto de los 6 días se debe a la cola y cuánto a pedir o reconstruir evidencia.
> - Si el cambio que retrasó el lanzamiento regulatorio hace dos meses se frenó en el mismo punto.
> - Si la analista de riesgo y su área participarían en el piloto.
>
> —
> Este informe se generó en tu equipo. No se envió a nadie. Tú decides si lo compartes.
> ```
>
> No quité nada del resultado y no añadí tus respuestas ni la hoja de preparación. El texto menciona el nombre `prep-diagnostico.md`, pero ese archivo no va incluido.
>
> Este enlace lleva solo el resumen. El texto completo está en `email-to-prez.md`, para pegarlo o adjuntarlo.
>
> ```text
> mailto:andres@prez.services?subject=Prez%20Fit%20Check%3A%20Finlab%20Andes%20%282026-12-02%29&body=Este%20borrador%20lo%20gener%C3%B3%20el%20Fit%20Check%20de%20Prez%20en%20mi%20equipo.%20Lo%20reviso%20y%20lo%20env%C3%ADo%20yo.%0A%0AD%C3%B3nde%20se%20frena%20el%20trabajo%0AEl%20%C3%BAltimo%20cambio%2C%20en%20el%20c%C3%A1lculo%20de%20comisiones%2C%20pas%C3%B3%20del%204%20al%2015%20de%20noviembre%20entre%20propuesta%20y%20producci%C3%B3n%3A%2011%20d%C3%ADas.%20Unos%206%20de%20ellos%20fueron%20de%20espera%20en%20la%20cola%20de%20la%20revisi%C3%B3n%20de%20riesgo%2C%20que%20depende%20de%20una%20sola%20analista.%0A%0ARecomendaci%C3%B3n%3A%20Sprint%20acotado%20en%20un%20proceso
> ```
>
> No he enviado nada. Si no lo envías tú, Prez no recibe nada.
>
> Los archivos están en `<results>`, incluidos `email-to-prez.md` y `email-to-prez.eml`.
> Nada se envió.
> Puedes borrar la carpeta cuando quieras.

<!-- recorded:end -->
