<script setup>
import { ref, watch } from 'vue'
import { useAuthStore } from '@/stores/auth'
import MarkdownEditor from '@/components/MarkdownEditor.vue'

const props = defineProps({
  postId: {
    type: Number,
    required: true,
  },
  editing: {
    type: Object,
    default: null,
  },
})

const emit = defineEmits(['submitted', 'updated', 'cancel'])
const authStore = useAuthStore()
const body = ref('')
const draft = ref('')
const submitting = ref(false)
const editorRef = ref(null)

// При входе в режим редактирования сохраняем недописанный комментарий,
// а при выходе — возвращаем его обратно в редактор
watch(
  () => props.editing,
  (comment, previous) => {
    if (comment) {
      if (!previous) draft.value = body.value
      body.value = comment.body || ''
      return
    }
    if (previous) {
      body.value = draft.value
      draft.value = ''
    }
  },
)

async function handleSubmit() {
  if (!body.value.trim()) return

  if (props.editing) {
    emit('updated', { id: props.editing.id, body: body.value })
    return
  }

  submitting.value = true
  try {
    emit('submitted', {
      body: body.value,
      content_type_str: 'posts.post',
      object_id: props.postId,
    })
    editorRef.value?.clear()
    body.value = ''
  } finally {
    submitting.value = false
  }
}

function handleCancel() {
  emit('cancel')
}
</script>

<template>
  <div v-if="authStore.isAuthenticated" class="mt-6">
    <form @submit.prevent="handleSubmit">
      <div v-if="editing" class="flex items-center gap-2 mb-2 text-xs font-medium text-primary-600">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
        </svg>
        <span>Редактирование комментария</span>
      </div>

      <MarkdownEditor
        ref="editorRef"
        v-model="body"
        :cache-id="`comment-${postId}`"
        :height="'200px'"
        placeholder="Напишите Markdown текст..."
      />

      <div class="flex justify-end items-center gap-2 mt-2">
        <template v-if="editing">
          <button type="button" @click="handleCancel" class="btn-secondary">
            Отмена
          </button>
          <button
            type="submit"
            :disabled="!body.trim()"
            class="btn-primary disabled:opacity-50"
          >
            Изменить
          </button>
        </template>
        <button
          v-else
          type="submit"
          :disabled="submitting || !body.trim()"
          class="btn-primary disabled:opacity-50"
        >
          {{ submitting ? 'Отправка...' : 'Отправить' }}
        </button>
      </div>
    </form>
  </div>
  <div v-else class="mt-6 text-center">
    <router-link to="/login" class="text-primary-600 hover:underline">Войдите</router-link>, чтобы оставить комментарий
  </div>
</template>

<style scoped>
.btn-primary {
  @apply bg-primary-600 text-white px-4 py-2 rounded-lg hover:bg-primary-700 transition-colors font-medium text-sm;
}

.btn-secondary {
  @apply text-gray-600 border border-gray-300 px-4 py-2 rounded-lg hover:bg-gray-50 transition-colors font-medium text-sm;
}
</style>
