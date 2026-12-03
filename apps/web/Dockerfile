# Multi-stage build for the Chokhix dashboard.
# Stage 1 builds the static bundle; stage 2 serves it with nginx and proxies API
# paths to the api service so the browser talks to a single origin.

# ---- build ----
FROM node:22-alpine AS build
WORKDIR /app

# Install dependencies first so they cache independently of source changes.
COPY package.json package-lock.json* ./
RUN npm ci

COPY . .
RUN npm run build

# ---- serve ----
FROM nginx:1.27-alpine AS serve

# SPA + API-proxy configuration.
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Static assets produced by the build stage.
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80
HEALTHCHECK --interval=15s --timeout=5s --retries=5 \
  CMD wget -qO- http://127.0.0.1/ >/dev/null 2>&1 || exit 1

CMD ["nginx", "-g", "daemon off;"]
