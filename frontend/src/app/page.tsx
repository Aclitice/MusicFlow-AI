import Link from "next/link";

const cards = [
  {
    href: "/create",
    title: "Create from Scratch",
    desc: "Generate original songs with AI — lyrics, melodies, and full arrangements.",
    tags: ["Lyrics Generation", "Multi-Segment", "Style Control", "Local Models"],
    color: "primary",
    icon: (
      <svg
        className="h-8 w-8 text-primary"
        fill="none"
        viewBox="0 0 24 24"
        stroke="currentColor"
        strokeWidth={1.5}
      >
        <path
          strokeLinecap="round"
          strokeLinejoin="round"
          d="M9 9l10.5-3m0 6.553v3.75a2.25 2.25 0 01-1.632 2.163l-1.32.377a1.803 1.803 0 11-.99-3.467l2.31-.66a2.25 2.25 0 001.632-2.163zm0 0V2.25L9 5.25v10.303m0 0v3.75a2.25 2.25 0 01-1.632 2.163l-1.32.377a1.803 1.803 0 01-.99-3.467l2.31-.66A2.25 2.25 0 009 15.553z"
        />
      </svg>
    ),
  },
  {
    href: "/transform",
    title: "Transform Existing",
    desc: "Upload a song to separate vocals, convert voices, or restyle the music.",
    tags: ["Voice Conversion", "Stem Separation", "Restyle", "Audio Upload"],
    color: "accent",
    icon: (
      <svg
        className="h-8 w-8 text-accent"
        fill="none"
        viewBox="0 0 24 24"
        stroke="currentColor"
        strokeWidth={1.5}
      >
        <path
          strokeLinecap="round"
          strokeLinejoin="round"
          d="M16.023 9.348h4.992v-.001M2.985 19.644v-4.992m0 0h4.992m-4.993 0l3.181 3.183a8.25 8.25 0 0013.803-3.7M4.031 9.865a8.25 8.25 0 0113.803-3.7l3.181 3.182"
        />
      </svg>
    ),
  },
];

export default function Home() {
  return (
    <div className="flex min-h-[calc(100vh-12rem)] flex-col items-center justify-center gap-12">
      <div className="text-center">
        <h1 className="text-4xl font-bold text-text-primary sm:text-5xl">
          Music, <span className="text-primary">reimagined</span> by AI
        </h1>
        <p className="mt-3 text-lg text-text-secondary">
          Create original songs or transform existing music — all powered by local models.
        </p>
      </div>

      <div className="grid w-full max-w-3xl gap-6 sm:grid-cols-2">
        {cards.map((c) => (
          <Link
            key={c.href}
            href={c.href}
            className="group rounded-2xl border border-border bg-surface p-6 transition-all hover:border-primary/40 hover:bg-surface-hover"
          >
            <div className="mb-4">{c.icon}</div>
            <h2 className="text-xl font-semibold text-text-primary transition-colors group-hover:text-primary">
              {c.title}
            </h2>
            <p className="mt-2 text-sm text-text-secondary">{c.desc}</p>
            <div className="mt-4 flex flex-wrap gap-2">
              {c.tags.map((t) => (
                <span
                  key={t}
                  className="rounded-full bg-surface-hover px-2.5 py-0.5 text-xs text-text-secondary"
                >
                  {t}
                </span>
              ))}
            </div>
          </Link>
        ))}
      </div>

      <div className="rounded-xl border border-border bg-surface/50 px-6 py-3 text-center text-sm text-text-secondary">
        Running with local models by default — no API keys required.
        <br className="sm:hidden" />{" "}
        <span className="text-muted">
          Configure cloud providers in{" "}
          <Link href="/settings" className="text-primary hover:underline">
            Settings
          </Link>{" "}
          for higher quality.
        </span>
      </div>
    </div>
  );
}
