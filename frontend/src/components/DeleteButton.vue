<script setup>
import { computed } from 'vue'

const props = defineProps({
  size: {
    type: String,
    default: 'sm',
    validator: (value) => ['xs', 'sm', 'md'].includes(value),
  },
  label: {
    type: String,
    default: 'Удалить',
  },
})

defineEmits(['click'])

const SIZES = {
  xs: { button: 'w-5 h-5', icon: 'w-3 h-3' },
  sm: { button: 'w-6 h-6', icon: 'w-3.5 h-3.5' },
  md: { button: 'w-7 h-7', icon: 'w-4 h-4' },
}

const buttonClasses = computed(() => [
  'inline-flex items-center justify-center rounded-md text-gray-400 hover:text-red-500 hover:bg-red-50 transition-colors',
  (SIZES[props.size] || SIZES.sm).button,
])

const iconClasses = computed(() => (SIZES[props.size] || SIZES.sm).icon)
</script>

<template>
  <button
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
        d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"
      />
    </svg>
  </button>
</template>
