<script setup>
import { ref } from "vue";
import { uploadDocument } from "../api/client.js";

const emit = defineEmits(["error"]);

const uploadStatus = ref("");
const loadingUpload = ref(false);

const handleFileUpload = async (event) => {
  const file = event.target.files?.[0];
  if (!file) return;

  loadingUpload.value = true;
  uploadStatus.value = `Uploading ${file.name}...`;
  emit("error", "");

  try {
    const data = await uploadDocument(file);
    uploadStatus.value = `Indexed ${data.chunks_indexed} chunks from ${file.name}`;
  } catch (error) {
    uploadStatus.value = "";
    emit("error", error.message);
  } finally {
    loadingUpload.value = false;
    event.target.value = "";
  }
};
</script>

<template>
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
</template>

<style scoped>
.upload-label input[type="file"] {
  width: 100%;
}

.status {
  margin-top: 10px;
  color: #374151;
}
</style>
