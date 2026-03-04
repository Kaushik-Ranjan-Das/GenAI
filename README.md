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

## Deployment

Deploy to Vercel:

```bash
npx vercel
```

Set `ANTHROPIC_API_KEY` in your Vercel project environment variables.
