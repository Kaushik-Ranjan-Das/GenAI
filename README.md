# Meeting Companion

AI-powered meeting assistant built with Next.js and the Claude API. Helps you summarize meetings, extract action items, draft follow-up emails, and generate meeting agendas.

## Features

- **Meeting Notes** - Input and save meeting transcripts/notes
- **AI Summarization** - Generate structured summaries with key discussion points and decisions
- **Action Items Extraction** - Extract tasks with owners, priorities, and deadlines
- **Follow-up Email Drafting** - Generate professional follow-up emails from meeting notes
- **Agenda Generator** - Create structured meeting agendas for upcoming meetings

## Setup

1. Install dependencies:

```bash
npm install
```

2. Create a `.env.local` file with your Anthropic API key:

```bash
cp .env.example .env.local
# Edit .env.local and add your API key
```

3. Run the development server:

```bash
npm run dev
```

4. Open [http://localhost:3000](http://localhost:3000)

## Tech Stack

- **Frontend**: Next.js 14 with React and TypeScript
- **AI**: Claude API via `@anthropic-ai/sdk`
- **Styling**: Custom CSS with dark theme

## Deploy (Local Server + Cloudflare Tunnel)

Run the app on your PC and expose it to the internet with a free public URL — no cloud hosting needed.

### 1. Install cloudflared

- **macOS**: `brew install cloudflared`
- **Windows**: `winget install Cloudflare.cloudflared`
- **Linux**: [Download from Cloudflare](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/)

### 2. Set your API key

```bash
cp .env.example .env.local
# Edit .env.local and add your ANTHROPIC_API_KEY
```

### 3. Start with tunnel

```bash
npm run tunnel
```

This will:
1. Build the Next.js app
2. Start the server on `localhost:3000`
3. Create a Cloudflare Tunnel with a public `https://xxx.trycloudflare.com` URL

Share that URL with anyone — it works as long as your PC is running.

> **Note:** The free quick tunnel gives you a random URL each time. For a permanent custom domain, set up a [named Cloudflare Tunnel](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/).
