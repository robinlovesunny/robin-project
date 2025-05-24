<!-- SvgIcon 組件：用於顯示 SVG 圖標
  使用方法：<SvgIcon icon="icon-name" />
  props:
    - icon: 必填，圖標名稱（不需要包含 'icon-' 前綴）
-->
<template>
<svg class="svg-icon" aria-hidden="true">
<use :xlink:href="iconName"></use>
</svg>
</template>
<script setup>
import { defineProps, computed } from 'vue'

// 定義組件的 props
const props = defineProps({
icon: {
type: String,
required: true
}
})

// 計算屬性：自動為圖標名稱添加 'icon-' 前綴
const iconName = computed(() => {
return `#icon-${props.icon}`
})
</script>
<style lang="scss" scoped>
// SVG 圖標的基本樣式
.svg-icon {
width: 1em;
height: 1em;
vertical-align: -0.15em;
fill: currentColor;
overflow: hidden;
}
</style>