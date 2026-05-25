FROM node:18-alpine AS build

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .

# VUE_APP_MOCK_ENABLED 控制 mock 开关
# 默认 false（生产安全）；docker-compose.dev.yml 覆盖为 true
ARG VUE_APP_MOCK_ENABLED=false
ENV VUE_APP_MOCK_ENABLED=$VUE_APP_MOCK_ENABLED

RUN npm run build

FROM nginx:1.18-alpine

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
