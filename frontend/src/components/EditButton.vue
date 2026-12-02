<script setup>
import { computed } from 'vue'

const props = defineProps({
  to: {
    type: [String, Object],
    default: null,
  },
  size: {
    type: String,
    default: 'sm',
    validator: (value) => ['xs', 'sm', 'md'].includes(value),
  },
  label: {
    type: String,
    default: 'Редактировать',
  },
})

defineEmits(['click'])

const SIZES = {
  xs: { button: 'w-5 h-5', icon: 'w-3 h-3' },
  sm: { button: 'w-6 h-6', icon: 'w-3.5 h-3.5' },
  md: { button: 'w-7 h-7', icon: 'w-4 h-4' },
}

const buttonClasses = computed(() => [
  'inline-flex items-center justify-center rounded-md text-gray-400 hover:text-primary-600 hover:bg-gray-100 transition-colors',
  (SIZES[props.size] || SIZES.sm).button,
])

const iconClasses = computed(() => (SIZES[props.size] || SIZES.sm).icon)
</script>

<template>
  <router-link
    v-if="to"
    :to="to"
    :class="buttonClasses"
    :title="label"
    :aria-label="label"
  >
    <svg :class="iconClasses" fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path
        stroke-linecap="round"
        stroke-linejoin="round"
        stroke-width="2"
        d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"
      />
    </svg>
  </router-link>
  <button
    v-else
    type="button"
    :class="buttonClasses"
    :title="label"
    :aria-label="label"
    @click="$emit('click', $event)"
  >
    <svg :class="iconClasses" fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path
        stroke-linecap="round"
        stroke-linejoin="round"
        stroke-width="2"
        d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"
      />
    </svg>
  </button>
</template>
