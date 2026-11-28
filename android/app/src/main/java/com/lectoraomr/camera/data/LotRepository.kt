package com.lectoraomr.camera.data

import android.content.Context
import java.io.File

class LotRepository(context: Context) {
    private val prefs = context.getSharedPreferences("fisma_capture", Context.MODE_PRIVATE)
    private val storage = File(context.getExternalFilesDir(null), "lotes")
    // Las preferencias antiguas no pueden volver a activar formatos retirados.
    val profile: CaptureProfile get() = CaptureProfile()
    val selectedLevel: String get() = prefs.getString("level",null)?.takeIf { it in Catalog.secciones } ?: Catalog.secciones.first()
    val selectedSector: String get() = prefs.getString("sector",null)?.takeIf { v -> Catalog.cursos.any { it.id==v } } ?: Catalog.cursos.first().id
    private val files = LotFiles(storage, profile)
    private val root: File get() = files.root

    fun setProfile(value: CaptureProfile) { prefs.edit().putInt("questions",value.questions).putInt("alternatives",value.alternatives).apply() }
    fun selectLevel(value: String) { require(value in Catalog.secciones); prefs.edit().putString("level",value).apply() }
    fun selectSector(value: String) { require(Catalog.cursos.any { it.id==value }); prefs.edit().putString("sector",value).apply() }

    fun root(): File = root

    fun lotDir(salon: String, curso: String): File = files.lotDir(salon, curso)

    fun photos(salon: String, curso: String): List<File> = files.photos(salon, curso)

    fun count(salon: String, curso: String): Int = photos(salon, curso).size

    fun nextPhotoFile(salon: String, curso: String): File = files.nextPhotoFile(salon, curso)

    fun deletePhoto(file: File) {
        if (file.exists()) file.delete()
    }

    fun deleteLot(salon: String, curso: String): Boolean = files.deleteLot(salon, curso)

    fun replacePhoto(target: File, source: File): Boolean {
        if (!source.exists()) return false
        source.copyTo(target, overwrite = true)
        return target.exists() && target.length() > 0L
    }

    fun replacePhotoFromStream(target: File, input: java.io.InputStream): Boolean {
        target.outputStream().use { input.copyTo(it) }
        return target.exists() && target.length() > 0L
    }

    fun listLots(): List<Lot> = files.listLots()

    fun totalPhotos(): Int = listLots().sumOf { it.photoCount }
}
