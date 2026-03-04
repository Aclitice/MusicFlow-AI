export const GENRES = [
  "pop", "rock", "jazz", "r&b", "hip-hop", "electronic",
  "classical", "lo-fi", "country", "folk", "metal", "latin",
  "blues", "reggae", "funk", "soul",
] as const;

export const SEGMENT_TYPES = [
  "intro", "verse", "pre_chorus", "chorus", "bridge", "outro",
] as const;

export const LLM_PROVIDERS = [
  { id: "ollama", name: "Ollama (Local)", needsKey: false },
  { id: "openai", name: "OpenAI", needsKey: true },
  { id: "claude", name: "Claude", needsKey: true },
  { id: "deepseek", name: "DeepSeek", needsKey: true },
] as const;

export const MUSIC_PROVIDERS = [
  { id: "musicgen_local", name: "MusicGen (Local)", needsKey: false },
  { id: "suno", name: "Suno", needsKey: true },
  { id: "udio", name: "Udio", needsKey: true },
] as const;

export const SEARCH_PROVIDERS = [
  { id: "", name: "Disabled", needsKey: false },
  { id: "serper", name: "Serper (Google)", needsKey: true },
  { id: "tavily", name: "Tavily", needsKey: true },
  { id: "searxng", name: "SearXNG", needsKey: true },
] as const;

export const STYLE_PRESETS = [
  { id: "jazz", name: "Jazz", description: "Smooth, sophisticated" },
  { id: "lo-fi", name: "Lo-fi", description: "Relaxed, nostalgic" },
  { id: "orchestral", name: "Orchestral", description: "Grand, cinematic" },
  { id: "edm", name: "EDM", description: "Electronic, energetic" },
  { id: "acoustic", name: "Acoustic", description: "Warm, stripped-back" },
  { id: "synthwave", name: "Synthwave", description: "Retro, neon" },
] as const;
