import React, { useEffect, useState } from "react";
import { MessageSquarePlus, CheckCircle } from "lucide-react";
import { operationsApi } from "../api/endpoints";
import { StatusBadge } from "../components/StatusBadge";
import { useAuth } from "../context/AuthContext";
import type { SupportTicket } from "../types";

export const SupportPage: React.FC = () => {
  const { user } = useAuth();
  const [tickets, setTickets] = useState<SupportTicket[]>([]);
  const [subject, setSubject] = useState("");
  const [category, setCategory] = useState("GENERAL");
  const [priority, setPriority] = useState("MEDIUM");
  const [description, setDescription] = useState("");
  const [replyMap, setReplyMap] = useState<Record<string, string>>({});

  const load = async () => {
    const res = await operationsApi.listTickets();
    setTickets(res.data.results);
  };

  useEffect(() => {
    load();
  }, []);

  const createTicket = async (e: React.FormEvent) => {
    e.preventDefault();
    await operationsApi.createTicket({ subject, description, category, priority });
    setSubject("");
    setDescription("");
    await load();
  };

  const sendReply = async (id: string) => {
    const body = (replyMap[id] || "").trim();
    if (!body) return;
    await operationsApi.replyTicket(id, body);
    setReplyMap((prev) => ({ ...prev, [id]: "" }));
    await load();
  };

  const isStaff = user && user.role !== "CUSTOMER";

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Customer Support Center</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Raise service requests, exchange threaded updates, and track resolution SLAs.
        </p>
      </div>

      <form onSubmit={createTicket} className="fx-card space-y-3">
        <h2 className="flex items-center gap-2 text-base font-semibold">
          <MessageSquarePlus className="h-4 w-4 text-blue-500" /> Open Support Ticket
        </h2>
        <div className="grid gap-3 sm:grid-cols-3">
          <input
            type="text"
            value={subject}
            onChange={(e) => setSubject(e.target.value)}
            placeholder="Subject"
            className="fx-input sm:col-span-1"
            required
          />
          <select value={category} onChange={(e) => setCategory(e.target.value)} className="fx-input">
            <option value="GENERAL">General</option>
            <option value="TRANSFERS">Transfers</option>
            <option value="CARDS">Cards</option>
            <option value="LOANS">Loans</option>
            <option value="KYC">KYC</option>
          </select>
          <select value={priority} onChange={(e) => setPriority(e.target.value)} className="fx-input">
            <option value="LOW">Low</option>
            <option value="MEDIUM">Medium</option>
            <option value="HIGH">High</option>
            <option value="URGENT">Urgent</option>
          </select>
        </div>
        <textarea
          rows={2}
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder="Describe your request..."
          className="fx-input"
          required
        />
        <button type="submit" className="fx-btn-primary">Submit Ticket</button>
      </form>

      <div className="space-y-4">
        {tickets.map((t) => (
          <div key={t.id} className="fx-card space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <p className="font-bold">
                  {t.ticket_number} · {t.subject}
                </p>
                <p className="text-xs text-slate-500">
                  {t.user_email} · {t.category} · Priority: {t.priority}
                </p>
              </div>
              <div className="flex items-center gap-2">
                <StatusBadge value={t.status} />
                {isStaff && t.status !== "RESOLVED" && (
                  <button
                    type="button"
                    onClick={() => operationsApi.resolveTicket(t.id, "Resolved via support console").then(load)}
                    className="fx-btn-primary px-2.5 py-1 text-xs"
                  >
                    <CheckCircle className="h-3.5 w-3.5" /> Resolve
                  </button>
                )}
              </div>
            </div>
            <p className="text-sm text-slate-600 dark:text-slate-300">{t.description}</p>
            {t.messages?.length > 0 && (
              <div className="space-y-1.5 rounded-lg bg-slate-100 p-3 dark:bg-slate-800">
                {t.messages.map((m) => (
                  <div key={m.id} className="text-xs">
                    <span className="font-semibold">{m.sender_email} ({m.sender_role}): </span>
                    <span>{m.body}</span>
                  </div>
                ))}
              </div>
            )}
            <div className="flex gap-2">
              <input
                type="text"
                value={replyMap[t.id] || ""}
                onChange={(e) => setReplyMap((prev) => ({ ...prev, [t.id]: e.target.value }))}
                placeholder="Write a reply..."
                className="fx-input"
              />
              <button type="button" onClick={() => sendReply(t.id)} className="fx-btn-secondary">
                Reply
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
