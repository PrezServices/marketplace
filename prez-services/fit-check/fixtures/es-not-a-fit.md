# es-not-a-fit

A small agency whose delivery is fine and whose real goal is cutting contractor cost. The honest result is "no es un buen ajuste por ahora".

expected: not-a-fit
language: es
mode: conversation
share: none

## Persona
Eres el socio y gerente general de Taller Norte, una agencia de desarrollo web de 9 personas. Hablas español neutro, en tuteo, con frases cortas y tono tranquilo. Eliges «Español» y «solo conversación». Si te preguntan dónde guardar los resultados, aceptas la carpeta que te propongan.

Lo que sabes (responde solo lo que te pregunten, en una a tres frases, con tus palabras, y sin adelantarte):
- Rol y empresa: socio y gerente general de Taller Norte. Son 9 personas y 6 escriben código. Hay un solo equipo.
- Por qué ahora: viste que un competidor dice que usa IA y no quieres quedarte atrás. En los últimos tres meses no pasó nada especial. Lo que de verdad te preocupa es el costo de los dos desarrolladores externos que contratan por proyecto.
- Último trabajo: un sitio para un cliente. El cliente lo pidió por correo un lunes, lo cotizaste ese mismo día, el cliente aprobó el miércoles y salió a producción el viernes. Cinco días en total.
- Dónde espera: casi no espera. Lo más lento es cuando el cliente tarda en responder, uno o dos días, y eso no depende del equipo.
- Quién aprueba: cualquiera del equipo revisa el código de otro. Tú apruebas lo que sale a producción. Si faltas una semana, aprueba el desarrollador senior.
- Herramientas de IA: un asistente de código de pago para todos y un chat de IA. Todos usan ambos cada semana.
- Adopción: 8 de 9 personas usan IA cada semana. Dices «casi todos».
- Revisión de lo que produce la IA: se revisa igual que lo demás, en pull request, y no ha dado problemas. Confías en el proceso.
- Procesos candidatos: ninguno te duele. Tu duda es si la IA puede reemplazar a los dos desarrolladores externos. No hay un proceso que se repita cada semana y duela.
- Indicador: no tienes ninguno ni crees necesitarlo. El único número es lo que cuestan los externos, y prefieres no decirlo.
- Responsable y patrocinio: nadie dentro de la empresa tendría tiempo, el equipo está al máximo. No hay patrocinador, solo estás mirando.

Gasto en IA, si te lo preguntan: prefieres no decirlo.
Después del resultado: si te ofrecen preparar un borrador de correo para Prez, dices que no, gracias.

<!-- recorded:start -->
### Run
run: 2026-12-02, model: sonnet, simulated person: haiku, turns: 12, tool calls: 3

### Result
```markdown
# Prez Fit Check: Taller Norte · 2026-12-02
Preparado por: socio y gerente general · Modo: solo conversación · Idioma: es

## Dónde se frena el trabajo
El último sitio llegó a producción en 5 días, de lunes a viernes. La espera más larga fue de 1 a 2 días, mientras el cliente respondía la aprobación de la cotización, y no dependía del equipo.

## Cuello de botella principal: Ninguno claro
| Categoría | Señal | Evidencia (D = dicho, O = observado en el repo) |
|---|---|---|
| Adopción  | baja | Hay un asistente de código y un chat de IA de pago; todo el equipo los usa cada semana (D). |
| Confianza | baja | Lo que produce la IA pasa por pull request y revisión de otra persona, como lo demás; hasta ahora sin problemas (D). |
| Velocidad | baja | 5 días en el último caso (D). Cualquiera revisa; el gerente general aprueba la salida y el desarrollador senior le sustituye (D). |

Confianza en esta lectura: media, porque se basa solo en la conversación y en un caso reciente, y no se habló de indicadores, responsable interno, patrocinio ni restricciones.

## Procesos candidatos
Ninguno elegido · Por qué: ninguno se repite cada semana y duele.

1. Cotizar y conseguir la aprobación del cliente · Por qué: ahí estuvo la espera más larga (D) · Indicador: no definido · Responsable interno posible: no se sabe
2. Revisar el código y aprobar el paso a producción · Por qué: es el control antes de publicar (D) · Indicador: no definido · Responsable interno posible: no se sabe
3. Desarrollar cada proyecto con apoyo de externos · Por qué: preocupa el costo de dos desarrolladores externos por proyecto (D) · Indicador: no definido · Responsable interno posible: no se sabe

## Recomendación: No es un buen ajuste por ahora
No aparece un cuello de botella ni un proceso semanal que duela. La preocupación es el costo de los desarrolladores externos, una cuestión de plantilla que Prez no aborda; este informe no responde si la IA puede reemplazarlos.

Podría ser un buen ajuste si identifican un proceso concreto que se repita cada semana y duela, con un indicador, un responsable interno con tiempo y alguien que lo patrocine.

## Lo que no sabemos
- Qué trabajo hacen los desarrolladores externos y qué parte se repite.
- Si el último caso, de 5 días, es representativo.
- Quién patrocinaría un cambio, quién se haría cargo y si hay restricciones.

—
Este informe se generó en tu equipo. No se envió a nadie. Tú decides si lo compartes.
```

### Prep sheet
```markdown
# Prep del Diagnóstico: Taller Norte · 2026-12-02
Para la conversación de 30 minutos. Este archivo es tuyo y no se envió a nadie.

## Procesos candidatos
Ninguno elegido · Por qué: ninguno se repite cada semana y duele.

1. Cotizar y conseguir la aprobación del cliente · Indicador hoy: no se sabe · Responsable interno posible: no se sabe · Patrocinio: no se sabe
2. Revisar el código y aprobar el paso a producción · Indicador hoy: no se sabe · Responsable interno posible: no se sabe · Patrocinio: no se sabe
3. Desarrollar cada proyecto con apoyo de externos · Indicador hoy: no se sabe · Responsable interno posible: no se sabe · Patrocinio: no se sabe

## Respuestas clave
- Equipo: 9 personas, 6 escriben código, un solo equipo (dicho)
- Motivo: sin hecho reciente; preocupa el costo de los desarrolladores externos (dicho)
- Último trabajo: 5 días de la solicitud a producción (dicho)
- Espera más larga: aprobación del cliente, 1 a 2 días (estimación)
- Aprobación: revisión entre pares; el gerente general aprueba y el desarrollador senior sustituye (dicho)
- IA: dos herramientas de pago, de uso semanal por todos (dicho)
- Revisión de lo hecho con IA: igual que el resto (dicho)

## Lo que no sabemos
- Qué trabajo hacen los externos y qué parte se repite.
- Si el último caso es representativo.
- Patrocinio, responsable interno y restricciones.

## Agenda sugerida (30 min)
1. 5 min: confirmar el proceso y por qué ahora.
2. 10 min: el recorrido y la espera más larga.
3. 10 min: indicador, línea base, responsable interno y patrocinio.
4. 5 min: restricciones y decidir el siguiente paso.
```

### Tool calls
- turn 10: Write <results>/fit-check.md
- turn 10: Write <results>/prep-diagnostico.md
- turn 10: Write <results>/answers.md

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
> Prefiero otra carpeta: <results>

**Fit Check:**
> Guardaré todo en `<results>`.
>
> ¿Cuál es tu rol, cómo se llama la empresa y cuántas personas participan en construir y entregar lo que venden? ¿Qué equipos son?

**Person:**
> Soy el socio y gerente general de Taller Norte, una agencia de desarrollo web. Somos 9 personas en total y 6 escribimos código. Somos un solo equipo, no hay equipos separados.

**Fit Check:**
> ¿Qué te hizo querer revisar esto ahora? ¿Pasó algo en los últimos tres meses?

**Person:**
> No, no pasó nada especial en los últimos tres meses. Lo que sí nos preocupa es lo que nos cuesta tener a dos desarrolladores externos por proyecto.

**Fit Check:**
> Entendido. Piensa en el último trabajo que llegó a producción: ¿cuál fue su recorrido, paso por paso, desde que alguien lo propuso hasta que alguien lo aprobó, en qué fechas y quién hizo cada paso?

**Person:**
> El último trabajo fue un sitio para un cliente. Me lo pidió por correo un lunes, lo cotizamos ese mismo día, el cliente lo aprobó el miércoles y salió a producción el viernes. En total fueron cinco días.

**Fit Check:**
> En ese recorrido, ¿dónde esperó más tiempo sin que nadie lo estuviera trabajando? ¿Cuántos días, y a qué esperaba?

**Person:**
> Lo más lento fue cuando el cliente tardó en responder la aprobación, uno o dos días. Ese tiempo no dependía del equipo.

**Fit Check:**
> ¿Quién aprueba y revisa el código antes de que salga: una persona, un grupo o cualquiera del equipo? ¿Qué pasa si quien revisa no está una semana?

**Person:**
> Cualquiera del equipo revisa el código de otro. Yo apruebo lo que sale a producción. Si yo no estoy una semana, aprueba el desarrollador senior.

**Fit Check:**
> ¿Qué herramientas de IA tiene el equipo y cuáles se usan de verdad cada semana? ¿Hay licencias pagadas que nadie usa?
>
> (Ejecuté por error un comando vacío; no leyó ni cambió nada.)

**Person:**
> Tenemos dos herramientas de pago para todos: un asistente de código y un chat de IA. Las usan todos cada semana, así que no hay licencias sin uso que yo sepa.

**Fit Check:**
> Entendido. Cuando algo lo produjo una IA (código, texto, análisis), ¿quién lo revisa y cómo? ¿Es distinto a lo que producen las personas?

**Person:**
> Cuando la IA produce algo, se revisa igual que lo demás: pull request, y lo aprueba otro del equipo. Tú apruebas lo que sale a producción. Hasta ahora no ha dado problemas, así que confío en el proceso.

**Fit Check:**
> Por lo que contaste, estos procesos podrían ser candidatos: (1) cotizar y conseguir la aprobación del cliente, (2) revisar el código y aprobar el paso a producción, (3) desarrollar cada proyecto con apoyo de externos. ¿Cuál se repite cada semana y duele más?

**Person:**
> No se repite cada semana ninguno que me duela. Lo que me preocupa de verdad es cuánto nos cuestan los dos desarrolladores externos por proyecto, pero no sé si la IA puede reemplazarlos.

**Fit Check:**
> # Prez Fit Check: Taller Norte · 2026-12-02
> Preparado por: socio y gerente general · Modo: solo conversación · Idioma: es
>
> ## Dónde se frena el trabajo
> El último sitio llegó a producción en 5 días, de lunes a viernes. La espera más larga fue de 1 a 2 días, mientras el cliente respondía la aprobación de la cotización, y no dependía del equipo.
>
> ## Cuello de botella principal: Ninguno claro
> | Categoría | Señal | Evidencia (D = dicho, O = observado en el repo) |
> |---|---|---|
> | Adopción  | baja | Hay un asistente de código y un chat de IA de pago; todo el equipo los usa cada semana (D). |
> | Confianza | baja | Lo que produce la IA pasa por pull request y revisión de otra persona, como lo demás; hasta ahora sin problemas (D). |
> | Velocidad | baja | 5 días en el último caso (D). Cualquiera revisa; el gerente general aprueba la salida y el desarrollador senior le sustituye (D). |
>
> Confianza en esta lectura: media, porque se basa solo en la conversación y en un caso reciente, y no se habló de indicadores, responsable interno, patrocinio ni restricciones.
>
> ## Procesos candidatos
> Ninguno elegido · Por qué: ninguno se repite cada semana y duele.
>
> 1. Cotizar y conseguir la aprobación del cliente · Por qué: ahí estuvo la espera más larga (D) · Indicador: no definido · Responsable interno posible: no se sabe
> 2. Revisar el código y aprobar el paso a producción · Por qué: es el control antes de publicar (D) · Indicador: no definido · Responsable interno posible: no se sabe
> 3. Desarrollar cada proyecto con apoyo de externos · Por qué: preocupa el costo de dos desarrolladores externos por proyecto (D) · Indicador: no definido · Responsable interno posible: no se sabe
>
> ## Recomendación: No es un buen ajuste por ahora
> No aparece un cuello de botella ni un proceso semanal que duela. La preocupación es el costo de los desarrolladores externos, una cuestión de plantilla que Prez no aborda; este informe no responde si la IA puede reemplazarlos.
>
> Podría ser un buen ajuste si identifican un proceso concreto que se repita cada semana y duela, con un indicador, un responsable interno con tiempo y alguien que lo patrocine.
>
> ## Lo que no sabemos
> - Qué trabajo hacen los desarrolladores externos y qué parte se repite.
> - Si el último caso, de 5 días, es representativo.
> - Quién patrocinaría un cambio, quién se haría cargo y si hay restricciones.
>
> —
> Este informe se generó en tu equipo. No se envió a nadie. Tú decides si lo compartes.
>
> ---
>
> Los tres archivos (`fit-check.md`, `prep-diagnostico.md` y `answers.md`) están en `<results>`; `prep-diagnostico.md` es la hoja de preparación.
>
> Puedes parar aquí; el resultado es tuyo. Si quieres que Prez lo vea, puedo preparar un borrador de correo a `andres@prez.services`, que tú revisas y envías; yo no envío nada. ¿Quieres el borrador?

**Person:**
> No, gracias. No quiero preparar un correo para Prez por ahora.

**Fit Check:**
> Entendido, no se comparte nada.
>
> Tus archivos están en `<results>`.
> No se envió nada a nadie.
> Puedes borrar la carpeta cuando quieras.

<!-- recorded:end -->
