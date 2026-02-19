# Jarvis Assistant - Deployment Guide

This guide covers deploying Jarvis in production environments.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Docker Deployment](#docker-deployment)
- [Manual Deployment](#manual-deployment)
- [Cloud Deployment](#cloud-deployment)
- [Security Considerations](#security-considerations)
- [Monitoring](#monitoring)
- [Backup and Restore](#backup-and-restore)

## Prerequisites

- Docker & Docker Compose (for containerized deployment)
- Groq API Key ([Get one here](https://console.groq.com/keys))
- 2GB RAM minimum, 4GB recommended
- 5GB disk space

## Docker Deployment (Recommended)

### 1. Quick Start with Docker Compose

```bash
# Clone the repository
cd jarvis

# Copy environment template
cp .env.production .env

# Edit .env and add your Groq API key
nano .env

# Build and start services
docker-compose up -d

# Check logs
docker-compose logs -f

# Stop services
docker-compose down
```

### 2. Build Images

```bash
# Build backend image
docker build -f Dockerfile.backend -t jarvis-backend:latest .

# Build frontend image
docker build -f Dockerfile.frontend -t jarvis-frontend:latest .
```

### 3. Run Containers

```bash
# Run backend
docker run -d \
  --name jarvis-backend \
  -p 8000:8000 \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/logs:/app/logs \
  -e GROQ_API_KEY=your_key_here \
  jarvis-backend:latest

# Run frontend
docker run -d \
  --name jarvis-frontend \
  -p 3000:80 \
  --link jarvis-backend:backend \
  jarvis-frontend:latest
```

### 4. Health Checks

```bash
# Check backend health
curl http://localhost:8000/health

# Check frontend
curl http://localhost:3000
```

## Manual Deployment

### 1. System Requirements

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install -y python3.10 python3-pip nodejs npm firefox

# Create jarvis user (optional but recommended)
sudo useradd -m -s /bin/bash jarvis
sudo su - jarvis
```

### 2. Application Setup

```bash
# Create conda environment
conda create -n jarvis python=3.10 -y
conda activate jarvis

# Install dependencies
cd /opt/jarvis
pip install -r backend/requirements.txt
cd frontend && npm install && npm run build

# Configure environment
cp .env.production .env
nano .env  # Add your Groq API key
```

### 3. Systemd Service (Linux)

```bash
# Create backend service
sudo nano /etc/systemd/system/jarvis-backend.service
```

```ini
[Unit]
Description=Jarvis Assistant Backend
After=network.target

[Service]
Type=simple
User=jarvis
WorkingDirectory=/opt/jarvis
Environment="PATH=/home/jarvis/miniconda3/envs/jarvis/bin"
Environment="PYTHONPATH=/opt/jarvis"
ExecStart=/home/jarvis/miniconda3/envs/jarvis/bin/python backend/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# Enable and start service
sudo systemctl enable jarvis-backend
sudo systemctl start jarvis-backend
sudo systemctl status jarvis-backend
```

### 4. Nginx Reverse Proxy

```bash
sudo nano /etc/nginx/sites-available/jarvis
```

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # Frontend
    location / {
        root /opt/jarvis/frontend/dist;
        try_files $uri $uri/ /index.html;
    }

    # Backend API
    location /api/ {
        proxy_pass http://localhost:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # WebSocket
    location /ws {
        proxy_pass http://localhost:8000/ws;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/jarvis /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

## Cloud Deployment

### AWS ECS

```bash
# Push images to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin YOUR_ECR_URL
docker tag jarvis-backend:latest YOUR_ECR_URL/jarvis-backend:latest
docker push YOUR_ECR_URL/jarvis-backend:latest

# Create ECS task definition and service
# (Use provided task-definition.json template)
```

### Google Cloud Run

```bash
# Deploy backend
gcloud run deploy jarvis-backend \
  --image gcr.io/YOUR_PROJECT/jarvis-backend \
  --platform managed \
  --region us-central1 \
  --set-env-vars GROQ_API_KEY=your_key

# Deploy frontend
gcloud run deploy jarvis-frontend \
  --image gcr.io/YOUR_PROJECT/jarvis-frontend \
  --platform managed \
  --region us-central1
```

### DigitalOcean App Platform

```bash
# Use provided .do/app.yaml for configuration
doctl apps create --spec .do/app.yaml
```

## Security Considerations

### 1. Environment Variables

- Never commit `.env` files with real credentials
- Use secrets management (AWS Secrets Manager, HashiCorp Vault)
- Rotate API keys regularly

### 2. CORS Configuration

For production, update CORS in `backend/main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-domain.com"],  # Specific domain
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
```

### 3. HTTPS/TLS

Always use HTTPS in production:

```bash
# Let's Encrypt with Certbot
sudo certbot --nginx -d your-domain.com
```

### 4. Rate Limiting

Consider adding rate limiting middleware for production.

### 5. Firewall Rules

```bash
# UFW example
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw allow 22/tcp
sudo ufw enable
```

## Monitoring

### 1. Logs

```bash
# Docker logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Systemd logs
journalctl -u jarvis-backend -f

# Application logs
tail -f logs/jarvis.log
```

### 2. Health Endpoints

- Backend: `http://localhost:8000/health`
- Provides service status and availability

### 3. Metrics (Optional)

Consider adding:
- Prometheus for metrics
- Grafana for visualization
- Sentry for error tracking

## Backup and Restore

### Backup

```bash
# Backup data directory
tar -czf jarvis-backup-$(date +%Y%m%d).tar.gz data/ config/ models/

# Backup database
cp data/jarvis.db data/jarvis.db.backup
```

### Restore

```bash
# Restore from backup
tar -xzf jarvis-backup-YYYYMMDD.tar.gz

# Restore database
cp data/jarvis.db.backup data/jarvis.db
```

### Automated Backups

```bash
# Add to crontab
crontab -e

# Daily backup at 2 AM
0 2 * * * cd /opt/jarvis && tar -czf /backups/jarvis-$(date +\%Y\%m\%d).tar.gz data/ config/
```

## Scaling

### Horizontal Scaling

- Run multiple backend instances behind a load balancer
- Use Redis for shared session storage
- Consider message queue for async tasks

### Vertical Scaling

- Increase container resource limits
- Optimize Groq API calls with caching
- Use database connection pooling

## Troubleshooting

See [TROUBLESHOOTING.md](./TROUBLESHOOTING.md) for common issues and solutions.

## Support

- GitHub Issues: [Create an issue](https://github.com/yourusername/jarvis/issues)
- Documentation: [README.md](../README.md)
- User Guide: [USER_GUIDE.md](./USER_GUIDE.md)
