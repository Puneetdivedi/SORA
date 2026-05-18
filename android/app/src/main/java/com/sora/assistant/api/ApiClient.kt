package com.sora.assistant.api

import okhttp3.OkHttpClient
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.RequestBody.Companion.toRequestBody
import okhttp3.Request
import org.json.JSONObject
import java.io.IOException

class ApiClient(private val baseUrl: String = "http://10.0.2.2:8000") {
    private val client = OkHttpClient()

    // NOTES API
    fun createNote(content: String): String {
        val json = JSONObject().apply {
            put("content", content)
        }
        return post("/api/notes", json.toString())
    }

    fun getNotes(): String {
        return get("/api/notes")
    }

    fun deleteNote(noteId: Int): String {
        return delete("/api/notes/$noteId")
    }

    // REMINDERS API
    fun createReminder(message: String, remindAt: String): String {
        val json = JSONObject().apply {
            put("message", message)
            put("remind_at", remindAt)
        }
        return post("/api/reminders", json.toString())
    }

    fun getReminders(): String {
        return get("/api/reminders")
    }

    fun deleteReminder(reminderId: Int): String {
        return delete("/api/reminders/$reminderId")
    }

    // DAILY PLANS API
    fun createPlan(task: String): String {
        val json = JSONObject().apply {
            put("task", task)
        }
        return post("/api/plans", json.toString())
    }

    fun getPlans(): String {
        return get("/api/plans")
    }

    fun updatePlan(planId: Int, completed: Boolean): String {
        val url = "$baseUrl/api/plans/$planId?completed=$completed"
        val request = Request.Builder().url(url).put("".toRequestBody()).build()
        return executeRequest(request)
    }

    fun deletePlan(planId: Int): String {
        return delete("/api/plans/$planId")
    }

    // CHAT API
    fun chat(message: String, conversationHistory: List<Map<String, String>>? = null): String {
        val json = JSONObject().apply {
            put("message", message)
            if (conversationHistory != null) {
                put("conversation_history", conversationHistory)
            }
        }
        return post("/api/chat", json.toString())
    }

    fun getChatHistory(): String {
        return get("/api/chat/history")
    }

    fun clearChatHistory(): String {
        return delete("/api/chat/history")
    }

    // DASHBOARD API
    fun getDashboard(): String {
        return get("/api/dashboard")
    }

    // Helper methods
    private fun get(endpoint: String): String {
        val request = Request.Builder().url("$baseUrl$endpoint").build()
        return executeRequest(request)
    }

    private fun post(endpoint: String, body: String): String {
        val requestBody = body.toRequestBody("application/json".toMediaType())
        val request = Request.Builder()
            .url("$baseUrl$endpoint")
            .post(requestBody)
            .build()
        return executeRequest(request)
    }

    private fun delete(endpoint: String): String {
        val request = Request.Builder()
            .url("$baseUrl$endpoint")
            .delete()
            .build()
        return executeRequest(request)
    }

    private fun executeRequest(request: Request): String {
        return try {
            val response = client.newCall(request).execute()
            response.body?.string() ?: "{\"error\": \"Empty response\"}"
        } catch (e: IOException) {
            "{\"error\": \"${e.message}\"}"
        }
    }
}
