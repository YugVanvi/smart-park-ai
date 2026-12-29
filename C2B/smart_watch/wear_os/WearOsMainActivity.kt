package com.smartpark.wearos

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import androidx.wear.compose.material.*

class WearOsMainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            WearParkApp()
        }
    }
}

@Composable
fun WearParkApp() {
    var availableSpots by remember { mutableStateOf("12 Spots Available") }

    LaunchedEffect(Unit) {
        WearApiService.getStatus { success, json ->
            if (success && json != null) {
                availableSpots = "Live Hubs Synced"
            }
        }
    }

    Scaffold {
        Column(
            modifier = Modifier.fillMaxSize(),
            verticalArrangement = Arrangement.Center,
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Text(text = "🚗 SmartPark", color = Color.Cyan, style = MaterialTheme.typography.title3)
            Spacer(modifier = Modifier.height(6.dp))
            Text(text = availableSpots, color = Color.Green, style = MaterialTheme.typography.body1)
            Spacer(modifier = Modifier.height(10.dp))
            Button(onClick = { /* Display QR Pass */ }) {
                Text("Show Pass")
            }
        }
    }
}
