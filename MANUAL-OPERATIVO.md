# Manual operativo y transferencia

Centinelas FEDES · Versión 1.0 · 8 de diciembre de 2026

## Responsabilidades y calendario

El operador revisa fuentes y registra criba. El revisor designado por FEDES aporta acreditación y acuerdo de preparación. El aprobador final valida la versión de propuesta. El custodio verifica permisos, acceso a actas, credenciales y continuidad del servicio. Los roles pueden recaer en las mismas personas según decida FEDES.

Las tareas de Centinelas operan de lunes a viernes a las 09:00 de Ecuador continental (America/Guayaquil), con horario exacto. Para C01, C02 y C03, el lunes añade Complementaria y búsqueda delimitada en español e inglés. En cada corrida de esos tres centinelas se revisa Núcleo. Exploratoria exige evidencia de encaje. CEDIA forma parte del Núcleo de C03.

C04 documenta antecedentes que podrían adaptarse a convocatorias abiertas. Sus hallazgos se registran en [Coincidencias POST](https://docs.google.com/spreadsheets/d/1Eb1WLDU5yVtQc_9HqaDGpaGDg4OUVBzzrxuNKgUjvss/edit#gid=1635739044), con el documento histórico, las bases vigentes y las brechas a verificar. Una coincidencia queda sujeta al flujo de criba y aprobación de FEDES. [Instrucciones de C04](automaciones/C04.md)

[Vigilancia y criterios por fuente](https://docs.google.com/spreadsheets/d/1Eb1WLDU5yVtQc_9HqaDGpaGDg4OUVBzzrxuNKgUjvss/edit#gid=2081671847)

## De la detección a la criba

Lee bases, TDR y adendas oficiales. Verifica fase, corte y huso, tipo de entidad, lugar de registro y ejecución, socios, aporte financiero, encaje, capacidad, obligaciones, datos, propiedad intelectual, rendición y uso de IA. Contrasta con DAT, INS-DOC, FEDES-EXP y POST. Una postulación histórica no demuestra admisibilidad, adjudicación, convenio o ejecución.

Conserva organismo, código, ronda y lote para comparar. Usa el mismo identificador ante una adenda y añade una versión si el cambio es material. Registra un dictamen único entre No elegible, Cerrada, Fuera de encaje, Inviable, Evidencia pendiente, Vigilar apertura y Pasa a revisión humana. Ante un impedimento obligatorio, registra el corte y lo que queda fuera de la revisión. Antes de elevar exige ventana pertinente abierta y evidencia de todos los requisitos decisivos.

[Base institucional de FEDES](https://docs.google.com/spreadsheets/d/1DYvdn-4C2bo2-QiabQRuBh_WHWw8Xw-g/edit)

[Historial de financiación de FEDES](https://docs.google.com/spreadsheets/d/10WEn4g80N3h2B07yAK2Bzoh54ikDbZsm/edit)

[Oportunidades](https://docs.google.com/spreadsheets/d/1Eb1WLDU5yVtQc_9HqaDGpaGDg4OUVBzzrxuNKgUjvss/edit#gid=1493742986)

[Criba Council](https://docs.google.com/spreadsheets/d/1Eb1WLDU5yVtQc_9HqaDGpaGDg4OUVBzzrxuNKgUjvss/edit#gid=1876540213)

## Trazabilidad y permisos

El único registro vivo es Google Sheets. Trabaja con rangos acotados y vuelve a leer antes de escribir. Usa IDs deterministas, inserta en lote atómico Corridas, Fuentes, Oportunidades, Criba Council y Cambios, y registra Alertas solo si corresponde. Verifica que cada clave expediente|versión sea única. Para una ficha nueva escribe únicamente W si está vacía después de encontrar la fila por su ID. La revisión técnica de un bloqueo se deja en Deliberaciones, sin llenar el acuerdo humano.

Council requiere expediente y criba vigentes únicos, J igual a Pasa a revisión humana, K Acreditada, L Autorizar preparación, M revisor, N fecha válida, O acta accesible y conforme, P igual a E y Q Autorizada. Una revisión material actualiza por ID E y G/I según corresponda, y obliga a confirmar la nueva versión. Los expedientes que no pasan quedan en Criba Council.

En Propuestas, la automatización escribe A:G y replica M de forma relativa. H:L registra la aprobación final de FEDES. M comprueba permiso; N:O registra fecha y comprobante de una presentación autorizada. Ninguna tarea presenta una propuesta, pulsa Enviar, firma o actúa como FEDES.

[Deliberaciones](https://docs.google.com/spreadsheets/d/1Eb1WLDU5yVtQc_9HqaDGpaGDg4OUVBzzrxuNKgUjvss/edit#gid=911688598)

[Historial de fuentes](https://docs.google.com/spreadsheets/d/1Eb1WLDU5yVtQc_9HqaDGpaGDg4OUVBzzrxuNKgUjvss/edit#gid=1406870246)

[Cambios por convocatoria](https://docs.google.com/spreadsheets/d/1Eb1WLDU5yVtQc_9HqaDGpaGDg4OUVBzzrxuNKgUjvss/edit#gid=717874144)

## Preparar y entregar para revisión

Tras releer el permiso y la convocatoria, genera documentos editables con caso + versión de ficha + versión de propuesta. Adjunta formulario, problema, objetivos, plan, indicadores, cronograma, presupuesto sustentado, matriz requisito–evidencia y anexos. Si faltan insumos esenciales, registra Preparación incompleta y sus dependencias. Aplica reglas de IA de la convocatoria, incluso cuando solo se admiten insumos y redacción humana.

[Carpeta de propuestas](https://drive.google.com/drive/folders/1gXGlVLqKPC14qIx1Gd92hRTljTo2aRpg)

[Ejemplo interno IKI, sin aprobación operativa](https://drive.google.com/drive/folders/1vSLlvP_pvOZe_Krhk7zHous9tRiRI9m-)

## Alertas y comunicaciones

Aplica los umbrales de 7 y 2 días a expedientes con Pasa a revisión humana vigente. Conserva evidencia y deduplica por evento, expediente, versión y plazo aplicable; registra retiro si se invalida. El lanzamiento AgentMail figura en Alertas. Las tareas activas registran las alertas en Sheets. Cada corrida registrada genera un resumen ejecutivo interno por AgentMail. Toda postulación exige la revisión y acción de FEDES. El remitente histórico de Brevo dependía de archivos del piloto y queda como referencia archivada.

[Alertas y registro histórico de comunicación](https://docs.google.com/spreadsheets/d/1Eb1WLDU5yVtQc_9HqaDGpaGDg4OUVBzzrxuNKgUjvss/edit#gid=772707501)

[Archivos de la etapa piloto](https://drive.google.com/drive/folders/1dyDqQK7oFdA8q6tmqixmPcEb85K0o-Tj)

## Transferir el servicio

El paquete incluye las tres instrucciones de ejecución y sus horarios verificados. Si el equipo opera desde otra cuenta, primero valida acceso a Drive y Sheets desde esa cuenta y comprueba las instrucciones con una lectura o un entorno de prueba. Coordina la sustitución con el titular actual para mantener un solo responsable de escritura por centinela y evitar corridas simultáneas para la misma fecha. La programación adjunta documenta la configuración; el equipo necesita recrear las tareas en una cuenta con acceso para ejecutar desde allí.

Verifica que la primera operación registre una fila de Corridas, sus vínculos y justificaciones W. Revisa que los descartes permanezcan fuera de Cohorte humana y que las fórmulas de autorización sigan operativas. Los accesos y responsabilidades de la cuenta de destino requieren comprobación institucional.

[Corridas](https://docs.google.com/spreadsheets/d/1Eb1WLDU5yVtQc_9HqaDGpaGDg4OUVBzzrxuNKgUjvss/edit#gid=1171561468)
