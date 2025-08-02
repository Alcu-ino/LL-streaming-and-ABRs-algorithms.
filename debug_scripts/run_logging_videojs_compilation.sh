#!/bin/bash

# Costruisci l'immagine Node
docker build -t videojs-builder -f ../videojs/Dockerfile.node ../videojs

# Esegui il container per buildare e copiare i file in ./videojs/dist
docker run --name videojs \
  -v "$(pwd)/../videojs/dist:/output" \
  videojs-builder \
  sh -c "npm install && npm run build && cp -r /app/* /output/"