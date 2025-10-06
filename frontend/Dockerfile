FROM oven/bun:1.1.22-alpine

WORKDIR /app

# Copy package files
COPY package*.json bun.lockb* ./

# Install dependencies
RUN bun install

# Copy source code
COPY . .

# Expose port
EXPOSE 3000

# Start the application in development mode (faster startup)
CMD ["bun", "run", "dev"]