"use client";

import { useCallback, useRef, useState, useEffect } from "react";

interface Props {
  value: { x: number; y: number };
  onChange: (val: { x: number; y: number }) => void;
}

const MOOD_LABELS: Record<string, string> = {
  "low-dark": "Melancholic, Sad",
  "low-bright": "Peaceful, Dreamy",
  "high-dark": "Aggressive, Intense",
  "high-bright": "Upbeat, Joyful",
};

function getMoodLabel(x: number, y: number): string {
  const energy = x > 0.5 ? "high" : "low";
  const brightness = y > 0.5 ? "bright" : "dark";
  return MOOD_LABELS[`${energy}-${brightness}`] || "";
}

export function StylePad({ value, onChange }: Props) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [isDragging, setIsDragging] = useState(false);
  const size = 240;

  const draw = useCallback(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d")!;

    ctx.clearRect(0, 0, size, size);

    const gradient = ctx.createLinearGradient(0, 0, size, size);
    gradient.addColorStop(0, "rgba(99, 102, 241, 0.15)");
    gradient.addColorStop(0.5, "rgba(20, 20, 32, 0.3)");
    gradient.addColorStop(1, "rgba(168, 85, 247, 0.15)");
    ctx.fillStyle = gradient;
    ctx.fillRect(0, 0, size, size);

    ctx.strokeStyle = "rgba(42, 42, 62, 0.5)";
    ctx.setLineDash([4, 4]);
    ctx.beginPath();
    ctx.moveTo(size / 2, 0);
    ctx.lineTo(size / 2, size);
    ctx.moveTo(0, size / 2);
    ctx.lineTo(size, size / 2);
    ctx.stroke();
    ctx.setLineDash([]);

    const px = value.x * size;
    const py = (1 - value.y) * size;

    ctx.beginPath();
    ctx.arc(px, py, 10, 0, Math.PI * 2);
    ctx.fillStyle = "#6366f1";
    ctx.fill();
    ctx.strokeStyle = "#a855f7";
    ctx.lineWidth = 2;
    ctx.stroke();
  }, [value, size]);

  useEffect(() => {
    draw();
  }, [draw]);

  const handlePointer = (e: React.MouseEvent | React.PointerEvent) => {
    const rect = canvasRef.current!.getBoundingClientRect();
    const x = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
    const y = Math.max(0, Math.min(1, 1 - (e.clientY - rect.top) / rect.height));
    onChange({ x, y });
  };

  return (
    <div className="flex flex-col items-center gap-2">
      <div className="relative">
        <canvas
          ref={canvasRef}
          width={size}
          height={size}
          className="cursor-crosshair rounded-lg border border-border"
          onPointerDown={(e) => {
            setIsDragging(true);
            handlePointer(e);
          }}
          onPointerMove={(e) => isDragging && handlePointer(e)}
          onPointerUp={() => setIsDragging(false)}
          onPointerLeave={() => setIsDragging(false)}
        />
        <span className="absolute left-1 top-1 text-[10px] text-text-secondary">
          Calm
        </span>
        <span className="absolute right-1 top-1 text-[10px] text-text-secondary">
          Energetic
        </span>
        <span className="absolute bottom-1 left-1 text-[10px] text-text-secondary">
          Dark
        </span>
        <span className="absolute bottom-1 right-1 text-[10px] text-text-secondary">
          Bright
        </span>
      </div>
      <p className="text-sm text-primary">{getMoodLabel(value.x, value.y)}</p>
    </div>
  );
}
