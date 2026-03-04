"use client";

import { useEffect, useRef, useState } from "react";

interface Props {
  audioUrl: string;
  height?: number;
}

export function WaveformPlayer({ audioUrl, height = 80 }: Props) {
  const containerRef = useRef<HTMLDivElement>(null);
  const wavesurferRef = useRef<any>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState("0:00");
  const [duration, setDuration] = useState("0:00");

  useEffect(() => {
    if (!containerRef.current || !audioUrl) return;

    let ws: any;

    const init = async () => {
      const WaveSurfer = (await import("wavesurfer.js")).default;
      ws = WaveSurfer.create({
        container: containerRef.current!,
        height,
        waveColor: "#6366f1",
        progressColor: "#a855f7",
        cursorColor: "#818cf8",
        barWidth: 2,
        barGap: 1,
        barRadius: 2,
        normalize: true,
        backend: "WebAudio",
      });

      ws.load(audioUrl);
      wavesurferRef.current = ws;

      ws.on("ready", () => {
        setDuration(formatTime(ws.getDuration()));
      });
      ws.on("audioprocess", () => {
        setCurrentTime(formatTime(ws.getCurrentTime()));
      });
      ws.on("play", () => setIsPlaying(true));
      ws.on("pause", () => setIsPlaying(false));
      ws.on("finish", () => setIsPlaying(false));
    };

    init();

    return () => {
      ws?.destroy();
    };
  }, [audioUrl, height]);

  const togglePlay = () => {
    wavesurferRef.current?.playPause();
  };

  return (
    <div className="rounded-lg border border-border bg-surface p-3">
      <div ref={containerRef} className="mb-2" />
      <div className="flex items-center justify-between">
        <button
          onClick={togglePlay}
          className="rounded-md bg-primary px-4 py-1.5 text-sm font-medium text-white transition-colors hover:bg-primary-hover"
        >
          {isPlaying ? "Pause" : "Play"}
        </button>
        <span className="text-xs text-text-secondary">
          {currentTime} / {duration}
        </span>
        <a
          href={audioUrl}
          download
          className="text-xs text-primary hover:underline"
        >
          Download
        </a>
      </div>
    </div>
  );
}

function formatTime(seconds: number): string {
  const m = Math.floor(seconds / 60);
  const s = Math.floor(seconds % 60);
  return `${m}:${s.toString().padStart(2, "0")}`;
}
