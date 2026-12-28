import com.android.apksig.ApkSigner;
import com.android.apksig.ApkVerifier;
import java.io.File;
import java.io.InputStream;
import java.security.KeyStore;
import java.security.PrivateKey;
import java.security.cert.X509Certificate;
import java.util.Collections;

/**
 * Firma una APK con v1 (JAR) + v2 (apksig 8.x) usando el keystore de Ania.
 * Uso: java -cp apksig.jar:firmador FirmaApk <entrada> <salida> <keystore> <alias> <clave>
 */
public class FirmaApk {

    public static void main(String[] a) throws Exception {
        if (a.length < 5) {
            System.err.println("uso: FirmaApk entrada salida keystore alias clave");
            System.exit(2);
        }
        String entrada = a[0], salida = a[1], ks = a[2], alias = a[3], clave = a[4];

        KeyStore keyStore = KeyStore.getInstance("PKCS12");
        try (InputStream is = new java.io.FileInputStream(ks)) {
            keyStore.load(is, clave.toCharArray());
        }
        PrivateKey llave = (PrivateKey) keyStore.getKey(alias, clave.toCharArray());
        X509Certificate cert = (X509Certificate) keyStore.getCertificate(alias);
        if (llave == null || cert == null) {
            System.err.println("keystore: no encontré alias " + alias);
            System.exit(2);
        }
        ApkSigner.SignerConfig sc = new ApkSigner.SignerConfig.Builder("ania", llave,
                Collections.singletonList(cert)).build();

        ApkSigner.Builder b = new ApkSigner.Builder(Collections.singletonList(sc));
        b.setV1SigningEnabled(true);
        b.setV2SigningEnabled(true);
        b.setV3SigningEnabled(false);
        b.setInputApk(new File(entrada));
        b.setOutputApk(new File(salida));
        b.build().sign();

        // verificación independiente
        ApkVerifier.Result r = new ApkVerifier.Builder(new File(salida))
                .setMinCheckedPlatformVersion(24)
                .build().verify();
        System.out.println("✓ firmada (v1+v2): " + salida);
        System.out.println("cert SHA-256: " + hex(cert.getEncoded()));
        if (r.isVerified()) System.out.println("✓ verificación apksig: OK");
        else System.out.println("⚠ verificación: " + r.getErrors());
        System.exit(r.isVerified() ? 0 : 3);
    }

    private static String hex(byte[] b) {
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < b.length; i++) {
            if (i % 2 == 0 && i > 0) sb.append(':');
            sb.append(String.format("%02X", b[i]));
        }
        return sb.toString();
    }
}
