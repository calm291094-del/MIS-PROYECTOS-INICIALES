#!/bin/bash
# ═══════════════════════════════════════════════════════════════
#  Compila ANIA TRANSCRIPTOR PRO v2.0 (voz a texto offline + Word/PDF)
#  aapt2 → javac → d8 → librerías nativas → zipalign → apksigner
#  Firma con la MISMA clave de Ania (ania.keystore, alias ania).
# ═══════════════════════════════════════════════════════════════
set -e

JAVA_HOME=/home/z/my-project/tools/jdk
export PATH="$JAVA_HOME/bin:$PATH"
BT=/home/z/my-project/tools/android/bt34/android-14
AJ=/home/z/my-project/tools/android/android-34/android.jar
DEPS=/home/z/my-project/tools/deps
VOSK="$DEPS/vosk_x/classes.jar"
JNA="$DEPS/jna_x/classes.jar"
P=/home/z/my-project/scripts/transcriptor_pro/apk
OUT=/home/z/my-project/download

cd "$P"

echo "── [1/8] aapt2: compilar recursos"
rm -f res.zip base.apk classes.dex alineado.apk
"$BT/aapt2" compile --dir res -o res.zip

echo "── [2/8] aapt2: enlazar"
rm -rf gen && mkdir -p gen
"$BT/aapt2" link -o base.apk -I "$AJ" --manifest AndroidManifest.xml -R res.zip \
    --java gen --auto-add-overlay -A assets \
    --min-sdk-version 24 --target-sdk-version 34 \
    --version-code 6 --version-name 2.0

echo "── [3/8] javac: compilar Java (app + Vosk + JNA)"
rm -rf clases && mkdir -p clases
"$JAVA_HOME/bin/javac" --release 8 -nowarn -classpath "$AJ:$VOSK:$JNA" -d clases \
    gen/com/ania/transcriptor/R.java src/com/ania/transcriptor/*.java

echo "── [4/8] d8: UN SOLO dex con app + Vosk + JNA"
rm -rf dex_all && mkdir -p dex_all
"$BT/d8" --release --lib "$AJ" --lib "$VOSK" --lib "$JNA" --min-api 24 \
    --output dex_all $(find clases -name '*.class') "$VOSK" "$JNA"
cp dex_all/classes.dex classes.dex
[ -f dex_all/classes2.dex ] && cp dex_all/classes2.dex classes2.dex || true

echo "── [5/8] Insertar dex en el APK"
zip -qj base.apk classes.dex
[ -f classes2.dex ] && zip -qj base.apk classes2.dex || true

echo "── [6/8] Librerías nativas SIN comprimir (STORED)"
JNI="$P/jni_oficial"
rm -rf "$JNI" && mkdir -p "$JNI/lib/armeabi-v7a" "$JNI/lib/arm64-v8a"
cp "$DEPS/vosk_x/jni/armeabi-v7a/libvosk.so" "$JNI/lib/armeabi-v7a/"
cp "$DEPS/vosk_x/jni/arm64-v8a/libvosk.so" "$JNI/lib/arm64-v8a/"
cp "$DEPS/jna_x/jni/armeabi-v7a/libjnidispatch.so" "$JNI/lib/armeabi-v7a/"
cp "$DEPS/jna_x/jni/arm64-v8a/libjnidispatch.so" "$JNI/lib/arm64-v8a/"
(cd "$JNI" && zip -0 -q "$P/base.apk" \
    lib/armeabi-v7a/libvosk.so lib/arm64-v8a/libvosk.so \
    lib/armeabi-v7a/libjnidispatch.so lib/arm64-v8a/libjnidispatch.so)

echo "── [7/8] zipalign + firma (misma clave de Ania)"
"$BT/zipalign" -f 4 base.apk alineado.apk
if [ ! -f ania.keystore ]; then
  echo "ERROR CRÍTICO: falta ania.keystore en transcriptor_apk." >&2
  echo "Cópialo de scripts/ania_apk/ania.keystore (JAMÁS generar otro)." >&2
  exit 1
fi
rm -f "$OUT/Ania-Transcriptor-Pro-v2.0-APKLIS-APK-FINAL.apk"
"$BT/apksigner" sign --ks ania.keystore --ks-pass pass:ania2026 --key-pass pass:ania2026 \
    --out "$OUT/Ania-Transcriptor-Pro-v2.0-APKLIS-APK-FINAL.apk" alineado.apk

echo "── [8/8] Verificación:"
"$BT/apksigner" verify "$OUT/Ania-Transcriptor-Pro-v2.0-APKLIS-APK-FINAL.apk" && echo "firma OK"
"$BT/aapt" dump badging "$OUT/Ania-Transcriptor-Pro-v2.0-APKLIS-APK-FINAL.apk" | head -4
ls -lh "$OUT/Ania-Transcriptor-Pro-v2.0-APKLIS-APK-FINAL.apk"
echo "── APK LISTO: $OUT/Ania-Transcriptor-Pro-v2.0-APKLIS-APK-FINAL.apk"
