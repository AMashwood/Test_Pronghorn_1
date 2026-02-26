<script setup>
import { ref, onMounted } from 'vue';

const apiKey = ref('');
const storedApiKey = ref('');

onMounted(() => {
  storedApiKey.value = localStorage.getItem('api_key') || '';
  apiKey.value = storedApiKey.value;
});

const saveApiKey = () => {
  localStorage.setItem('api_key', apiKey.value);
  storedApiKey.value = apiKey.value;
  alert('API Key saved!');
};

const clearApiKey = () => {
  localStorage.removeItem('api_key');
  apiKey.value = '';
  storedApiKey.value = '';
  alert('API Key cleared!');
};
</script>

<template>
  <div class="auth-manager">
    <h2>API Key Management</h2>
    <div class="api-key-input">
      <input type="password" v-model="apiKey" placeholder="Enter your API Key" />
      <button @click="saveApiKey">Save API Key</button>
      <button @click="clearApiKey" v-if="storedApiKey">Clear API Key</button>
    </div>
    <p v-if="storedApiKey">Current API Key: <span style="color: green;">Set</span></p>
    <p v-else>Current API Key: <span style="color: red;">Not Set</span></p>
  </div>
</template>

<style scoped>
.auth-manager {
  margin-top: 2rem;
  padding: 1rem;
  border: 1px solid var(--color-border);
  border-radius: 8px;
  background-color: var(--color-background-soft);
}

.api-key-input {
  display: flex;
  gap: 0.5rem;
  margin-top: 1rem;
}

.api-key-input input {
  flex-grow: 1;
  padding: 0.5rem;
  border: 1px solid var(--color-border);
  border-radius: 4px;
}

.api-key-input button {
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 4px;
  background-color: hsla(160, 100%, 37%, 1);
  color: white;
  cursor: pointer;
}

.api-key-input button:hover {
  background-color: hsla(160, 100%, 37%, 0.8);
}

p {
  margin-top: 1rem;
  font-size: 0.9rem;
}
</style>
