<script setup>
import { ref, computed, nextTick, watch } from 'vue'
import PostCard from '@/components/PostCard.vue'
import PostComments from '@/components/PostComments.vue'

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

defineEmits(['like'])

const commentsOpen = ref(false)
const totalComments = ref(props.post.comments_count || 0)
const commentsSection = ref(null)

const postAuthorLogin = computed(
  () => props.post.author?.login || props.post.author_login || null,
)

const commentsButtonLabel = computed(() => {
  if (commentsOpen.value) return 'Скрыть комментарии'
  if (totalComments.value > 0) return `Комментарии (${totalComments.value})`
  return 'Добавить комментарий'
})

// При смене поста (или перезагрузке списка) сбрасываем состояние
watch(
  () => props.post.id,
  () => {
    commentsOpen.value = false
    totalComments.value = props.post.comments_count || 0
  },
)

watch(
  () => props.post.comments_count,
  (value) => {
    totalComments.value = value || 0
  },
)

async function toggleComments() {
  commentsOpen.value = !commentsOpen.value
  if (!commentsOpen.value) return

  await nextTick()
  commentsSection.value?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}
</script>

<template>
  <div>
    <PostCard
      :post="post"
      :is-author="isAuthor"
      :on-edit="onEdit"
      :on-delete="onDelete"
      @like="$emit('like', $event)"
    >
      <template #meta-center>
        <button
          type="button"
          @click="toggleComments"
          class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-sm border-none outline-none focus:outline-none focus:ring-0 text-gray-500 hover:bg-gray-100 hover:text-gray-700 transition-colors"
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

    <transition name="comments">
      <div v-if="commentsOpen" ref="commentsSection" class="scroll-mt-24">
        <PostComments
          :post-id="post.id"
          :post-author-login="postAuthorLogin"
          @count="totalComments = $event"
        />
      </div>
    </transition>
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
