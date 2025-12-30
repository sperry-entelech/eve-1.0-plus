# Deployment Guide

How to get Eve 1 running in production. This assumes MVP (Tier 1) with SQLite.

## Requirements

- Python 3.11+
- A server (VPS, cloud VM, etc.) with:
  - 1GB RAM minimum
  - 10GB disk
  - Stable network
- Discord bot token + server with configured channels
- Telegram bot token + group/channel created
- Stripe account with products/prices configured
- Domain for admin interface (optional but recommended)

## Pre-Deployment Checklist

```
[ ] Discord bot created and added to server
[ ] Discord roles created: @Subscriber, @Admin
[ ] Discord channel #signals is subscriber-only
[ ] Telegram bot created via @BotFather
[ ] Telegram group/channel created, bot is admin
[ ] Stripe products created (monthly, annual)
[ ] Stripe webhook endpoint ready
[ ] Domain pointed to server (if using)
[ ] SSL certificate (use Let's Encrypt)
```

## Step 1: Server Setup

We recommend a simple VPS. DigitalOcean, Linode, Vultr, Hetzner all work.

```bash
# On a fresh Ubuntu 22.04 server

# Update system
sudo apt update && sudo apt upgrade -y

# Install Python
sudo apt install python3.11 python3.11-venv python3-pip -y

# Create app user
sudo useradd -m -s /bin/bash eve
sudo su - eve

# Clone repo
git clone https://github.com/sperry-entelech/eve-1.0-plus.git
cd eve-1.0-plus
```

## Step 2: Environment Setup

```bash
# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy and edit config
cp config/example.env .env
nano .env  # or vim, whatever
```

## Step 3: Configure Environment Variables

Edit `.env` with your values:

```bash
# Required
DISCORD_TOKEN=your_discord_bot_token
DISCORD_SIGNALS_CHANNEL_ID=123456789
DISCORD_SUBSCRIBER_ROLE_ID=987654321

TELEGRAM_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=-1001234567890

STRIPE_SECRET_KEY=sk_live_...
STRIPE_WEBHOOK_SECRET=whsec_...

ADMIN_PASSWORD=a_strong_password_here

# Optional
DATABASE_URL=sqlite:///eve.db  # default
LOG_LEVEL=INFO
SENTRY_DSN=  # for error tracking
```

## Step 4: Initialize Database

```bash
# Create database and tables
python -m src.core.db init

# Verify
python -m src.core.db check
```

## Step 5: Set Up Stripe Webhook

In Stripe Dashboard:
1. Go to Developers → Webhooks
2. Add endpoint: `https://yourdomain.com/webhooks/stripe`
3. Select events:
   - `checkout.session.completed`
   - `customer.subscription.updated`
   - `customer.subscription.deleted`
   - `invoice.payment_failed`
4. Copy webhook signing secret to `.env`

## Step 6: Run the Bots

We'll use systemd to keep everything running.

Create `/etc/systemd/system/eve-bot.service`:

```ini
[Unit]
Description=Eve Signal Bot
After=network.target

[Service]
Type=simple
User=eve
WorkingDirectory=/home/eve/eve-1.0-plus
Environment=PATH=/home/eve/eve-1.0-plus/venv/bin
ExecStart=/home/eve/eve-1.0-plus/venv/bin/python -m src.bot.main
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Create `/etc/systemd/system/eve-admin.service`:

```ini
[Unit]
Description=Eve Admin Interface
After=network.target

[Service]
Type=simple
User=eve
WorkingDirectory=/home/eve/eve-1.0-plus
Environment=PATH=/home/eve/eve-1.0-plus/venv/bin
ExecStart=/home/eve/eve-1.0-plus/venv/bin/python -m src.admin.main
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Start and enable:

```bash
sudo systemctl daemon-reload
sudo systemctl enable eve-bot eve-admin
sudo systemctl start eve-bot eve-admin
```

Check status:

```bash
sudo systemctl status eve-bot
sudo systemctl status eve-admin
```

## Step 7: Reverse Proxy (Nginx)

For the admin interface and webhooks.

Install Nginx:
```bash
sudo apt install nginx -y
```

Create `/etc/nginx/sites-available/eve`:

```nginx
server {
    listen 80;
    server_name admin.yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable and restart:

```bash
sudo ln -s /etc/nginx/sites-available/eve /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

## Step 8: SSL with Let's Encrypt

```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d admin.yourdomain.com
```

## Step 9: Verify Everything Works

```bash
# Check bot is running
sudo journalctl -u eve-bot -f

# Check admin is running
sudo journalctl -u eve-admin -f

# Test admin interface
curl -I https://admin.yourdomain.com

# Test Stripe webhook (from Stripe dashboard, send test event)
# Check logs for webhook received
```

## Monitoring

### Logs

```bash
# Bot logs
sudo journalctl -u eve-bot -n 100

# Admin logs
sudo journalctl -u eve-admin -n 100

# Follow logs
sudo journalctl -u eve-bot -f
```

### Health Checks

Add to cron for basic monitoring:

```bash
# Check every 5 minutes, restart if down
*/5 * * * * systemctl is-active eve-bot || systemctl restart eve-bot
*/5 * * * * systemctl is-active eve-admin || systemctl restart eve-admin
```

### Error Tracking

Consider adding Sentry for error tracking:

```bash
pip install sentry-sdk
```

Add to `.env`:
```
SENTRY_DSN=https://xxx@sentry.io/yyy
```

## Backup

### Database

```bash
# Daily backup script
#!/bin/bash
DATE=$(date +%Y%m%d)
cp /home/eve/eve-1.0-plus/eve.db /home/eve/backups/eve-$DATE.db
# Keep last 30 days
find /home/eve/backups -name "eve-*.db" -mtime +30 -delete
```

Add to cron:
```bash
0 3 * * * /home/eve/backup.sh
```

### Configuration

Keep `.env` backed up separately. Consider using a secrets manager for production.

## Updating

```bash
# SSH into server
sudo su - eve
cd eve-1.0-plus

# Pull latest
git pull origin main

# Update dependencies
source venv/bin/activate
pip install -r requirements.txt

# Run migrations if any
python -m src.core.db migrate

# Restart services
sudo systemctl restart eve-bot eve-admin
```

## Rollback

```bash
# Find previous commit
git log --oneline -10

# Reset to previous
git reset --hard <commit-hash>

# Restart
sudo systemctl restart eve-bot eve-admin
```

## Scaling (When Needed)

When SQLite becomes a bottleneck (probably 10k+ subscribers):

1. Set up Postgres
2. Update `DATABASE_URL` in `.env`
3. Run migration script
4. Update connection pooling config

When single server isn't enough:

1. Move database to managed Postgres (RDS, Cloud SQL)
2. Run multiple bot instances behind load balancer
3. Add Redis for queue management
4. Consider container orchestration (but probably not Kubernetes, that's overkill)

## Common Issues

**Bot not responding to commands:**
- Check bot has correct permissions in Discord/Telegram
- Check token is correct
- Check logs for errors

**Webhooks failing:**
- Verify webhook secret is correct
- Check server is accessible from internet
- Check SSL certificate is valid

**Signals not delivering:**
- Check channel/chat IDs are correct
- Check bot has permission to post
- Check queue is being processed (look at logs)

**Admin interface not loading:**
- Check service is running
- Check nginx config
- Check firewall allows port 80/443
