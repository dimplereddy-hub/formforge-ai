# Use official Node image for frontend build
FROM node:20-alpine AS build
WORKDIR /app
COPY package*.json .
COPY postcss.config.js tailwind.config.js vite.config.js ./
COPY src ./src
COPY index.html ./
RUN npm install
RUN npm run build

# Production image
FROM nginx:stable-alpine
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
