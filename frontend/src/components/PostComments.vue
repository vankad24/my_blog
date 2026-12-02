<script setup>
import { ref, computed, nextTick, onMounted } from 'vue'
import { usePostsStore } from '@/stores/posts'
import { useAuthStore } from '@/stores/auth'
import CommentForm from '@/components/CommentForm.vue'
import MarkdownPreview from '@/components/MarkdownPreview.vue'
import { formatRelativeDate } from '@/utils/formatDate'

const props = defineProps({
  postId: {
    type: Number,
    required: true,
  },
  postAuthorLogin: {
    type: String,
    default: null,
  },
})

const emit = defineEmits(['count'])

const postsStore = usePostsStore()
const authStore = useAuthStore()
const comments = ref([])
const loading = ref(true)
const editingComment = ref(null)
const formAnchor = ref(null)

const totalComments = computed(() =>
  comments.value.reduce((sum, comment) => sum + 1 + (comment.replies?.length || 0), 0),
)

onMounted(loadComments)

async function loadComments() {
  try {
    comments.value = await postsStore.fetchComments(props.postId)
  } catch {
    comments.value = []
  } finally {
    loading.value = false
    emit('count', totalComments.value)
  }
}

async function handleComment(data) {
  data.object_id = props.postId
  await postsStore.createComment(data)
  await loadComments()
}

function canEdit(comment) {
  return Boolean(
    authStore.isAuthenticated &&
    authStore.user?.login &&
    comment.author_login &&
    comment.author_login === authStore.user.login
  )
}

async function startEditing(comment) {
  editingComment.value = comment
  await nextTick()
  formAnchor.value?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

function cancelEditing() {
  editingComment.value = null
}

async function saveEdit({ id, body }) {
  try {
    await postsStore.updateComment(id, { body })
  } catch (err) {
    console.error('[PostComments] Ошибка обновления комментария:', err)
    return
  }
  editingComment.value = null
  await loadComments()
}

async function removeComment(comment) {
  if (!confirm('Удалить комментарий?')) return
  try {
    await postsStore.deleteComment(comment.id)
  } catch (err) {
    console.error('[PostComments] Ошибка удаления комментария:', err)
    return
  }
  if (editingComment.value?.id === comment.id) {
    editingComment.value = null
  }
  await loadComments()
}

function formatDate(dateStr) {
  return formatRelativeDate(dateStr)
}

function commentAuthorName(comment) {
  return comment.author_name || comment.author_login || 'Аноним'
}

function commentAuthorLogin(comment) {
  return comment.author_login || null
}

function isCommentByPostAuthor(comment) {
  return Boolean(props.postAuthorLogin) && commentAuthorLogin(comment) === props.postAuthorLogin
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
</script>

<template>
  <div class="border-t border-gray-100 p-8">
    <h2 class="text-xl font-bold text-gray-900 mb-6">
      Комментарии
      <span v-if="totalComments" class="text-gray-500 text-base font-normal">({{ totalComments }})</span>
    </h2>

    <div ref="formAnchor" class="scroll-mt-24">
      <CommentForm
        :post-id="postId"
        :editing="editingComment"
        @submitted="handleComment"
        @updated="saveEdit"
        @cancel="cancelEditing"
      />
    </div>

    <div v-if="loading" class="mt-6 space-y-3 animate-pulse">
      <div class="h-16 bg-gray-100 rounded-2xl"></div>
      <div class="h-16 bg-gray-100 rounded-2xl"></div>
    </div>

    <div v-else-if="!comments.length" class="mt-8 text-center py-10">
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

    <div v-else class="mt-4 space-y-6">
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
          <div
            class="bg-white rounded-2xl rounded-tl-sm px-4 py-3 border border-gray-200 shadow-sm transition-shadow"
            :class="{ 'ring-2 ring-primary-200': editingComment?.id === comment.id }"
          >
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

              <div v-if="canEdit(comment)" class="ml-auto flex items-center gap-0.5">
                <button
                  type="button"
                  @click="startEditing(comment)"
                  class="inline-flex items-center justify-center w-6 h-6 rounded-md text-gray-400 hover:text-primary-600 hover:bg-gray-100 transition-colors"
                  title="Редактировать комментарий"
                  aria-label="Редактировать комментарий"
                >
                  <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      stroke-width="2"
                      d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"
                    />
                  </svg>
                </button>

                <button
                  type="button"
                  @click="removeComment(comment)"
                  class="inline-flex items-center justify-center w-6 h-6 rounded-md text-gray-400 hover:text-red-500 hover:bg-red-50 transition-colors"
                  title="Удалить комментарий"
                  aria-label="Удалить комментарий"
                >
                  <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      stroke-width="2"
                      d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"
                    />
                  </svg>
                </button>
              </div>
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
                <div
                  class="bg-gray-50 rounded-2xl rounded-tl-sm px-3.5 py-2.5 border border-gray-100 transition-shadow"
                  :class="{ 'ring-2 ring-primary-200': editingComment?.id === reply.id }"
                >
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

                    <div v-if="canEdit(reply)" class="ml-auto flex items-center gap-0.5">
                      <button
                        type="button"
                        @click="startEditing(reply)"
                        class="inline-flex items-center justify-center w-5 h-5 rounded-md text-gray-400 hover:text-primary-600 hover:bg-gray-100 transition-colors"
                        title="Редактировать комментарий"
                        aria-label="Редактировать комментарий"
                      >
                        <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path
                            stroke-linecap="round"
                            stroke-linejoin="round"
                            stroke-width="2"
                            d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"
                          />
                        </svg>
                      </button>

                      <button
                        type="button"
                        @click="removeComment(reply)"
                        class="inline-flex items-center justify-center w-5 h-5 rounded-md text-gray-400 hover:text-red-500 hover:bg-red-50 transition-colors"
                        title="Удалить комментарий"
                        aria-label="Удалить комментарий"
                      >
                        <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path
                            stroke-linecap="round"
                            stroke-linejoin="round"
                            stroke-width="2"
                            d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"
                          />
                        </svg>
                      </button>
                    </div>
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
</template>
