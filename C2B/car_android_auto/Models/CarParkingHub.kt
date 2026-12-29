package com.smartpark.car.models

data class CarParkingHub(
    val id: String,
    val name: String,
    val tag: String,
    val distance: Double,
    val duration: Int,
    val compatibleAvailable: Int
)

data class CarReservation(
    val id: String,
    val buildingId: String,
    val buildingName: String,
    val slotId: String,
    val vehicleSize: String,
    val plate: String,
    val qrCodePayload: String
)
