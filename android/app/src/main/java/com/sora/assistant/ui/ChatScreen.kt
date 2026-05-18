package com.sora.assistant.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import com.sora.assistant.api.ApiClient

@Composable
fun ChatScreen() {
    var messages by remember { mutableStateOf(listOf<Message>()) }
    var inputText by remember { mutableStateOf("") }
    val apiClient = remember { ApiClient() }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(Color(0xFFF5F5F5))
    ) {
        // Chat header
        Surface(
            modifier = Modifier
                .fillMaxWidth()
                .padding(16.dp),
            color = Color(0xFF6200EE),
            shape = androidx.compose.foundation.shape.RoundedCornerShape(12.dp)
        ) {
            Column(
                modifier = Modifier.padding(16.dp)
            ) {
                Text(
                    text = "👩‍💻 Sora Assistant",
                    color = Color.White,
                    fontSize = 24.sp,
                    fontWeight = FontWeight.Bold
                )
                Text(
                    text = "Your AI-powered personal assistant",
                    color = Color.White,
                    fontSize = 12.sp
                )
            }
        }

        // Messages list
        LazyColumn(
            modifier = Modifier
                .weight(1f)
                .fillMaxWidth()
                .padding(horizontal = 16.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            items(messages) { message ->
                ChatBubble(message)
            }
        }

        // Input area
        Surface(
            modifier = Modifier
                .fillMaxWidth()
                .padding(16.dp),
            color = Color.White,
            shape = androidx.compose.foundation.shape.RoundedCornerShape(12.dp),
            elevation = 8.dp
        ) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(8.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                OutlinedTextField(
                    value = inputText,
                    onValueChange = { inputText = it },
                    placeholder = { Text("Ask Sora anything...") },
                    modifier = Modifier
                        .weight(1f)
                        .padding(8.dp),
                    singleLine = true
                )
                IconButton(onClick = {
                    if (inputText.isNotEmpty()) {
                        // add user message
                        messages = messages + Message("user", inputText)

                        // async call to backend
                        CoroutineScope(Dispatchers.IO).launch {
                            val resp = apiClient.chat(inputText)
                            // simple parsing: show raw response
                            val assistantText = try {
                                // crude parse of JSON response
                                val start = resp.indexOf("\"response\":")
                                if (start >= 0) {
                                    val sub = resp.substring(start)
                                    val firstQuote = sub.indexOf(':')
                                    var body = sub.substring(firstQuote + 1).trim()
                                    if (body.startsWith('\"')) body = body.substring(1)
                                    val endIdx = body.indexOf('\"')
                                    if (endIdx > 0) body = body.substring(0, endIdx)
                                    body
                                } else resp
                            } catch (e: Exception) { resp }

                            withContext(Dispatchers.Main) {
                                messages = messages + Message("assistant", assistantText)
                            }
                        }

                        inputText = ""
                    }
                }) {
                    Icon(Icons.Default.Send, contentDescription = "Send")
                }
            }
        }
    }
}

@Composable
fun ChatBubble(message: Message) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 4.dp),
        horizontalArrangement = if (message.role == "user") Arrangement.End else Arrangement.Start
    ) {
        Surface(
            modifier = Modifier
                .widthIn(max = 300.dp),
            color = if (message.role == "user") Color(0xFF6200EE) else Color(0xFFE8E8E8),
            shape = androidx.compose.foundation.shape.RoundedCornerShape(12.dp)
        ) {
            Text(
                text = message.content,
                modifier = Modifier.padding(12.dp),
                color = if (message.role == "user") Color.White else Color.Black
            )
        }
    }
}

data class Message(val role: String, val content: String)
