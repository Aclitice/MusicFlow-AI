"use client";

import { Task } from "@/lib/api";

interface Props {
  task: Task | null;
  isPolling: boolean;
}

export function TaskProgress({ task, isPolling }: Props) {
  if (!task) return null;

  const statusColor = {
    pending: "text-muted",
    processing: "text-primary",
    completed: "text-green-400",
    failed: "text-red-400",
  }[task.status] || "text-muted";

  return (
    <div className="rounded-lg border border-border bg-surface p-4">
      <div className="mb-2 flex items-center justify-between text-sm">
        <span className={statusColor}>
          {task.stage || task.status}
        </span>
        <span className="text-text-secondary">{task.progress}%</span>
      </div>

      <div className="h-2 overflow-hidden rounded-full bg-background">
        <div
          className="h-full rounded-full bg-primary transition-all duration-500"
          style={{ width: `${task.progress}%` }}
        />
      </div>

      {task.status === "failed" && task.error_message && (
        <p className="mt-2 text-sm text-red-400">{task.error_message}</p>
      )}

      {isPolling && (
        <div className="mt-2 flex items-center gap-2 text-xs text-text-secondary">
          <span className="inline-block h-2 w-2 animate-pulse rounded-full bg-primary" />
          Processing...
        </div>
      )}
    </div>
  );
}
