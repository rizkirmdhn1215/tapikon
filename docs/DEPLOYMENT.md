# Deployment Guide — Ubuntu VPS

## Prerequisites

- Ubuntu 22.04+ VPS
- Docker Engine 24+ & Docker Compose v2
- Domain (optional, for HTTPS)
- Minimum: 4 GB RAM, 2 vCPU, 40 GB storage

---

## 1. Server Setup

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y git curl ufw

# Install Docker
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER
```

Configure firewall:

```bash
sudo ufw allow OpenSSH
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

---

## 2. Clone & Configure

```bash
git clone <repository-url> /opt/pikon
cd /opt/pikon
cp .env.example .env
```

Edit `.env` for production:

```env
POSTGRES_PASSWORD=<strong-password>
SECRET_KEY=<random-64-char-string>
CORS_ORIGINS=https://yourdomain.com
NEXT_PUBLIC_API_URL=https://api.yourdomain.com
```

---

## 3. Deploy with Docker Compose

```bash
docker compose up -d --build
docker compose ps
docker compose logs -f backend
```

Services:
- Frontend: port 3000
- Backend: port 8000
- PostgreSQL: port 5432 (internal)

---

## 4. Reverse Proxy (Nginx + SSL)

Install Nginx and Certbot:

```bash
sudo apt install -y nginx certbot python3-certbot-nginx
```

`/etc/nginx/sites-available/pikon`:

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
    }
}

server {
    listen 80;
    server_name api.yourdomain.com;

    client_max_body_size 20M;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/pikon /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
sudo certbot --nginx -d yourdomain.com -d api.yourdomain.com
```

---

## 5. Database Migration

Migrations run automatically on backend container start. Manual run:

```bash
docker compose exec backend sh -c "cd /app/prisma && npx prisma migrate deploy"
```

Seed endpoint config:

```bash
cd prisma && npm install && npx tsx seed.ts
```

---

## 6. TensorBoard (Optional)

For training visualization on VPS:

```bash
docker compose exec backend tensorboard --logdir=/app/tensorboard --host=0.0.0.0 --port=6006
```

Use SSH tunnel: `ssh -L 6006:localhost:6006 user@vps`

---

## 7. Backup

```bash
# Database backup
docker compose exec postgres pg_dump -U pikon pikon_db > backup_$(date +%Y%m%d).sql

# Model & upload backup
tar -czf pikon_data_$(date +%Y%m%d).tar.gz \
  $(docker volume inspect pikon_models_data -f '{{ .Mountpoint }}') \
  $(docker volume inspect pikon_uploads_data -f '{{ .Mountpoint }}')
```

---

## 8. Monitoring

```bash
docker compose logs -f --tail=100
curl http://localhost:8000/health
```

---

## 9. Updates

```bash
cd /opt/pikon
git pull
docker compose up -d --build
```

---

## Production Checklist

- [ ] Change default passwords in `.env`
- [ ] Enable HTTPS via Certbot
- [ ] Restrict PostgreSQL port (not exposed publicly)
- [ ] Configure automated backups
- [ ] Set up log rotation
- [ ] Train models with sufficient labeled dataset (≥50 samples recommended)
