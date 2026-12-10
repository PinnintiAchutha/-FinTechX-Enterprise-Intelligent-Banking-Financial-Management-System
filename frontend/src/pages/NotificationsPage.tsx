import React, { useEffect, useState } from "react";
import { Bell, CheckCheck } from "lucide-react";
import { operationsApi } from "../api/endpoints";
import { StatusBadge } from "../components/StatusBadge";
import type { NotificationItem } from "../types";

export const NotificationsPage: React.FC = () => {
  const [items, setItems] = useState<NotificationItem[]>([]);

  const load = async () => {
    const res = await operationsApi.listNotifications();
    setItems(res.data.results);
  };

  useEffect(() => {
    load();
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Notifications</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Transaction, security, KYC, loan, and budget alerts.
          </p>
        </div>
        <button
          type="button"
          onClick={() => operationsApi.markAllRead().then(load)}
          className="fx-btn-secondary text-xs"
        >
          <CheckCheck className="h-4 w-4" /> Mark All Read
        </button>
      </div>

      <div className="space-y-2">
        {items.map((n) => (
          <div
            key={n.id}
            className={`fx-card flex items-start justify-between gap-4 ${
              n.is_read ? "opacity-75" : "border-l-4 border-l-blue-500"
            }`}
          >
            <div className="flex gap-3">
              <Bell className="mt-1 h-4 w-4 text-blue-500" />
              <div>
                <p className="font-semibold">{n.title}</p>
                <p className="text-sm text-slate-500 dark:text-slate-400">{n.message}</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <StatusBadge value={n.category} />
              {!n.is_read && (
                <button
                  type="button"
                  onClick={() => operationsApi.markRead(n.id).then(load)}
                  className="fx-btn-secondary px-2.5 py-1 text-xs"
                >
                  Mark Read
                </button>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
