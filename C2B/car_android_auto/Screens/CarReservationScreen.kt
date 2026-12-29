package com.smartpark.car.screens

import androidx.car.app.CarContext
import androidx.car.app.Screen
import androidx.car.app.model.*
import com.smartpark.car.models.CarParkingHub
import com.smartpark.car.models.CarReservation
import com.smartpark.car.services.CarApiClient

class CarReservationScreen(
    carContext: CarContext,
    private val hub: CarParkingHub
) : Screen(carContext) {

    private var activeReservation: CarReservation? = null

    override fun onGetTemplate(): Template {
        val res = activeReservation
        if (res != null) {
            val row = Row.Builder()
                .setTitle("🎉 VIP GATE PASS CONFIRMED")
                .addText("Building: ${res.buildingName}")
                .addText("Slot Bay: ${res.slotId} | Plate: ${res.plate}")
                .build()

            return MessageTemplate.Builder("Pass ID: ${res.id}\nProceed to entrance camera.")
                .setTitle("VIP Pass Activated")
                .setHeaderAction(Action.BACK)
                .addAction(
                    Action.Builder()
                        .setTitle("Return to Hubs")
                        .setOnClickListener { screenManager.pop() }
                        .build()
                )
                .build()
        }

        return MessageTemplate.Builder("Reserve VIP Spot at ${hub.name} (${hub.compatibleAvailable} Available)?")
            .setTitle("Confirm 1-Tap Booking")
            .setHeaderAction(Action.BACK)
            .addAction(
                Action.Builder()
                    .setTitle("CONFIRM (GJ01AB1234)")
                    .setOnClickListener {
                        val slotId = "${hub.id}-M1"
                        CarApiClient.reserveSlot(hub.id, slotId, "M", "GJ01AB1234") { reservation ->
                            activeReservation = reservation
                            invalidate()
                        }
                    }
                    .build()
            )
            .build()
    }
}
