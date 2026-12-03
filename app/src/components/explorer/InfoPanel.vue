<script setup lang="ts">
// Floating four-part explanation modal for a control. Never expands page height or shifts layout.
import { onBeforeUnmount, watch } from "vue";
import { EXPLANATION_HEADINGS, type Explanation } from "@/lib/explanations";

const props = withDefaults(
  defineProps<{
    id: string;
    title: string;
    open: boolean;
    explanation: Explanation;
    actionHeading?: string;
  }>(),
  { actionHeading: EXPLANATION_HEADINGS.slider },
);

const emit = defineEmits<{ close: [] }>();

function onKeydown(e: KeyboardEvent) {
  if (e.key === "Escape" && props.open) emit("close");
}

watch(
  () => props.open,
  (isOpen) => {
    if (isOpen) window.addEventListener("keydown", onKeydown);
    else window.removeEventListener("keydown", onKeydown);
  },
  { immediate: true },
);

onBeforeUnmount(() => {
  window.removeEventListener("keydown", onKeydown);
});
</script>

<template>
  <Teleport to="body">
    <div
      v-if="open"
      class="info-backdrop"
      role="dialog"
      aria-modal="true"
      :aria-label="`${title}: explanation`"
      @click.self="emit('close')"
    >
      <div :id="`exp-${props.id}`" class="info-panel">
        <div class="info-panel__head">
          <h3 class="headline info-panel__title">{{ title }}</h3>
          <button
            type="button"
            class="info-panel__close tm-focusable"
            aria-label="Close explanation"
            @click="emit('close')"
          >
            ×
          </button>
        </div>
        <div class="info-panel__body">
          <div>
            <h4 class="label">{{ EXPLANATION_HEADINGS.what }}</h4>
            <p>{{ explanation.what }}</p>
          </div>
          <div>
            <h4 class="label">{{ EXPLANATION_HEADINGS.measure }}</h4>
            <p>{{ explanation.measure }}</p>
          </div>
          <div>
            <h4 class="label">{{ actionHeading }}</h4>
            <p>{{ explanation.slider }}</p>
          </div>
          <div>
            <h4 class="label">{{ EXPLANATION_HEADINGS.why }}</h4>
            <p>{{ explanation.why }}</p>
          </div>
          <p v-if="explanation.note" class="info-panel__note">{{ explanation.note }}</p>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<style lang="scss" scoped>
.info-backdrop {
  position: fixed;
  inset: 0;
  z-index: 1200;
  display: grid;
  place-items: center;
  padding: var(--space-4);
  background: rgba(15, 16, 17, 0.42);
  backdrop-filter: blur(2px);
}

.info-panel {
  width: min(540px, 100%);
  max-height: 82vh;
  display: flex;
  flex-direction: column;
  background: var(--surface-raised);
  border: var(--stroke-hairline) solid var(--ink);
  border-left: var(--stroke-bar) solid var(--signal);
  box-shadow: 0 20px 56px rgba(0, 0, 0, 0.24);
  color: var(--ink);
}

.info-panel__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-3);
  padding: var(--space-3) var(--space-4);
  border-bottom: var(--stroke-hairline) solid var(--line);
  background: var(--surface);
}

.info-panel__title {
  margin: 0;
  font-size: 16px;
}

.info-panel__close {
  display: inline-grid;
  place-items: center;
  width: 30px;
  height: 30px;
  padding: 0;
  border: var(--stroke-hairline) solid var(--line);
  background: transparent;
  color: var(--ink);
  font-size: 20px;
  line-height: 1;
  cursor: pointer;

  &:hover {
    border-color: var(--ink);
    background: var(--surface-ghost);
  }
}

.info-panel__body {
  display: grid;
  gap: var(--space-4);
  padding: var(--space-4);
  overflow-y: auto;
  font-size: 14px;
  line-height: 20px;

  h4 {
    margin: 0 0 var(--space-1);
    color: var(--ink-muted);
  }

  p {
    margin: 0;
  }
}

.info-panel__note {
  color: var(--ink-muted);
}
</style>
