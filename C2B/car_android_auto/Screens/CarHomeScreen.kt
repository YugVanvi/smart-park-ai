package com.smartpark.car.screens

import androidx.car.app.CarContext
import androidx.car.app.Screen
import androidx.car.app.model.*
import com.smartpark.car.models.CarParkingHub
import com.smartpark.car.services.CarApiClient

class CarHomeScreen(carContext: CarContext) : Screen(carContext) {

    private var hubs: List<CarParkingHub> = emptyList()
    private var isLoading = true

    init {
        loadData()
    }

    private fun loadData() {
        CarApiClient.fetchHubs("M") { fetched ->
            hubs = fetched
            isLoading = false
            invalidate()
        }
    }

    override fun onGetTemplate(): Template {
        val listBuilder = ItemList.Builder()

        if (isLoading) {
            return PlaceListMapTemplate.Builder()
                .setTitle("SmartPark AI - Locating Nearby Hubs...")
                .setLoading(true)
                .build()
        }

        hubs.forEach { hub ->
            val row = Row.Builder()
                .setTitle(hub.name)
                .addText("📍 ${hub.distance} km | ⏱️ ${hub.duration} mins | ${hub.compatibleAvailable} Spots Available")
                .setOnClickListener {
                    screenManager.push(CarReservationScreen(carContext, hub))
                }
                .build()
            listBuilder.addItem(row)
        }

        return ItemListTemplate.Builder()
            .setTitle("🚗 SmartPark AI - In-Car Head Unit")
            .setSingleList(listBuilder.build())
            .setHeaderAction(Action.APP_ICON)
            .build()
    }
}
