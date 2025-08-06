# 🚀 Snapzy Quick Start Guide

Get Snapzy up and running in under 5 minutes!

## ⚡ Super Quick Setup

```bash
# 1. Run the setup script
chmod +x setup.sh
./setup.sh

# 2. Configure environment variables
# Edit backend/.env with your MongoDB and Cloudinary credentials

# 3. Start both servers
# Terminal 1 - Backend
cd backend && npm run dev

# Terminal 2 - Frontend  
npm run dev
```

That's it! Open http://localhost:5173 and start using Snapzy.

## 🔧 Minimal Configuration

### MongoDB (Required)
```bash
# Option 1: Local MongoDB
brew install mongodb-community
brew services start mongodb-community

# Option 2: MongoDB Atlas (Cloud)
# Get connection string from https://cloud.mongodb.com
```

### Cloudinary (Required for image uploads)
1. Sign up at https://cloudinary.com (free tier available)
2. Get your credentials from the dashboard
3. Add to `backend/.env`:
```env
CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key  
CLOUDINARY_API_SECRET=your_api_secret
```

## 🎯 Test the App

1. **Register**: Create a new account
2. **Upload**: Share your first photo
3. **Explore**: Search for users and follow them
4. **Interact**: Like and comment on posts

## 🆘 Common Issues

**Can't connect to database?**
- Check if MongoDB is running: `mongosh`
- Verify connection string in `backend/.env`

**Image uploads not working?**
- Verify Cloudinary credentials in `backend/.env`
- Check file size (max 5MB)

**CORS errors?**
- Ensure `CLIENT_URL=http://localhost:5173` in `backend/.env`

## 📚 Need More Help?

Check the full [README.md](README.md) for detailed setup instructions and deployment guides.

---

Happy Snapzing! 📸