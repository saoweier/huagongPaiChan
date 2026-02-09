<template>
    <div class="ip-input">
      <div v-for="(segment, index) in ipSegments" :key="index" class="ip-input__item-wrap">
        <input
          v-model="ipSegments[index]"
          type="text"
          class="ip-input__item"
          ref="ipInputRefs"
          @input="onInputChange(index)"
          @keydown="onKeydown(index, $event)"
        />
        <span v-if="index !== ipSegments.length - 1" class="ip-input__dot">.</span>
      </div>
    </div>
  </template>
  
  <script setup lang="ts">
  import { ref, watch, defineEmits, nextTick, onMounted } from 'vue';
  
  // 定义 props 接口
  interface Props {
    ipmessage?: string;
  }
  
  // 接收来自父组件的 props
  const props = defineProps<Props>();
  
  // 用于触发父组件的事件
  const emit = defineEmits(['update:ipmessage']);
  
  // 用于存储 IP 地址的各个段
  const ipSegments = ref(['', '', '', '']);
  
  // 用于存储每个输入框的 ref
  const ipInputRefs = ref<(HTMLInputElement | null)[]>([]);
  
  // 初始化时将父组件传递的 IP 地址分割成数组
  if (props.ipmessage) {
    ipSegments.value = props.ipmessage.split('.');
  }
  
  // 监听父组件传递的值的变化，实时更新 IP 段数组
  watch(() => props.ipmessage, (newVal) => {
    if (newVal) {
      ipSegments.value = newVal.split('.');
    } else {
      ipSegments.value = ['', '', '', ''];  // 防止未定义的情况
    }
  });
  
  // 处理输入变化
  const onInputChange = (index: number) => {
    let segment = ipSegments.value[index];
    // 确保每个段的值都在 0-255 之间
    if (!/^\d*$/.test(segment) || parseInt(segment) > 255) {
      segment = segment.substring(0, segment.length - 1);
    }
    ipSegments.value[index] = segment;
  
    // 自动跳转到下一个输入框
    if (segment.length === 3 && index < 3) {
      focusNextInput(index + 1);
    }
  
    // 将修改后的 IP 地址通过 emit 发回父组件
    emit('update:ipmessage', ipSegments.value.join('.'));
  };
  
  // 处理键盘事件，检测输入 `.` 时切换到下一个输入框
  const onKeydown = (index: number, event: KeyboardEvent) => {
    if (event.key === '.' && index < 3) {
      event.preventDefault();
      focusNextInput(index + 1);
    }
  };
  
  // 聚焦到下一个输入框并选中内容
  const focusNextInput = (index: number) => {
    nextTick(() => {
      const nextInput = ipInputRefs.value[index];
      if (nextInput) {
        nextInput.focus();
        nextInput.select();
      }
    });
  };
  
  // 在组件挂载时，初始化 `ipInputRefs`
  onMounted(() => {
    ipInputRefs.value = ipInputRefs.value.slice(0, 4);
  });
  </script>
  
  <style scoped>
  .ip-input {
    display: flex;
    align-items: center;
    justify-content: center;
  }
  
  .ip-input__item-wrap {
    display: flex;
    align-items: center;
    background: transparent; /* 背景透明 */
  }
  
  .ip-input__item {
    
    height: 33px;
    width: 35px;
    text-align: center;
    border: 1px solid #dcdfe6;
    border-radius: 4px;
    background: transparent; /* 背景透明 */
    color: rgb(0, 0, 0); /* 字体颜色 */
    border: 0; /* 无边框 */
    resize: none;
    box-shadow: none ; /* 无阴影 */
    outline: none ; /* 取消聚焦样式 */
    text-align: center; /* 文本居中 */
    font-size: 20px;
    padding: 2px;
  }
  /* 桌面端布局调整 */
  @media (min-width: 1024px) {
    .ip-input__item {
      height: 30px;
      width: 50px;
      font-size: 25px;
      padding: 5px;
    }
  }

  .ip-input__dot {
    margin: 0 2px;
    font-size: 36px;
    color: #606266;
  }
/* 桌面端布局调整 */
@media (min-width: 1024px) {
    .ip-input__dot {
      margin: 0 5px;
      font-size: 36px;
      color: #606266;
    }
  }
  </style>
  