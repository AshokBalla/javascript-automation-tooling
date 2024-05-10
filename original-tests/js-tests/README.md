# JavaScript API Testing Project

This project demonstrates automated API testing using Jest and Axios. It includes a collection of tests for a RESTful API, showcasing various testing scenarios and best practices.

## 🚀 Features

- REST API testing with Jest
- HTTP requests using Axios
- Asynchronous testing patterns
- Response validation
- Performance testing
- Modular test structure

## 📁 Project Structure

```
js-tests/
├── __tests__/           # Test files
│   └── api.test.js      # API test suite
├── helpers/             # Helper utilities
│   └── apiHelper.js     # API client helper
├── package.json         # Project configuration
└── README.md           # Project documentation
```

## 🛠️ Prerequisites

- Node.js (v14 or higher)
- npm (Node Package Manager)

## 📥 Installation

1. Clone the repository or navigate to the project directory:
   ```bash
   cd js-tests
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

## 🧪 Running Tests

### Run all tests once:
```bash
npm test
```

### Run tests in watch mode (for development):
```bash
npm run test:watch
```

## 📋 Test Scenarios

### 1. GET /users
- Validates response status code (200)
- Verifies response structure (array)
- Checks required user fields (id, name, email)
- Tests response time (< 1000ms)

### 2. POST /posts
- Verifies post creation (status 201)
- Validates response data structure
- Confirms request/response data match

### 3. PUT /users/{id}
- Tests user update functionality
- Verifies updated data in response

### 4. DELETE /posts/{id}
- Confirms post deletion
- Validates empty response object

## 🔧 Configuration

The project uses the following main dependencies:
- Jest: Testing framework
- Axios: HTTP client
- @types/jest: TypeScript definitions for Jest

Jest configuration in `package.json`:
```json
{
  "jest": {
    "testEnvironment": "node",
    "testTimeout": 10000,
    "verbose": true
  }
}
```

## 📡 API Helper

The `apiHelper.js` provides a clean interface for API interactions:
- Base URL configuration
- Timeout settings
- Common headers
- Methods for all CRUD operations

Example usage:
```javascript
const apiHelper = require('./helpers/apiHelper');

// Get users
const response = await apiHelper.getUsers();

// Create post
const newPost = await apiHelper.createPost({
  title: 'Test Post',
  body: 'Content',
  userId: 1
});
```

## 🔍 Test Results

Sample test output:
```
 PASS  __tests__/api.test.js
  API Tests
    GET /users
      ✓ should return status code 200 (57 ms)
      ✓ should return an array of users (15 ms)
      ✓ should have users with required fields (14 ms)
      ✓ should respond within 1000ms (12 ms)
    POST /posts
      ✓ should create a new post (658 ms)
      ✓ should return the created post with correct data (653 ms)
    PUT /users/1
      ✓ should update the user (678 ms)
    DELETE /posts/1
      ✓ should delete the post (231 ms)
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📝 Notes

- Tests use the JSONPlaceholder API (https://jsonplaceholder.typicode.com)
- All API endpoints are mock endpoints returning fake data
- Response times may vary based on network conditions
- No authentication is required for these test endpoints

## 📚 Further Improvements

Potential enhancements for the project:
1. Add error handling tests
2. Implement test data fixtures
3. Add authentication tests
4. Include CI/CD pipeline configuration
5. Add API documentation tests
6. Implement test reporting with detailed metrics 