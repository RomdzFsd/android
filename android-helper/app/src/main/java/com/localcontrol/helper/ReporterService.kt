package com.localcontrol.helper

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.Service
import android.content.Intent
import android.os.Build
import android.os.IBinder
import java.net.ServerSocket
import java.net.Socket
import kotlin.concurrent.thread

class ReporterService : Service() {
    @Volatile private var running = false
    private var server: ServerSocket? = null
    private val port = 27184
    private val channelId = "localcontrol_helper"

    override fun onCreate() {
        super.onCreate()
        createNotification()
        startForeground(7, notification())
        running = true
        thread(name = "LocalControlReporter") { listenLoop() }
    }

    private fun createNotification() {
        if (Build.VERSION.SDK_INT >= 26) {
            val nm = getSystemService(NotificationManager::class.java)
            nm.createNotificationChannel(NotificationChannel(channelId, "LocalControl Helper", NotificationManager.IMPORTANCE_LOW))
        }
    }

    private fun notification(): Notification {
        val b = if (Build.VERSION.SDK_INT >= 26) Notification.Builder(this, channelId) else Notification.Builder(this)
        return b.setContentTitle("LocalControl Helper")
            .setContentText("Edge reporter active on port $port")
            .setSmallIcon(android.R.drawable.stat_sys_data_bluetooth).build()
    }

    private fun listenLoop() {
        try {
            server = ServerSocket(port)
            while (running) {
                val client = server?.accept() ?: break
                thread(name = "LocalControlClient") { handle(client) }
            }
        } catch (_: Exception) { }
    }

    private fun handle(socket: Socket) {
        socket.use { s ->
            val reader = s.getInputStream().bufferedReader()
            val writer = s.getOutputStream().bufferedWriter()
            var lastEdge = false
            while (running) {
                val line = reader.readLine() ?: break
                val parts = line.trim().split(" ")
                if (parts.size >= 5 && parts[0] == "P") {
                    val x = parts[1].toIntOrNull() ?: continue
                    val w = parts[3].toIntOrNull() ?: continue
                    val atLeft = x <= 8
                    if (atLeft && !lastEdge) {
                        writer.write("EDGE_LEFT\n")
                        writer.flush()
                    }
                    lastEdge = atLeft
                }
            }
        }
    }

    override fun onDestroy() {
        running = false
        try { server?.close() } catch (_: Exception) {}
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null
}
