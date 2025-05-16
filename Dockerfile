# Stage 1: Build con Node.js
FROM node:24-alpine AS build

WORKDIR /app

# Copia tutto il codice (inclusa la cartella http-streaming-main)
RUN apk add --no-cache git
COPY ./http-streaming-main ./

RUN npm install
RUN npm run build

# Stage 2: Nginx per servire i file
FROM nginx:stable-alpine
# Copia configurazione nginx personalizzata
COPY nginx.conf /etc/nginx/nginx.conf

# Copia i file buildati
COPY --from=build /app /usr/share/nginx/html

# Espone la porta giusta
EXPOSE 8080

# Avvia nginx
CMD ["nginx", "-g", "daemon off;"]
