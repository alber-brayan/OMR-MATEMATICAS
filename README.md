# OMR Matemáticas

Calificación de fichas ópticas A5 de **13 preguntas y cinco alternativas A–E**, para grados **1° a 5°** e instituciones **públicas o privadas**. La app Android captura y organiza las fotos; la web de PC aplica las claves y exporta PDF y Excel.

- [Descargas: APK, fichas y manual](https://github.com/alber-brayan/OMR-MATEMATICAS/releases/tag/v1.2.1)
- [APK Android 1.2.0](https://github.com/alber-brayan/OMR-MATEMATICAS/releases/download/v1.2.0/Matematicas-OMR-1.2.0.apk)
- [Manual web en línea](https://alber-brayan.github.io/OMR-MATEMATICAS/)
- [Ficha A5](https://github.com/alber-brayan/OMR-MATEMATICAS/releases/download/v1.2.0/Ficha_Matematica_A5_13Preguntas_Ayacucho_2026.pdf) · [Dos fichas en A4 horizontal](https://github.com/alber-brayan/OMR-MATEMATICAS/releases/download/v1.2.0/Ficha_Matematica_A4_2en1_13Preguntas_Ayacucho_2026.pdf)

## Iniciar la web en Windows

Probado con Python 3.14 en Windows.

1. Descarga o clona este repositorio.
2. Ejecuta **PrepararWindows.bat**. Crea `.venv`, instala `requirements.txt` y copia la configuración de ejemplo si no existe una propia.
3. Ejecuta **IniciarMatematicas.bat**.
4. Abre **http://127.0.0.1:5027/**. Desde otro equipo utiliza la IP que el servidor muestra como «Red local» y el puerto 5027.
5. En **Claves**, completa Q1–Q13 para cada grado/tipo que vas a calificar. Puedes ingresarlas manualmente o descargar, completar e importar el Excel desde esa misma pantalla.

Las claves y los resultados reales no están incluidos. Se crean y guardan en cada instalación. La configuración de ejemplo asigna +5 por buena y 0 por mala o en blanco; puedes cambiar el baremo en Plantilla.

## Actualizar una instalación

Desde la carpeta clonada, ejecuta `git pull` y reinicia IniciarMatematicas.bat. Recarga la web con Ctrl+F5. La corrección web 1.2.1 carga fotos, carpetas y ZIP por partes para evitar el error «The data value transmitted exceeds the capacity limit». No recomprime las fotos; conserva el orden y entrega un solo lote de resultados. Muestra el progreso de carga y reintenta fragmentos si se interrumpe la conexión. El APK Android 1.2.0 sigue siendo compatible y no necesita reinstalarse para esta corrección.

## Ficha e impresión

A5 vertical, **148 × 210 mm**, con 7 preguntas a la izquierda y 6 a la derecha. La descarga A4 coloca dos fichas a tamaño real sobre una hoja horizontal de 297 × 210 mm. Imprime al **100 % / tamaño real**, sin ajustar a página, y separa las fichas para fotografiarlas individualmente.

Las letras A–E mantienen el gris aprobado; los números de los cinco grados aparecen en negro. Las guías principales miden 8 mm y los dos apoyos laterales 4 mm. Las burbujas de respuestas miden 5.5 mm. El título y la imagen del encabezado se pueden reemplazar en Plantilla.

Esta edición usa su propia retícula de **13 × 5**. Utiliza las fichas de Matemáticas publicadas con ella.

## Android: capturar y exportar

Instala el APK firmado de las descargas. Compatible con **Android 8 o posterior**, paquete `pe.matematicas.omr`, nombre «OMR Matemáticas». Puede coexistir con Fisma.

1. Selecciona grado y tipo de institución.
2. Captura las fotos. La captura automática admite cuatro guías, o tres con suficiente luz, papel y nitidez; también hay disparo manual.
3. Revisa los lotes. Cambiar de grado o institución conserva las fotos de los otros grupos; la selección se guarda al cerrar.
4. Exporta un lote o todos como ZIP o carpetas. Android los guarda en `Descargas/MatematicasOMR` con rutas como `3°/Publico/foto.jpg` y un manifiesto de 13 preguntas.
5. Carga el ZIP o las carpetas en la web de Matemáticas. La web usa el grado/tipo de la ruta y su clave para calificar cada grupo. Descarga el PDF, las imágenes calificadas y el Excel con una hoja por grado.

Más detalles en [android/README.md](android/README.md). Para habilitar la descarga del APK desde tu instalación web, copia el archivo oficial en `releases/Matematicas-OMR-1.2.0.apk`.

## Memoria y límites actuales

La configuración, las claves y el reporte Excel permanecen en la carpeta de esa instalación. Los enlaces rápidos del último lote dependen de la sesión del servidor; descarga los archivos al terminar.

Los nombres manuscritos no se reconocen por OCR: las fichas se enumeran Est 01, Est 02, etc. La enumeración empieza de nuevo en cada lote. Guardar otra vez el mismo nombre enumerado, grado y tipo reemplaza su fila anterior, aunque cambie la institución o procedencia. Respalda los resultados de cada lote antes de procesar otro del mismo grupo.

## Código y verificación

El lector conserva `omr_align.py` de V2; su hash está en `BASE_V2.json`. Se usan fiduciales por forma, homografía a 800 × 1130, orientación en cuatro giros, ajuste Hough, descriptores de tinta y voto de detectores. La recuperación adicional agrupa las guías de una ficha y puede usar los apoyos laterales. La compensación de sombras se aplica a la lectura; la foto de salida se conserva para revisión. La calificación de esta ficha no depende de un modelo YOLO.

- Web: **23 pruebas** de geometría, rotación, perspectiva, sombras, guías, claves, lotes y exportaciones. Las diez combinaciones de grado e institución se prueban con claves distintas.
- Cliente de carga: `node tests/test_uploads_js.cjs` prueba 1001 archivos, la recuperación de un fragmento y el error 413 en español.
- Android: **9 pruebas** de guías, perfiles y almacenamiento por grupo, incluida la conservación de las diez combinaciones al reabrir y el borrado de una sin afectar las otras nueve.
- APK release compilado y firma v2 verificada. La captura física de esta edición queda pendiente de probar en el celular del usuario.

Para las pruebas web, después de preparar el entorno:

```powershell
.venv\Scripts\python.exe -m unittest tests.test_fisma tests.test_matematicas tests.test_uploads -v
```

Las imágenes y ZIP de `samples/` son ejemplos ficticios para una instalación de prueba. Su clave de 13 respuestas está en `samples/LEEME.txt`; no hay claves de ejemplo cargadas automáticamente.

## Estructura

- `app.py`, `templates/`, `static/`: web de escritorio y descargas.
- `sheet_pdf.py`: geometría compartida entre ficha y lector.
- `omr_align.py`, `fisma_alignment.py`, `omr_processor.py`: alineación, lectura y calificación.
- `android/`: fuentes de captura, agrupación y exportación Android.
- `tests/`: pruebas Python; las pruebas Android están dentro de `android/app/src/test`.
- `docs/`, `tools/build_manual.py`: manual HTML/PDF y su fuente.
- `samples/`: datos ficticios de demostración.
- `licenses/`, `LICENSE`, `THIRD_PARTY_NOTICES.md`: autoría y licencias.

La publicación excluye fotos, claves y resultados reales, la configuración local, entornos virtuales, cachés, rutas del SDK y la firma privada. Los binarios instalables se distribuyen en GitHub Releases.

## Derechos

© 2026 Alberto Brayan. Aportes originales de OMR Matemáticas: **todos los derechos reservados**; consulta [LICENSE](LICENSE). La base MIT y los componentes de terceros conservan sus propios permisos y avisos en [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
