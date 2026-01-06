# MEGAN Deployment Guide

## Prerequisites

- Docker & Docker Compose
- Kubernetes cluster (for production)
- GPU support (optional but recommended)
- 16GB+ RAM
- 100GB+ storage

## Local Development Deployment

### Using Docker Compose

1. **Clone repository:**
```bash
git clone <repository-url>
cd offc\ work
```

2. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with your settings
```

3. **Start services:**
```bash
cd deployment
docker-compose up -d
```

4. **Verify deployment:**
```bash
curl http://localhost:8000/health
```

Services available:
- MEGAN API: http://localhost:8000
- MLflow: http://localhost:5000
- Grafana: http://localhost:3000
- Prometheus: http://localhost:9090

---

## Production Deployment (Kubernetes)

### 1. Prepare Cluster

```bash
# Create namespace
kubectl create namespace megan-production

# Create secrets
kubectl create secret generic megan-secrets \
  --from-literal=SECRET_KEY="your-secret-key" \
  --from-literal=JWT_SECRET_KEY="your-jwt-key" \
  --from-literal=ENCRYPTION_KEY="your-encryption-key" \
  -n megan-production
```

### 2. Build and Push Image

```bash
# Build Docker image
docker build -t your-registry.com/megan:latest -f deployment/Dockerfile .

# Push to registry
docker push your-registry.com/megan:latest
```

### 3. Deploy to Kubernetes

```bash
# Apply configurations
kubectl apply -f deployment/k8s/deployment.yaml

# Verify deployment
kubectl get pods -n megan-production
kubectl get svc -n megan-production
```

### 4. Configure Ingress (Optional)

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: megan-ingress
  namespace: megan-production
spec:
  tls:
  - hosts:
    - api.megan.health
    secretName: megan-tls
  rules:
  - host: api.megan.health
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: megan-api-service
            port:
              number: 80
```

---

## On-Premise Hospital Deployment

### Air-Gapped Environment

1. **Prepare offline packages:**
```bash
# Download all dependencies
pip download -r requirements.txt -d ./packages

# Build Docker image
docker save megan:latest -o megan-image.tar
```

2. **Transfer to secure environment**

3. **Load and run:**
```bash
# Load Docker image
docker load -i megan-image.tar

# Run with local data
docker run -d \
  --name megan \
  --gpus all \
  -p 8000:8000 \
  -v /secure/data:/app/data \
  -v /secure/models:/app/models \
  -e HIPAA_MODE=true \
  -e ENVIRONMENT=production \
  megan:latest
```

---

## GPU Configuration

### NVIDIA GPU

```bash
# Install NVIDIA Docker runtime
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | \
  sudo tee /etc/apt/sources.list.d/nvidia-docker.list

sudo apt-get update && sudo apt-get install -y nvidia-docker2
sudo systemctl restart docker

# Test GPU
docker run --rm --gpus all nvidia/cuda:11.8.0-base-ubuntu22.04 nvidia-smi
```

---

## Monitoring Setup

### Prometheus Configuration

```yaml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'megan-api'
    static_configs:
      - targets: ['megan-api:8000']
```

### Grafana Dashboards

Import pre-built MEGAN dashboard:
1. Access Grafana (http://localhost:3000)
2. Login (admin/admin)
3. Import dashboard from `docs/grafana-dashboard.json`

---

## Scaling

### Horizontal Pod Autoscaling

```bash
# Already configured in deployment.yaml
# Scales between 3-10 pods based on CPU/Memory

# Manual scaling
kubectl scale deployment megan-api --replicas=5 -n megan-production
```

### Vertical Scaling

Adjust resource limits in deployment.yaml:
```yaml
resources:
  requests:
    memory: "8Gi"
    cpu: "4"
  limits:
    memory: "16Gi"
    cpu: "8"
```

---

## Backup & Recovery

### Database Backup

```bash
# Backup PostgreSQL
kubectl exec -n megan-production postgres-pod -- \
  pg_dump -U megan megan_db > backup.sql

# Restore
kubectl exec -i -n megan-production postgres-pod -- \
  psql -U megan megan_db < backup.sql
```

### Model Backup

```bash
# Backup models
kubectl cp megan-production/megan-pod:/app/models ./models-backup

# Restore
kubectl cp ./models-backup megan-production/megan-pod:/app/models
```

---

## Troubleshooting

### Check Logs

```bash
# Docker Compose
docker-compose logs -f megan-api

# Kubernetes
kubectl logs -f deployment/megan-api -n megan-production
```

### Common Issues

**Issue:** Out of memory
- Increase memory limits
- Enable model quantization
- Reduce batch size

**Issue:** Slow inference
- Enable GPU support
- Use model optimization
- Scale horizontally

**Issue:** Database connection failed
- Check connection strings
- Verify network policies
- Check credentials

---

## Security Checklist

- [ ] Update all default passwords
- [ ] Configure TLS certificates
- [ ] Enable audit logging
- [ ] Set up firewall rules
- [ ] Configure backup strategy
- [ ] Enable monitoring alerts
- [ ] Review access controls
- [ ] Test disaster recovery

---

## Support

For deployment assistance:
- Email: deploy@megan.health
- Documentation: https://docs.megan.health
- Discord: https://discord.gg/megan
