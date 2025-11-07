# Google Forms Quiz System Backend

A FastAPI-based backend system that creates and manages quizzes using Google Forms integration. The system parses structured quiz text, creates Google Forms automatically, and provides a comprehensive API for quiz management with support for the React frontend integration.

## Features

- ✅ **Quiz Creation**: Parse structured text into multiple choice questions
- ✅ **Google Forms Integration**: Automatically create Google Forms from quiz data
- ✅ **Email Notifications**: Send quiz links via email when approved
- ✅ **Status Management**: Manage quiz lifecycle (draft → approved)
- ✅ **MongoDB Storage**: Persistent storage with MongoDB Atlas
- ✅ **RESTful API**: Full REST API with OpenAPI documentation
- ✅ **Python SDK**: Auto-generated Python SDK for easy integration
- ✅ **Multiple Quiz Formats**: Support for various quiz text formats
- ✅ **Frontend Integration**: Seamless integration with React frontend
- ✅ **Authentication Support**: User authentication and authorization endpoints
- ✅ **WebSocket Status**: API endpoint for Socket.io status detection

## Quick Start

### Prerequisites

- Python 3.8+
- MongoDB Atlas account (connection string provided)
- Google Cloud Project with Forms API enabled
- SMTP credentials for email notifications

### Installation

1. **Clone and Setup**
   ```bash
   cd google-quiz-backend
   # Windows
   setup.bat
   
   # Linux/Mac
   chmod +x setup.sh
   ./setup.sh
   ```

2. **Configure Environment**
   
   Update the `.env` file with your credentials:
   ```env
   MONGODB_URI= url 
   DATABASE_NAME=quiz_master
   
   GOOGLE_CLIENT_ID=id
   GOOGLE_CLIENT_SECRET=key
   GOOGLE_PROJECT_ID=id
   
   SMTP_USERNAME=your-email@gmail.com
   SMTP_PASSWORD=your-app-password
   ```

3. **Setup Google Service Account**
   
   Replace `credentials/service-account.json` with your actual Google service account key file.

4. **Start the Server**
   ```bash
   # Windows
   run.bat
   
   # Linux/Mac
   chmod +x run.sh
   ./run.sh
   ```

The API will be available at:
- **Server**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## Project Structure

```
google-quiz-backend/
├── app/                      # Main application package
│   ├── __init__.py
│   ├── api/                  # API route handlers
│   │   ├── __init__.py
│   │   ├── auth.py           # Authentication endpoints
│   │   └── quizzes.py        # Quiz management endpoints
│   ├── core/                 # Core functionality
│   │   ├── __init__.py
│   │   ├── config.py         # Application configuration
│   │   └── database.py       # MongoDB connection and utilities
│   ├── models/               # Pydantic models and schemas
│   │   ├── __init__.py
│   │   ├── quiz.py           # Quiz-related models
│   │   └── user.py           # User-related models
│   └── services/             # Business logic services
│       ├── __init__.py
│       ├── email.py          # Email notification service
│       ├── email_mock.py     # Mock email service for testing
│       ├── google_forms.py   # Google Forms API integration
│       ├── google_forms_mock.py # Mock Google Forms for testing
│       ├── quiz_parser.py    # Quiz text parsing logic
│       └── quiz_service.py   # Quiz business logic
├── credentials/              # Google Cloud credentials
│   └── service-account.json  # Google service account key
├── tests/                    # Test suite
│   ├── __init__.py
│   ├── test_api.py           # API endpoint tests
│   ├── test_quiz_parser.py   # Quiz parser tests
│   └── test_quiz_service.py  # Quiz service tests
├── main.py                   # FastAPI application entry point
├── requirements.txt          # Python dependencies
├── pyproject.toml           # Project configuration
├── .env                     # Environment variables (not in git)
├── .gitignore              # Git ignore rules
├── setup.bat/setup.sh      # Setup scripts
├── run.bat/run.sh          # Run scripts
├── generate_sdk.bat/sh     # SDK generation scripts
├── init_database.py        # Database initialization
├── sdk_example.py          # SDK usage example
└── README.md               # This file
```

## API Endpoints

### Quiz Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/quizzes/` | Create a new quiz from structured text |
| `POST` | `/quizzes/upload` | Create a quiz from uploaded file |
| `GET` | `/quizzes/` | List quizzes with pagination and filtering |
| `GET` | `/quizzes/{quiz_id}` | Get detailed quiz information |
| `PUT` | `/quizzes/{quiz_id}` | Update quiz (drafts only) |
| `POST` | `/quizzes/{quiz_id}/approve` | Approve quiz and send emails |
| `DELETE` | `/quizzes/{quiz_id}` | Soft delete quiz |

### Authentication & User Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/auth/register` | Register new user account |
| `POST` | `/auth/login` | User login with credentials |
| `POST` | `/auth/logout` | User logout |
| `GET` | `/auth/me` | Get current user profile |
| `PUT` | `/auth/profile` | Update user profile |

### Utility Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/quizzes/parse-text` | Parse quiz text without creating |
| `GET` | `/quizzes/{quiz_id}/parse-preview` | Preview parsing for existing quiz |
| `GET` | `/quizzes/formats/samples` | Get sample quiz formats |
| `GET` | `/quizzes/stats/overview` | Get quiz statistics |
| `GET` | `/health` | Health check endpoint |
| `GET` | `/api/socket-status` | WebSocket support status (for frontend) |
| `GET` | `/` | Root endpoint with API information |

## Quiz Text Formats

The system supports multiple quiz text formats:

### Standard Format
```
Q1: What is the capital of France?
A) London
B) Berlin
C) Paris *
D) Madrid

Q2: Which planet is closest to the Sun?
A) Venus
B) Mercury *
C) Earth
D) Mars
```

### Simple Format
```
1. What is 2 + 2?
a) 3
b) 4 (correct)
c) 5
d) 6

2. What color is the sky?
a) Red
b) Blue (correct)
c) Green
d) Yellow
```

### Markdown Format
```
## Question 1
What is the largest ocean?
- Atlantic
- **Pacific**
- Indian
- Arctic

## Question 2
Who wrote Romeo and Juliet?
- Charles Dickens
- **William Shakespeare**
- Mark Twain
- Jane Austen
```

## Recent Improvements (November 2024)

### 🔧 Backend Enhancements
- **Frontend Integration**: Added seamless support for React frontend communication
- **Authentication System**: Implemented user registration, login, and profile management endpoints
- **WebSocket Status API**: Added `/api/socket-status` endpoint for frontend Socket.io detection
- **Enhanced Error Handling**: Improved global exception handling and error responses
- **CORS Configuration**: Properly configured CORS middleware for frontend-backend communication

### 🚀 API Improvements
- **Comprehensive Documentation**: Enhanced OpenAPI documentation with detailed descriptions
- **Health Check**: Added robust health monitoring endpoint
- **Root Endpoint**: Informative root endpoint with API navigation
- **Status Management**: Better quiz lifecycle management with status transitions
- **Mock Services**: Added mock services for testing without external dependencies

### 📊 Architecture Enhancements
- **Modular Structure**: Well-organized code structure with clear separation of concerns
- **Service Layer**: Dedicated service classes for business logic
- **Model Validation**: Comprehensive Pydantic models for data validation
- **Database Integration**: Robust MongoDB integration with connection management
- **Environment Configuration**: Flexible configuration management with environment variables

### 🔌 Frontend-Backend Integration
- **API Compatibility**: Full compatibility with React frontend quiz management system
- **Real-time Support**: Infrastructure ready for WebSocket implementation
- **Error Handling**: Consistent error responses that frontend can handle gracefully
- **Data Formats**: Standardized data formats for seamless frontend consumption

## Technology Stack

- **Framework**: FastAPI 0.104+ with async support
- **Language**: Python 3.8+ with type hints
- **Database**: MongoDB Atlas with Motor async driver
- **Authentication**: JWT-based authentication system
- **Google Integration**: Google Forms API with service account authentication
- **Email Service**: SMTP-based email notifications
- **Validation**: Pydantic for data validation and serialization
- **Documentation**: Automatic OpenAPI/Swagger documentation
- **Testing**: Pytest with async support
- **Deployment**: Uvicorn ASGI server with Docker support
- **Development**: Hot reload, environment-based configuration

## Architecture Overview

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React Frontend│    │   FastAPI       │    │   MongoDB       │
│                 │    │   Backend       │    │   Atlas         │
│   - Dashboard   │◄──►│                 │◄──►│                 │
│   - Quiz Taking │    │   - API Routes  │    │   - Quiz Data   │
│   - Results     │    │   - Services    │    │   - User Data   │
└─────────────────┘    │   - Models      │    │   - Statistics  │
                       └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │   Google Forms  │    │   Email Service │
                       │   API           │    │   (SMTP)        │
                       │                 │    │                 │
                       │   - Form        │    │   - Notifications│
                       │     Creation    │    │   - Quiz Links  │
                       │   - Management  │    │   - Approvals   │
                       └─────────────────┘    └─────────────────┘
```

## Workflow

1. **Create Quiz**: POST structured quiz text to `/quizzes/`
   - System parses text into MCQ format
   - Quiz is created in "draft" status
   - Creator receives confirmation email

2. **Review & Edit**: Use GET and PUT endpoints
   - Review parsed questions
   - Make edits if needed (drafts only)
   - Validate quiz format

3. **Approve Quiz**: POST to `/quizzes/{id}/approve`
   - Creates Google Form automatically
   - Transitions status to "approved"
   - Sends email with form link to recipients

4. **Manage**: List, view, and delete quizzes as needed

## Status Transitions

```
draft → approved  ✅ (Valid)
approved → draft  ❌ (Invalid)
* → deleted       ✅ (Soft delete)
```

## Python SDK Generation

Generate a Python SDK for easy integration:

```bash
# Windows
generate_sdk.bat

# Linux/Mac
chmod +x generate_sdk.sh
./generate_sdk.sh
```

### Using the Generated SDK

```python
from google_quiz_sdk import ApiClient, Configuration, QuizzesApi
from google_quiz_sdk.models import QuizCreate, QuizApproveRequest

# Configure client
config = Configuration(host="http://localhost:8000")
client = ApiClient(config)
api = QuizzesApi(client)

# Create a quiz
quiz_data = QuizCreate(
    title="My Quiz",
    description="A sample quiz",
    quiz_text='''Q1: What is 2+2?
    A) 3
    B) 4 *
    C) 5
    D) 6''',
    creator_email="creator@example.com"
)

quiz = api.create_quiz(quiz_data)
print(f"Created quiz: {quiz.id}")

# Approve and send emails
approve_request = QuizApproveRequest(
    recipient_emails=["student@example.com"],
    subject="New Quiz Available"
)

result = api.approve_quiz(quiz.id, approve_request)
print(f"Form URL: {result.form_url}")
```

## Testing

The backend includes a comprehensive test suite covering all major functionality.

### Running Tests

```bash
# Activate virtual environment
# Windows: venv\Scripts\activate
# Linux/Mac: source venv/bin/activate

# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run all tests
pytest tests/ -v

# Run specific test files
pytest tests/test_api.py -v
pytest tests/test_quiz_parser.py -v
pytest tests/test_quiz_service.py -v

# Run with coverage
pip install pytest-cov
pytest tests/ --cov=app --cov-report=html
```

### Test Coverage

The test suite includes:

- **API Endpoint Tests** (`test_api.py`):
  - Quiz creation and management endpoints
  - Authentication endpoints
  - Error handling and validation
  - Response format validation

- **Quiz Parser Tests** (`test_quiz_parser.py`):
  - Multiple quiz text format parsing
  - Question extraction and validation
  - Answer choice processing
  - Error handling for malformed input

- **Quiz Service Tests** (`test_quiz_service.py`):
  - Business logic validation
  - Status transition testing
  - Database interaction testing
  - Google Forms integration (mocked)

### Mock Services

For testing without external dependencies:

- **Email Mock** (`email_mock.py`): Simulates email sending
- **Google Forms Mock** (`google_forms_mock.py`): Simulates Google Forms API

### Testing Configuration

Tests use separate configuration to avoid affecting production data:

```python
# Test configuration example
TEST_DATABASE_NAME = "quiz_master_test"
USE_MOCK_SERVICES = True
```

## Google Cloud Setup

### 1. Enable APIs

In your Google Cloud Console:
1. Enable the Google Forms API
2. Enable the Gmail API (if using Gmail for emails)

### 2. Create Service Account

1. Go to IAM & Admin → Service Accounts
2. Create new service account
3. Download JSON key file
4. Place in `credentials/service-account.json`

### 3. OAuth2 Setup (Alternative)

For OAuth2 flow instead of service account:
1. Create OAuth2 credentials
2. Add authorized redirect URIs
3. Implement OAuth2 flow in your frontend

## Email Configuration

### Gmail SMTP

1. Enable 2-factor authentication
2. Generate app password
3. Use app password in SMTP_PASSWORD

### Other SMTP Providers

Update `.env` with your SMTP provider settings:
```env
SMTP_SERVER=smtp.your-provider.com
SMTP_PORT=587
SMTP_USERNAME=your-username
SMTP_PASSWORD=your-password
```

## Development

### Local Development Setup

1. **Environment Setup**:
   ```bash
   # Clone repository
   git clone <repository-url>
   cd google-quiz-backend
   
   # Setup virtual environment
   python -m venv venv
   # Windows: venv\Scripts\activate
   # Linux/Mac: source venv/bin/activate
   
   # Install dependencies
   pip install -r requirements.txt
   ```

2. **Configuration**:
   ```bash
   # Copy and edit environment file
   cp .env.example .env
   # Edit .env with your credentials
   ```

3. **Database Setup**:
   ```bash
   # Initialize database (optional)
   python init_database.py
   ```

4. **Run Development Server**:
   ```bash
   # With auto-reload
   python main.py
   
   # Or using uvicorn directly
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

### Development Features

- **Auto-reload**: Code changes automatically restart the server
- **Interactive Docs**: Available at http://localhost:8000/docs
- **Debug Mode**: Detailed error messages and logging
- **Mock Services**: Test without external API dependencies

### Code Quality

```bash
# Format code
pip install black
black app/ tests/

# Type checking
pip install mypy
mypy app/

# Linting
pip install flake8
flake8 app/ tests/
```

1. Create `Dockerfile`:
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["python", "main.py"]
```

2. **Build and Run**:
```bash
# Build image
docker build -t google-quiz-backend .

# Run container
docker run -p 8000:8000 --env-file .env google-quiz-backend

# Or with docker-compose
docker-compose up -d
```

3. **Docker Compose Example**:
```yaml
version: '3.8'
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - MONGODB_URI=${MONGODB_URI}
      - GOOGLE_CLIENT_ID=${GOOGLE_CLIENT_ID}
      - GOOGLE_CLIENT_SECRET=${GOOGLE_CLIENT_SECRET}
    volumes:
      - ./credentials:/app/credentials:ro
    restart: unless-stopped
```

### Cloud Deployment

#### Production Deployment Checklist

For production deployment:
- ✅ Use environment variables instead of `.env` file
- ✅ Set up proper logging and monitoring
- ✅ Configure reverse proxy (nginx) for SSL termination
- ✅ Use production ASGI server (uvicorn with multiple workers)
- ✅ Set up health checks and auto-scaling
- ✅ Configure database connection pooling
- ✅ Implement rate limiting and security headers
- ✅ Set up backup and disaster recovery

## Frontend Integration

This backend is designed to work seamlessly with the React frontend quiz system. The backend provides all necessary endpoints for the frontend's functionality.

### API Configuration

Update your frontend's API configuration:

```javascript
// Frontend environment configuration
const API_CONFIG = {
  BASE_URL: 'http://localhost:8000',
  ENDPOINTS: {
    // Authentication
    LOGIN: '/auth/login',
    REGISTER: '/auth/register',
    PROFILE: '/auth/me',
    
    // Quiz Management
    QUIZZES: '/quizzes/',
    QUIZ_DETAIL: '/quizzes/{id}',
    QUIZ_APPROVE: '/quizzes/{id}/approve',
    
    // Utility
    HEALTH: '/health',
    SOCKET_STATUS: '/api/socket-status'
  }
};
```

### Frontend Service Integration

```javascript
// Authentication Service
const authService = {
  async login(credentials) {
    const response = await fetch(`${API_CONFIG.BASE_URL}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(credentials)
    });
    return response.json();
  },

  async register(userData) {
    const response = await fetch(`${API_CONFIG.BASE_URL}/auth/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(userData)
    });
    return response.json();
  }
};

// Quiz Service
const quizService = {
  async createQuiz(quizData) {
    const response = await fetch(`${API_CONFIG.BASE_URL}/quizzes/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(quizData)
    });
    return response.json();
  },

  async approveQuiz(quizId, approveData) {
    const response = await fetch(`${API_CONFIG.BASE_URL}/quizzes/${quizId}/approve`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(approveData)
    });
    return response.json();
  },

  async getQuizzes(params = {}) {
    const queryString = new URLSearchParams(params).toString();
    const response = await fetch(`${API_CONFIG.BASE_URL}/quizzes/?${queryString}`);
    return response.json();
  }
};
```

### WebSocket Status Detection

The backend provides a special endpoint for the frontend to detect WebSocket support:

```javascript
// Frontend Socket.io support detection
const checkSocketSupport = async () => {
  try {
    const response = await fetch(`${API_CONFIG.BASE_URL}/api/socket-status`);
    const data = await response.json();
    return data.socketSupported; // Currently returns false
  } catch (error) {
    console.log('Socket status check failed, using HTTP-only mode');
    return false;
  }
};
```

### Error Handling

The backend provides consistent error responses:

```javascript
// Frontend error handling
const handleApiError = (error) => {
  if (error.detail) {
    // Backend validation error
    showNotification(error.detail, 'error');
  } else if (error.message) {
    // Network or other error
    showNotification(error.message, 'error');
  } else {
    // Generic error
    showNotification('An unexpected error occurred', 'error');
  }
};
```

### Data Flow

1. **User Authentication**: Frontend sends credentials to `/auth/login`
2. **Quiz Creation**: Teacher creates quiz via `/quizzes/` with structured text
3. **Quiz Approval**: Teacher approves quiz via `/quizzes/{id}/approve`
4. **Google Form Creation**: Backend automatically creates Google Form
5. **Email Notification**: Backend sends quiz links to students
6. **Quiz Taking**: Students access quizzes through Google Forms
7. **Results Tracking**: Results managed through the quiz system

## Troubleshooting

### Common Issues

1. **MongoDB Connection Failed**
   - Check MONGODB_URI in .env
   - Verify network access to MongoDB Atlas
   - Check database name

2. **Google Forms API Errors**
   - Verify service account JSON file
   - Check API is enabled in Google Cloud
   - Verify service account permissions

3. **Email Sending Failed**
   - Check SMTP credentials
   - Verify app password for Gmail
   - Check firewall/network restrictions

4. **Import Errors**
   - Ensure virtual environment is activated
   - Run `pip install -r requirements.txt`

### Debug Mode

Enable debug logging by setting `DEBUG=true` in `.env`.

### API Testing

Use the interactive docs at http://localhost:8000/docs to test endpoints directly.

## Contributing

1. Fork the repository
2. Create feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit pull request

## License

This project is part of the Aumne Quiz System and is proprietary software.

## Support

For support and questions:
- Check the API documentation at `/docs`
- Review the troubleshooting section
- Check the test files for usage examples

---

**Note**: This backend provides the foundation for a Google Forms-based quiz system. Ensure you have the proper Google Cloud credentials and MongoDB access before deployment.