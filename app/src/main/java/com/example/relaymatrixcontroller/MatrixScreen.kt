package com.example.relaymatrixcontroller

import android.graphics.Color as AndroidColor
import androidx.compose.foundation.ExperimentalFoundationApi
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.combinedClickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.delay

data class CellState(
    val row: Int,
    val col: Int,
    val label: String,
    val baseColor: Color,
    val isHighlighted: Boolean = false,       // para parpadeo (modo conexión)
    val pathColors: List<Color> = emptyList(),// colores acumulados A,B,C,...
    val isActive: Boolean = false             // encendido/apagado local
)

data class MatrixPreset(
    val name: String,
    val numRows: Int,
    val numCols: Int,
    val cells: List<CellState>,
    val columnLocks: Map<Int, Int>,
    val globalOn: Boolean,
    val inOn: Boolean,
    val outOn: Boolean,
    val hpOn: Boolean,
    val fpOn: Boolean
)

@OptIn(ExperimentalFoundationApi::class)
@Composable
fun MatrixScreen() {

    // Tamaño matriz editable
    var numCols by remember { mutableStateOf(5) }
    var numRows by remember { mutableStateOf(8) }

    // Celdas
    var cells by remember { mutableStateOf(buildCells(numRows, numCols)) }

    // Índice del botón de origen actual (para conexión)
    var selectingFromIndex by remember { mutableStateOf<Int?>(null) }

    // Un solo “botón válido” por columna: columna → índice de celda
    var columnLocks by remember { mutableStateOf<Map<Int, Int>>(emptyMap()) }

    // Menú y diálogos generales
    var menuExpanded by remember { mutableStateOf(false) }
    var showConfigDialog by remember { mutableStateOf(false) }
    var rowsText by remember { mutableStateOf(numRows.toString()) }
    var colsText by remember { mutableStateOf(numCols.toString()) }

    // Renombrar
    var showRenameDialog by remember { mutableStateOf(false) }
    var renameSelectedIndex by remember { mutableStateOf<Int?>(null) }
    var renameNewText by remember { mutableStateOf("") }
    var renameError by remember { mutableStateOf<String?>(null) }
    var renameMenuExpanded by remember { mutableStateOf(false) }

    // Presets
    var presets by remember { mutableStateOf(listOf<MatrixPreset>()) }
    var presetQuery by remember { mutableStateOf("") }
    var presetDropdownExpanded by remember { mutableStateOf(false) }
    var showSavePresetDialog by remember { mutableStateOf(false) }
    var newPresetName by remember { mutableStateOf("") }
    var savePresetMenuExpanded by remember { mutableStateOf(false) }

    // Parpadeo global para las celdas resaltadas
    val hasHighlighted = cells.any { it.isHighlighted }
    var blinkAlpha by remember { mutableStateOf(1f) }

    LaunchedEffect(hasHighlighted) {
        if (!hasHighlighted) {
            blinkAlpha = 1f
            return@LaunchedEffect
        }
        var low = true
        while (true) {
            blinkAlpha = if (low) 0.3f else 1f
            low = !low
            delay(400)
        }
    }

    // Botones inferiores
    var globalOn by remember { mutableStateOf(false) }
    var inOn by remember { mutableStateOf(false) }
    var outOn by remember { mutableStateOf(false) }
    var hpOn by remember { mutableStateOf(false) }
    var fpOn by remember { mutableStateOf(false) }

    Surface(
        modifier = Modifier.fillMaxSize(),
        color = MaterialTheme.colorScheme.background
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(8.dp)
        ) {

            // ======= BARRA SUPERIOR =======
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                // Título izquierda
                Text(
                    text = "Matriz de relés (${numCols} x ${numRows})",
                    style = MaterialTheme.typography.titleMedium,
                    modifier = Modifier.weight(0.35f)
                )

                // Centro: barra de presets + botón +
                Column(
                    modifier = Modifier.weight(0.45f)
                ) {
                    Row(
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        OutlinedTextField(
                            value = presetQuery,
                            onValueChange = {
                                presetQuery = it
                                presetDropdownExpanded = true
                            },
                            label = { Text("Preset") },
                            singleLine = true,
                            modifier = Modifier.weight(1f)
                        )
                        TextButton(
                            onClick = {
                                newPresetName = if (presetQuery.isNotBlank()) {
                                    presetQuery
                                } else {
                                    "Preset ${presets.size + 1}"
                                }
                                showSavePresetDialog = true
                            },
                            modifier = Modifier.padding(start = 4.dp)
                        ) {
                            Text(text = "+", fontSize = 22.sp)
                        }
                    }

                    val filteredPresets = presets.filter {
                        if (presetQuery.isBlank()) true
                        else it.name.contains(presetQuery, ignoreCase = true)
                    }

                    DropdownMenu(
                        expanded = presetDropdownExpanded && filteredPresets.isNotEmpty(),
                        onDismissRequest = { presetDropdownExpanded = false }
                    ) {
                        filteredPresets.forEach { preset ->
                            DropdownMenuItem(
                                text = { Text(preset.name) },
                                onClick = {
                                    // Cargar preset completo
                                    numRows = preset.numRows
                                    numCols = preset.numCols
                                    cells = preset.cells
                                    columnLocks = preset.columnLocks
                                    globalOn = preset.globalOn
                                    inOn = preset.inOn
                                    outOn = preset.outOn
                                    hpOn = preset.hpOn
                                    fpOn = preset.fpOn

                                    selectingFromIndex = null
                                    presetQuery = preset.name
                                    presetDropdownExpanded = false
                                }
                            )
                        }
                    }
                }

                // Derecha: menú ⋮
                Box(
                    modifier = Modifier
                        .weight(0.2f)
                        .padding(start = 4.dp)
                        .combinedClickable(
                            onClick = { menuExpanded = true },
                            onLongClick = { menuExpanded = true }
                        ),
                    contentAlignment = Alignment.CenterEnd
                ) {
                    Text(text = "⋮", fontSize = 32.sp)

                    DropdownMenu(
                        expanded = menuExpanded,
                        onDismissRequest = { menuExpanded = false }
                    ) {
                        DropdownMenuItem(
                            text = { Text("Configuración", fontSize = 18.sp) },
                            onClick = {
                                menuExpanded = false
                                rowsText = numRows.toString()
                                colsText = numCols.toString()
                                showConfigDialog = true
                            }
                        )
                        DropdownMenuItem(
                            text = { Text("Renombrar botón", fontSize = 18.sp) },
                            onClick = {
                                menuExpanded = false
                                renameSelectedIndex = null
                                renameNewText = ""
                                renameError = null
                                renameMenuExpanded = false
                                showRenameDialog = true
                            }
                        )
                        DropdownMenuItem(
                            text = { Text("Limpiar resaltado", fontSize = 18.sp) },
                            onClick = {
                                menuExpanded = false
                                selectingFromIndex = null
                                columnLocks = emptyMap()
                                cells = cells.map {
                                    it.copy(
                                        isHighlighted = false,
                                        pathColors = emptyList()
                                    )
                                }
                            }
                        )
                    }
                }
            }

            // ======= MATRIZ (con marco) =======
            Box(
                modifier = Modifier
                    .weight(1f)
                    .fillMaxWidth()
                    .padding(top = 8.dp)
                    .border(2.dp, Color.Gray, shape = RoundedCornerShape(12.dp))
                    .padding(6.dp)
            ) {
                Column(
                    modifier = Modifier.fillMaxSize(),
                    verticalArrangement = Arrangement.SpaceEvenly
                ) {
                    for (row in 0 until numRows) {
                        Row(
                            modifier = Modifier
                                .weight(1f, fill = true)
                                .fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceEvenly,
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            for (col in 0 until numCols) {
                                val index = row * numCols + col
                                if (index >= cells.size) continue
                                val cell = cells[index]

                                val alpha = if (cell.isHighlighted) blinkAlpha else 1f

                                // Colores base (ruta o color propio)
                                val baseSegments = if (cell.pathColors.isNotEmpty()) {
                                    cell.pathColors
                                } else {
                                    listOf(cell.baseColor)
                                }

                                // Ajuste por encendido/apagado local
                                val segments = if (cell.isActive) {
                                    if (cell.pathColors.isNotEmpty()) {
                                        // Si tiene ruta, se ve la ruta (normal)
                                        cell.pathColors
                                    } else {
                                        if (cell.col == 0) {
                                            // Columna A activa: mantener su color base (brillante)
                                            listOf(cell.baseColor)
                                        } else {
                                            // Otras columnas activas sin ruta -> NEGRO
                                            listOf(Color.Black)
                                        }
                                    }
                                } else {
                                    // Botón normal -> se ve su color base MUY atenuado
                                    baseSegments.map { color -> color.copy(alpha = 0.25f) }
                                }

                                Box(
                                    modifier = Modifier
                                        .weight(1f, fill = true)
                                        .padding(4.dp)
                                        .alpha(alpha)
                                        .shadow(
                                            elevation = 6.dp,
                                            shape = RoundedCornerShape(12.dp),
                                            clip = false
                                        )
                                        .border(
                                            width = 2.dp,
                                            color = Color(0xFF444444),
                                            shape = RoundedCornerShape(12.dp)
                                        )
                                        .background(
                                            color = Color(0xFFF5E9D3), // fondo crema vintage
                                            shape = RoundedCornerShape(12.dp)
                                        )
                                        .combinedClickable(
                                            onClick = {
                                                val lockedIndex = columnLocks[cell.col]
                                                if (selectingFromIndex != null) {
                                                    // ================== MODO CONEXIÓN (ya hay origen) ==================
                                                    val originIndex = selectingFromIndex!!
                                                    val originCell = cells[originIndex]
                                                    val originCol = originCell.col

                                                    // destino debe ser columna siguiente
                                                    if (cell.col == originCol + 1) {
                                                        val destCol = cell.col
                                                        val prevDestLock = columnLocks[destCol]

                                                        // Ruta acumulada hasta ahora
                                                        val existingPath =
                                                            if (originCell.pathColors.isNotEmpty())
                                                                originCell.pathColors
                                                            else
                                                                listOf(originCell.baseColor)

                                                        val newPath =
                                                            existingPath + cell.baseColor

                                                        val newCells = cells.mapIndexed { i, c0 ->
                                                            when {
                                                                // origen
                                                                i == originIndex -> c0.copy(
                                                                    isHighlighted = false,
                                                                    isActive = true
                                                                )
                                                                // nuevo destino
                                                                i == index -> c0.copy(
                                                                    isHighlighted = false,
                                                                    pathColors = newPath,
                                                                    isActive = true
                                                                )
                                                                // destino anterior en esta columna: limpiar ruta y apagar
                                                                prevDestLock != null &&
                                                                        prevDestLock == i &&
                                                                        prevDestLock != index ->
                                                                    c0.copy(
                                                                        isHighlighted = false,
                                                                        pathColors = emptyList(),
                                                                        isActive = false
                                                                    )
                                                                else -> {
                                                                    // apagar otros de la misma columna origen y destino
                                                                    when {
                                                                        c0.col == originCol && i != originIndex ->
                                                                            c0.copy(
                                                                                isHighlighted = false,
                                                                                isActive = false
                                                                            )
                                                                        c0.col == destCol && i != index ->
                                                                            c0.copy(
                                                                                isHighlighted = false,
                                                                                isActive = false
                                                                            )
                                                                        else ->
                                                                            c0.copy(
                                                                                isHighlighted = false
                                                                            )
                                                                    }
                                                                }
                                                            }
                                                        }

                                                        cells = newCells
                                                        columnLocks = columnLocks +
                                                                (originCol to originIndex) +
                                                                (destCol to index)
                                                        selectingFromIndex = null
                                                    } else {
                                                        // toque en lugar no válido → cancelar conexión
                                                        cells = cells.map { c0 ->
                                                            c0.copy(isHighlighted = false)
                                                        }
                                                        selectingFromIndex = null
                                                    }
                                                } else {
                                                    // ================== TOQUE CORTO NORMAL ==================
                                                    // Si la columna está bloqueada para otro índice, no responde
                                                    if (lockedIndex != null && lockedIndex != index) {
                                                        return@combinedClickable
                                                    }

                                                    // En cada columna solo puede haber UN botón encendido.
                                                    val targetCol = cell.col
                                                    val willTurnOn = !cell.isActive

                                                    cells = cells.mapIndexed { i, c0 ->
                                                        if (c0.col == targetCol) {
                                                            if (i == index) {
                                                                c0.copy(isActive = willTurnOn)
                                                            } else {
                                                                // misma columna → se apagan
                                                                c0.copy(isActive = false)
                                                            }
                                                        } else {
                                                            c0
                                                        }
                                                    }
                                                }
                                            },
                                            onLongClick = {
                                                // ================== TOQUE LARGO: INICIAR / CAMBIAR MODO CONEXIÓN ==================
                                                // no puede ser última columna
                                                if (cell.col >= numCols - 1) return@combinedClickable

                                                val lockedIndex = columnLocks[cell.col]
                                                // si la columna está bloqueada y este no es el bloqueado → no hace nada
                                                if (lockedIndex != null && lockedIndex != index) {
                                                    return@combinedClickable
                                                }

                                                val originCol = cell.col
                                                selectingFromIndex = index

                                                val destCol = originCol + 1
                                                val destLock = columnLocks[destCol]

                                                cells = cells.mapIndexed { i, c0 ->
                                                    when {
                                                        i == index -> c0.copy(
                                                            isHighlighted = true
                                                        ) // origen
                                                        c0.col == destCol && (destLock == null || i == destLock) ->
                                                            c0.copy(isHighlighted = true) // columna siguiente válida
                                                        else -> c0.copy(isHighlighted = false)
                                                    }
                                                }
                                            }
                                        ),
                                    contentAlignment = Alignment.Center
                                ) {
                                    // interior tipo "pantalla"
                                    Row(
                                        modifier = Modifier
                                            .padding(3.dp)
                                            .fillMaxSize()
                                            .background(
                                                Color(0xFF201A16),
                                                shape = RoundedCornerShape(10.dp)
                                            )
                                            .padding(3.dp)
                                    ) {
                                        segments.forEachIndexed { iSeg, color ->
                                            Box(
                                                modifier = Modifier
                                                    .weight(1f)
                                                    .fillMaxSize()
                                                    .background(
                                                        color = color,
                                                        shape = when {
                                                            segments.size == 1 ->
                                                                RoundedCornerShape(8.dp)
                                                            iSeg == 0 ->
                                                                RoundedCornerShape(
                                                                    topStart = 8.dp,
                                                                    bottomStart = 8.dp
                                                                )
                                                            iSeg == segments.size - 1 ->
                                                                RoundedCornerShape(
                                                                    topEnd = 8.dp,
                                                                    bottomEnd = 8.dp
                                                                )
                                                            else ->
                                                                RoundedCornerShape(0.dp)
                                                        }
                                                    )
                                            )
                                        }
                                    }

                                    // Color del texto: blanco normal, negro cuando el botón está activo
                                    val labelColor = if (cell.isActive) Color.Black else Color.White

                                    // Texto encima
                                    Text(
                                        text = cell.label,
                                        textAlign = TextAlign.Center,
                                        color = labelColor,
                                        fontSize = 20.sp
                                    )
                                }
                            }
                        }
                    }
                }
            }

            // ======= CONTROLES INFERIORES =======
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(top = 8.dp),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                // Izquierda: RESET + POWER
                Row(
                    horizontalArrangement = Arrangement.Start,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    ResetButton(
                        onReset = {
                            // Reset general SIN borrar nombres personalizados
                            cells = cells.map { c ->
                                c.copy(
                                    isHighlighted = false,
                                    isActive = false,
                                    pathColors = emptyList()
                                )
                            }

                            selectingFromIndex = null
                            columnLocks = emptyMap()

                            globalOn = false
                            inOn = false
                            outOn = false
                            hpOn = false
                            fpOn = false
                        }
                    )

                    ToggleControlButton(
                        label = "POWER",
                        isOn = globalOn,
                        onToggle = { globalOn = !globalOn }
                    )
                }

                // Centro: IN / OUT / H.P.
                Row(
                    horizontalArrangement = Arrangement.Center,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    ToggleControlButton(
                        label = "IN",
                        isOn = inOn,
                        onToggle = { inOn = !inOn }
                    )
                    ToggleControlButton(
                        label = "OUT",
                        isOn = outOn,
                        onToggle = { outOn = !outOn }
                    )
                    ToggleControlButton(
                        label = "H.P.",
                        isOn = hpOn,
                        onToggle = { hpOn = !hpOn }
                    )
                }

                // Derecha: F.P. también con ON/OFF
                ToggleControlButton(
                    label = "F.P.",
                    isOn = fpOn,
                    onToggle = { fpOn = !fpOn }
                )
            }
        }
    }

    // ======= DIÁLOGO DE CONFIGURACIÓN =======
    if (showConfigDialog) {
        AlertDialog(
            onDismissRequest = { showConfigDialog = false },
            title = { Text("Configuración de matriz") },
            text = {
                Column {
                    OutlinedTextField(
                        value = rowsText,
                        onValueChange = { rowsText = it },
                        label = { Text("Filas") }
                    )
                    OutlinedTextField(
                        value = colsText,
                        onValueChange = { colsText = it },
                        label = { Text("Columnas") }
                    )
                }
            },
            confirmButton = {
                TextButton(onClick = {
                    val newRows = rowsText.toIntOrNull()?.coerceAtLeast(1) ?: numRows
                    val newCols = colsText.toIntOrNull()?.coerceAtLeast(1) ?: numCols

                    numRows = newRows
                    numCols = newCols

                    cells = buildCells(numRows, numCols)
                    selectingFromIndex = null
                    columnLocks = emptyMap()
                    showConfigDialog = false
                }) {
                    Text("Aceptar")
                }
            },
            dismissButton = {
                TextButton(onClick = { showConfigDialog = false }) {
                    Text("Cancelar")
                }
            }
        )
    }

    // ======= DIÁLOGO DE RENOMBRAR BOTÓN =======
    if (showRenameDialog) {
        AlertDialog(
            onDismissRequest = { showRenameDialog = false },
            title = { Text("Renombrar botón") },
            text = {
                Column {
                    // Selector desplegable de celda
                    Box(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(bottom = 8.dp)
                            .border(1.dp, Color.Gray, RoundedCornerShape(8.dp))
                            .combinedClickable(
                                onClick = { renameMenuExpanded = true },
                                onLongClick = { renameMenuExpanded = true }
                            )
                            .padding(8.dp)
                    ) {
                        val selectedText = renameSelectedIndex?.let { idx ->
                            val row = idx / numCols
                            val col = idx % numCols
                            val id = "${('A' + col)}${row + 1}"
                            val currentLabel = cells[idx].label
                            if (currentLabel == id) id else "$id ($currentLabel)"
                        } ?: "Seleccionar botón"

                        Text(text = selectedText)

                        DropdownMenu(
                            expanded = renameMenuExpanded,
                            onDismissRequest = { renameMenuExpanded = false }
                        ) {
                            // Recorremos primero todas las A, luego B, etc.
                            for (col in 0 until numCols) {
                                for (row in 0 until numRows) {
                                    val idx = row * numCols + col
                                    if (idx >= cells.size) continue

                                    val c = cells[idx]
                                    val id = "${('A' + col)}${row + 1}"
                                    val text = if (c.label == id) id else "$id (${c.label})"

                                    DropdownMenuItem(
                                        text = { Text(text) },
                                        onClick = {
                                            renameSelectedIndex = idx
                                            renameMenuExpanded = false
                                            renameError = null
                                        }
                                    )
                                }
                            }
                        }
                    }

                    OutlinedTextField(
                        value = renameNewText,
                        onValueChange = {
                            renameNewText = it
                            renameError = null
                        },
                        label = { Text("Nuevo texto") }
                    )
                    if (renameError != null) {
                        Text(
                            text = renameError ?: "",
                            color = Color.Red,
                            modifier = Modifier.padding(top = 4.dp)
                        )
                    }
                }
            },
            confirmButton = {
                TextButton(onClick = {
                    val idx = renameSelectedIndex
                    if (idx == null) {
                        renameError = "Selecciona un botón"
                        return@TextButton
                    }
                    if (renameNewText.isBlank()) {
                        renameError = "El texto no puede estar vacío"
                        return@TextButton
                    }

                    cells = cells.mapIndexed { i, c ->
                        if (i == idx) c.copy(label = renameNewText)
                        else c
                    }

                    showRenameDialog = false
                }) {
                    Text("Aceptar")
                }
            },
            dismissButton = {
                TextButton(onClick = { showRenameDialog = false }) {
                    Text("Cancelar")
                }
            }
        )
    }

    // ======= DIÁLOGO DE GUARDAR PRESET =======
    if (showSavePresetDialog) {
        AlertDialog(
            onDismissRequest = { showSavePresetDialog = false },
            title = { Text("Guardar preset") },
            text = {
                Column {
                    if (presets.isNotEmpty()) {
                        // Desplegable para elegir uno existente (sobrescribir)
                        Box(
                            modifier = Modifier
                                .fillMaxWidth()
                                .padding(bottom = 8.dp)
                                .border(1.dp, Color.Gray, RoundedCornerShape(8.dp))
                                .combinedClickable(
                                    onClick = { savePresetMenuExpanded = true },
                                    onLongClick = { savePresetMenuExpanded = true }
                                )
                                .padding(8.dp)
                        ) {
                            val label = if (newPresetName.isNotBlank()) {
                                "Preset base: $newPresetName"
                            } else {
                                "Elegir preset existente (opcional)"
                            }

                            Text(text = label, fontSize = 14.sp)

                            DropdownMenu(
                                expanded = savePresetMenuExpanded,
                                onDismissRequest = { savePresetMenuExpanded = false }
                            ) {
                                presets.forEach { p ->
                                    DropdownMenuItem(
                                        text = { Text(p.name) },
                                        onClick = {
                                            newPresetName = p.name
                                            savePresetMenuExpanded = false
                                        }
                                    )
                                }
                            }
                        }
                    }

                    OutlinedTextField(
                        value = newPresetName,
                        onValueChange = { newPresetName = it },
                        label = { Text("Nombre del preset") }
                    )
                    if (newPresetName.isBlank()) {
                        Text(
                            text = "El nombre no puede estar vacío",
                            color = Color.Red,
                            fontSize = 12.sp,
                            modifier = Modifier.padding(top = 4.dp)
                        )
                    }
                }
            },
            confirmButton = {
                TextButton(onClick = {
                    if (newPresetName.isBlank()) return@TextButton

                    val preset = MatrixPreset(
                        name = newPresetName,
                        numRows = numRows,
                        numCols = numCols,
                        cells = cells,
                        columnLocks = columnLocks,
                        globalOn = globalOn,
                        inOn = inOn,
                        outOn = outOn,
                        hpOn = hpOn,
                        fpOn = fpOn
                    )

                    // Reemplazar si ya existe uno con el mismo nombre
                    presets = presets.filter { it.name != newPresetName } + preset
                    presetQuery = newPresetName
                    showSavePresetDialog = false
                }) {
                    Text("Guardar")
                }
            },
            dismissButton = {
                TextButton(onClick = { showSavePresetDialog = false }) {
                    Text("Cancelar")
                }
            }
        )
    }
}

// ======= BOTONES DE CONTROL INFERIORES =======

@Composable
fun ToggleControlButton(
    label: String,
    isOn: Boolean,
    onToggle: () -> Unit
) {
    val bgColor = if (isOn) Color(0xFF3FAF3F) else Color(0xFF8A2A2A)
    val text = if (isOn) "$label ON" else "$label OFF"

    Box(
        modifier = Modifier
            .padding(4.dp)
            .shadow(4.dp, RoundedCornerShape(10.dp), clip = false)
            .border(2.dp, Color(0xFF333333), RoundedCornerShape(10.dp))
            .background(Color(0xFFEDE0C8), RoundedCornerShape(10.dp))
            .combinedClickable(
                onClick = onToggle,
                onLongClick = onToggle
            )
            .padding(horizontal = 12.dp, vertical = 8.dp),
        contentAlignment = Alignment.Center
    ) {
        Box(
            modifier = Modifier
                .background(bgColor, RoundedCornerShape(6.dp))
                .padding(horizontal = 10.dp, vertical = 4.dp),
            contentAlignment = Alignment.Center
        ) {
            Text(text = text, color = Color.Black)
        }
    }
}

@Composable
fun ResetButton(
    onReset: () -> Unit
) {
    Box(
        modifier = Modifier
            .padding(4.dp)
            .shadow(4.dp, RoundedCornerShape(10.dp), clip = false)
            .border(2.dp, Color(0xFF663333), RoundedCornerShape(10.dp))
            .background(Color(0xFFEDE0C8), RoundedCornerShape(10.dp))
            .combinedClickable(
                onClick = onReset,
                onLongClick = onReset
            )
            .padding(horizontal = 10.dp, vertical = 8.dp),
        contentAlignment = Alignment.Center
    ) {
        Box(
            modifier = Modifier
                .background(Color(0xFFCC4444), RoundedCornerShape(6.dp))
                .padding(horizontal = 10.dp, vertical = 4.dp),
            contentAlignment = Alignment.Center
        ) {
            Text(text = "RESET", color = Color.Black)
        }
    }
}

// ======= CONSTRUCCIÓN DE CELDAS Y COLORES =======

fun buildCells(numRows: Int, numCols: Int): List<CellState> {
    return List(numRows * numCols) { index ->
        val row = index / numCols
        val col = index % numCols

        val label = "${('A' + col)}${row + 1}"   // A1, B3, etc.
        val color = colorForCell(row, col, numRows, numCols)

        CellState(row, col, label, color)
    }
}

/**
 * Color por celda:
 * - La fila recorre el arcoíris (rojo → violeta).
 * - Cada columna desplaza el tono para que se vean bien distintas.
 */
fun colorForCell(row: Int, col: Int, totalRows: Int, totalCols: Int): Color {
    val rows = if (totalRows < 2) 2 else totalRows
    val fractionRow = row.toFloat() / (rows - 1)
    val baseHue = 270f * (1f - fractionRow) // igual que antes para columna A

    // Desplazamiento de tono por columna
    val hueShiftPerCol = if (totalCols <= 1) 0f else 40f
    val hue = (baseHue + col * hueShiftPerCol) % 360f

    val hsv = floatArrayOf(hue, 1f, 1f)
    val intColor = AndroidColor.HSVToColor(hsv)
    return Color(intColor)
}
