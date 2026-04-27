<script setup>
import { ref } from "vue";

const uploadStatus = ref("");
const question = ref("");
const latestAnswer = ref("");
const loadingUpload = ref(false);
const loadingChat = ref(false);
const errorMessage = ref("");

const handleFileUpload = async (event) => {
  const file = event.target.files?.[0];
  if (!file) return;

  loadingUpload.value = true;
  uploadStatus.value = `Uploading ${file.name}...`;
  errorMessage.value = "";

  try {
    const formData = new FormData();
    formData.append("file", file);

    const response = await fetch("/api/upload", {
      method: "POST",
      body: formData,
    });
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Upload failed.");
    }

    uploadStatus.value = `Indexed ${data.chunks_indexed} chunks from ${file.name}`;
  } catch (error) {
    uploadStatus.value = "";
    errorMessage.value = error.message;
  } finally {
    loadingUpload.value = false;
    event.target.value = "";
  }
};

const sendQuestion = async () => {
  const text = question.value.trim();
  if (!text || loadingChat.value) return;

  loadingChat.value = true;
  errorMessage.value = "";
  latestAnswer.value = "";

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text }),
    });
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Could not get LLM response.");
    }

    latestAnswer.value = data.answer || "No response from model.";
  } catch (error) {
    errorMessage.value = error.message;
  } finally {
    loadingChat.value = false;
  }
};
</script>

<template>
  <main class="app-shell">
    <h1>RAG Chat</h1>
    <p class="subtitle">Upload a document, then ask one-off questions against it.</p>

    <section class="card">
      <h2>1) Upload Document</h2>
      <label class="upload-label">
        <input
          type="file"
          accept=".pdf,.txt,.md,.csv,.json"
          @change="handleFileUpload"
          :disabled="loadingUpload"
        />
      </label>
      <p v-if="uploadStatus" class="status">{{ uploadStatus }}</p>
    </section>

    <section class="card">
      <h2>2) Chat With LLM</h2>
      <div class="chat-row">
        <input
          v-model="question"
          class="chat-input"
          placeholder="Ask a question about your uploaded content..."
          @keyup.enter="sendQuestion"
        />
        <button class="primary" :disabled="loadingChat" @click="sendQuestion">
          {{ loadingChat ? "Sending..." : "Send" }}
        </button>
      </div>
      <p v-if="errorMessage" class="error">{{ errorMessage }}</p>
      <div v-if="latestAnswer" class="answer-box">
        <h3>Latest Response</h3>
        <p>{{ latestAnswer }}</p>
      </div>
    </section>
  </main>
</template>
