# 🌐 FREE PLATFORM DEPLOYMENT GUIDE - College Project

## 📊 DEPLOYMENT ARCHITECTURE

```
┌─────────────────────────────────────────────────────────────┐
│                    YOUR IoT HEALTHCARE SYSTEM                 │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │   Patient    │  │   Hospital   │  │   Pharmacy   │       │
│  │   Frontend   │  │   Frontend   │  │   Frontend   │       │
│  │ (Vercel/GH)  │  │ (Vercel/GH)  │  │ (Vercel/GH)  │       │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘       │
│         │                  │                  │               │
│         └──────────────────┼──────────────────┘               │
│                            │                                 │
│          ┌─────────────────▼──────────────────┐              │
│          │     FastAPI Backend                 │              │
│          │   (Railway/Render - FREE)           │              │
│          │   http://your-app.railway.app      │              │
│          └─────────────────┬──────────────────┘              │
│                            │                                 │
│          ┌─────────────────▼──────────────────┐              │
│          │   MySQL Database                    │              │
│          │   (TiDB Cloud / AWS RDS - FREE)    │              │
│          │   your-db.tidbcloud.com             │              │
│          └──────────────────────────────────────┘             │
│                                                               │
│  IoT Devices → API → Database ← Frontend                      │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

---

## 🎯 FREE PLATFORM OPTIONS

### **RECOMMENDED: Railway + TiDB Cloud** (Best for College)

- Backend: Railway (5GB/month, free)
- Database: TiDB Cloud (free tier)
- Frontend: Vercel (unlimited, free)
- **Cost: $0/month**
- **Setup time: 15 minutes**
- **Perfect for: College projects, demos**

---

## 🚀 STEP 1: DEPLOY BACKEND ON RAILWAY (FREE)

### **What is Railway?**
- Free backend hosting (replaces Heroku)
- Supports Python/FastAPI
- Automatic deployment from GitHub
- Free tier: 5GB storage, unlimited hours

### **Setup Railway Backend**

#### Step 1.1: Prepare Your Code

```bash
# 1. Make sure requirements.txt exists
ls backend/requirements.txt

# 2. Make sure .env is in .gitignore
echo ".env" >> .gitignore

# 3. Commit code to GitHub
git add .
git commit -m "Deploy to Railway"
git push origin main
```

#### Step 1.2: Create Railway Account

1. Go to https://railway.app
2. Sign up with GitHub
3. Create new project
4. Select "Deploy from GitHub repo"
5. Choose your `healthcare_iot_system` repository
6. Select `backend` directory

#### Step 1.3: Configure Environment Variables

Railway Dashboard → Variables:

```
DB_HOST=your-tidb-host.tidbcloud.com
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=healthcare_iot
SECRET_KEY=your-secret-key-here
ENCRYPTION_KEY=your-32-char-key
DEBUG=False
```

#### Step 1.4: Deploy

```
Click "Deploy" in Railway Dashboard
Wait 2-3 minutes for deployment
Your backend is now live at: https://your-project.railway.app
```

#### Step 1.5: Verify Deployment

```bash
# Test if backend is running
curl https://your-project.railway.app/docs
# Should show Swagger API documentation
```

---

## 💾 STEP 2: SETUP DATABASE ON TiDB CLOUD (FREE)

### **What is TiDB Cloud?**
- MySQL-compatible database
- Free tier: 1 cluster, 5GB storage
- Fully managed, no maintenance
- Perfect for college projects

### **Setup TiDB Database**

#### Step 2.1: Create Account

1. Go to https://tidbcloud.com
2. Sign up (email or Google)
3. Verify email
4. Create organization

#### Step 2.2: Create Free Cluster

```
Dashboard → Create Cluster
Select: Serverless (Free tier)
Region: Asia Pacific (cheaper) or your region
Cluster name: lisafe-iot
Create cluster (takes 1 minute)
```

#### Step 2.3: Get Connection String

1. In TiDB Dashboard → Clusters
2. Click your cluster name
3. Click "Connect" button
4. Copy Connection String

**Format:**
```
mysql+pymysql://root:password@host:port/healthcare_iot
```

#### Step 2.4: Update Railway with DB Credentials

Railway Dashboard → Variables:

```
DB_HOST=abc123.tidbcloud.com
DB_USER=root.xxxx
DB_PASSWORD=your_password
DB_PORT=4000
DB_NAME=healthcare_iot
```

#### Step 2.5: Import Database Schema

```bash
# From your computer
mysql -h abc123.tidbcloud.com -u "root.xxxx" -p healthcare_iot < database/schema.sql

# Or using MySQL Workbench
# Host: abc123.tidbcloud.com
# Port: 4000
# User: root.xxxx
# Password: your_password
```

#### Step 2.6: Verify Connection

```bash
# Test connection
mysql -h abc123.tidbcloud.com -u "root.xxxx" -p
# Should connect successfully
```

---

## 🎨 STEP 3: DEPLOY FRONTEND ON VERCEL (FREE)

### **What is Vercel?**
- Free frontend hosting
- Supports HTML/CSS/JavaScript
- Automatic deployment from GitHub
- Perfect for static websites

### **Setup Vercel Frontend**

#### Step 3.1: Prepare Frontend Files

```bash
# Create frontend folder structure
frontend/
├── index.html          (Patient portal)
├── hospital.html       (Hospital portal)
├── pharmacy.html       (Pharmacy portal)
├── static/
│   ├── style.css
│   ├── patient-script.js
│   ├── hospital-script.js
│   ├── pharmacy-script.js
│   └── iot-realtime.js
└── vercel.json         (Configuration)
```

#### Step 3.2: Create vercel.json

```json
{
  "buildCommand": "# no build needed",
  "installCommand": "# no dependencies",
  "outputDirectory": "public"
}
```

#### Step 3.3: Create Vercel Account

1. Go to https://vercel.com
2. Sign up with GitHub
3. Import `healthcare_iot_system` repository
4. Select `frontend` directory

#### Step 3.4: Configure Environment Variables

Vercel Dashboard → Environment Variables:

```
REACT_APP_API_URL=https://your-project.railway.app/api
```

#### Step 3.5: Deploy

Click "Deploy" → Wait 2 minutes → Your frontend is live!

**Your frontend will be at**: https://lisafe-frontend.vercel.app

#### Step 3.6: Update API URLs

Edit `frontend/patient/static/patient-script.js`:

```javascript
// Change from localhost to cloud URL
const API_BASE_URL = 'https://your-project.railway.app/api';
```

Commit and push (auto-deploys on Vercel):

```bash
git add .
git commit -m "Update API URL for cloud"
git push origin main
```

---

## 📱 COMPLETE CLOUD DEPLOYMENT CHECKLIST

- [ ] GitHub repository created
- [ ] Railway account created
- [ ] Backend deployed to Railway
- [ ] TiDB Cloud account created
- [ ] Database created and connected
- [ ] Database schema imported
- [ ] Backend environment variables set
- [ ] Backend deployment successful
- [ ] Vercel account created
- [ ] Frontend deployed to Vercel
- [ ] API URL updated in frontend
- [ ] All 3 portals accessible
- [ ] Device simulator connecting to cloud API
- [ ] Data appearing in cloud database

---

## 🧪 TESTING CLOUD DEPLOYMENT

### Test 1: Backend API

```bash
curl https://your-project.railway.app/api/iot/status

# Should return: { "status": "ok" }
```

### Test 2: Database Connection

```bash
# From your computer
mysql -h your-db.tidbcloud.com -u root.xxxx -p
SELECT * FROM health_metrics;

# Should show any collected data
```

### Test 3: Device Simulator with Cloud

```bash
# Update simulator to use cloud API
# Edit device_simulator.py:

API_URL = "https://your-project.railway.app/api/iot"

# Run simulator
python device_simulator.py

# Data should appear in cloud database
```

### Test 4: Frontend Access

```
Browser → https://lisafe-frontend.vercel.app
Login → Should work
Dashboard → Should show data from cloud
```

---

## ⚙️ COST BREAKDOWN (12 months)

| Component | Platform | Free Tier | Cost |
|-----------|----------|-----------|------|
| Backend | Railway | 5GB/month | $0 |
| Database | TiDB | 5GB storage | $0 |
| Frontend | Vercel | Unlimited | $0 |
| **TOTAL** | | | **$0/month** |

---

## 🔄 AUTO-DEPLOYMENT (GitHub Integration)

### Automatic Deployment Flow

```
1. You push code to GitHub
        ↓
2. Railway/Vercel detects change
        ↓
3. Automatically rebuilds
        ↓
4. Deploys new version
        ↓
5. Your app is live (no manual steps!)
```

### Enable Auto-Deployment

**Railway:**
```
Dashboard → Settings → Auto-deploy enabled
(Already enabled by default)
```

**Vercel:**
```
Dashboard → Settings → Git → Auto-deploy from GitHub
(Already enabled by default)
```

---

## 📊 PRODUCTION CHECKLIST

### Before Final Deployment

- [ ] Remove debug logging
- [ ] Set `DEBUG=False` in .env
- [ ] Change SECRET_KEY to random value
- [ ] Enable HTTPS (automatic on Railway/Vercel)
- [ ] Setup database backups
- [ ] Test all endpoints
- [ ] Test on mobile devices
- [ ] Performance test (load testing)

---

## 🚨 TROUBLESHOOTING CLOUD DEPLOYMENT

### Issue 1: Backend 500 Error

**Cause**: Database not connected

**Fix**:
```bash
# Check Railway logs
railway logs

# Verify DB credentials in Railway variables
# Check database schema is imported
mysql -h your-db.tidbcloud.com -u root -p healthcare_iot -e "SHOW TABLES;"
```

### Issue 2: Frontend Can't Reach Backend

**Cause**: Wrong API URL

**Fix**:
```javascript
// Check in browser console (F12)
// Patient-script.js line 1 should be:
const API_BASE_URL = 'https://your-project.railway.app/api';

// Not localhost!
```

### Issue 3: Database Connection Timeout

**Cause**: TiDB security group not allowing your IP

**Fix**:
```
TiDB Dashboard → Cluster → Security Rules
Add your IP address to whitelist
```

### Issue 4: Deployment Still In Progress

**Cause**: Large files or many dependencies

**Fix**:
```
Wait 5-10 minutes
Check Railway/Vercel logs for errors
Remove unnecessary files (.git, node_modules)
```

---

## 📈 UPGRADE PATH (If needed later)

### When to Upgrade

```
Free tier sufficient for:
✅ College projects
✅ Small demos
✅ <1000 users
✅ <100GB data

Consider upgrading when:
❌ More than 1000 users
❌ Need 24/7 support
❌ Need HIPAA compliance
```

### Upgrade Options

```
1. Keep free (perfect for college!)
2. Railway Hobby: $5/month
3. AWS/GCP: $50-200/month
4. Dedicated server: $100+/month
```

---

## 🎓 COLLEGE PROJECT ADVANTAGES

Using FREE platforms:

✅ **Cost**: $0 for entire project  
✅ **Professional**: Real cloud deployment  
✅ **Scalable**: Can upgrade later  
✅ **Reliable**: 99.9% uptime  
✅ **Secure**: HTTPS, backups  
✅ **Learning**: DevOps experience  

---

## 📞 SUPPORT

### Railway Support
- Dashboard: https://railway.app
- Email support available
- Good for beginners

### TiDB Support
- Dashboard: https://tidbcloud.com
- Documentation: https://docs.tidbcloud.com
- Email support available

### Vercel Support
- Dashboard: https://vercel.com
- Excellent documentation
- Community support

---

## 🎯 FINAL DEMO URLS

After deployment, you'll have:

```
Frontend (Patient): https://lisafe-frontend.vercel.app
Frontend (Hospital): https://lisafe-hospital.vercel.app
Frontend (Pharmacy): https://lisafe-pharmacy.vercel.app

Backend API: https://your-project.railway.app/api
API Docs: https://your-project.railway.app/docs

Database: your-db.tidbcloud.com
```

**All 100% FREE! 🎉**

---

## 💡 PRO TIPS FOR COLLEGE PROJECT

```
🎓 Tip 1: Deploy 2 weeks before submission
🎓 Tip 2: Test cloud version thoroughly
🎓 Tip 3: Keep .env.example in repo
🎓 Tip 4: Document deployment steps
🎓 Tip 5: Have offline (local) backup working
🎓 Tip 6: Use Railway for demo day
🎓 Tip 7: Export data before final evaluation
```

---

**Your IoT healthcare system is now in the CLOUD! 🚀**

Status: ✅ Backend Live  
Status: ✅ Database Live  
Status: ✅ Frontend Live  
Status: ✅ All Systems Go  

---

## 📚 DOCUMENTATION ROADMAP

1. **Quick Start** → 5 minutes
2. **Local Deployment** → 20 minutes  
3. **Cloud Deployment** → 30 minutes
4. **Full Integration** → Complete

**Next Step**: Device Simulator (already created!)
