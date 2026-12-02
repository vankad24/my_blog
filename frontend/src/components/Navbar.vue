<script setup>
import { computed, ref, watch, onMounted, onBeforeUnmount } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
const router = useRouter()
const route = useRoute()

const isLoggedIn = computed(() => authStore.isAuthenticated)
const currentUser = computed(() => authStore.user)
const isModerator = computed(() => authStore.isModerator)

const mobileMenuOpen = ref(false)

function toggleMobileMenu() {
  mobileMenuOpen.value = !mobileMenuOpen.value
}

function closeMobileMenu() {
  mobileMenuOpen.value = false
}

// Закрываем меню при переходе на другую страницу
watch(() => route.fullPath, closeMobileMenu)

function handleKeydown(event) {
  if (event.key === 'Escape') closeMobileMenu()
}

onMounted(() => window.addEventListener('keydown', handleKeydown))
onBeforeUnmount(() => window.removeEventListener('keydown', handleKeydown))

function handleLogout() {
  closeMobileMenu()
  authStore.logout()
  router.push('/')
}
</script>

<template>
  <nav class="bg-white shadow-sm border-b border-gray-200 sticky top-0 z-50">
    <div class="max-w-5xl mx-auto px-4">
      <div class="flex justify-between items-center h-16 gap-2">
        <!-- Logo -->
        <router-link to="/" class="flex items-center min-w-0" @click="closeMobileMenu">
          <span class="logo font-bold text-primary-600 truncate">Блог молочка🥛</span>
        </router-link>

        <!-- Navigation (desktop) -->
        <div class="hidden lg:flex items-center space-x-4">
          <router-link to="/" class="nav-link" :class="{ 'is-active': route.name === 'Home' }">
            Главная
          </router-link>

          <template v-if="isLoggedIn">
            <router-link to="/create" class="nav-link" :class="{ 'is-active': route.name === 'CreatePost' }">
              Написать
            </router-link>
            <router-link to="/liked" class="nav-link" :class="{ 'is-active': route.name === 'LikedPosts' }">
              Избранное
            </router-link>
            <router-link
              v-if="isModerator"
              to="/moderation"
              class="nav-link"
              :class="{ 'is-active': route.name === 'Moderation' }"
            >
              Модерация
            </router-link>
            <router-link
              v-if="currentUser"
              :to="{ name: 'Profile', params: { login: currentUser.login } }"
              class="nav-link"
              :class="{ 'is-active': route.name === 'Profile' }"
            >
              Профиль
            </router-link>
            <button
              @click="handleLogout"
              class="btn-secondary text-sm"
            >
              Выйти
            </button>
          </template>
          <template v-else>
            <router-link to="/login" class="btn-secondary text-sm">Войти</router-link>
            <router-link to="/register" class="btn-primary text-sm">Регистрация</router-link>
          </template>
        </div>

        <!-- Hamburger (mobile) -->
        <button
          type="button"
          class="lg:hidden inline-flex items-center justify-center shrink-0 w-10 h-10 -mr-1 rounded-lg text-gray-600 hover:bg-gray-100 active:bg-gray-200 transition-colors"
          :aria-expanded="mobileMenuOpen"
          aria-label="Меню"
          @click="toggleMobileMenu"
        >
          <svg v-if="!mobileMenuOpen" class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16" />
          </svg>
          <svg v-else class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>
    </div>

    <!-- Mobile menu -->
    <transition name="mobile-menu">
      <div
        v-if="mobileMenuOpen"
        class="lg:hidden absolute inset-x-0 top-full bg-white border-b border-gray-200 shadow-lg"
        @click="closeMobileMenu"
      >
        <div class="max-w-5xl mx-auto px-4 py-3 space-y-1">
          <router-link
            to="/"
            class="mobile-link"
            :class="{ 'is-active': route.name === 'Home' }"
          >
            Главная
          </router-link>

          <template v-if="isLoggedIn">
            <router-link
              to="/create"
              class="mobile-link"
              :class="{ 'is-active': route.name === 'CreatePost' }"
            >
              Написать
            </router-link>
            <router-link
              to="/liked"
              class="mobile-link"
              :class="{ 'is-active': route.name === 'LikedPosts' }"
            >
              Избранное
            </router-link>
            <router-link
              v-if="isModerator"
              to="/moderation"
              class="mobile-link"
              :class="{ 'is-active': route.name === 'Moderation' }"
            >
              Модерация
            </router-link>
            <router-link
              v-if="currentUser"
              :to="{ name: 'Profile', params: { login: currentUser.login } }"
              class="mobile-link"
              :class="{ 'is-active': route.name === 'Profile' }"
            >
              Профиль
            </router-link>

            <div class="pt-2 mt-2 border-t border-gray-100">
              <button
                type="button"
                class="mobile-link mobile-logout w-full text-left"
                @click="handleLogout"
              >
                Выйти
              </button>
            </div>
          </template>

          <template v-else>
            <router-link to="/login" class="mobile-link">Войти</router-link>
            <router-link to="/register" class="mobile-link mobile-register">Регистрация</router-link>
          </template>
        </div>
      </div>
    </transition>
  </nav>

  <!-- Затемнение под мобильным меню -->
  <transition name="fade">
    <div
      v-if="mobileMenuOpen"
      class="lg:hidden fixed inset-0 z-40 bg-gray-900/20"
      @click="closeMobileMenu"
    ></div>
  </transition>
</template>

<style scoped>
.logo {
  font-size: clamp(1.05rem, 0.9rem + 1vw, 1.5rem);
}

.nav-link {
  @apply text-gray-600 hover:text-primary-600 px-3 py-2 text-sm font-medium transition-colors border-b-2 border-transparent;
}

.nav-link.is-active {
  @apply text-primary-600 border-b-2 border-primary-600;
}

.mobile-link {
  @apply block px-3 py-2.5 rounded-lg text-base font-medium text-gray-700 hover:bg-gray-50 hover:text-primary-600 transition-colors;
}

.mobile-link.is-active {
  @apply text-primary-600 bg-primary-50;
}

.mobile-register {
  @apply text-primary-600 font-semibold;
}

.mobile-logout {
  @apply text-red-600 hover:bg-red-50 hover:text-red-700;
}

.btn-primary {
  @apply bg-primary-600 text-white px-4 py-2 rounded-lg hover:bg-primary-700 transition-colors font-medium;
}
.btn-secondary {
  @apply text-gray-600 border border-gray-300 px-4 py-2 rounded-lg hover:bg-gray-50 transition-colors font-medium;
}

.mobile-menu-enter-active,
.mobile-menu-leave-active {
  transition: opacity 0.2s ease, transform 0.2s ease;
}

.mobile-menu-enter-from,
.mobile-menu-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
