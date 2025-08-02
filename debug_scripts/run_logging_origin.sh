#!/bin/bash
docker build -t nginx-server-origin ../nginx-server-origin
docker run -d \
  --name server-origin \
  -p 80:80 \
  -v "$(pwd)/../nginx-server-origin/nginx.conf:/etc/nginx/conf.d/default.conf:ro" \
  -v "$(pwd)/../nginx-server-origin/chunks:/usr/share/nginx/html:rw" \
  -e NGINX_USER=root \
  nginx-server-origin

# Log in tempo reale
docker logs -f server-origin