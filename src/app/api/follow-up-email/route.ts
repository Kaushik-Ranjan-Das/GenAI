import Anthropic from "@anthropic-ai/sdk";
import { NextRequest, NextResponse } from "next/server";

const anthropic = new Anthropic();

export async function POST(req: NextRequest) {
  try {
    const { transcript, recipientName, senderName } = await req.json();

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
          content: `You are a professional meeting assistant. Draft a follow-up email based on the following meeting transcript.

The email should:
1. Thank attendees for their time
2. Summarize the key discussion points
3. List the action items with owners and deadlines
4. Mention any next steps or upcoming meetings
5. Be professional but warm in tone

${recipientName ? `Recipient: ${recipientName}` : "Address it to 'Team'"}
${senderName ? `Sender: ${senderName}` : ""}

Format as a complete email with Subject line, greeting, body, and sign-off.

Meeting Transcript:
${transcript}`,
        },
      ],
    });

    const content = message.content[0];
    const text = content.type === "text" ? content.text : "";

    return NextResponse.json({ email: text });
  } catch (error: unknown) {
    const errMsg =
      error instanceof Error
        ? error.message
        : "Failed to draft follow-up email";
    return NextResponse.json({ error: errMsg }, { status: 500 });
  }
}
