#!/bin/bash

# Start Meeting Companion with Cloudflare Tunnel
# This runs the Next.js server locally and exposes it via a public URL

set -e

# Check for .env.local
if [ ! -f .env.local ]; then
  echo "ERROR: .env.local not found."
  echo "Run: cp .env.example .env.local"
  echo "Then add your ANTHROPIC_API_KEY to .env.local"
  exit 1
fi

# Check for cloudflared
if ! command -v cloudflared &> /dev/null; then
  echo "cloudflared is not installed."
  echo ""
  echo "Install it:"
  echo "  macOS:   brew install cloudflared"
  echo "  Windows: winget install Cloudflare.cloudflared"
  echo "  Linux:   https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/"
  exit 1
fi

# Build the app
echo "Building the app..."
npm run build

# Start Next.js in background
echo "Starting server on http://localhost:3000..."
npm run start &
SERVER_PID=$!

# Wait for server to be ready
sleep 3

# Start Cloudflare Tunnel
echo ""
echo "Starting Cloudflare Tunnel..."
echo "Your public URL will appear below:"
echo ""
cloudflared tunnel --url http://localhost:3000

# Cleanup on exit
kill $SERVER_PID 2>/dev/null
