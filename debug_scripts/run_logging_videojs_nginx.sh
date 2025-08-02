#!/bin/bash

# Costruisci l'immagine Nginx
docker build -t nginx-videojs -f ../videojs/Dockerfile.nginx ../videojs

# Avvia Nginx per servire i file dal build precedente
docker run -d \
  --name nginx-videojs \
  -p 8080:8080 \
  -v "$(pwd)/../videojs/dist:/usr/share/nginx/html" \
  nginx-videojs

# Mostra i log del container
docker logs -f nginx-videojs