package com.lectoraomr.camera

import com.lectoraomr.camera.data.CaptureProfile
import com.lectoraomr.camera.data.Catalog
import com.lectoraomr.camera.data.LotFiles
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder

class MathematicsLotsTest {
    @get:Rule val temporary = TemporaryFolder()

    @Test fun tenGroupsRemainSeparateWhenSwitchingAndReopening() {
        val storage = temporary.newFolder("lotes")
        val files = LotFiles(storage)
        for (grade in Catalog.secciones) {
            for (kind in Catalog.cursos) {
                files.nextPhotoFile(grade, kind.id).writeText("$grade/${kind.id}")
            }
        }
        assertEquals(10, files.listLots().size)
        // Seleccionar/revisar otras carpetas y volver no modifica ninguna foto.
        for (grade in Catalog.secciones.reversed()) {
            for (kind in Catalog.cursos.reversed()) {
                val photo = files.photos(grade, kind.id).single()
                assertEquals("$grade/${kind.id}", photo.readText())
            }
        }
        val reopened = LotFiles(storage)
        assertEquals(10, reopened.listLots().sumOf { it.photoCount })
        assertEquals("13p_5a", reopened.root.name)
        assertEquals(10, reopened.listLots().map { it.dir.canonicalPath }.distinct().size)
    }

    @Test fun deletingOneGroupKeepsTheOtherNine() {
        val files = LotFiles(temporary.newFolder("lotes"))
        for (grade in Catalog.secciones) {
            for (kind in Catalog.cursos) files.nextPhotoFile(grade, kind.id).writeText("photo")
        }
        assertTrue(files.deleteLot("3°", "Privado"))
        assertEquals(9, files.listLots().size)
        assertEquals(1, files.photos("3°", "Publico").size)
        assertEquals(1, files.photos("5°", "Privado").size)
    }

    @Test fun captureAndExportUseTheMathematicsProfile() {
        assertEquals("matematicas_a5_13p_5a.pdf", CaptureProfile().assetName)
        assertEquals("Grado 4° · Privado", Catalog.lotLabel("4°", "Privado"))
        for (questions in listOf(12, 15, 20)) {
            try { CaptureProfile(questions, 5); fail("No debe aceptar $questions preguntas") }
            catch (_: IllegalArgumentException) { }
        }
    }
}
