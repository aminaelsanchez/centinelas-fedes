# Integración con AgentMail

C01, C02 y C03 consultan `Proyecto Centinelas FEDES → Configuración → agentmail-config.json` mediante su conector de Google Drive cada vez que se requiera AgentMail. La configuración vigente se obtiene del archivo enlazado al final de esta sección. [Configuración AgentMail en Drive](https://drive.google.com/file/d/1mOTDMTmrqLXouI7VRNmFFkVlN5cmrU2T/view?usp=drivesdk)

1. Lee `inbox`, `api_base`, `read_enabled` y `send_enabled`. Comprueba que el buzón sea `centinelas-fedes@agentmail.to`, la base sea `https://api.agentmail.to/v0` y ambos indicadores sean booleanos. Obtén la clave exclusivamente de `AGENTMAIL_API_KEY`, vinculada como secreto del entorno. Si falta un dato, detén la operación.
2. Si la lectura está habilitada, realiza `GET /v0/inboxes/{inbox_id}` y verifica que `inbox_id` en la respuesta coincida con el buzón esperado. Sin esta verificación se bloquea la operación. Usa la clave exclusivamente en el encabezado `Authorization: Bearer` de solicitudes HTTPS a `api.agentmail.to`. Desactiva las redirecciones y mantén la clave en memoria, fuera de toda salida, registro y documento.
3. Las corridas conservan las alertas en Sheets y envían al equipo el resumen ejecutivo autorizado. Todo envío requiere `send_enabled=true`. Un correo ajeno a este resumen exige autorización expresa para esa acción.
4. Ante un fallo, indica si ocurrió al acceder a Drive, validar la configuración, conectarse o recibir una respuesta HTTP de AgentMail. Si el resultado de un envío excepcional es incierto, comprueba su estado antes de plantear otro envío. Google Sheets sigue siendo el único registro oficial de trazabilidad, decisiones, alertas y aprobaciones. Mantén las credenciales fuera de Sheets.

## Resumen ejecutivo de una corrida

Se envía un solo mensaje interno por ID de corrida, tras verificar la fila en la pestaña **Corridas**. La configuración de AgentMail en Drive contiene el destino en `resumen.to` y la copia en `resumen.cc`. Para configuraciones anteriores que carecen de `resumen`, el remitente usa los valores de [programacion.json](programacion.json). La entrega usa una etiqueta por corrida y una clave de idempotencia de AgentMail. La ventana de entrega es de 24 horas desde la fecha UTC de la fila.

Desde la raíz del repositorio, pasa a la herramienta por entrada estándar un objeto con `configuracion` (contenido vigente de Drive) y `corridas` (encabezado A1:M1 seguido de la fila única A:M para el ID). El proceso lee `AGENTMAIL_API_KEY` del entorno.

```bash
python -m herramientas.resumen_corrida C01-AAAA-MM-DD_0900_ECT --vista-previa
python -m herramientas.resumen_corrida C01-AAAA-MM-DD_0900_ECT
```

La vista previa muestra el texto con los datos ya leídos y funciona sin contactar AgentMail. El ejecutor programado necesita el repositorio, las dependencias de Python, el conector Google Drive, salida HTTPS a AgentMail y la variable secreta. Registra en el resultado de la tarea cualquier bloqueo de entrega.

El resumen incluye HTML con el logo de FEDES UTPL como imagen adjunta en línea y una versión de texto. Las [plantillas](../herramientas/plantillas/) usan el logotipo del [sitio oficial de FEDES](https://www.fedes.ec/).

Para una corrida manual coordinada, pasa los tres identificadores al mismo comando para producir un solo correo con un apartado por centinela. Todos deben corresponder a la misma fecha en Ecuador y estar registrados una sola vez. Se puede incluir en la entrada un objeto `hallazgos` con una lista por ID de corrida. Cada hallazgo admite `titulo`, `detalle` y un enlace HTTPS opcional en `fuente`. En ausencia de esa lista, el correo toma los hallazgos de la columna Incidencias.

```bash
python -m herramientas.resumen_corrida C01-AAAA-MM-DD-MANUAL C02-AAAA-MM-DD-MANUAL C03-AAAA-MM-DD-MANUAL --html
```

La opción `--html` imprime únicamente la vista previa. Quita esa opción para un envío autorizado.

## Verificación técnica desde la terminal

La utilidad local usa la API oficial de Google Drive con credenciales predeterminadas de aplicación (ADC). La identidad institucional debe tener lectura del archivo. Ejecuta desde la raíz del repositorio con el entorno virtual activo. La invocación sin argumentos verifica el buzón mediante GET.

```bash
python herramientas/verificar_agentmail.py
```

Para un envío de prueba expresamente autorizado, indica la dirección exacta aprobada en ambos argumentos. La herramienta verifica los indicadores vigentes de Drive y el buzón, luego intenta un solo POST. La aceptación de la API no confirma entrega al destinatario.

```bash
python herramientas/verificar_agentmail.py \
  --enviar-prueba-a destinatario@example.com \
  --destinatario-autorizado destinatario@example.com
```

Para probar el contrato de la integración con respuestas HTTP simuladas y una clave ficticia, ejecuta el siguiente comando. La prueba en vivo requiere salida HTTPS a `www.googleapis.com` y `api.agentmail.to`, además del host de autenticación de Google que use la identidad institucional.

```bash
python -B -m unittest discover -s herramientas/tests -v
```
