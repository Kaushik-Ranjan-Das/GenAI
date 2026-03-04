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
          content: `You are a professional meeting assistant. Extract all action items from the following meeting transcript. For each action item, identify:

1. **Task** - What needs to be done
2. **Owner** - Who is responsible (use the name mentioned, or "Unassigned" if unclear)
3. **Priority** - High, Medium, or Low based on context
4. **Deadline** - Any mentioned deadline, or "TBD" if not specified

Format as a numbered list with clear structure. Use markdown formatting.

Meeting Transcript:
${transcript}`,
        },
      ],
    });

    const content = message.content[0];
    const text = content.type === "text" ? content.text : "";

    return NextResponse.json({ actionItems: text });
  } catch (error: unknown) {
    const errMsg =
      error instanceof Error
        ? error.message
        : "Failed to extract action items";
    return NextResponse.json({ error: errMsg }, { status: 500 });
  }
}
