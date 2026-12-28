# TOOLCHAIN ANDROID — cómo se compilan las APKs de Ania (permanente)

El toolchain vive en el sandbox en `/home/z/my-project/tools/android/` (ya no en
/tmp, que era lo que se perdía al reciclarse). Componentes y para qué sirven:

| Componente | Ruta | Uso |
|---|---|---|
| **aapt2** 2.19 | `bt34/aapt2` | compilar recursos + `link` (genera base.apk y R.java) |
| **android.jar** API 34 | `bt34/android-14/android.jar` | plataforma para javac y d8 |
| **R8/D8** 8.3.37 estable | `dl/r8.jar` | .class → classes.dex (`com.android.tools.r8.D8`) |
| **apksig** 8.7.3 | `dl/apksig.jar` | firmar v1+v2 y verificar (`FirmaApk.java`) |
| **JDK 21** portátil | `jdk/` | javac y jar (el sistema solo trae JRE) |
| platform/bt zips | `dl/*.zip` | originales por si hay que reextraer |

⚠️ Nota: el d8 de build-tools r34 es una build `-dev` con un bug (NPE al dexar);
por eso se usa el R8 estable de Maven con la misma clase `D8`.

## Cadena de construcción (la que ejecuta construir.py de cada APK)

1. `aapt2 compile --dir res -o res.zip`
2. `aapt2 link -o base.apk -I android.jar --manifest AndroidManifest.xml --java gen --min-sdk-version 24 --target-sdk-version 34 res.zip`
3. `javac --release 11` (fuentes + R.java) con `-cp android.jar`
4. `jar cf classes.jar -C classes .` → `java -cp r8.jar com.android.tools.r8.D8 --release --min-api 24 --lib android.jar --output . classes.jar`
5. **Reempaquetado** (crítico): `resources.arsc` SIN comprimir y **alineado a 4 bytes** (obligatorio desde targetSdk 30+ o Android no instala), manifiesto/res/dex comprimidos.
6. Firma v1+v2 con apksig usando `upload/ania.keystore` (alias `ania`, clave `ania2026`) y verificación con ApkVerifier.

## Firma de la suite

- Keystore: `upload/ania.keystore` — alias `ania`, clave `ania2026`
- Cert SHA-256: `E11D:23C9:E328:6E60:DDBF:32D5:4D37:5AAE:4B18:B1E9:E173:9AFB:2D2F:1E80:4F3D:750F`
- Cert SHA-1: `C0:43:B0:F4:BB80:BA1B:4884:2EA9:9CAD:BE0E:DC20:945C`
- TODAS las APK de Ania (principal v7.x y Guardián v1.1) firman con este mismo
  certificado → Apklis acepta actualizaciones y el teléfono las instala encima.

⚠️ El keystore NO va dentro de este zip (es el secreto que no debe compartirse).
