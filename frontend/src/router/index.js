import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView
    },
    {
      path: '/submit',
      name: 'submit',
      // route level code-splitting
      // this generates a separate chunk (About.[hash].js) for this route
      // which is lazy-loaded when the route is visited.
      component: () => import('../views/SubmitProfileView.vue')
    },
    {
      path: '/datasets',
      name: 'datasets',
      component: () => import('../views/DatasetsView.vue')
    },
    {
      path: '/profile/:profile_id',
      name: 'profile-results',
      component: () => import('../views/ProfileResultsView.vue'),
      props: true
    },
    {
      path: '/job/:job_id',
      name: 'job-status',
      component: () => import('../views/JobStatusView.vue'),
      props: true
    }
  ]
})

export default router
