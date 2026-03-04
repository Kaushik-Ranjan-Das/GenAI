"use client";

import { useState } from "react";

type Tab = "notes" | "summarize" | "actions" | "email" | "agenda";

export default function Home() {
  const [activeTab, setActiveTab] = useState<Tab>("notes");
  const [transcript, setTranscript] = useState("");
  const [meetingTitle, setMeetingTitle] = useState("");

  // Saved meetings
  const [savedMeetings, setSavedMeetings] = useState<
    { title: string; transcript: string; date: string }[]
  >([]);

  // Results
  const [summary, setSummary] = useState("");
  const [actionItems, setActionItems] = useState("");
  const [email, setEmail] = useState("");
  const [agenda, setAgenda] = useState("");

  // Loading states
  const [loadingSummary, setLoadingSummary] = useState(false);
  const [loadingActions, setLoadingActions] = useState(false);
  const [loadingEmail, setLoadingEmail] = useState(false);
  const [loadingAgenda, setLoadingAgenda] = useState(false);

  // Error state
  const [error, setError] = useState("");

  // Email fields
  const [recipientName, setRecipientName] = useState("");
  const [senderName, setSenderName] = useState("");

  // Agenda fields
  const [agendaTopic, setAgendaTopic] = useState("");
  const [agendaDuration, setAgendaDuration] = useState("60");
  const [agendaAttendees, setAgendaAttendees] = useState("");
  const [agendaGoals, setAgendaGoals] = useState("");

  const saveMeeting = () => {
    if (!transcript.trim()) return;
    const title = meetingTitle.trim() || `Meeting ${savedMeetings.length + 1}`;
    setSavedMeetings((prev) => [
      { title, transcript, date: new Date().toLocaleDateString() },
      ...prev,
    ]);
    setMeetingTitle("");
  };

  const loadMeeting = (index: number) => {
    setTranscript(savedMeetings[index].transcript);
    setActiveTab("notes");
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
  };

  async function handleSummarize() {
    if (!transcript.trim()) {
      setError("Please enter meeting notes first");
      return;
    }
    setError("");
    setLoadingSummary(true);
    try {
      const res = await fetch("/api/summarize", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ transcript }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error);
      setSummary(data.summary);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to summarize");
    } finally {
      setLoadingSummary(false);
    }
  }

  async function handleActionItems() {
    if (!transcript.trim()) {
      setError("Please enter meeting notes first");
      return;
    }
    setError("");
    setLoadingActions(true);
    try {
      const res = await fetch("/api/action-items", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ transcript }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error);
      setActionItems(data.actionItems);
    } catch (err: unknown) {
      setError(
        err instanceof Error ? err.message : "Failed to extract action items"
      );
    } finally {
      setLoadingActions(false);
    }
  }

  async function handleFollowUpEmail() {
    if (!transcript.trim()) {
      setError("Please enter meeting notes first");
      return;
    }
    setError("");
    setLoadingEmail(true);
    try {
      const res = await fetch("/api/follow-up-email", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ transcript, recipientName, senderName }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error);
      setEmail(data.email);
    } catch (err: unknown) {
      setError(
        err instanceof Error ? err.message : "Failed to draft follow-up email"
      );
    } finally {
      setLoadingEmail(false);
    }
  }

  async function handleGenerateAgenda() {
    if (!agendaTopic.trim()) {
      setError("Please enter a meeting topic");
      return;
    }
    setError("");
    setLoadingAgenda(true);
    try {
      const res = await fetch("/api/agenda", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          topic: agendaTopic,
          duration: agendaDuration,
          attendees: agendaAttendees,
          goals: agendaGoals,
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error);
      setAgenda(data.agenda);
    } catch (err: unknown) {
      setError(
        err instanceof Error ? err.message : "Failed to generate agenda"
      );
    } finally {
      setLoadingAgenda(false);
    }
  }

  const tabs: { id: Tab; label: string }[] = [
    { id: "notes", label: "Meeting Notes" },
    { id: "summarize", label: "Summarize" },
    { id: "actions", label: "Action Items" },
    { id: "email", label: "Follow-up Email" },
    { id: "agenda", label: "Agenda Generator" },
  ];

  return (
    <div className="container">
      <header>
        <h1>Meeting Companion</h1>
        <p>AI-powered meeting assistant for notes, summaries, and more</p>
      </header>

      <div className="tabs">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            className={`tab ${activeTab === tab.id ? "active" : ""}`}
            onClick={() => {
              setActiveTab(tab.id);
              setError("");
            }}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {error && <div className="error">{error}</div>}

      {/* Meeting Notes Tab */}
      {activeTab === "notes" && (
        <div>
          <div className="card">
            <h2>Meeting Notes / Transcript</h2>
            <div className="form-group">
              <label>Meeting Title (optional)</label>
              <input
                type="text"
                placeholder="e.g. Weekly Standup - March 4"
                value={meetingTitle}
                onChange={(e) => setMeetingTitle(e.target.value)}
              />
            </div>
            <div className="form-group">
              <label>Paste or type your meeting notes below</label>
              <textarea
                placeholder="Paste your meeting transcript or notes here...&#10;&#10;Example:&#10;John: Let's start with the sprint review. Sarah, can you give us an update on the API integration?&#10;Sarah: Sure. We've completed the authentication module and the user endpoints are about 80% done..."
                value={transcript}
                onChange={(e) => setTranscript(e.target.value)}
                style={{ minHeight: "300px" }}
              />
            </div>
            <div className="actions-row">
              <button className="btn btn-primary" onClick={saveMeeting}>
                Save Meeting
              </button>
              <button
                className="btn btn-secondary"
                onClick={() => {
                  setTranscript("");
                  setMeetingTitle("");
                  setSummary("");
                  setActionItems("");
                  setEmail("");
                }}
              >
                Clear
              </button>
            </div>
          </div>

          {savedMeetings.length > 0 && (
            <div className="card">
              <h2>Saved Meetings</h2>
              <ul className="meeting-list">
                {savedMeetings.map((meeting, i) => (
                  <li key={i} onClick={() => loadMeeting(i)}>
                    <span className="meeting-title">{meeting.title}</span>
                    <span className="meeting-date">{meeting.date}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      {/* Summarize Tab */}
      {activeTab === "summarize" && (
        <div>
          <div className="card">
            <h2>Meeting Summary</h2>
            <p style={{ color: "var(--text-secondary)", marginBottom: "1rem" }}>
              Generate an AI-powered summary of your meeting notes.
              {!transcript && " Enter meeting notes in the Meeting Notes tab first."}
            </p>
            {transcript && (
              <div
                style={{
                  padding: "0.75rem",
                  background: "var(--bg-input)",
                  borderRadius: "8px",
                  marginBottom: "1rem",
                  fontSize: "0.85rem",
                  color: "var(--text-secondary)",
                  maxHeight: "100px",
                  overflow: "hidden",
                }}
              >
                {transcript.substring(0, 200)}
                {transcript.length > 200 && "..."}
              </div>
            )}
            <button
              className="btn btn-primary"
              onClick={handleSummarize}
              disabled={loadingSummary || !transcript}
            >
              {loadingSummary && <span className="spinner" />}
              {loadingSummary ? "Generating..." : "Generate Summary"}
            </button>
          </div>
          {summary && (
            <div className="card">
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  marginBottom: "1rem",
                }}
              >
                <h2>Result</h2>
                <button
                  className="copy-btn"
                  onClick={() => copyToClipboard(summary)}
                >
                  Copy
                </button>
              </div>
              <div className="result">{summary}</div>
            </div>
          )}
        </div>
      )}

      {/* Action Items Tab */}
      {activeTab === "actions" && (
        <div>
          <div className="card">
            <h2>Extract Action Items</h2>
            <p style={{ color: "var(--text-secondary)", marginBottom: "1rem" }}>
              Extract tasks, owners, priorities and deadlines from your meeting.
              {!transcript && " Enter meeting notes in the Meeting Notes tab first."}
            </p>
            {transcript && (
              <div
                style={{
                  padding: "0.75rem",
                  background: "var(--bg-input)",
                  borderRadius: "8px",
                  marginBottom: "1rem",
                  fontSize: "0.85rem",
                  color: "var(--text-secondary)",
                  maxHeight: "100px",
                  overflow: "hidden",
                }}
              >
                {transcript.substring(0, 200)}
                {transcript.length > 200 && "..."}
              </div>
            )}
            <button
              className="btn btn-primary"
              onClick={handleActionItems}
              disabled={loadingActions || !transcript}
            >
              {loadingActions && <span className="spinner" />}
              {loadingActions ? "Extracting..." : "Extract Action Items"}
            </button>
          </div>
          {actionItems && (
            <div className="card">
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  marginBottom: "1rem",
                }}
              >
                <h2>Action Items</h2>
                <button
                  className="copy-btn"
                  onClick={() => copyToClipboard(actionItems)}
                >
                  Copy
                </button>
              </div>
              <div className="result">{actionItems}</div>
            </div>
          )}
        </div>
      )}

      {/* Follow-up Email Tab */}
      {activeTab === "email" && (
        <div>
          <div className="card">
            <h2>Draft Follow-up Email</h2>
            <p style={{ color: "var(--text-secondary)", marginBottom: "1rem" }}>
              Generate a professional follow-up email based on your meeting.
              {!transcript && " Enter meeting notes in the Meeting Notes tab first."}
            </p>
            <div className="form-group">
              <label>Recipient Name (optional)</label>
              <input
                type="text"
                placeholder="e.g. Team, Sarah"
                value={recipientName}
                onChange={(e) => setRecipientName(e.target.value)}
              />
            </div>
            <div className="form-group">
              <label>Your Name (optional)</label>
              <input
                type="text"
                placeholder="e.g. John"
                value={senderName}
                onChange={(e) => setSenderName(e.target.value)}
              />
            </div>
            <button
              className="btn btn-primary"
              onClick={handleFollowUpEmail}
              disabled={loadingEmail || !transcript}
            >
              {loadingEmail && <span className="spinner" />}
              {loadingEmail ? "Drafting..." : "Draft Follow-up Email"}
            </button>
          </div>
          {email && (
            <div className="card">
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  marginBottom: "1rem",
                }}
              >
                <h2>Follow-up Email</h2>
                <button
                  className="copy-btn"
                  onClick={() => copyToClipboard(email)}
                >
                  Copy
                </button>
              </div>
              <div className="result">{email}</div>
            </div>
          )}
        </div>
      )}

      {/* Agenda Generator Tab */}
      {activeTab === "agenda" && (
        <div>
          <div className="card">
            <h2>Generate Meeting Agenda</h2>
            <p style={{ color: "var(--text-secondary)", marginBottom: "1rem" }}>
              Create a structured agenda for your upcoming meeting.
            </p>
            <div className="form-group">
              <label>Meeting Topic *</label>
              <input
                type="text"
                placeholder="e.g. Q1 Product Roadmap Review"
                value={agendaTopic}
                onChange={(e) => setAgendaTopic(e.target.value)}
              />
            </div>
            <div className="form-group">
              <label>Duration (minutes)</label>
              <input
                type="text"
                placeholder="60"
                value={agendaDuration}
                onChange={(e) => setAgendaDuration(e.target.value)}
              />
            </div>
            <div className="form-group">
              <label>Attendees (optional)</label>
              <input
                type="text"
                placeholder="e.g. Product team, Engineering leads"
                value={agendaAttendees}
                onChange={(e) => setAgendaAttendees(e.target.value)}
              />
            </div>
            <div className="form-group">
              <label>Goals (optional)</label>
              <textarea
                placeholder="e.g. Review Q1 progress, align on Q2 priorities, assign ownership for key initiatives"
                value={agendaGoals}
                onChange={(e) => setAgendaGoals(e.target.value)}
                style={{ minHeight: "100px" }}
              />
            </div>
            <button
              className="btn btn-primary"
              onClick={handleGenerateAgenda}
              disabled={loadingAgenda || !agendaTopic}
            >
              {loadingAgenda && <span className="spinner" />}
              {loadingAgenda ? "Generating..." : "Generate Agenda"}
            </button>
          </div>
          {agenda && (
            <div className="card">
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  marginBottom: "1rem",
                }}
              >
                <h2>Meeting Agenda</h2>
                <button
                  className="copy-btn"
                  onClick={() => copyToClipboard(agenda)}
                >
                  Copy
                </button>
              </div>
              <div className="result">{agenda}</div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
