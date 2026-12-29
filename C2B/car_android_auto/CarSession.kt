package com.smartpark.car

import android.content.Intent
import androidx.car.app.CarContext
import androidx.car.app.Session
import androidx.car.app.Screen
import com.smartpark.car.screens.CarHomeScreen

class CarSession : Session() {
    override fun onCreateScreen(intent: Intent): Screen {
        return CarHomeScreen(carContext)
    }
}
