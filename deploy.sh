#!/bin/bash

# Deployment script for Physical AI & Humanoid Robotics Textbook
# This script handles deployment of both frontend (Docusaurus) to GitHub Pages
# and backend (FastAPI) to Vercel

set -e  # Exit on any error

echo "Starting deployment process for Physical AI & Humanoid Robotics Textbook..."

# Function to deploy frontend to GitHub Pages
deploy_frontend() {
    echo "Deploying frontend (Docusaurus) to GitHub Pages..."

    cd /mnt/d/hackathon/AI_Humanoid_Robotics/physical-ai-book

    # Install dependencies
    npm install

    # Build the static site
    npm run build

    # Deploy to GitHub Pages
    npx gh-pages -d build -r origin -b gh-pages -m "Deploy textbook to GitHub Pages [skip ci]"

    echo "Frontend deployment completed!"
}

# Function to prepare backend for Vercel deployment
prepare_backend() {
    echo "Preparing backend for Vercel deployment..."

    cd /mnt/d/hackathon/AI_Humanoid_Robotics/backend

    # Create requirements.txt if it doesn't exist
    if [ ! -f "requirements.txt" ]; then
        pip freeze > requirements.txt
    fi

    # Create .vercel directory and configuration
    mkdir -p .vercel
    cat > .vercel/project.json << EOF
{
  "projectId": "",
  "orgId": "",
  "settings": {
    "framework": "fastapi",
    "serverless": true
  }
}
EOF

    # Create vercel.json configuration
    cat > vercel.json << EOF
{
  "version": 2,
  "builds": [
    {
      "src": "src/main.py",
      "use": "@vercel/python",
      "config": {
        "runtime": "python3.12"
      }
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "src/main.py"
    }
  ],
  "env": {
    "GEMINI_API_KEY": "@gemini_api_key",
    "NEON_DATABASE_URL": "@neon_database_url",
    "QDRANT_API_KEY": "@qdrant_api_key",
    "QDRANT_HOST": "@qdrant_host",
    "JWT_SECRET_KEY": "@jwt_secret_key"
  }
}
EOF

    echo "Backend preparation completed!"
}

# Function to create deployment documentation
create_deployment_docs() {
    echo "Creating deployment documentation..."

    cat > /mnt/d/hackathon/AI_Humanoid_Robotics/docs/deployment.md << EOF
# Deployment Guide

## Overview
This guide describes how to deploy the Physical AI & Humanoid Robotics textbook platform.

## Architecture
- **Frontend**: Docusaurus static site deployed to GitHub Pages
- **Backend**: FastAPI application deployed to Vercel
- **Database**: Neon Postgres and Qdrant vector database

## Prerequisites
- Node.js 18+ for frontend
- Python 3.12+ for backend
- GitHub account for Pages deployment
- Vercel account for backend deployment
- API keys for external services

## Environment Variables

### Backend (.env)
\`\`\`bash
GEMINI_API_KEY=your_gemini_api_key
NEON_DATABASE_URL=your_neon_database_url
QDRANT_API_KEY=your_qdrant_api_key
QDRANT_HOST=your_qdrant_host
JWT_SECRET_KEY=your_jwt_secret_key
ACCESS_TOKEN_EXPIRE_MINUTES=30
\`\`\`

### Frontend (.env)
\`\`\`bash
REACT_APP_API_BASE_URL=https://your-vercel-app-url.vercel.app
\`\`\`

## Deployment Steps

### 1. Backend Deployment to Vercel
1. Install Vercel CLI: \`npm install -g vercel\`
2. Login to Vercel: \`vercel login\`
3. Navigate to backend directory: \`cd backend\`
4. Deploy: \`vercel --prod\`
5. Configure environment variables in Vercel dashboard

### 2. Frontend Deployment to GitHub Pages
1. Ensure GitHub Pages is enabled in repository settings
2. Run: \`cd physical-ai-book && npm run build && npx gh-pages -d build\`
3. Set GitHub Pages source to gh-pages branch

## Monitoring and Logging
- Backend logs available in Vercel dashboard
- Frontend error tracking via browser console
- Performance monitoring with Vercel Analytics

## Scaling Considerations
- Vercel automatically scales backend functions
- GitHub Pages handles static content efficiently
- Database scaling configured in Neon and Qdrant settings

## Rollback Procedure
1. Identify the last known good deployment
2. For frontend: Use git to revert and redeploy
3. For backend: Use Vercel's deployment history to rollback

## Security Considerations
- API keys stored securely in environment variables
- JWT tokens for authentication
- Input validation on all endpoints
- HTTPS enforced for all communications
EOF

    echo "Deployment documentation created!"
}

# Function to create operational procedures
create_operational_docs() {
    echo "Creating operational procedures..."

    cat > /mnt/d/hackathon/AI_Humanoid_Robotics/docs/operations.md << EOF
# Operational Procedures

## Daily Operations

### Health Checks
- Frontend: Verify GitHub Pages site is accessible
- Backend: Check API endpoints with health check
- Database: Monitor connection health
- Vector DB: Verify Qdrant connectivity

### Monitoring
- Response times for API endpoints
- Error rates and user feedback
- Database performance metrics
- Resource utilization

## Weekly Operations

### Maintenance Tasks
- Database optimization and cleanup
- Log file rotation and analysis
- Content freshness verification
- User account maintenance

### Backup Procedures
- Database backup verification
- Content backup validation
- Configuration backup

## Monthly Operations

### Performance Review
- API response time analysis
- Database query optimization
- User engagement metrics
- Resource usage trends

### Security Review
- API key rotation
- User access verification
- Security scanning
- Compliance check

## Incident Response

### Critical Issues
1. Backend API down
   - Check Vercel dashboard for errors
   - Review logs for root cause
   - Rollback if necessary
   - Notify stakeholders

2. Database connectivity issues
   - Check Neon dashboard
   - Verify connection strings
   - Scale database if needed
   - Contact Neon support if persistent

3. Frontend not loading
   - Check GitHub Pages status
   - Verify build process
   - Rollback to previous version if needed

### Escalation Process
- Level 1: Automated monitoring alerts
- Level 2: Development team notification
- Level 3: Management escalation for extended outages

## Performance Optimization

### Backend Optimization
- API response caching
- Database query optimization
- Vector search optimization
- Resource scaling based on usage

### Frontend Optimization
- Asset compression
- CDN configuration
- Image optimization
- Bundle size reduction

## Content Management

### Adding New Content
1. Create markdown file in docs/
2. Update sidebar configuration
3. Test locally
4. Deploy to production
5. Verify search indexing

### Content Updates
1. Update existing markdown files
2. Verify internal links
3. Update citations if needed
4. Test with chatbot functionality
5. Deploy and verify

## User Management

### Account Monitoring
- Registration trends
- Active user metrics
- Authentication failures
- Profile completeness

### Personalization Analytics
- Content recommendation effectiveness
- Learning path completion rates
- User engagement metrics
- Feedback analysis

## Security Procedures

### Access Control
- API key management
- User authentication monitoring
- Admin access control
- Data privacy compliance

### Data Protection
- User data encryption
- API rate limiting
- Input validation
- Audit logging

## Troubleshooting

### Common Issues
1. Slow API responses
   - Check database connection
   - Verify Qdrant connectivity
   - Review query complexity

2. Chatbot not responding
   - Verify Gemini API access
   - Check vector search functionality
   - Review context injection

3. Search not working
   - Verify index integrity
   - Check content ingestion
   - Review search configuration

### Diagnostic Commands
\`\`\`bash
# Check backend health
curl https://your-backend-url/health/ping

# Check database connectivity
curl https://your-backend-url/health/db

# Check vector database
curl https://your-backend-url/health/vector
\`\`\`
EOF

    echo "Operational procedures created!"
}

# Function to create user guides
create_user_guides() {
    echo "Creating user guides..."

    cat > /mnt/d/hackathon/AI_Humanoid_Robotics/docs/user-guide.md << EOF
# User Guide for Physical AI & Humanoid Robotics Textbook

## Getting Started

### Account Creation
1. Visit the textbook website
2. Click "Sign Up" to create an account
3. Provide your email and set a password
4. Optionally add your background information (beginner, intermediate, advanced)

### Navigation
- Use the sidebar to browse textbook content
- Use the search bar to find specific topics
- Click on "Chatbot" icon for AI assistance

## Using the Chatbot

### Basic Interaction
1. Click the chatbot icon in the bottom-right corner
2. Type your question about Physical AI or Humanoid Robotics
3. Press Enter or click Send to submit

### Context Injection
1. Select text on any textbook page
2. The chatbot will automatically use this context
3. Ask a question related to the selected text
4. The response will be tailored to the context

### Feedback System
- Click 👍 to indicate helpful responses
- Click 👎 to indicate unhelpful responses
- Your feedback helps improve the system

## Personalization Features

### Profile Management
1. Click on your profile icon (if logged in)
2. Update your background information
3. Set learning preferences

### Learning Paths
- View personalized learning paths on your dashboard
- Track your progress through content
- Get recommendations based on your background

### Content Recommendations
- Recommendations appear on your dashboard
- Based on your learning history and preferences
- Contextually relevant to current content

## Accessibility Features

### Keyboard Navigation
- Use Tab to navigate interactive elements
- Use Enter to activate buttons and links
- Screen readers are fully supported

### Text Adjustment
- Zoom in/out using browser controls
- High contrast mode available
- Text spacing adjustable

## Translation Features

### Language Switching
1. Use the language selector in the header
2. Choose between English and Urdu
3. Content will translate automatically

### Technical Term Preservation
- Technical terms are preserved in translations
- Context-appropriate translations provided
- Quality verified for technical accuracy

## Troubleshooting

### Common Issues
1. Chatbot not responding
   - Check internet connection
   - Refresh the page
   - Clear browser cache

2. Content not loading
   - Check network connection
   - Try a different browser
   - Contact support if issue persists

3. Login problems
   - Verify email and password
   - Use "Forgot Password" if needed
   - Check spam folder for verification emails

## Getting Help

### Support Channels
- Use the chatbot for content-related questions
- Email support: support@physical-ai-textbook.com
- GitHub Issues: Report technical problems

### Feedback
- Use the feedback buttons in the chatbot
- Submit content suggestions
- Report technical issues

## Advanced Features

### Text Selection and Context
- Select any text in the textbook
- Ask the chatbot about the selected content
- Get context-aware responses

### Session Management
- Chat history persists in your browser
- Start new sessions as needed
- History is private to your browser

### Content Interaction
- Follow links within chatbot responses
- Navigate to related content
- Use the search function for broader queries
EOF

    echo "User guides created!"
}

# Function to create API documentation
create_api_docs() {
    echo "Creating API documentation..."

    cat > /mnt/d/hackathon/AI_Humanoid_Robotics/docs/api-reference.md << EOF
# API Reference for Physical AI & Humanoid Robotics Textbook

## Base URL
\`\`\`bash
https://your-backend-url.vercel.app
\`\`\`

## Authentication
All authenticated endpoints require a Bearer token in the Authorization header:
\`\`\`bash
Authorization: Bearer <your-jwt-token>
\`\`\`

## API Endpoints

### Health Checks

#### GET /health/ping
Health check endpoint.

**Response:**
\`\`\`json
{
  "status": "healthy",
  "message": "API is running"
}
\`\`\`

#### GET /health/db
Database connectivity check.

**Response:**
\`\`\`json
{
  "status": "healthy",
  "database": "connected"
}
\`\`\`

### Authentication

#### POST /auth/register
Register a new user.

**Request Body:**
\`\`\`json
{
  "email": "user@example.com",
  "password": "securepassword123",
  "name": "User Name",
  "background": "intermediate"
}
\`\`\`

**Response:**
\`\`\`json
{
  "access_token": "jwt_token",
  "token_type": "bearer",
  "user_id": "user_id",
  "email": "user@example.com"
}
\`\`\`

#### POST /auth/login
Login with credentials.

**Request Body:**
\`\`\`json
{
  "email": "user@example.com",
  "password": "securepassword123"
}
\`\`\`

**Response:**
\`\`\`json
{
  "access_token": "jwt_token",
  "token_type": "bearer",
  "user_id": "user_id",
  "email": "user@example.com"
}
\`\`\`

### Chatbot Query

#### POST /api/query
Query the RAG system.

**Request Body:**
\`\`\`json
{
  "question": "Your question here",
  "selected_text": "Optional selected text for context injection"
}
\`\`\`

**Response:**
\`\`\`json
{
  "answer": "The answer to your question",
  "sources": ["source1", "source2"],
  "used_selected_text": true,
  "confidence_score": 0.85
}
\`\`\`

### User Profile

#### GET /api/profile
Get current user's profile.

**Headers:**
\`\`\`bash
Authorization: Bearer <token>
\`\`\`

**Response:**
\`\`\`json
{
  "id": "user_id",
  "email": "user@example.com",
  "name": "User Name",
  "background": "intermediate",
  "created_at": "2023-01-01T00:00:00Z",
  "updated_at": "2023-01-01T00:00:00Z"
}
\`\`\`

#### PUT /api/profile
Update user profile.

**Headers:**
\`\`\`bash
Authorization: Bearer <token>
\`\`\`

**Request Body:**
\`\`\`json
{
  "name": "Updated Name",
  "background": "advanced"
}
\`\`\`

### Content Recommendations

#### GET /api/recommendations
Get personalized content recommendations.

**Headers:**
\`\`\`bash
Authorization: Bearer <token>
\`\`\`

**Response:**
\`\`\`json
{
  "recommendations": [
    {
      "id": "content_id",
      "title": "Content Title",
      "description": "Content description",
      "category": "category"
    }
  ]
}
\`\`\`

### Learning Path

#### GET /api/learning-path
Get user's learning path.

**Headers:**
\`\`\`bash
Authorization: Bearer <token>
\`\`\`

**Response:**
\`\`\`json
{
  "personalized_path": [
    {
      "title": "Path Title",
      "content_ids": ["id1", "id2"],
      "completed_content": 2,
      "total_content": 5,
      "completion_percentage": 40.0
    }
  ],
  "custom_paths": []
}
\`\`\`

#### POST /api/learning-path/custom
Create custom learning path.

**Headers:**
\`\`\`bash
Authorization: Bearer <token>
\`\`\`

**Request Body:**
\`\`\`json
{
  "name": "My Path",
  "content_ids": ["id1", "id2", "id3"]
}
\`\`\`

### Progress Tracking

#### POST /api/progress/track
Track content progress.

**Headers:**
\`\`\`bash
Authorization: Bearer <token>
\`\`\`

**Request Body:**
\`\`\`json
{
  "content_id": "content_id",
  "progress": 50.0,
  "time_spent": 1200
}
\`\`\`

#### GET /api/progress
Get user progress.

**Headers:**
\`\`\`bash
Authorization: Bearer <token>
\`\`\`

**Response:**
\`\`\`json
{
  "progress_summary": {
    "total_contents": 10,
    "completed_contents": 3,
    "avg_progress": 45.0,
    "total_time_spent": 3600
  },
  "recent_progress": [
    {
      "content_id": "id",
      "title": "Title",
      "progress": 100.0,
      "time_spent": 1800,
      "updated_at": "2023-01-01T00:00:00Z"
    }
  ]
}
\`\`\`

### Translation

#### POST /api/translate
Translate text.

**Request Body:**
\`\`\`json
{
  "text": "Text to translate",
  "target_language": "ur",
  "source_language": "en"
}
\`\`\`

**Response:**
\`\`\`json
{
  "original_text": "Original text",
  "translated_text": "Translated text",
  "source_language": "en",
  "target_language": "ur"
}
\`\`\`

## Error Handling

### HTTP Status Codes
- 200: Success
- 400: Bad Request
- 401: Unauthorized
- 404: Not Found
- 500: Internal Server Error

### Error Response Format
\`\`\`json
{
  "detail": "Error message"
}
\`\`\`

## Rate Limiting
API requests are rate limited to prevent abuse. Exceeding limits will result in 429 responses.

## CORS Policy
The API allows requests from the frontend domain only.
EOF

    echo "API documentation created!"
}

# Execute deployment steps
create_deployment_docs
create_operational_docs
create_user_guides
create_api_docs
prepare_backend

echo "Deployment preparation completed!"
echo "Next steps:"
echo "1. Review the documentation files created"
echo "2. Set up your Vercel and GitHub Pages environments"
echo "3. Configure environment variables"
echo "4. Deploy the backend to Vercel"
echo "5. Deploy the frontend to GitHub Pages"