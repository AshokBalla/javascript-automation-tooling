const apiHelper = require('../helpers/apiHelper');

describe('API Tests', () => {
    describe('GET /users', () => {
        it('should return status code 200', async () => {
            const response = await apiHelper.getUsers();
            expect(response.status).toBe(200);
        });

        it('should return an array of users', async () => {
            const response = await apiHelper.getUsers();
            expect(Array.isArray(response.data)).toBe(true);
        });

        it('should have users with required fields', async () => {
            const response = await apiHelper.getUsers();
            const firstUser = response.data[0];
            expect(firstUser).toHaveProperty('id');
            expect(firstUser).toHaveProperty('name');
            expect(firstUser).toHaveProperty('email');
        });

        it('should respond within 1000ms', async () => {
            const startTime = Date.now();
            await apiHelper.getUsers();
            const endTime = Date.now();
            expect(endTime - startTime).toBeLessThan(1000);
        });
    });

    describe('POST /posts', () => {
        const postData = {
            title: 'Sample Post',
            body: 'This is a sample post body',
            userId: 1
        };

        it('should create a new post', async () => {
            const response = await apiHelper.createPost(postData);
            expect(response.status).toBe(201);
        });

        it('should return the created post with correct data', async () => {
            const response = await apiHelper.createPost(postData);
            expect(response.data).toMatchObject(postData);
            expect(response.data).toHaveProperty('id');
        });
    });

    describe('PUT /users/1', () => {
        const updateData = {
            name: 'Updated Name',
            email: 'updated@email.com'
        };

        it('should update the user', async () => {
            const response = await apiHelper.updateUser(1, updateData);
            expect(response.status).toBe(200);
            expect(response.data).toMatchObject(updateData);
        });
    });

    describe('DELETE /posts/1', () => {
        it('should delete the post', async () => {
            const response = await apiHelper.deletePost(1);
            expect(response.status).toBe(200);
            expect(Object.keys(response.data).length).toBe(0);
        });
    });
}); 