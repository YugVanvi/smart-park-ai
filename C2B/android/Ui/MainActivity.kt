package com.smartpark.android.ui

import android.content.Intent
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import com.smartpark.android.models.AndroidParkingHub
import com.smartpark.android.services.ApiService

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            MaterialTheme {
                Surface(
                    modifier = Modifier.fillMaxSize(),
                    color = Color(0xFF0F172A)
                ) {
                    DriverPortalScreen(
                        onBookPass = { passId, slotId ->
                            val intent = Intent(this, QrPassActivity::class.java).apply {
                                putExtra("PASS_ID", passId)
                                putExtra("SLOT_ID", slotId)
                            }
                            startActivity(intent)
                        }
                    )
                }
            }
        }
    }
}

@Composable
fun DriverPortalScreen(onBookPass: (String, String) -> Unit) {
    var selectedSize by remember { mutableStateOf("M") }
    var hubs by remember { mutableStateOf<List<AndroidParkingHub>>(emptyList()) }
    var isLoading by remember { mutableStateOf(true) }

    fun refresh() {
        isLoading = true
        ApiService.fetchHubs(selectedSize) { fetched ->
            hubs = fetched
            isLoading = false
        }
    }

    LaunchedEffect(selectedSize) {
        refresh()
    }

    Column(modifier = Modifier.padding(16.dp)) {
        Text(
            text = "🤖 SmartPark AI Android Driver Hub",
            style = MaterialTheme.typography.titleLarge,
            color = Color.Cyan
        )

        Spacer(modifier = Modifier.height(12.dp))

        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            listOf("S", "M", "L").forEach { size ->
                FilterChip(
                    selected = selectedSize == size,
                    onClick = { selectedSize = size },
                    label = { Text("Class $size") }
                )
            }
        }

        Spacer(modifier = Modifier.height(16.dp))

        if (isLoading) {
            CircularProgressIndicator(modifier = Modifier.align(Alignment.CenterHorizontally))
        } else {
            LazyColumn(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                items(hubs) { hub ->
                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        colors = CardDefaults.cardColors(containerColor = Color(0xFF1E293B))
                    ) {
                        Column(modifier = Modifier.padding(16.dp)) {
                            Text(text = "${hub.name} (${hub.tag})", color = Color.White, style = MaterialTheme.typography.titleMedium)
                            Text(text = "📍 ${hub.distance} km | ⏱️ ${hub.duration} mins", color = Color.LightGray, style = MaterialTheme.typography.bodySmall)
                            Spacer(modifier = Modifier.height(6.dp))
                            Text(text = "${hub.compatibleAvailable} Spots Available", color = Color.Green, style = MaterialTheme.typography.bodyMedium)
                            Spacer(modifier = Modifier.height(10.dp))
                            Button(
                                onClick = {
                                    val slotId = "${hub.id}-$selectedSize1"
                                    ApiService.reserveSlot(hub.id, slotId, selectedSize, "GJ01AB1234") { res ->
                                        if (res != null) {
                                            onBookPass(res.id, res.slotId)
                                        }
                                    }
                                }
                            ) {
                                Text("Reserve VIP Spot")
                            }
                        }
                    }
                }
            }
        }
    }
}
