<script setup>
import { ref } from "vue";
import DocumentUpload from "./components/DocumentUpload.vue";
import ChatBox from "./components/ChatBox.vue";

const errorMessage = ref("");

const handleError = (message) => {
  errorMessage.value = message;
};
</script>

<template>
  <main class="app-shell">
    <h1>RAG Chat</h1>
    <p class="subtitle">Upload a document, then ask one-off questions against it.</p>

    <DocumentUpload @error="handleError" />
    <ChatBox @error="handleError" />

    <p v-if="errorMessage" class="error">{{ errorMessage }}</p>
  </main>
</template>
