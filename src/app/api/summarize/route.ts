import Anthropic from "@anthropic-ai/sdk";
import { NextRequest, NextResponse } from "next/server";

const anthropic = new Anthropic();

export async function POST(req: NextRequest) {
  try {
    const { transcript } = await req.json();

    if (!transcript || typeof transcript !== "string") {
      return NextResponse.json(
        { error: "Meeting transcript is required" },
        { status: 400 }
      );
    }

    const message = await anthropic.messages.create({
      model: "claude-sonnet-4-20250514",
      max_tokens: 2048,
      messages: [
        {
          role: "user",
          content: `You are a professional meeting assistant. Summarize the following meeting transcript into a clear, well-structured summary. Include:

1. **Meeting Overview** - A brief 2-3 sentence overview of what the meeting was about
2. **Key Discussion Points** - The main topics discussed, with brief descriptions
3. **Decisions Made** - Any decisions that were reached during the meeting
4. **Open Questions** - Any unresolved questions or topics that need further discussion

Format the output in clean markdown.

Meeting Transcript:
${transcript}`,
        },
      ],
    });

    const content = message.content[0];
    const text = content.type === "text" ? content.text : "";

    return NextResponse.json({ summary: text });
  } catch (error: unknown) {
    const errMsg =
      error instanceof Error ? error.message : "Failed to generate summary";
    return NextResponse.json({ error: errMsg }, { status: 500 });
  }
}
