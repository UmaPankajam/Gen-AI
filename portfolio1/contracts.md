# Portfolio Website API Contracts

## Overview
This document outlines the API contracts for Uma Pankajam's portfolio website, detailing the backend implementation needed to replace mock data with real functionality.

## Current Frontend Mock Data (to be replaced)

### Contact Form Submissions
- **File**: `/app/frontend/src/data/mock.js`
- **Mock Function**: `mockContactData.submitContactForm()`
- **Current Behavior**: Simulates form submission with 1.5s delay, shows success message

## Backend API Endpoints to Implement

### 1. Contact Form Submission
**Endpoint**: `POST /api/contact`
**Purpose**: Handle contact form submissions from the portfolio website

**Request Body**:
```json
{
  "name": "string (required, max 100 chars)",
  "email": "string (required, valid email format)",
  "subject": "string (required, max 200 chars)", 
  "message": "string (required, max 1000 chars)"
}
```

**Response Success (201)**:
```json
{
  "success": true,
  "message": "Thank you for your message! I will get back to you soon.",
  "submissionId": "string"
}
```

**Response Error (400)**:
```json
{
  "success": false,
  "message": "Validation error message",
  "errors": ["array of specific field errors"]
}
```

### 2. Get Contact Submissions (Admin)
**Endpoint**: `GET /api/contact/submissions`
**Purpose**: Retrieve all contact form submissions (for admin use)

**Response Success (200)**:
```json
{
  "success": true,
  "data": [
    {
      "id": "string",
      "name": "string",
      "email": "string", 
      "subject": "string",
      "message": "string",
      "timestamp": "ISO date string",
      "status": "new|read|replied"
    }
  ]
}
```

## MongoDB Models

### ContactSubmission Model
```javascript
{
  _id: ObjectId,
  name: String (required, maxLength: 100),
  email: String (required, email validation),
  subject: String (required, maxLength: 200),
  message: String (required, maxLength: 1000),
  timestamp: Date (default: Date.now),
  status: String (enum: ['new', 'read', 'replied'], default: 'new'),
  ipAddress: String (optional, for spam protection),
  userAgent: String (optional, for analytics)
}
```

## Frontend Integration Changes

### Contact Component Updates
1. **Remove mock import**: Remove `import { mockContactData } from "../data/mock"`
2. **Update API calls**: Replace mock function with real API calls to backend
3. **Error handling**: Implement proper error handling for network failures
4. **Loading states**: Maintain current loading states during form submission

### API Integration Points
```javascript
// Replace this mock code:
const submissionData = {
  ...formData,
  timestamp: new Date().toISOString(),
  id: Math.random().toString(36).substr(2, 9)
};

// With real API call:
const response = await axios.post(`${API}/contact`, formData);
```

## Implementation Steps

### Backend Implementation
1. Create ContactSubmission MongoDB model with Pydantic schemas
2. Implement POST /api/contact endpoint with validation
3. Implement GET /api/contact/submissions endpoint  
4. Add basic rate limiting for contact form submissions
5. Add email validation and sanitization
6. Test endpoints with proper error handling

### Frontend Integration  
1. Update Contact component to use real API endpoints
2. Remove mock data dependencies
3. Update error handling for real network scenarios
4. Test form submission flow end-to-end
5. Verify success/error message display

## Security Considerations
- Input validation and sanitization
- Rate limiting on contact form submissions
- Basic spam protection (optional: CAPTCHA integration)
- Email format validation
- XSS protection for message content

## Testing Requirements
- Unit tests for API endpoints
- Form validation testing
- Error scenario testing (network failures, validation errors)
- End-to-end contact form submission flow
- Rate limiting verification

## Notes
- The current mock implementation provides good UX patterns to maintain
- All existing frontend functionality (loading states, success messages) should be preserved
- Backend should return consistent response formats for easy frontend integration