package com.localcontrol.helper

import android.app.Activity
import android.content.Intent
import android.os.Bundle
import android.widget.Button
import android.widget.LinearLayout
import android.widget.TextView

class MainActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val layout = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(32, 48, 32, 32)
        }
        layout.addView(TextView(this).apply {
            text = "LocalControl Helper 0.1\nKeep this service running while using Auto Edge."
            textSize = 18f
        })
        layout.addView(Button(this).apply {
            text = "Start helper"
            setOnClickListener {
                val i = Intent(this@MainActivity, ReporterService::class.java)
                startForegroundService(i)
            }
        })
        layout.addView(Button(this).apply {
            text = "Stop helper"
            setOnClickListener { stopService(Intent(this@MainActivity, ReporterService::class.java)) }
        })
        setContentView(layout)
    }
}
