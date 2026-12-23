// This file is imported by `main.js`
import { createRouter, createWebHistory } from 'vue-router';
import HomeView from '@/pages/HomeView.vue';

const router = createRouter({
	history: createWebHistory(import.meta.env.BASE_URL),
	routes: [
		{
			path: '/',
			name: 'home',
			component: HomeView,
		},
		{
			path: '/solo',
			name: 'solo',
			component: () => import('@/pages/SoloView.vue'),
		},
		{
			path: '/coop',
			name: 'coop',
			component: () => import('@/pages/CoopView.vue'),
		},
		{
			path: '/apidocs',
			name: 'apidocs',
			beforeEnter() {
				window.location.href = 'http://backend:5001/apidocs';
			},
		},
	],
});

export default router;
