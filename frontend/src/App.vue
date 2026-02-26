<script setup>
import { RouterLink, RouterView } from 'vue-router'
</script>

<template>
  <header>
    <div class="wrapper">
      <nav>
<script setup>
import { RouterLink, RouterView } from 'vue-router'
import AuthManager from './components/AuthManager.vue';
</script>
        <RouterLink to="/submit">Submit Profile</RouterLink>
        <RouterLink to="/datasets">Datasets</RouterLink>
      </nav>
    </div>
  </header>

  <RouterView />
</template>

<style scoped>
  <RouterView />
  <AuthManager />
  line-height: 1.5;
  max-height: 100vh;
}

nav {
  width: 100%;
  font-size: 12px;
  text-align: center;
  margin-top: 2rem;
}

nav a.router-link-exact-active {
  color: var(--color-text);
}

nav a.router-link-exact-active:hover {
  background-color: transparent;
}

nav a {
  display: inline-block;
  padding: 0 1rem;
  border-left: 1px solid var(--color-border);
}

nav a:first-of-type {
  border: 0;
}
</style>
