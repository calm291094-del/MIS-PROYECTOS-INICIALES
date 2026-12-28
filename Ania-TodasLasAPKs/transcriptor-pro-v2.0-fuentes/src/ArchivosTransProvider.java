package com.ania.transcriptor;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.database.Cursor;
import android.net.Uri;
import android.os.ParcelFileDescriptor;

import java.io.File;

/**
 * v1.0 · sirve los Word/PDF/TXT exportados (carpeta Exportos) a las apps
 * que el usuario elija al compartir. Mismo patrón que Ania v7.2:
 * content://com.ania.transcriptor.archivos/exporto/NOMBRE
 */
public class ArchivosTransProvider extends ContentProvider {

    @Override public boolean onCreate() { return true; }

    @Override
    public ParcelFileDescriptor openFile(Uri uri, String mode) throws java.io.FileNotFoundException {
        String nombre = uri.getLastPathSegment();
        if (nombre == null || nombre.contains("..") || nombre.contains("/"))
            throw new java.io.FileNotFoundException("ruta inválida");
        File base = new File(getContext().getExternalFilesDir(null), "Exportos");
        File f = new File(base, nombre);
        if (!f.exists()) throw new java.io.FileNotFoundException("no existe");
        return ParcelFileDescriptor.open(f, ParcelFileDescriptor.MODE_READ_ONLY);
    }

    @Override
    public String getType(Uri uri) {
        String n = uri.getLastPathSegment() == null ? "" : uri.getLastPathSegment();
        if (n.endsWith(".docx")) return "application/vnd.openxmlformats-officedocument.wordprocessingml.document";
        if (n.endsWith(".pdf")) return "application/pdf";
        if (n.endsWith(".txt")) return "text/plain";
        if (n.endsWith(".md")) return "text/markdown";
        return "application/octet-stream";
    }

    @Override public Cursor query(Uri uri, String[] p, String s, String[] a, String o) { return null; }
    @Override public Uri insert(Uri uri, ContentValues v) { return null; }
    @Override public int delete(Uri uri, String s, String[] a) { return 0; }
    @Override public int update(Uri uri, ContentValues v, String s, String[] a) { return 0; }
}
