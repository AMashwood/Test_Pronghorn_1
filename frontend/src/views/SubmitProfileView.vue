<script setup>
import { ref } from 'vue';
import api from '@/services/api';
import { useRouter } from 'vue-router';

const router = useRouter();

const file = ref(null);
const url = ref('');
const options = ref('{}'); // JSON string for profiling options
const jobResponse = ref(null);
const errorMessage = ref('');
const isLoading = ref(false);

const handleFileUpload = (event) => {
  file.value = event.target.files[0];
};

const submitProfileJob = async () => {
  errorMessage.value = '';
  jobResponse.value = null;
  isLoading.value = true;

  const formData = new FormData();
  if (file.value) {
    formData.append('file', file.value);
  } else if (url.value) {
    formData.append('url', url.value);
  }
  formData.append('options', options.value);

  try {
    const response = await api.post('/profiles/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    jobResponse.value = response.data;
    router.push({ name: 'job-status', params: { job_id: response.data.job_id } });
  } catch (error) {
    console.error('Error submitting profile job:', error);
    errorMessage.value = error.response?.data?.detail || 'Failed to submit job.';
  } finally {
    isLoading.value = false;
  }
};
</script>

<template>
  <div class="submit-profile">
    <h1>Submit New Data Profile</h1>
    <form @submit.prevent="submitProfileJob" class="profile-form">
      <div class="form-group">
        <label for="file-upload">Upload CSV File:</label>
        <input type="file" id="file-upload" @change="handleFileUpload" accept=".csv" :disabled="!!url" />
      </div>

      <div class="form-group">
        <label for="url-input">Or provide a public URL to a CSV:</label>
        <input type="text" id="url-input" v-model="url" placeholder="e.g., http://example.com/data.csv" :disabled="!!file" />
      </div>

      <div class="form-group">
        <label for="options-json">Profiling Options (JSON):</label>
        <textarea id="options-json" v-model="options" rows="5"></textarea>
        <small>e.g., {'sample_rows': 1000, 'has_header': true}</small>
      </div>

      <button type="submit" :disabled="isLoading || (!file && !url)">
        <span v-if="isLoading">Submitting...</span>
        <span v-else>Submit Profile Job</span>
      </button>

      <p v-if="errorMessage" class="error-message">{{ errorMessage }}</p>
    </form>
  </div>
</template>

<style scoped>
.submit-profile {
  max-width: 600px;
  margin: 2rem auto;
  padding: 2rem;
  border: 1px solid var(--color-border);
  border-radius: 8px;
  background-color: var(--color-background-soft);
}

h1 {
  text-align: center;
  margin-bottom: 2rem;
  color: var(--color-heading);
}

.profile-form .form-group {
  margin-bottom: 1.5rem;
}

.profile-form label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: bold;
  color: var(--color-text);
}

.profile-form input[type="file"],
.profile-form input[type="text"],
.profile-form textarea {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid var(--color-border);
  border-radius: 4px;
  background-color: var(--color-background);
  color: var(--color-text);
  font-size: 1rem;
}

.profile-form input[type="file"]:disabled,
.profile-form input[type="text"]:disabled {
  background-color: var(--color-background-mute);
  cursor: not-allowed;
}

.profile-form textarea {
  resize: vertical;
  font-family: monospace;
}

.profile-form small {
  display: block;
  margin-top: 0.5rem;
  color: var(--vt-c-text-light-2);
  font-size: 0.85rem;
}

.profile-form button {
  width: 100%;
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 4px;
  background-color: hsla(160, 100%, 37%, 1);
  color: white;
  font-size: 1.1rem;
  font-weight: bold;
  cursor: pointer;
  transition: background-color 0.3s ease;
}

.profile-form button:hover:not(:disabled) {
  background-color: hsla(160, 100%, 37%, 0.8);
}

.profile-form button:disabled {
  background-color: #cccccc;
  cursor: not-allowed;
}

.error-message {
  color: red;
  margin-top: 1rem;
  text-align: center;
}
</style>