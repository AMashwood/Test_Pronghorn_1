<script setup>
import { ref, onMounted } from 'vue';
import api from '@/services/api';
import { useRouter } from 'vue-router';

const router = useRouter();
const datasets = ref([]);
const errorMessage = ref('');
const isLoading = ref(true);

const fetchDatasets = async () => {
  try {
    const response = await api.get('/datasets');
    datasets.value = response.data;
  } catch (error) {
    console.error('Error fetching datasets:', error);
    errorMessage.value = error.response?.data?.detail || 'Failed to fetch datasets.';
  } finally {
    isLoading.value = false;
  }
};

const viewProfile = (profile_id) => {
  if (profile_id) {
    router.push({ name: 'profile-results', params: { profile_id } });
  } else {
    alert('No latest profile available for this dataset.');
  }
};

onMounted(() => {
  fetchDatasets();
});
</script>

<template>
  <div class="datasets-view">
    <h1>Available Datasets</h1>

    <div v-if="isLoading" class="loading-message">
      <p>Loading datasets...</p>
    </div>

    <div v-else-if="errorMessage" class="error-message">
      <p>{{ errorMessage }}</p>
    </div>

    <div v-else-if="datasets.length > 0" class="datasets-list">
      <table>
        <thead>
          <tr>
            <th>Dataset Name</th>
            <th>Owner</th>
            <th>Last Profiled</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="dataset in datasets" :key="dataset.dataset_id">
            <td>{{ dataset.dataset_name }}</td>
            <td>{{ dataset.owner }}</td>
            <td>{{ dataset.last_profiled_at ? new Date(dataset.last_profiled_at).toLocaleString() : 'N/A' }}</td>
            <td>
              <button @click="viewProfile(dataset.latest_profile_id)" :disabled="!dataset.latest_profile_id">
                View Latest Profile
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-else class="no-datasets-message">
      <p>No datasets found. Submit a new profiling job to get started!</p>
      <button @click="router.push('/submit')">Submit New Job</button>
    </div>
  </div>
</template>

<style scoped>
.datasets-view {
  max-width: 900px;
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
.error-message,
.no-datasets-message {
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

.no-datasets-message {
  background-color: #fff3e0;
  color: #e65100;
}

.no-datasets-message button {
  margin-top: 1rem;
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

.no-datasets-message button:hover {
  background-color: hsla(160, 100%, 37%, 0.8);
}

.datasets-list table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 1.5rem;
}

.datasets-list th,
.datasets-list td {
  border: 1px solid var(--color-border);
  padding: 0.75rem;
  text-align: left;
}

.datasets-list th {
  background-color: var(--color-background-mute);
  font-weight: bold;
  color: var(--color-heading);
}

.datasets-list tr:nth-child(even) {
  background-color: var(--color-background-soft);
}

.datasets-list button {
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 4px;
  background-color: #007bff; /* Blue for action */
  color: white;
  cursor: pointer;
  transition: background-color 0.3s ease;
}

.datasets-list button:hover:not(:disabled) {
  background-color: #0056b3;
}

.datasets-list button:disabled {
  background-color: #cccccc;
  cursor: not-allowed;
}
</style>