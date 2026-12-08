# Centinelas FEDES

Centinelas FEDES monitorea convocatorias de financiación para FEDES y registra las fuentes, la criba técnica y las decisiones humanas en Google Sheets.

## Empezar en Codex

En el espacio FEDES, abre **Codex → Chat nuevo → Trabajar en → Cloud** y selecciona el entorno compartido de Centinelas FEDES. El entorno debe tener este repositorio como proyecto de trabajo para que Codex cargue las instrucciones de [AGENTS.md](AGENTS.md) al iniciar. Puedes empezar con «¿Qué encontraron los centinelas en la última corrida?».

## Primera sesión de trabajo

1. Abre la hoja maestra y entra en Cohorte humana. Si hay casos, empieza por ese grupo. Si la vista está vacía, revisa la última fila de cada centinela en Corridas y su evidencia en Criba Council.

2. Para un caso de la cohorte, abre Council, confirma el expediente y la versión en E y lee el dictamen en J y las bases en F. La persona revisora registra su decisión en K:P, con acta y versión exacta. El permiso Q se calcula a partir de esa evidencia.

3. Con el permiso de preparación vigente, revisa el documento y matriz enlazados en Propuestas. La persona que aprueba la versión final registra H:L y consulta M. Cualquier envío al financiador requiere la autorización de FEDES para la acción y el canal.

[Abrir la hoja maestra de trazabilidad y aprobaciones](https://docs.google.com/spreadsheets/d/1Eb1WLDU5yVtQc_9HqaDGpaGDg4OUVBzzrxuNKgUjvss/edit)

[Cohorte humana](https://docs.google.com/spreadsheets/d/1Eb1WLDU5yVtQc_9HqaDGpaGDg4OUVBzzrxuNKgUjvss/edit#gid=1876540214)

[Council y decisiones](https://docs.google.com/spreadsheets/d/1Eb1WLDU5yVtQc_9HqaDGpaGDg4OUVBzzrxuNKgUjvss/edit#gid=140222035)

[Propuestas y aprobación final](https://docs.google.com/spreadsheets/d/1Eb1WLDU5yVtQc_9HqaDGpaGDg4OUVBzzrxuNKgUjvss/edit#gid=1101853048)

## Qué cubren los centinelas

C01 Cooperación internacional · convocatorias de cooperación, subvenciones y contrataciones institucionales; distingue postulación directa de participación como socio o prestador.

C02 Filantropía institucional · fundaciones, filantropía comunitaria y programas de apoyo; verifica la ruta de entrada y el perfil institucional.

C03 Investigación e innovación · financiación de investigación e innovación aplicada; verifica madurez, consorcio, papel institucional y tramos de elegibilidad.

C04 Coincidencias POST · compara propuestas anteriores de FEDES con convocatorias abiertas y documenta qué se puede adaptar y qué falta acreditar. [Instrucciones de C04](automaciones/C04.md)

## Dónde consultar evidencia

[Vigilancia · fuentes fijas y régimen de revisión](https://docs.google.com/spreadsheets/d/1Eb1WLDU5yVtQc_9HqaDGpaGDg4OUVBzzrxuNKgUjvss/edit#gid=2081671847)

[Corridas · historial de ejecución](https://docs.google.com/spreadsheets/d/1Eb1WLDU5yVtQc_9HqaDGpaGDg4OUVBzzrxuNKgUjvss/edit#gid=1171561468)

[Coincidencias POST · propuestas anteriores y convocatorias relacionadas](https://docs.google.com/spreadsheets/d/1Eb1WLDU5yVtQc_9HqaDGpaGDg4OUVBzzrxuNKgUjvss/edit#gid=1635739044)

[Oportunidades · columna W con justificación FEDES](https://docs.google.com/spreadsheets/d/1Eb1WLDU5yVtQc_9HqaDGpaGDg4OUVBzzrxuNKgUjvss/edit#gid=1493742986)

[Criba Council · dictámenes y fuentes](https://docs.google.com/spreadsheets/d/1Eb1WLDU5yVtQc_9HqaDGpaGDg4OUVBzzrxuNKgUjvss/edit#gid=1876540213)

[Deliberaciones · actuaciones técnicas y humanas](https://docs.google.com/spreadsheets/d/1Eb1WLDU5yVtQc_9HqaDGpaGDg4OUVBzzrxuNKgUjvss/edit#gid=911688598)

## Antes de operar con el equipo

Designen responsable del servicio, revisor por expediente, validador de propuestas y custodio de documentos. Confirmen con sus cuentas el acceso a la hoja, la carpeta de propuestas y las fuentes institucionales. Tres tareas existentes se verificaron activas. El equipo puede empezar la revisión en la hoja oficial y coordinar con su titular cualquier transferencia futura de la ejecución.

[Manual operativo y transferencia](https://docs.google.com/document/d/1J1DFqrC3h0Y_yzM48KvVXv_BS0A8Gc5x9KBFT-PR-tE/edit?usp=drivesdk)

[Plantillas de trabajo](https://docs.google.com/document/d/1w4k8o7XPbaDH3BXkJXlXYsjTZdzwUBzDa1IkiVBAK1o/edit?usp=drivesdk)

[Carpeta de propuestas versionadas](https://drive.google.com/drive/folders/1gXGlVLqKPC14qIx1Gd92hRTljTo2aRpg)

[Demostración IKI · ejercicio interno v0.1](https://drive.google.com/drive/folders/1vSLlvP_pvOZe_Krhk7zHous9tRiRI9m-)

## Programación y avisos

Las tareas de ChatGPT se ejecutan **de lunes a viernes a las 09:00 de Ecuador continental** (`America/Guayaquil`), con horario exacto. [Configuración versionada](automaciones/programacion.json)

Las corridas de C01, C02 y C03 generan un resumen ejecutivo HTML para el equipo por AgentMail, incluso cuando no hay oportunidades nuevas. El correo incluye el logotipo de FEDES UTPL y un apartado por centinela incluido. Las corridas manuales coordinadas pueden enviarse juntas en un solo correo. Entre los datos del resumen están los hallazgos, las alertas y las fuentes que sustentan la próxima acción. La tarea coteja la fila única en **Corridas** y el remitente deduplica por ID. C04 publica sus hallazgos en el resultado de su tarea de ChatGPT y en la hoja maestra. [Plantilla y uso](automaciones/AGENTMAIL.md)

Usa las tareas existentes para aplicar cambios de horario o de instrucciones. Si transfieres la ejecución, coordina el relevo antes de habilitar otro programador. [Operación de los centinelas](automaciones/README.md)

## Desarrollo y pruebas

Requisitos de las utilidades locales:

- Python 3.10 o posterior.
- Conector Google Drive para leer la configuración y el registro desde una tarea. El auditor y la verificación directa desde terminal usan credenciales predeterminadas de aplicación de Google.
- `AGENTMAIL_API_KEY` como variable de entorno secreta del ejecutor, y lectura y envío habilitados en el archivo de configuración de Drive.

Desde la raíz del repositorio:

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -r herramientas/requirements.txt
python -B -m unittest discover -s herramientas/tests -v
```

La suite simula AgentMail. Para la comprobación del buzón, la vista previa y el envío de una corrida registrada, consulta [AgentMail](automaciones/AGENTMAIL.md). El [auditor](herramientas/README.md) revisa claves duplicadas y la consistencia del registro con acceso de solo lectura.

## Archivos del repositorio

- [`automaciones/`](automaciones/) contiene las instrucciones, los calendarios VEVENT y los IDs de las tareas activas.
- [`herramientas/`](herramientas/) contiene el auditor, el remitente, el verificador y las pruebas.
- [`referencias/`](referencias/) contiene el índice de Drive y una copia de consulta del catálogo. La pestaña **Vigilancia** contiene la versión operativa.
- [Manual operativo](MANUAL-OPERATIVO.md) describe las fases de criba, revisión y preparación.

[Carpeta del proyecto en Drive](https://drive.google.com/drive/folders/1A3k3yw4wH-U7orH26OnUrMNHHuDL33jC)
