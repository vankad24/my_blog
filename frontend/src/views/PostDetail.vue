<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { usePostsStore } from '@/stores/posts'
import { useAuthStore } from '@/stores/auth'
import PostWithComments from '@/components/PostWithComments.vue'

const route = useRoute()
const router = useRouter()
const postsStore = usePostsStore()
const authStore = useAuthStore()

const loading = ref(true)
const post = ref(null)

const isAuthor = computed(() => {
  if (!authStore.user || !post.value) return false
  const authorLogin = post.value.author?.login || post.value.author_login
  return Boolean(authorLogin) && authStore.user.login === authorLogin
})

onMounted(async () => {
  try {
    await postsStore.fetchPost(route.params.id)
    post.value = postsStore.currentPost
    await countView()
  } finally {
    loading.value = false
  }
})

async function countView() {
  if (!post.value) return
  try {
    const data = await postsStore.registerPostView(post.value.id)
    if (typeof data.views === 'number') {
      post.value.views = data.views
    }
  } catch {
    // Счётчик просмотров не критичен
  }
}

async function handleLike() {
  if (!authStore.isAuthenticated) {
    router.push('/login')
    return
  }
  const result = await postsStore.likePost(post.value.id)
  post.value.likes_count = result.likes_count
  post.value.is_liked = result.liked
}

async function handleDelete() {
  await postsStore.deletePost(post.value.id)
  router.push('/')
}
</script>

<template>
  <div>
    <div v-if="loading" class="animate-pulse space-y-4">
      <div class="h-8 bg-gray-200 rounded w-3/4"></div>
      <div class="h-4 bg-gray-200 rounded w-1/4"></div>
      <div class="h-64 bg-gray-200 rounded"></div>
    </div>

    <div v-else-if="post">
      <PostWithComments
        :post="post"
        :is-author="isAuthor"
        :on-edit="(id) => router.push({ name: 'EditPost', params: { id } })"
        :on-delete="handleDelete"
        @like="handleLike"
      />
    </div>

    <div v-else class="text-center py-12">
      <p class="text-gray-500 text-lg">Пост не найден</p>
      <router-link to="/" class="text-primary-600 hover:underline mt-2 inline-block">Вернуться на главную</router-link>
    </div>
  </div>
</template>
