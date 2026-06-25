FROM node:18-alpine

WORKDIR /app

# Copy dependency configs
COPY package.json ./
RUN npm install

# Copy source code
COPY . .

# Build the Next.js application
RUN npm run build

EXPOSE 3000

# Run in production or development mode
CMD ["npm", "run", "dev"]
