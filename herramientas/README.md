# Auditor de la hoja maestra

Herramienta opcional para soporte técnico. Lee cuatro pestañas de Google Sheets con el alcance `spreadsheets.readonly` y muestra en consola las últimas corridas, claves duplicadas, justificaciones W ausentes de esas corridas y coherencia de los permisos de preparación. No crea archivos de seguimiento, no modifica Drive y no ejecuta la investigación. La coherencia de campos no autoriza preparar una propuesta. Aún se deben verificar el acta y las bases.

Con Python 3.10 o superior, la API de Google Sheets habilitada y credenciales de aplicación predeterminadas de Google con acceso de lectura a la hoja, ejecuta desde la carpeta del proyecto:

```bash
python3 -m pip install -r herramientas/requirements.txt
python3 herramientas/auditar.py
```

Usa `--hoja ID` para una hoja de prueba con las mismas pestañas y `--filas N` para ajustar el límite de lectura. Si se amplía la cuadrícula por encima de 1.000 filas, revisa el rango antes de adaptar el límite del script. Mantén fuera del proyecto las credenciales y los tokens de Google. Para evitar exposición, el informe no incluye nombres de revisores o enlaces a actas.

Código de salida 0 cuando no hay claves duplicadas ni justificaciones faltantes, 1 cuando aparece alguna de esas incidencias y 2 cuando falla la lectura. Los expedientes excluidos o pendientes son parte normal del flujo.

[Referencia del método batchGet de Google Sheets](https://developers.google.com/workspace/sheets/api/reference/rest/v4/spreadsheets.values/batchGet)

## Verificador de AgentMail

Las mismas dependencias habilitan `python herramientas/verificar_agentmail.py`. Consulta la [integración con AgentMail](../automaciones/AGENTMAIL.md) para los permisos, el alcance de la comprobación y las pruebas locales.
