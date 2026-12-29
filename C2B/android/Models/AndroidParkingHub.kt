package com.smartpark.android.models

data class AndroidParkingHub(
    val id: String,
    val name: String,
    val tag: String,
    val distance: Double,
    val duration: Int,
    val compatibleAvailable: Int
)

data class AndroidReservation(
    val id: String,
    val buildingId: String,
    val buildingName: String,
    val slotId: String,
    val vehicleSize: String,
    val plate: String,
    val qrCodePayload: String
)
