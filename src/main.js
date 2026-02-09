import { createApp } from 'vue';
import App from './App.vue';
import router from './router';
import store from './store/index';
import ElementPlus from 'element-plus';
import 'element-plus/dist/index.css'; // Ensure correct path
import { ElLoading } from 'element-plus';

const app = createApp(App);

app.use(router);
app.use(store);
app.use(ElementPlus);




app.mount('#app');
