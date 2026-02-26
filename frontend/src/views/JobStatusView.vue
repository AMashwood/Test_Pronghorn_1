<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import api from '@/services/api';

const route = useRoute();
const router = useRouter();
const job_id = route.params.job_id;

const jobStatus = ref(null);
const errorMessage = ref('');
const isLoading = ref(true);
let pollInterval = null;

const fetchJobStatus = async () => {
  try {
    const response = await api.get(`/profiles/${job_id}`);
    jobStatus.value = response.data;
    if (jobStatus.value.status === 'succeeded' || jobStatus.value.status === 'failed') {
      stopPolling();
      if (jobStatus.value.status === 'succeeded' && jobStatus.value.profile_id) {
        router.push({ name: 'profile-results', params: { profile_id: jobStatus.value.profile_id } });
      }
    }
  } catch (error) {
    console.error('Error fetching job status:', error);
    errorMessage.value = error.response?.data?.detail || 'Failed to fetch job status.';
    stopPolling();
  } finally {
    isLoading.value = false;
  }
};

const startPolling = () => {
  stopPolling(); // Ensure no duplicate intervals
  pollInterval = setInterval(fetchJobStatus, 3000); // Poll every 3 seconds
};

const stopPolling = () => {
  if (pollInterval) {
    clearInterval(pollInterval);
    pollInterval = null;
  }
};

onMounted(() => {
  fetchJobStatus();
  startPolling();
});

onUnmounted(() => {
  stopPolling();
});
</script>

<template>
  <div class="job-status-view">
    <h1>Job Status for ID: {{ job_id }}</h1>

    <div v-if="isLoading" class="loading-message">
      <p>Loading job status...</p>
    </div>

    <div v-else-if="errorMessage" class="error-message">
      <p>{{ errorMessage }}</p>
      <button @click="router.push('/')">Go to Home</button>
    </div>

    <div v-else-if="jobStatus">
      <div class="status-card">
        <p><strong>Status:</strong> <span :class="['status', jobStatus.status]">{{ jobStatus.status }}</span></p>
        <p v-if="jobStatus.started_at"><strong>Started At:</strong> {{ new Date(jobStatus.started_at).toLocaleString() }}</p>
        <p v-if="jobStatus.finished_at"><strong>Finished At:</strong> {{ new Date(jobStatus.finished_at).toLocaleString() }}</p>
        <p v-if="jobStatus.profile_id"><strong>Profile ID:</strong> {{ jobStatus.profile_id }}</p>
        <p v-if="jobStatus.error_message"><strong>Error:</strong> {{ jobStatus.error_message }}</p>

        <div v-if="jobStatus.status === 'succeeded'" class="action-buttons">
          <button @click="router.push({ name: 'profile-results', params: { profile_id: jobStatus.profile_id } })">
            View Profile Results
          </button>
        </div>
        <div v-else-if="jobStatus.status === 'failed'" class="action-buttons">
          <p>The job failed. Please check the error message or try again.</p>
          <button @click="router.push('/submit')">Submit New Job</button>
        </div>
        <div v-else class="action-buttons">
          <p>Job is currently {{ jobStatus.status }}. This page will update automatically.</p>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.job-status-view {
  max-width: 700px;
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

.loading-message,
.error-message {
  text-align: center;
  padding: 1rem;
  border-radius: 4px;
  margin-bottom: 1rem;
}

.loading-message {
  background-color: #e0f7fa;
  color: #00796b;
}

.error-message {
  background-color: #ffebee;
  color: #c62828;
}

.status-card {
  padding: 1.5rem;
  border: 1px solid var(--color-border);
  border-radius: 8px;
  background-color: var(--color-background);
}

.status-card p {
  margin-bottom: 0.75rem;
  font-size: 1.1rem;
  color: var(--color-text);
}

.status {
  font-weight: bold;
  padding: 0.2em 0.5em;
  border-radius: 4px;
  text-transform: uppercase;
  font-size: 0.9em;
}

.status.queued {
  background-color: #ffecb3;
  color: #ff8f00;
}

.status.running {
  background-color: #bbdefb;
  color: #1976d2;
}

.status.succeeded {
  background-color: #c8e6c9;
  color: #2e7d32;
}

.status.failed {
  background-color: #ffcdd2;
  color: #d32f2f;
}

.action-buttons {
  margin-top: 1.5rem;
  text-align: center;
}

.action-buttons button {
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 4px;
  background-color: hsla(160, 100%, 37%, 1);
  color: white;
  font-size: 1rem;
  font-weight: bold;
  cursor: pointer;
  transition: background-color 0.3s ease;
}

.action-buttons button:hover {
  background-color: hsla(160, 100%, 37%, 0.8);
}
</style>