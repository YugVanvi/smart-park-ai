package com.smartpark.android.services

import com.smartpark.android.models.AndroidParkingHub
import com.smartpark.android.models.AndroidReservation
import java.net.HttpURLConnection
import java.net.URL
import org.json.JSONObject

object ApiService {
    private const val BASE_URL = "http://127.0.0.1:5000/api"

    fun fetchHubs(vehicleSize: String = "M", callback: (List<AndroidParkingHub>) -> Unit) {
        Thread {
            val list = mutableListOf<AndroidParkingHub>()
            try {
                val url = URL("$BASE_URL/status?size=$vehicleSize")
                val conn = url.openConnection() as HttpURLConnection
                conn.requestMethod = "GET"
                conn.connectTimeout = 3000

                if (conn.responseCode == 200) {
                    val stream = conn.inputStream.bufferedReader().use { it.readText() }
                    val json = JSONObject(stream)
                    if (json.optBoolean("success")) {
                        val buildings = json.optJSONObject("buildings")
                        buildings?.keys()?.forEach { key ->
                            val b = buildings.getJSONObject(key)
                            list.add(
                                AndroidParkingHub(
                                    id = key,
                                    name = b.optString("name"),
                                    tag = b.optString("tag"),
                                    distance = b.optDouble("distance"),
                                    duration = b.optInt("duration"),
                                    compatibleAvailable = b.optInt("compatible_available")
                                )
                            )
                        }
                    }
                }
            } catch (e: Exception) {
                e.printStackTrace()
            }
            callback(list)
        }.start()
    }

    fun reserveSlot(buildingId: String, slotId: String, vehicleSize: String, plate: String, callback: (AndroidReservation?) -> Unit) {
        Thread {
            try {
                val url = URL("$BASE_URL/reserve")
                val conn = url.openConnection() as HttpURLConnection
                conn.requestMethod = "POST"
                conn.setRequestProperty("Content-Type", "application/json")
                conn.doOutput = true
                conn.connectTimeout = 3000

                val payload = JSONObject().apply {
                    put("building_id", buildingId)
                    put("slot_id", slotId)
                    put("vehicle_size", vehicleSize)
                    put("plate", plate)
                }

                conn.outputStream.use { it.write(payload.toString().toByteArray()) }

                if (conn.responseCode == 200) {
                    val stream = conn.inputStream.bufferedReader().use { it.readText() }
                    val json = JSONObject(stream)
                    if (json.optBoolean("success")) {
                        val res = json.optJSONObject("reservation")
                        if (res != null) {
                            val reservation = AndroidReservation(
                                id = res.optString("id"),
                                buildingId = res.optString("building_id"),
                                buildingName = res.optString("building_name"),
                                slotId = res.optString("slot_id"),
                                vehicleSize = res.optString("vehicle_size"),
                                plate = res.optString("plate"),
                                qrCodePayload = res.optString("qr_code_payload")
                            )
                            callback(reservation)
                            return@Thread
                        }
                    }
                }
            } catch (e: Exception) {
                e.printStackTrace()
            }
            callback(null)
        }.start()
    }
}
