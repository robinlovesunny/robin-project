import axios from 'axios';

let baseUrl = "http://localhost:8001/";
// 創建 axios 實例
const httpService = axios.create({
  baseURL: baseUrl, // 請求前綴
  timeout: 3000 // 請求超時時間
});

// 添加請求攔截器
httpService.interceptors.request.use(
  function (config) {
    // 在發送請求之前做些什麼
    config.headers.AUTHORIZATION = window.sessionStorage.getItem('token');
    return config;
  },
  function (error) {
    // 對請求錯誤做些什麼
    return Promise.reject(error);
  }
);

// 添加響應攔截器
httpService.interceptors.response.use(
  function (response) {
    // 對響應數據做些什麼
    return response;
  },
  function (error) {
    // 對響應錯誤做些什麼
    return Promise.reject(error);
  }
);

/**
 * get請求
 * url: 請求地址
 * params: 參數
 */
export function get(url, params = {}) {
  return new Promise((resolve, reject) => {
    httpService({
      url: url,
      method: 'get',
      params: params
    })
      .then(response => {
        resolve(response);
      })
      .catch(error => {
        reject(error);
      });
  });
}

/**
 * post請求
 * url: 請求地址
 * params: 參數
 */
export function post(url, params = {}) {
  return new Promise((resolve, reject) => {
    httpService({
      url: url,
      method: 'post',
      data: params
    })
      .then(response => {
        console.log(response);
        resolve(response);
      })
      .catch(error => {
        console.log(error);
        reject(error);
      });
  });
}

/**
 * delete請求
 * url: 請求地址
 * params: 參數
 */
export function del(url, params = {}) {
  return new Promise((resolve, reject) => {
    httpService({
      url: url,
      method: 'delete',
      data: params
    })
      .then(response => {
        console.log(response);
        resolve(response);
      })
      .catch(error => {
        console.log(error);
        reject(error);
      });
  });
}

/**
 * 文件上傳
 * url: 請求地址
 * params: 參數
 */
export function fileUpload(url, params = {}) {
  return new Promise((resolve, reject) => {
    httpService({
      url: url,
      method: 'post',
      data: params,
      headers: { 'Content-Type': 'multipart/form-data' }
    })
      .then(response => {
        resolve(response);
      })
      .catch(error => {
        reject(error);
      });
  });
}

export function getServerUrl() {
  return baseUrl;
}

export default {
  get,
  post,
  del,
  fileUpload,
  getServerUrl
}; 