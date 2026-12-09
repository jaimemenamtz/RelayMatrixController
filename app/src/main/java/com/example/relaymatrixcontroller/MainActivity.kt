package com.example.relaymatrixcontroller

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import com.example.relaymatrixcontroller.ui.theme.RelayMatrixControllerTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            RelayMatrixControllerTheme {
                MatrixScreen()
            }
        }
    }
}
