package com.smartpark.android.ui

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp

class QrPassActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val passId = intent.getStringExtra("PASS_ID") ?: "RES-88B923"
        val slotId = intent.getStringExtra("SLOT_ID") ?: "A-M1"

        setContent {
            MaterialTheme {
                Surface(
                    modifier = Modifier.fillMaxSize(),
                    color = Color(0F172A)
                ) {
                    Column(
                        modifier = Modifier.padding(24.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.Center
                    ) {
                        Text(
                            text = "🎉 VIP GATE PASS",
                            style = MaterialTheme.typography.headlineMedium,
                            color = Color(0xFF10B981)
                        )
                        Spacer(modifier = Modifier.height(16.dp))
                        Text(
                            text = "Assigned Slot: $slotId",
                            style = MaterialTheme.typography.titleLarge,
                            color = Color.White
                        )
                        Spacer(modifier = Modifier.height(8.dp))
                        Text(
                            text = "Pass ID: $passId",
                            style = MaterialTheme.typography.bodyLarge,
                            color = Color.Cyan
                        )
                        Spacer(modifier = Modifier.height(24.dp))
                        Button(onClick = { finish() }) {
                            Text("Return to Driver Hub")
                        }
                    }
                }
            }
        }
    }
}
