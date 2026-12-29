package com.smartpark.wearos

import java.net.HttpURLConnection
import java.net.URL
import org.json.JSONObject

object WearApiService {
    private const val BASE_URL = "http://127.0.0.1:5000/api"

    fun getStatus(vehicleSize: String = "M", callback: (Boolean, JSONObject?) -> Unit) {
        Thread {
            try {
                val url = URL("$BASE_URL/status?size=$vehicleSize")
                val conn = url.openConnection() as HttpURLConnection
                conn.requestMethod = "GET"
                conn.connectTimeout = 3000

                if (conn.responseCode == 200) {
                    val stream = conn.inputStream.bufferedReader().use { it.readText() }
                    val json = JSONObject(stream)
                    callback(true, json)
                } else {
                    callback(false, null)
                }
            } catch (e: Exception) {
                callback(false, null)
            }
        }.start()
    }
}
