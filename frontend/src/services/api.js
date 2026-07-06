import axios from 'axios';

const API = axios.create({
  baseURL: 'http://localhost:8000'
});

export const askChatbot = async (query) => {
  try {
    const response = await API.post('/chat', { query });
    console.log('=== FULL API RESPONSE ===');
    console.log('response.data:', JSON.stringify(response.data, null, 2));
    console.log('Has formatted?', 'formatted' in response.data);
    console.log('formatted value:', response.data.formatted);
    return response.data;
  } catch (error) {
    console.error('API Error:', error);
    throw error;
  }
};
