package com.lectoraomr.camera.data

import java.io.File
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/** Almacenamiento por perfil / grado / institución, independiente de la selección visible. */
class LotFiles(storage: File, profile: CaptureProfile = CaptureProfile()) {
    val root: File = File(storage, profile.id).apply { mkdirs() }

    fun lotDir(salon: String, curso: String): File {
        require(salon in Catalog.secciones) { "Grado no válido: $salon" }
        require(Catalog.cursos.any { it.id == curso }) { "Tipo de institución no válido: $curso" }
        return File(root, "${Catalog.safeName(salon)}/${Catalog.safeName(curso)}").apply { mkdirs() }
    }

    fun photos(salon: String, curso: String): List<File> =
        lotDir(salon, curso).listFiles { f ->
            f.isFile && f.extension.lowercase() in listOf("jpg", "jpeg")
        }?.sortedBy { it.name } ?: emptyList()

    fun nextPhotoFile(salon: String, curso: String): File {
        val n = photos(salon, curso).size + 1
        val stamp = SimpleDateFormat("HHmmss", Locale.US).format(Date())
        return File(lotDir(salon, curso), "%03d_%s.jpg".format(n, stamp))
    }

    fun deleteLot(salon: String, curso: String): Boolean {
        val dir = lotDir(salon, curso)
        val ok = dir.deleteRecursively()
        val parent = dir.parentFile
        if (parent != null && parent.isDirectory && parent.list().isNullOrEmpty()) parent.delete()
        return ok
    }

    fun listLots(): List<Lot> = buildList {
        for (grade in Catalog.secciones) {
            for (kind in Catalog.cursos) {
                val folder = File(root, "${Catalog.safeName(grade)}/${Catalog.safeName(kind.id)}")
                val count = folder.listFiles { f ->
                    f.isFile && f.extension.lowercase() in listOf("jpg", "jpeg")
                }?.size ?: 0
                if (count > 0) add(Lot(grade, kind.id, count, folder))
            }
        }
    }
}
