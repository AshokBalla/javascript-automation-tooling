const axios = require('axios');

class ApiHelper {
    constructor() {
        this.baseURL = 'https://jsonplaceholder.typicode.com';
        this.client = axios.create({
            baseURL: this.baseURL,
            timeout: 5000,
            headers: {
                'Content-Type': 'application/json'
            }
        });
    }

    async getUsers() {
        return this.client.get('/users');
    }

    async createPost(data) {
        return this.client.post('/posts', data);
    }

    async updateUser(userId, data) {
        return this.client.put(`/users/${userId}`, data);
    }

    async deletePost(postId) {
        return this.client.delete(`/posts/${postId}`);
    }
}

module.exports = new ApiHelper(); 