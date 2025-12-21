<template>
  <div class="footer">
    <span class="footer-text">Powered by</span>
    <span class="footer-brand">Qoder</span>
    <span class="footer-divider">|</span>
    <span class="footer-version">v1.0.0</span>
  </div>
</template>

<script setup>

</script>

<style lang="scss" scoped>
.footer {
  padding: 15px 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  
  .footer-text {
    color: rgba(255, 255, 255, 0.5);
    font-size: 12px;
  }
  
  .footer-brand {
    background: linear-gradient(90deg, #667eea, #764ba2, #00f2fe);
    background-size: 200% 100%;
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: gradient-flow 3s ease infinite;
    font-weight: 600;
    font-size: 13px;
  }
  
  .footer-divider {
    color: rgba(255, 255, 255, 0.2);
  }
  
  .footer-version {
    color: rgba(255, 255, 255, 0.4);
    font-size: 11px;
  }
}

@keyframes gradient-flow {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}
</style>
