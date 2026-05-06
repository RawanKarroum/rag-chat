<script setup>
import { ref } from "vue";
import { sendChat } from "../api/client.js";

const emit = defineEmits(["error"]);

const question = ref("");
const latestAnswer = ref("");
const loadingChat = ref(false);

const submitQuestion = async () => {
  const text = question.value.trim();
  if (!text || loadingChat.value) return;

  loadingChat.value = true;
  emit("error", "");
  latestAnswer.value = "";

  try {
    const data = await sendChat(text);
    latestAnswer.value = data.answer || "No response from model.";
  } catch (error) {
    emit("error", error.message);
  } finally {
    loadingChat.value = false;
  }
};
</script>

<template>
  <section class="card">
    <h2>2) Chat With LLM</h2>
    <div class="chat-row">
      <input
        v-model="question"
        class="chat-input"
        placeholder="Ask a question about your uploaded content..."
        @keyup.enter="submitQuestion"
      />
      <button class="primary" :disabled="loadingChat" @click="submitQuestion">
        {{ loadingChat ? "Sending..." : "Send" }}
      </button>
    </div>
    <div v-if="latestAnswer" class="answer-box">
      <h3>Latest Response</h3>
      <p>{{ latestAnswer }}</p>
    </div>
  </section>
</template>

<style scoped>
.chat-row {
  display: flex;
  gap: 10px;
}

.chat-input {
  flex: 1;
  padding: 10px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  font-size: 14px;
}

.primary {
  border: 1px solid #2563eb;
  background: #2563eb;
  color: #ffffff;
  border-radius: 8px;
  padding: 10px 14px;
  cursor: pointer;
}

.primary:disabled {
  opacity: 0.65;
  cursor: not-allowed;
}

.answer-box {
  margin-top: 12px;
  padding: 12px;
  border-radius: 8px;
  background: #f9fafb;
  border: 1px solid #e5e7eb;
}

.answer-box h3 {
  margin: 0 0 8px;
}

.answer-box p {
  margin: 0;
  white-space: pre-wrap;
}
</style>
