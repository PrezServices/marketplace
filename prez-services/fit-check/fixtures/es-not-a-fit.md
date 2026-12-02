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
run: 2026-12-02, model: sonnet, simulated person: haiku, turns: 14, tool calls: 3

### Result
```markdown
# Prez Fit Check: Taller Norte · 2026-12-02
Preparado por: socio y gerente general · Modo: solo conversación · Idioma: es

## Dónde se frena el trabajo
El último sitio para un cliente se pidió un lunes, se aprobó el miércoles y salió a producción el viernes (D). La mayor espera es la respuesta del cliente, de uno o dos días, y no depende del equipo (D).

## Cuello de botella principal: Ninguno claro
| Categoría | Señal | Evidencia (D = dicho, O = observado en el repo) |
|---|---|---|
| Adopción  | baja | Todo el equipo usa cada semana un asistente de código de pago y un chat de IA (D). |
| Confianza | baja | Lo hecho con IA se revisa en pull request como lo demás, sin problemas hasta ahora (D). |
| Velocidad | baja | Cualquiera revisa el código de otro; tú apruebas la salida a producción y, si faltas, el desarrollador senior (D). |

Confianza en esta lectura: media, porque se basa en tu relato y en un solo trabajo reciente, sin mediciones ni revisión de repositorio.

## Procesos candidatos
1. Ninguno elegido · Por qué: ni la cotización, ni la revisión de código, ni la espera del cliente te duelen de verdad, y no hay otro flujo semanal que les frene (D).

## Recomendación: No es un buen ajuste por ahora
No aparece un cuello de botella ni un proceso que mejorar. Lo que más les cuesta, según contaste, es el gasto en dos desarrolladores externos por proyecto (D); es una decisión de equipo y contratación, que Prez no aborda.

Sería un buen ajuste si un flujo semanal empezara a esperar dentro del equipo, o si lo hecho con IA se atascara en revisión o aprobación, con un indicador, un patrocinador y un responsable interno.

## Lo que no sabemos
- Si el último trabajo es representativo de los demás.
- Si el uso de IA ha cambiado los plazos de entrega; no tenemos una medición.
- Qué parte del trabajo hacen los desarrolladores externos y por qué se necesitan.

—
Este informe se generó en tu equipo. No se envió a nadie. Tú decides si lo compartes.
```

### Prep sheet
```markdown
# Prep del Diagnóstico: Taller Norte · 2026-12-02
Para la conversación de 30 minutos. Este archivo es tuyo y no se envió a nadie.

## Procesos candidatos
1. Ninguno elegido · Indicador hoy: no se definió · Responsable interno posible: no se definió · Patrocinio: no se definió

## Respuestas clave
- Equipo: un solo equipo de 9 personas, 6 escriben código (dicho)
- Motivo: un competidor dice usar IA; sin hechos particulares en tres meses (dicho)
- Recorrido: pedido el lunes, aprobado el miércoles, en producción el viernes (dicho)
- Mayor espera: respuesta del cliente, uno o dos días (estimación)
- Aprobación: gerente general; en su ausencia, desarrollador senior (dicho)
- IA: asistente de código y chat, usados por todo el equipo cada semana (dicho)
- Revisión de lo hecho con IA: pull request, sin problemas hasta ahora (dicho)
- Mayor costo: desarrolladores externos por proyecto (dicho)

## Lo que no sabemos
- Si el último trabajo es representativo de los demás.
- Si el uso de IA ha cambiado los plazos de entrega.
- Qué parte del trabajo hacen los desarrolladores externos y por qué se necesitan.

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
> Usaré esa carpeta.
>
> ¿Cuál es tu rol, cómo se llama la empresa y cuántas personas participan en construir y entregar lo que venden? ¿Qué equipos son?

**Person:**
> Soy socio y gerente general de Taller Norte. Somos 9 personas, 6 escriben código, y somos un solo equipo.

**Fit Check:**
> ¿Qué te hizo querer revisar esto ahora? ¿Pasó algo en los últimos tres meses?

**Person:**
> Me animó que un competidor dice que usa IA y no quiero quedarme atrás. Pero en los últimos tres meses no pasó nada especial.

**Fit Check:**
> Piensa en el último trabajo que llegó a producción. Cuéntame su recorrido desde que alguien lo propuso hasta que alguien lo aprobó, paso por paso.

**Person:**
> Mi último trabajo fue un sitio para un cliente. El cliente lo pidió por correo un lunes, lo cotizamos ese mismo día, aprobó el miércoles y salió a producción el viernes.

**Fit Check:**
> En ese recorrido, ¿dónde esperó más tiempo sin que nadie lo estuviera trabajando?

**Person:**
> Lo más lento es esperar al cliente. Tarda uno o dos días en responder, y eso no depende del equipo.

**Fit Check:**
> ¿Quién aprueba y revisa el código antes de que salga: una persona, un grupo o cualquiera del equipo?

**Person:**
> Cualquiera del equipo revisa el código de otro. Yo apruebo lo que sale a producción.

**Fit Check:**
> ¿Qué pasa con lo que va a salir si tú no estás una semana?

**Person:**
> Si faltas una semana, aprueba el desarrollador senior. Lo que salga a producción lo aprueba él, así que no nos detenemos.

**Fit Check:**
> ¿Qué herramientas de IA tiene el equipo y cuáles se usan de verdad cada semana?

**Person:**
> Tenemos un asistente de código de pago para todos y un chat de IA. Los dos los usa todo el equipo cada semana.

**Fit Check:**
> ¿Cuando algo lo produjo una IA (código, texto, análisis), quién lo revisa y cómo? ¿Es distinto a lo que producen las personas?

**Person:**
> Se revisa igual que lo demás, en pull request, y hasta ahora no nos ha dado problemas. Confiamos en el proceso.

**Fit Check:**
> Por lo que contaste, estos procesos podrían ser candidatos: la cotización de pedidos de clientes, la revisión de código en pull request, o la espera de respuestas y aprobaciones del cliente. ¿Cuál se repite cada semana y duele más?

**Person:**
> Ninguno de esos me duele de verdad. La revisión de código funciona bien y los clientes tardan un par de días en responder, pero eso no depende de nosotros.

**Fit Check:**
> Entendido. ¿Hay algún otro flujo de trabajo, repetido cada semana, que sí les frene o les cueste? «No» es una respuesta válida.

**Person:**
> No, en nuestro caso no hay un flujo semanal que nos frene. Lo que más nos cuesta es el dinero que gastamos en los dos desarrolladores externos por proyecto.

**Fit Check:**
> # Prez Fit Check: Taller Norte · 2026-12-02
> Preparado por: socio y gerente general · Modo: solo conversación · Idioma: es
>
> ## Dónde se frena el trabajo
> El último sitio para un cliente se pidió un lunes, se aprobó el miércoles y salió a producción el viernes (D). La mayor espera es la respuesta del cliente, de uno o dos días, y no depende del equipo (D).
>
> ## Cuello de botella principal: Ninguno claro
> | Categoría | Señal | Evidencia (D = dicho, O = observado en el repo) |
> |---|---|---|
> | Adopción  | baja | Todo el equipo usa cada semana un asistente de código de pago y un chat de IA (D). |
> | Confianza | baja | Lo hecho con IA se revisa en pull request como lo demás, sin problemas hasta ahora (D). |
> | Velocidad | baja | Cualquiera revisa el código de otro; tú apruebas la salida a producción y, si faltas, el desarrollador senior (D). |
>
> Confianza en esta lectura: media, porque se basa en tu relato y en un solo trabajo reciente, sin mediciones ni revisión de repositorio.
>
> ## Procesos candidatos
> 1. Ninguno elegido · Por qué: ni la cotización, ni la revisión de código, ni la espera del cliente te duelen de verdad, y no hay otro flujo semanal que les frene (D).
>
> ## Recomendación: No es un buen ajuste por ahora
> No aparece un cuello de botella ni un proceso que mejorar. Lo que más les cuesta, según contaste, es el gasto en dos desarrolladores externos por proyecto (D); es una decisión de equipo y contratación, que Prez no aborda.
>
> Sería un buen ajuste si un flujo semanal empezara a esperar dentro del equipo, o si lo hecho con IA se atascara en revisión o aprobación, con un indicador, un patrocinador y un responsable interno.
>
> ## Lo que no sabemos
> - Si el último trabajo es representativo de los demás.
> - Si el uso de IA ha cambiado los plazos de entrega; no tenemos una medición.
> - Qué parte del trabajo hacen los desarrolladores externos y por qué se necesitan.
>
> —
> Este informe se generó en tu equipo. No se envió a nadie. Tú decides si lo compartes.
>
> ---
>
> Los tres archivos (`fit-check.md`, `prep-diagnostico.md` y `answers.md`) están en `<results>`; `prep-diagnostico.md` es la hoja de preparación.
>
> Puedes quedarte aquí; el resultado es tuyo. Si quieres que Prez lo vea, puedo preparar un borrador de correo para `andres@prez.services`, que tú revisas y envías desde tu propio correo; yo no envío nada. ¿Quieres el borrador?

**Person:**
> No, gracias.

**Fit Check:**
> Entendido, no se comparte nada.
>
> Tus archivos están en `<results>`.
> No se ha enviado nada.
> Puedes borrar la carpeta cuando quieras.

<!-- recorded:end -->
