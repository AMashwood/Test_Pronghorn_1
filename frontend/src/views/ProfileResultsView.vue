<script setup>
import { ref, onMounted } from 'vue';
import { useRoute } from 'vue-router';
import api from '@/services/api';

const route = useRoute();
const profile_id = route.params.profile_id;

const profileResult = ref(null);
const errorMessage = ref('');
const isLoading = ref(true);

const fetchProfileResults = async () => {
  try {
    const response = await api.get(`/profiles/${profile_id}/results`);
    profileResult.value = response.data;
  } catch (error) {
    console.error('Error fetching profile results:', error);
    errorMessage.value = error.response?.data?.detail || 'Failed to fetch profile results.';
  } finally {
    isLoading.value = false;
  }
};

const downloadReport = async () => {
  try {
    const response = await api.get(`/profiles/${profile_id}/report?format=json`, {
      responseType: 'blob', // Important for downloading files
    });
    const blob = new Blob([response.data], { type: 'application/json' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = `profile_${profile_id}.json`;
    link.click();
    URL.revokeObjectURL(link.href);
  } catch (error) {
    console.error('Error downloading report:', error);
    errorMessage.value = error.response?.data?.detail || 'Failed to download report.';
  }
};

onMounted(() => {
  fetchProfileResults();
});
</script>

<template>
  <div class="profile-results-view">
    <h1>Data Profile Results for ID: {{ profile_id }}</h1>

    <div v-if="isLoading" class="loading-message">
      <p>Loading profile results...</p>
    </div>

    <div v-else-if="errorMessage" class="error-message">
      <p>{{ errorMessage }}</p>
    </div>

    <div v-else-if="profileResult" class="profile-content">
      <div class="summary-section card">
        <h2>Dataset Summary</h2>
        <p><strong>Dataset Name:</strong> {{ profileResult.dataset_name }}</p>
        <p><strong>Generated At:</strong> {{ new Date(profileResult.generated_at).toLocaleString() }}</p>
        <p><strong>Row Count:</strong> {{ profileResult.row_count }}</p>
        <p><strong>Column Count:</strong> {{ profileResult.column_count }}</p>
        <p><strong>Duplicate Rows:</strong> {{ profileResult.duplicate_rows }}</p>
        <p v-if="profileResult.source_info"><strong>Source Type:</strong> {{ profileResult.source_info.type }}</p>
        <button @click="downloadReport" class="download-button">Download JSON Report</button>
      </div>

      <div class="columns-section">
        <h2>Column Statistics</h2>
        <div v-for="(stats, colName) in profileResult.columns" :key="colName" class="column-card card">
          <h3>{{ colName }}</h3>
          <p><strong>Type:</strong> {{ stats.type }}</p>
          <p><strong>Completeness:</strong> {{ (stats.completeness * 100).toFixed(2) }}%</p>
          <p><strong>Unique Count:</strong> {{ stats.unique_count }}</p>
          <div v-if="stats.top_k_values">
            <strong>Top Values:</strong>
            <ul>
              <li v-for="(value, key) in stats.top_k_values" :key="key">{{ key }}: {{ value }}</li>
            </ul>
          </div>
          <div v-if="stats.mean !== undefined">
            <p><strong>Mean:</strong> {{ stats.mean?.toFixed(2) }}</p>
            <p><strong>Std Dev:</strong> {{ stats.std?.toFixed(2) }}</p>
            <p><strong>Median:</strong> {{ stats.median?.toFixed(2) }}</p>
            <p><strong>Min:</strong> {{ stats.min }}</p>
            <p><strong>Max:</strong> {{ stats.max }}</p>
            <p><strong>Outliers:</strong> {{ stats.outliers }}</p>
          </div>
          <div v-if="stats.date_range">
            <p><strong>Date Range:</strong> {{ stats.date_range.min }} to {{ stats.date_range.max }}</p>
          </div>
        </div>
      </div>

      <div v-if="profileResult.data_quality_issues && profileResult.data_quality_issues.length > 0" class="issues-section card">
        <h2>Data Quality Issues</h2>
        <ul>
          <li v-for="(issue, index) in profileResult.data_quality_issues" :key="index" :class="['issue-item', issue.severity]">
            <strong>Rule:</strong> {{ issue.rule_name }} <span class="severity">({{ issue.severity }})</span><br/>
            <strong>Description:</strong> {{ issue.description }}<br/>
            <span v-if="issue.column"><strong>Column:</strong> {{ issue.column }}</span>
          </li>
        </ul>
      </div>

      <div v-if="profileResult.recommendations && profileResult.recommendations.length > 0" class="recommendations-section card">
        <h2>Recommendations</h2>
        <ul>
          <li v-for="(rec, index) in profileResult.recommendations" :key="index">
            <strong>Column:</strong> {{ rec.column }}<br/>
            <strong>Action:</strong> {{ rec.action }}<br/>
            <strong>Reason:</strong> {{ rec.reason }}
          </li>
        </ul>
      </div>
    </div>
  </div>
</template>

<style scoped>
.profile-results-view {
  max-width: 1000px;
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

.profile-content > div {
  margin-bottom: 2rem;
}

.card {
  background-color: var(--color-background);
  border: 1px solid var(--color-border);
  border-radius: 8px;
  padding: 1.5rem;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.summary-section h2,
.columns-section h2,
.issues-section h2,
.recommendations-section h2 {
  color: var(--color-heading);
  margin-bottom: 1rem;
  border-bottom: 1px solid var(--color-border);
  padding-bottom: 0.5rem;
}

.summary-section p {
  margin-bottom: 0.5rem;
}

.download-button {
  margin-top: 1rem;
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 4px;
  background-color: #42b983; /* Vue green */
  color: white;
  font-size: 1rem;
  font-weight: bold;
  cursor: pointer;
  transition: background-color 0.3s ease;
}

.download-button:hover {
  background-color: #369f78;
}

.columns-section {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1.5rem;
}

.column-card h3 {
  color: var(--vt-c-indigo);
  margin-bottom: 0.75rem;
  border-bottom: 1px dashed var(--color-border);
  padding-bottom: 0.5rem;
}

.column-card p,
.column-card li {
  font-size: 0.95rem;
  line-height: 1.4;
  margin-bottom: 0.3rem;
}

.column-card ul {
  list-style-type: disc;
  padding-left: 20px;
  margin-top: 0.5rem;
}

.issues-section ul,
.recommendations-section ul {
  list-style-type: none;
  padding: 0;
}

.issue-item,
.recommendations-section li {
  background-color: var(--color-background-soft);
  border: 1px solid var(--color-border);
  border-radius: 6px;
  padding: 1rem;
  margin-bottom: 0.75rem;
  font-size: 0.95rem;
}

.issue-item.warning {
  border-left: 5px solid orange;
}

.issue-item.error {
  border-left: 5px solid red;
}

.severity {
  font-weight: bold;
  text-transform: capitalize;
}
</style>