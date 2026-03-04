"use client";

interface StepDef {
  id: string;
  label: string;
}

interface Props<T extends string> {
  steps: StepDef[];
  current: T;
  /** The furthest step the user has reached — can go back to any step up to this */
  reached: T;
  onStepClick: (step: T) => void;
  accentColor?: "primary" | "accent";
}

export function StepIndicator<T extends string>({
  steps,
  current,
  reached,
  onStepClick,
  accentColor = "primary",
}: Props<T>) {
  const currentIdx = steps.findIndex((s) => s.id === current);
  const reachedIdx = steps.findIndex((s) => s.id === reached);

  const activeBg = accentColor === "accent" ? "bg-accent" : "bg-primary";
  const completedBg = accentColor === "accent" ? "bg-accent/20 text-accent" : "bg-primary/20 text-primary";
  const completedHover = accentColor === "accent" ? "hover:bg-accent/30" : "hover:bg-primary/30";

  return (
    <div className="mb-8 flex gap-2">
      {steps.map((s, i) => {
        const isCurrent = s.id === current;
        const isCompleted = i < currentIdx;
        const isReachable = i <= reachedIdx;

        let className = "flex-1 rounded-full py-1.5 text-center text-xs font-medium transition-colors ";

        if (isCurrent) {
          className += `${activeBg} text-white`;
        } else if (isCompleted) {
          className += `${completedBg} ${isReachable ? `cursor-pointer ${completedHover}` : ""}`;
        } else if (isReachable) {
          className += `bg-surface text-text-secondary cursor-pointer hover:bg-surface-hover`;
        } else {
          className += "bg-surface text-text-secondary/40 cursor-not-allowed";
        }

        return (
          <button
            key={s.id}
            type="button"
            disabled={!isReachable}
            onClick={() => isReachable && onStepClick(s.id as T)}
            className={className}
          >
            {isCompleted && <span className="mr-1">&#10003;</span>}
            {s.label}
          </button>
        );
      })}
    </div>
  );
}
