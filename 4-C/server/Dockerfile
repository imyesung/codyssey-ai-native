FROM node:22-bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates python3 python3-pil python3-cryptography tzdata && rm -rf /var/lib/apt/lists/*
RUN python3 -c "import ssl; assert ssl.create_default_context().cert_store_stats()['x509_ca'] > 0"
WORKDIR /opt/aigo4c
COPY node-red/package.json node-red/package-lock.json ./node-red/
RUN npm --prefix node-red ci --omit=dev --ignore-scripts
COPY production ./production
COPY candidates.live.json ./
ENV PYTHONDONTWRITEBYTECODE=1
USER node
CMD ["python3", "-B", "production/live_server.py", "--node-root", "/opt/aigo4c/node-red", "--manifest", "/opt/aigo4c/candidates.live.json"]
