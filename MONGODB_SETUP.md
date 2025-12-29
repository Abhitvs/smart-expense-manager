# MongoDB Setup Guide

The Smart Expense Manager requires MongoDB to store user data and expenses. You have several options:

## Option 1: MongoDB Atlas (Recommended - Free Cloud Database)

1. **Create a MongoDB Atlas Account**
   - Go to https://www.mongodb.com/atlas
   - Click "Try Free" and create an account
   - Create a new cluster (free tier available)

2. **Get Connection String**
   - Click "Connect" on your cluster
   - Choose "Connect your application"
   - Copy the connection string (it looks like: `mongodb+srv://username:password@cluster.mongodb.net/database`)

3. **Update Settings**
   - Create a `.env` file in the project root if it doesn't exist
   - Add these variables:
   ```
   MONGODB_HOST=your-cluster-url.mongodb.net
   MONGODB_DB=smart_expense_manager
   MONGODB_USERNAME=your-username
   MONGODB_PASSWORD=your-password
   ```

## Option 2: Install MongoDB Locally (Windows)

1. **Download MongoDB**
   - Go to https://www.mongodb.com/try/download/community
   - Download MongoDB Community Server for Windows
   - Run the installer

2. **Start MongoDB Service**
   ```powershell
   # Start MongoDB as a Windows service
   net start MongoDB
   
   # Or run manually
   mongod --dbpath "C:\data\db"
   ```

3. **Verify Installation**
   ```powershell
   mongo --version
   ```

## Option 3: Use Docker (If you have Docker installed)

1. **Run MongoDB in Docker**
   ```bash
   docker run -d --name mongodb -p 27017:27017 mongo:latest
   ```

2. **Connect to it**
   - The application will automatically connect to `localhost:27017`

## Quick Start with MongoDB Atlas

1. **Create Atlas Account**: https://www.mongodb.com/atlas
2. **Create Free Cluster**
3. **Add Database User** with username/password
4. **Whitelist IP Address** (or use 0.0.0.0/0 for development)
5. **Get Connection String** and update your `.env` file:

```env
MONGODB_HOST=cluster0.xxxxx.mongodb.net
MONGODB_DB=smart_expense_manager
MONGODB_USERNAME=your_username
MONGODB_PASSWORD=your_password
```

6. **Restart the Django server**
   ```bash
   python manage.py runserver
   ```

## Troubleshooting

- **Connection Timeout**: Check if MongoDB service is running
- **Authentication Failed**: Verify username/password in Atlas
- **Network Error**: Check firewall settings and IP whitelist in Atlas

## Alternative: SQLite Development Mode

If you want to quickly test without MongoDB, we can temporarily use SQLite:

1. Comment out MongoEngine models
2. Use Django's built-in User model
3. Switch back to MongoDB when ready

Let me know if you need help with any of these options!