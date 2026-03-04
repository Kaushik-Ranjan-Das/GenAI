import Anthropic from "@anthropic-ai/sdk";
import { NextRequest, NextResponse } from "next/server";

const anthropic = new Anthropic();

export async function POST(req: NextRequest) {
  try {
    const { topic, duration, attendees, goals } = await req.json();

    if (!topic || typeof topic !== "string") {
      return NextResponse.json(
        { error: "Meeting topic is required" },
        { status: 400 }
      );
    }

    const message = await anthropic.messages.create({
      model: "claude-sonnet-4-20250514",
      max_tokens: 2048,
      messages: [
        {
          role: "user",
          content: `You are a professional meeting assistant. Generate a detailed meeting agenda based on the following information:

**Meeting Topic:** ${topic}
${duration ? `**Duration:** ${duration} minutes` : "**Duration:** 60 minutes"}
${attendees ? `**Attendees:** ${attendees}` : ""}
${goals ? `**Goals:** ${goals}` : ""}

Create a structured agenda that includes:
1. Time allocations for each section
2. Opening/welcome
3. Main discussion topics broken into logical sections
4. Time for Q&A
5. Action items review
6. Closing/next steps

Format in clean markdown with time blocks.`,
        },
      ],
    });

    const content = message.content[0];
    const text = content.type === "text" ? content.text : "";

    return NextResponse.json({ agenda: text });
  } catch (error: unknown) {
    const errMsg =
      error instanceof Error ? error.message : "Failed to generate agenda";
    return NextResponse.json({ error: errMsg }, { status: 500 });
  }
}
