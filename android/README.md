# OMR Matemáticas para Android · 1.2.0

Captura para el II Concurso Regional de Matemática 2026, Ayacucho. Paquete independiente `pe.matematicas.omr`.

## Uso

1. En Organizar captura, elige Grado: 1°, 2°, 3°, 4° o 5°.
2. Elige Tipo de institución: Público o Privado.
3. Pulsa Escanear y fotografía una ficha A5 completa por captura (13 preguntas, cinco alternativas). Si se imprimió 2 en 1 sobre A4, separa las fichas antes de fotografiar.
4. Cambiar el grado o el tipo conserva los lotes anteriores. En Lotes guardados aparecen todas las combinaciones que contienen fotos.
5. Revisa las fotos, reemplaza o elimina solo las necesarias. La selección de grado y tipo se conserva al cerrar y volver a abrir.
6. Exporta un lote o todos, como ZIP o carpetas, a `Descargas/MatematicasOMR`. Cada grupo conserva su ruta `1°/Publico` a `5°/Privado`, y el manifiesto indica el formato 13 × 5. El ZIP puede compartirse mediante el selector de Android.
7. En la web de Matemáticas, configura las 13 claves del grupo y carga el ZIP o la carpeta. La web usa el grado y tipo de la ruta para calificar cada lote. Descarga los resultados Excel/PDF.

La app captura y organiza; la calificación se realiza en PC. La captura automática mantiene las técnicas de V2: permite cuatro guías, o tres con suficiente papel, luz y nitidez, además del disparo manual.

## Instalación

Instala `Matematicas-OMR-1.2.0.apk` desde `releases` o desde `/download_android_apk` en la web de Matemáticas. Compatible con Android 8 o posterior. Convive con Fisma y utiliza su propio almacenamiento.

## Compilación y firma

JDK 17, Android SDK 35 y Gradle 8.13. Configura `local.properties` con la ruta de tu SDK. Ejecuta `gradlew.bat :app:testDebugUnitTest :app:assembleDebug`; la primera ejecución descarga las dependencias. Para release usa `:app:assembleRelease` con tu configuración de firma. La firma privada oficial no se incluye: el APK público ya firmado se descarga desde GitHub Releases.
La firma privada de Matemáticas se conserva en `../.signing` y está excluida de la entrega y del repositorio. Debe respaldarse de forma privada para futuras actualizaciones.

Pruebas: detección de guías, perfiles, diez combinaciones separadas, conservación de fotos al recorrer los grupos y reabrir el almacenamiento, y borrado de un solo grupo sin afectar los otros nueve. No se ejecuta un emulador; la captura real debe probarse en el celular.
