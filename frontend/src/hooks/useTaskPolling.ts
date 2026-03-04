"use client";

import { useEffect, useRef, useState } from "react";
import { api, Task } from "@/lib/api";

export function useTaskPolling(taskId: string | null, intervalMs = 2000) {
  const [task, setTask] = useState<Task | null>(null);
  const [isPolling, setIsPolling] = useState(false);
  const timerRef = useRef<NodeJS.Timeout | null>(null);

  useEffect(() => {
    if (!taskId) {
      setTask(null);
      return;
    }

    setIsPolling(true);

    const poll = async () => {
      try {
        const t = await api.getTask(taskId);
        setTask(t);
        if (t.status === "completed" || t.status === "failed") {
          setIsPolling(false);
          if (timerRef.current) clearInterval(timerRef.current);
        }
      } catch {
        setIsPolling(false);
        if (timerRef.current) clearInterval(timerRef.current);
      }
    };

    poll();
    timerRef.current = setInterval(poll, intervalMs);

    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
    };
  }, [taskId, intervalMs]);

  return { task, isPolling };
}
