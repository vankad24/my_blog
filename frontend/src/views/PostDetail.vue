<script setup>
import { ref, computed, nextTick, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { usePostsStore } from '@/stores/posts'
import { useAuthStore } from '@/stores/auth'
import CommentForm from '@/components/CommentForm.vue'
import PostCard from '@/components/PostCard.vue'
import MarkdownPreview from '@/components/MarkdownPreview.vue'
import { formatRelativeDate } from '@/utils/formatDate'

const route = useRoute()
const router = useRouter()
const postsStore = usePostsStore()
const authStore = useAuthStore()

const loading = ref(true)
const comments = ref([])
const post = ref(null)
const showCopied = ref(false)
const commentsOpen = ref(false)
const commentsSection = ref(null)

const isAuthor = computed(() => {
  if (!authStore.user || !post.value) return false
  const authorLogin = post.value.author?.login || post.value.author_login
  return Boolean(authorLogin) && authStore.user.login === authorLogin
})

const postAuthorLogin = computed(
  () => post.value?.author?.login || post.value?.author_login || null,
)

const totalComments = computed(() =>
  comments.value.reduce((sum, comment) => sum + 1 + (comment.replies?.length || 0), 0),
)

const commentsButtonLabel = computed(() => {
  if (commentsOpen.value) return 'Скрыть комментарии'
  if (totalComments.value > 0) return `Комментарии (${totalComments.value})`
  return 'Добавить комментарий'
})

async function toggleComments() {
  commentsOpen.value = !commentsOpen.value
  if (commentsOpen.value) {
    await nextTick()
    commentsSection.value?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }
}

function commentAuthorName(comment) {
  return comment.author_name || comment.author_login || 'Аноним'
}

function commentAuthorLogin(comment) {
  return comment.author_login || null
}

function isCommentByPostAuthor(comment) {
  return Boolean(postAuthorLogin.value) && commentAuthorLogin(comment) === postAuthorLogin.value
}

const AVATAR_COLORS = [
  'bg-rose-500',
  'bg-pink-500',
  'bg-fuchsia-500',
  'bg-violet-500',
  'bg-indigo-500',
  'bg-blue-500',
  'bg-sky-500',
  'bg-teal-500',
  'bg-emerald-500',
  'bg-amber-500',
  'bg-orange-500',
  'bg-cyan-600',
]

function avatarClass(login) {
  const key = login || 'anonymous'
  let hash = 0
  for (let i = 0; i < key.length; i += 1) {
    hash = (hash * 31 + key.charCodeAt(i)) % 100000
  }
  return AVATAR_COLORS[hash % AVATAR_COLORS.length]
}

function avatarInitial(comment) {
  const source = comment.author_name || comment.author_login || '?'
  return source.trim().charAt(0).toUpperCase()
}

onMounted(async () => {
  try {
    await postsStore.fetchPost(route.params.id)
    post.value = postsStore.currentPost
    await countView()
    await loadComments()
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

async function loadComments() {
  try {
    const data = await postsStore.fetchComments(post.value.id)
    comments.value = data
  } catch (e) {
    comments.value = []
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

async function handleComment(data) {
  data.object_id = post.value.id
  await postsStore.createComment(data)
  await loadComments()
}

async function sharePost() {
  try {
    await navigator.clipboard.writeText(window.location.href)
  } catch {
    const input = document.createElement('input')
    input.value = window.location.href
    document.body.appendChild(input)
    input.select()
    document.execCommand('copy')
    document.body.removeChild(input)
  }
  showCopied.value = true
  setTimeout(() => { showCopied.value = false }, 2000)
}

function formatDate(dateStr) {
  return formatRelativeDate(dateStr)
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
      <!-- Post Card -->
      <PostCard
        :post="post"
        :is-author="isAuthor"
        :on-edit="(id) => router.push({ name: 'EditPost', params: { id } })"
        :on-delete="handleDelete"
        @like="handleLike"
      >
        <template #meta-center>
          <button
            type="button"
            @click="toggleComments"
            class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs font-medium text-gray-500 hover:bg-gray-100 hover:text-gray-700 transition-colors"
            :aria-expanded="commentsOpen"
          >
            <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.86 9.86 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z"
              />
            </svg>
            <span>{{ commentsButtonLabel }}</span>
            <svg
              class="w-3 h-3 transition-transform"
              :class="{ 'rotate-180': commentsOpen }"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
            </svg>
          </button>
        </template>
      </PostCard>

      <!-- Comments Section -->
      <transition name="comments">
        <div v-if="commentsOpen" ref="commentsSection" class="border-t border-gray-100 p-8 mt-6 scroll-mt-24">
          <h2 class="text-xl font-bold text-gray-900 mb-6">
            Комментарии
            <span v-if="totalComments" class="text-gray-500 text-base font-normal">({{ totalComments }})</span>
          </h2>

          <CommentForm :post-id="post.id" @submitted="handleComment" />

          <div v-if="!comments.length" class="mt-8 text-center py-10">
            <svg class="w-12 h-12 mx-auto text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="1.5"
                d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.86 9.86 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z"
              />
            </svg>
            <p class="text-gray-500 mt-3">Пока нет комментариев. Будьте первым!</p>
          </div>

          <div v-else class="mt-8 space-y-6">
            <div v-for="comment in comments" :key="comment.id" class="flex gap-3">
              <!-- Avatar -->
              <div
                class="shrink-0 w-10 h-10 rounded-full flex items-center justify-center text-white font-semibold text-sm select-none"
                :class="avatarClass(comment.author_login)"
              >
                {{ avatarInitial(comment) }}
              </div>

              <div class="flex-1 min-w-0">
                <!-- Comment body -->
                <div class="bg-white rounded-2xl rounded-tl-sm px-4 py-3 border border-gray-200 shadow-sm">
                  <div class="flex flex-wrap items-center gap-x-2 gap-y-1 mb-1.5">
                    <router-link
                      v-if="commentAuthorLogin(comment)"
                      :to="{ name: 'Profile', params: { login: commentAuthorLogin(comment) } }"
                      class="font-semibold text-sm text-gray-900 hover:text-primary-600 transition-colors"
                    >
                      {{ commentAuthorName(comment) }}
                    </router-link>
                    <span v-else class="font-semibold text-sm text-gray-900">
                      {{ commentAuthorName(comment) }}
                    </span>

                    <span
                      v-if="isCommentByPostAuthor(comment)"
                      class="inline-block bg-primary-50 text-primary-700 text-[11px] font-medium px-2 py-0.5 rounded-full"
                    >
                      автор
                    </span>

                    <span class="text-xs text-gray-400">{{ formatDate(comment.created_at) }}</span>
                  </div>
                  <div class="text-sm text-gray-700">
                    <MarkdownPreview :markdown="comment.body" />
                  </div>
                </div>

                <!-- Replies -->
                <div
                  v-if="comment.replies?.length"
                  class="mt-3 space-y-3 pl-4 border-l-2 border-gray-100"
                >
                  <div v-for="reply in comment.replies" :key="reply.id" class="flex gap-2.5">
                    <div
                      class="shrink-0 w-8 h-8 rounded-full flex items-center justify-center text-white font-semibold text-xs select-none"
                      :class="avatarClass(reply.author_login)"
                    >
                      {{ avatarInitial(reply) }}
                    </div>

                    <div class="flex-1 min-w-0">
                      <div class="bg-gray-50 rounded-2xl rounded-tl-sm px-3.5 py-2.5 border border-gray-100">
                        <div class="flex flex-wrap items-center gap-x-2 gap-y-1 mb-1">
                          <router-link
                            v-if="commentAuthorLogin(reply)"
                            :to="{ name: 'Profile', params: { login: commentAuthorLogin(reply) } }"
                            class="font-semibold text-xs text-gray-900 hover:text-primary-600 transition-colors"
                          >
                            {{ commentAuthorName(reply) }}
                          </router-link>
                          <span v-else class="font-semibold text-xs text-gray-900">
                            {{ commentAuthorName(reply) }}
                          </span>

                          <span
                            v-if="isCommentByPostAuthor(reply)"
                            class="inline-block bg-primary-50 text-primary-700 text-[11px] font-medium px-2 py-0.5 rounded-full"
                          >
                            автор
                          </span>

                          <span class="text-xs text-gray-400">{{ formatDate(reply.created_at) }}</span>
                        </div>
                        <div class="text-sm text-gray-700">
                          <MarkdownPreview :markdown="reply.body" />
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </transition>
    </div>

    <div v-else class="text-center py-12">
      <p class="text-gray-500 text-lg">Пост не найден</p>
      <router-link to="/" class="text-primary-600 hover:underline mt-2 inline-block">Вернуться на главную</router-link>
    </div>
  </div>
</template>

<style scoped>
.comments-enter-active,
.comments-leave-active {
  transition: opacity 0.25s ease, transform 0.25s ease;
}

.comments-enter-from,
.comments-leave-to {
  opacity: 0;
  transform: translateY(-8px);
}
</style>