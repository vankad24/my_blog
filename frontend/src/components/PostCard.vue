<script setup>
import { computed, ref } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { usePostsStore } from '@/stores/posts'
import MarkdownPreview from '@/components/MarkdownPreview.vue'
import TagChip from '@/components/TagChip.vue'
import { formatRelativeDate } from '@/utils/formatDate'

// Количество строк превью перед сворачиванием
const PREVIEW_LINES = 14
const LINE_HEIGHT = 24 // px, стандартный line-height для body

const props = defineProps({
  post: {
    type: Object,
    required: true,
  },
  isAuthor: {
    type: Boolean,
    default: false,
  },
  onEdit: {
    type: Function,
    default: null,
  },
  onDelete: {
    type: Function,
    default: null,
  },
})

const emit = defineEmits(['like'])
const authStore = useAuthStore()
const postsStore = usePostsStore()
const expanded = ref(false)
const viewCounted = ref(false)
const copied = ref(false)
const shareTooltip = ref(false)
const showCopied = ref(false)

const authorName = computed(() => props.post.author_name || props.post.author?.name || props.post.author_login)
const authorLogin = computed(() => props.post.author_login || props.post.author?.login)
const isLiked = computed(() => props.post.is_liked)
const likesCount = computed(() => props.post.likes_count)
const viewsCount = computed(() =>
  Number(props.post.views || 0).toLocaleString('ru-RU')
)

const postUrl = computed(() => window.location.origin + `/post/${props.post.id}`)

const contentMaxHeight = computed(() => {
  if (expanded.value) return 'none'
  return `${PREVIEW_LINES * LINE_HEIGHT}px`
})

function toggleExpand() {
  expanded.value = !expanded.value
  if (expanded.value) {
    countView()
  }
}

async function countView() {
  if (viewCounted.value) return
  viewCounted.value = true
  try {
    const data = await postsStore.registerPostView(props.post.id)
    if (typeof data.views === 'number') {
      props.post.views = data.views
    }
  } catch {
    // Счётчик просмотров не должен мешать чтению поста
  }
}

async function sharePost() {
  try {
    await navigator.clipboard.writeText(postUrl.value)
  } catch {
    const input = document.createElement('input')
    input.value = postUrl.value
    document.body.appendChild(input)
    input.select()
    document.execCommand('copy')
    document.body.removeChild(input)
  }
  showCopied.value = true
  shareTooltip.value = false
  setTimeout(() => {
    showCopied.value = false
  }, 2000)
}

function formatDate(dateStr) {
  return formatRelativeDate(dateStr)
}

function handleLike() {
  if (authStore.isAuthenticated) {
    emit('like', props.post.id)
  }
}

function handleDelete() {
  if (confirm('Удалить пост?')) {
    props.onDelete?.(props.post.id)
  }
}
</script>

<template>
  <article class="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden hover:shadow-md transition-shadow">
    <div class="p-6">
      <!-- Status badge -->
      <div class="mb-3" v-if="post.status !== 'published'">
        <span
          v-if="post.status === 'draft'"
          class="inline-block bg-yellow-50 text-yellow-700 text-xs font-medium px-2.5 py-1 rounded-full"
        >
          Черновик
        </span>
        <span
          v-else-if="post.status === 'moderation'"
          class="inline-block bg-orange-50 text-orange-700 text-xs font-medium px-2.5 py-1 rounded-full"
        >
          На модерации
        </span>
      </div>

      <div class="flex items-start justify-end gap-4">
        <div v-if="isAuthor" class="flex items-center gap-1 shrink-0">
          <router-link
            :to="{ name: 'EditPost', params: { id: post.id } }"
            class="text-gray-400 hover:text-primary-600 transition-colors"
          >
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
            </svg>
          </router-link>
          <button
            @click="handleDelete"
            class="text-gray-400 hover:text-red-500 transition-colors"
          >
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
            </svg>
          </button>
        </div>
      </div>

      <!-- Content preview -->
      <div class="mb-4">
        <!-- Visible preview -->
        <div
          v-if="!expanded"
          class="overflow-hidden relative"
          :style="{ maxHeight: contentMaxHeight }"
        >
          <MarkdownPreview :markdown="post.content" />
          <!-- Gradient overlay -->
          <div
            class="absolute bottom-0 left-0 right-0 h-12 bg-gradient-to-t from-white to-transparent pointer-events-none"
          ></div>
        </div>

        <!-- Full content -->
        <div v-if="expanded">
          <MarkdownPreview :markdown="post.content" />
        </div>

        <!-- Toggle button -->
        <button
          @click="toggleExpand"
          class="text-primary-600 hover:text-primary-700 text-sm font-medium mt-2 inline-flex items-center gap-1 transition-colors"
        >
          <span>{{ expanded ? 'Свернуть' : 'Развернуть' }}</span>
          <svg
            class="w-4 h-4 transition-transform"
            :class="{ 'rotate-180': expanded }"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
          </svg>
        </button>
      </div>

      <!-- Tags -->
      <div v-if="post.tags?.length" class="flex flex-wrap gap-2 mb-4">
        <TagChip
          v-for="tag in post.tags"
          :key="tag.id"
          :name="tag.name"
          :to="{ name: 'Home', query: { tag: tag.id } }"
        />
      </div>

      <!-- Meta -->
      <div class="flex flex-wrap items-center justify-between gap-x-4 gap-y-2 text-sm text-gray-500">
        <div class="flex items-center space-x-4">
          <router-link
            :to="{ name: 'Profile', params: { login: authorLogin } }"
            class="hover:text-primary-600"
          >
            {{ authorName }}
          </router-link>
          <span>{{ formatDate(post.published_at || post.created_at) }}</span>
        </div>

        <!-- Slot для дополнительного действия по центру (например, кнопки комментариев) -->
        <div v-if="$slots['meta-center']" class="flex justify-center">
          <slot name="meta-center" />
        </div>
        <div class="flex items-center space-x-4">
          <!-- Views -->
          <div class="relative group">
            <span class="flex items-center space-x-1">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
              </svg>
              <span>{{ viewsCount }}</span>
            </span>
            <span class="absolute -top-8 left-1/2 -translate-x-1/2 px-2 py-1 bg-gray-800 text-white text-xs rounded opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap">
              Просмотры
            </span>
          </div>

          <!-- Like -->
          <div class="relative group">
            <button
              @click="handleLike"
              class="flex items-center space-x-1 transition-colors"
              :class="isLiked ? 'text-red-500' : 'hover:text-red-500'"
            >
              <svg
                class="w-4 h-4"
                :fill="isLiked ? 'currentColor' : 'none'"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  stroke-width="2"
                  d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z"
                />
              </svg>
              <span>{{ likesCount || 0 }}</span>
            </button>
            <span class="absolute -top-8 left-1/2 -translate-x-1/2 px-2 py-1 bg-gray-800 text-white text-xs rounded opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap">
              Нравится
            </span>
          </div>

          <!-- Share -->
          <div class="relative group flex">
            <button
              @click="sharePost"
              class="text-gray-500 hover:text-primary-600 transition-colors"
            >
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8.684 13.342C8.886 12.938 9 12.482 9 12c0-.482-.114-.938-.316-1.342m0 2.684a3 3 0 110-2.684m0 2.684l6.632 3.316m-6.632-6l6.632-3.316m0 0a3 3 0 105.367-2.684 3 3 0 00-5.367 2.684zm0 9.316a3 3 0 105.368 2.684 3 3 0 00-5.368-2.684z" />
              </svg>
            </button>
            <span class="absolute -top-8 right-0 px-2 py-1 bg-gray-800 text-white text-xs rounded opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap">
              Поделиться
            </span>
            <!-- Copied tooltip -->
            <span
              v-show="showCopied"
              class="absolute -top-8 right-0 px-2 py-1 bg-primary-600 text-white text-xs rounded whitespace-nowrap"
            >
              Скопировано!
            </span>
          </div>
        </div>
      </div>
    </div>
  </article>
</template>