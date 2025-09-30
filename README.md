# Facebook Main Tool - Lucifer Tool

A comprehensive Facebook automation and management system with advanced features.

## Features

- 🔍 **Token Checker**: Validate Facebook access tokens
- 📱 **Show All Posts**: Fetch and display user's Facebook posts
- 👥 **Group UID Fetcher**: Get Facebook group and conversation UIDs
- 💬 **Post Commenter**: Automated commenting system
- 🔐 **Access Key System**: Secure login with approval system
- ⚡ **Health Monitoring**: Built-in uptime monitoring
- 🎨 **Modern UI**: Beautiful, responsive interface with animations

## Installation

1. Clone this repository
2. Install dependencies: `pip install -r requirements.txt`
3. Set environment variables:
   - `SECRET_KEY`: Flask secret key
   - `APPROVAL_APP_URL`: URL of the approval system
   - `PORT`: Port number (default: 5000)

## Deployment on Render.com

1. Connect your GitHub repository to Render.com
2. Create a new Web Service
3. Set build command: `pip install -r requirements.txt`
4. Set start command: `gunicorn app:app`
5. Add environment variables in Render dashboard

## Environment Variables

- `SECRET_KEY`: Your Flask secret key
- `APPROVAL_APP_URL`: URL of the approval system (e.g., https://your-approval-app.onrender.com/check_key)
- `PORT`: Port number (automatically set by Render.com)

## Usage

1. Visit the welcome page
2. Login with your access key (must be approved by admin)
3. Use various tools from the dashboard
4. Monitor health at `/health` endpoint

## Security

- All user sessions are secured
- Access keys must be approved by admin
- Input validation and error handling
- HTTPS recommended for production

## Support

For issues or questions, contact the administrator.

## License

Private use only.
