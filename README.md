# 📸 Snapzy - Instagram Clone

A full-stack social media application built with React, Node.js, Express, and MongoDB. Share photos, connect with friends, and discover amazing content.

![Snapzy](https://img.shields.io/badge/Snapzy-Social%20Media-blue)
![React](https://img.shields.io/badge/React-18.x-61dafb)
![Node.js](https://img.shields.io/badge/Node.js-18.x-green)
![MongoDB](https://img.shields.io/badge/MongoDB-6.x-green)
![TypeScript](https://img.shields.io/badge/TypeScript-5.x-blue)

## ✨ Features

### 🔐 Authentication
- User registration and login
- JWT-based authentication
- Protected routes and API endpoints
- Profile management

### 📱 Social Features
- Upload and share photos with captions
- Like and comment on posts
- Follow/unfollow users
- Real-time feed updates
- User search and discovery
- Profile pages with post grids

### 🎨 User Interface
- Modern, responsive design
- Mobile-first approach
- Instagram-like user experience
- Dark/light theme support
- Smooth animations and transitions

### 🚀 Technical Features
- Image upload with Cloudinary integration
- Real-time notifications
- Infinite scroll pagination
- Image optimization and compression
- RESTful API design
- Input validation and sanitization

## 🛠️ Tech Stack

### Frontend
- **React 18** - UI framework
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **React Router** - Navigation
- **Axios** - HTTP client
- **React Hot Toast** - Notifications
- **Lucide React** - Icons

### Backend
- **Node.js** - Runtime environment
- **Express.js** - Web framework
- **MongoDB** - Database
- **Mongoose** - ODM
- **JWT** - Authentication
- **Cloudinary** - Image storage
- **Multer** - File uploads
- **bcryptjs** - Password hashing

## 📦 Installation

### Prerequisites
- Node.js 18+ and npm
- MongoDB database
- Cloudinary account (for image uploads)

### 1. Clone the Repository
```bash
git clone <repository-url>
cd snapzy
```

### 2. Backend Setup
```bash
# Navigate to backend directory
cd backend

# Install dependencies
npm install

# Create environment file
cp .env.example .env

# Configure environment variables (see configuration section)
nano .env

# Start development server
npm run dev
```

### 3. Frontend Setup
```bash
# Navigate to frontend directory (from project root)
cd ../

# Install dependencies
npm install

# Create environment file
cp .env.example .env

# Configure environment variables
nano .env

# Start development server
npm run dev
```

## ⚙️ Configuration

### Backend Environment Variables (`backend/.env`)
```env
# Database
MONGODB_URI=mongodb://localhost:27017/snapzy
MONGODB_URI_PRODUCTION=mongodb+srv://username:password@cluster.mongodb.net/snapzy

# JWT
JWT_SECRET=your_super_secret_jwt_key_change_this_in_production
JWT_EXPIRE=7d

# Server
PORT=5000
NODE_ENV=development

# Cloudinary (for image uploads)
CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret

# Client URL (for CORS)
CLIENT_URL=http://localhost:5173
```

### Frontend Environment Variables (`/.env`)
```env
# API Configuration
VITE_API_URL=http://localhost:5000/api

# App Configuration
VITE_APP_NAME=Snapzy
VITE_APP_URL=http://localhost:5173
```

### Setting up Cloudinary
1. Create a free account at [Cloudinary](https://cloudinary.com/)
2. Get your Cloud Name, API Key, and API Secret from the dashboard
3. Add these to your backend `.env` file

### Setting up MongoDB
#### Local MongoDB
```bash
# Install MongoDB locally
# macOS with Homebrew
brew install mongodb-community

# Start MongoDB service
brew services start mongodb-community

# Use local connection string
MONGODB_URI=mongodb://localhost:27017/snapzy
```

#### MongoDB Atlas (Cloud)
1. Create account at [MongoDB Atlas](https://www.mongodb.com/atlas)
2. Create a new cluster
3. Get connection string and add to `.env`
4. Whitelist your IP address

## 🚀 Running the Application

### Development Mode
```bash
# Terminal 1 - Backend
cd backend
npm run dev

# Terminal 2 - Frontend
npm run dev
```

The application will be available at:
- Frontend: http://localhost:5173
- Backend API: http://localhost:5000

### Production Build
```bash
# Build frontend
npm run build

# Start backend in production
cd backend
npm start
```

## 📝 API Documentation

### Authentication Endpoints
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user
- `PUT /api/auth/profile` - Update profile

### Posts Endpoints
- `GET /api/posts/feed` - Get user feed
- `POST /api/posts` - Create new post
- `GET /api/posts/:id` - Get single post
- `PUT /api/posts/:id/like` - Like/unlike post
- `POST /api/posts/:id/comments` - Add comment
- `DELETE /api/posts/:id` - Delete post
- `GET /api/posts/user/:username` - Get user posts

### Users Endpoints
- `GET /api/users/:username` - Get user profile
- `PUT /api/users/:userId/follow` - Follow/unfollow user
- `GET /api/users/search` - Search users
- `GET /api/users/suggested` - Get suggested users
- `PUT /api/users/profile-picture` - Update profile picture

## 🎯 Usage

### Creating an Account
1. Visit the application
2. Click "Sign up" 
3. Fill in your details
4. Verify your account

### Posting Photos
1. Click the "+" icon in navigation
2. Select or drag an image
3. Add caption, location, and tags
4. Share your post

### Social Interactions
- Like posts by double-tapping or clicking the heart
- Comment on posts
- Follow users to see their content
- Search for new people to follow

## 🚢 Deployment

### Frontend Deployment (Vercel)
```bash
# Build the project
npm run build

# Deploy to Vercel
npx vercel

# Set environment variables in Vercel dashboard
```

### Backend Deployment (Railway/Render)
```bash
# Set environment variables
# Deploy using Railway CLI or Render dashboard
```

### Database (MongoDB Atlas)
- Use MongoDB Atlas for production database
- Update connection string in environment variables

## 📁 Project Structure

```
snapzy/
├── backend/                 # Node.js/Express backend
│   ├── config/             # Database and service configs
│   ├── controllers/        # Route controllers
│   ├── middleware/         # Custom middleware
│   ├── models/            # MongoDB models
│   ├── routes/            # API routes
│   ├── uploads/           # Local file storage
│   ├── .env               # Environment variables
│   ├── package.json       # Backend dependencies
│   └── server.js          # Main server file
├── src/                   # React frontend
│   ├── components/        # Reusable components
│   ├── context/          # React context
│   ├── pages/            # Page components
│   ├── types/            # TypeScript types
│   ├── utils/            # Utility functions
│   └── App.tsx           # Main app component
├── package.json          # Frontend dependencies
├── tailwind.config.js    # Tailwind configuration
├── vite.config.ts        # Vite configuration
└── README.md             # This file
```

## 🧪 Testing

### Running Tests
```bash
# Backend tests
cd backend
npm test

# Frontend tests
npm test
```

### Manual Testing
1. Test user registration and login
2. Upload and share posts
3. Like and comment functionality
4. Follow/unfollow users
5. Search functionality
6. Profile management

## 🔧 Troubleshooting

### Common Issues

#### MongoDB Connection Error
```bash
# Check if MongoDB is running
mongosh

# Restart MongoDB service
brew services restart mongodb-community
```

#### Cloudinary Upload Error
- Verify API credentials in `.env`
- Check image file size (max 5MB)
- Ensure file type is supported

#### CORS Error
- Check `CLIENT_URL` in backend `.env`
- Verify frontend URL matches

#### Build Errors
```bash
# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Authors

- **Snapzy Team** - *Initial work*

## 🙏 Acknowledgments

- Instagram for design inspiration
- MongoDB for excellent documentation
- Cloudinary for image management
- The open-source community

## 📞 Support

For support, email support@snapzy.com or join our Slack channel.

---

**Happy Coding! 🚀**