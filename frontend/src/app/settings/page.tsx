"use client";

import { useEffect, useState } from "react";
import { api, Settings } from "@/lib/api";
import { LLM_PROVIDERS, MUSIC_PROVIDERS, SEARCH_PROVIDERS } from "@/lib/constants";

export default function SettingsPage() {
  const [settings, setSettings] = useState<Settings | null>(null);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");

  useEffect(() => {
    api.getSettings().then(setSettings).catch(console.error);
  }, []);

  const handleSave = async () => {
    if (!settings) return;
    setSaving(true);
    setMessage("");
    try {
      const updated = await api.updateSettings(settings);
      setSettings(updated);
      setMessage("Settings saved successfully");
    } catch (err: any) {
      setMessage(`Error: ${err.message}`);
    }
    setSaving(false);
  };

  const handleTest = async (provider: string) => {
    try {
      const result = await api.testProvider(provider);
      setMessage(`${provider}: ${result.status} ${result.message || ""}`);
    } catch (err: any) {
      setMessage(`${provider}: Error - ${err.message}`);
    }
  };

  if (!settings) {
    return <div className="py-12 text-center text-text-secondary">Loading settings...</div>;
  }

  const currentLLM = LLM_PROVIDERS.find((p) => p.id === settings.llm_provider);
  const currentMusic = MUSIC_PROVIDERS.find((p) => p.id === settings.music_provider);

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <h1 className="text-2xl font-bold">Settings</h1>

      <div className="rounded-lg border border-border/50 bg-surface/50 px-4 py-2.5 text-sm text-text-secondary">
        You&apos;re using free local models. Everything works out of the box. Add API keys below to switch to cloud providers.
      </div>

      {/* LLM Provider */}
      <ProviderCard title="Text / Lyrics AI" badge={currentLLM?.needsKey ? "Cloud API" : "Local (Free)"}>
        <label className="text-sm text-text-secondary">Provider</label>
        <select
          value={settings.llm_provider}
          onChange={(e) => setSettings({ ...settings, llm_provider: e.target.value })}
          className="w-full rounded-md border border-border bg-background px-3 py-2 text-sm"
        >
          {LLM_PROVIDERS.map((p) => (
            <option key={p.id} value={p.id}>{p.name}</option>
          ))}
        </select>

        {currentLLM?.needsKey && (
          <>
            <label className="mt-3 text-sm text-text-secondary">API Key</label>
            <input
              type="password"
              value={settings.llm_api_key || ""}
              onChange={(e) => setSettings({ ...settings, llm_api_key: e.target.value })}
              placeholder="sk-..."
              className="w-full rounded-md border border-border bg-background px-3 py-2 text-sm"
            />
          </>
        )}

        <label className="mt-3 text-sm text-text-secondary">Model</label>
        <input
          value={settings.llm_model}
          onChange={(e) => setSettings({ ...settings, llm_model: e.target.value })}
          className="w-full rounded-md border border-border bg-background px-3 py-2 text-sm"
        />

        {settings.llm_provider === "ollama" && (
          <>
            <label className="mt-3 text-sm text-text-secondary">Ollama URL</label>
            <input
              value={settings.llm_base_url}
              onChange={(e) => setSettings({ ...settings, llm_base_url: e.target.value })}
              className="w-full rounded-md border border-border bg-background px-3 py-2 text-sm"
            />
          </>
        )}

        <button
          onClick={() => handleTest(settings.llm_provider)}
          className="mt-3 rounded-md border border-border px-3 py-1.5 text-xs hover:bg-surface-hover"
        >
          Test Connection
        </button>
      </ProviderCard>

      {/* Music Provider */}
      <ProviderCard title="Music Generation" badge={currentMusic?.needsKey ? "Cloud API" : "Local (Free)"}>
        <label className="text-sm text-text-secondary">Provider</label>
        <select
          value={settings.music_provider}
          onChange={(e) => setSettings({ ...settings, music_provider: e.target.value })}
          className="w-full rounded-md border border-border bg-background px-3 py-2 text-sm"
        >
          {MUSIC_PROVIDERS.map((p) => (
            <option key={p.id} value={p.id}>{p.name}</option>
          ))}
        </select>

        {currentMusic?.needsKey && (
          <>
            <label className="mt-3 text-sm text-text-secondary">API Key</label>
            <input
              type="password"
              value={settings.music_api_key || ""}
              onChange={(e) => setSettings({ ...settings, music_api_key: e.target.value })}
              className="w-full rounded-md border border-border bg-background px-3 py-2 text-sm"
            />
          </>
        )}

        <label className="mt-3 text-sm text-text-secondary">Model</label>
        <input
          value={settings.music_model}
          onChange={(e) => setSettings({ ...settings, music_model: e.target.value })}
          className="w-full rounded-md border border-border bg-background px-3 py-2 text-sm"
        />
      </ProviderCard>

      {/* Search Provider */}
      <ProviderCard title="Web Search" badge={settings.search_provider ? "Enabled" : "Disabled"}>
        <label className="text-sm text-text-secondary">Provider</label>
        <select
          value={settings.search_provider || ""}
          onChange={(e) => setSettings({ ...settings, search_provider: e.target.value || null })}
          className="w-full rounded-md border border-border bg-background px-3 py-2 text-sm"
        >
          {SEARCH_PROVIDERS.map((p) => (
            <option key={p.id} value={p.id}>{p.name}</option>
          ))}
        </select>

        {settings.search_provider && (
          <>
            <label className="mt-3 text-sm text-text-secondary">API Key</label>
            <input
              type="password"
              value={settings.search_api_key || ""}
              onChange={(e) => setSettings({ ...settings, search_api_key: e.target.value })}
              className="w-full rounded-md border border-border bg-background px-3 py-2 text-sm"
            />
          </>
        )}
      </ProviderCard>

      {message && (
        <p className={`text-sm ${message.startsWith("Error") ? "text-red-400" : "text-green-400"}`}>
          {message}
        </p>
      )}

      <button
        onClick={handleSave}
        disabled={saving}
        className="w-full rounded-lg bg-primary py-2.5 text-sm font-medium text-white transition-colors hover:bg-primary-hover disabled:opacity-50"
      >
        {saving ? "Saving..." : "Save Settings"}
      </button>
    </div>
  );
}

function ProviderCard({
  title,
  badge,
  children,
}: {
  title: string;
  badge: string;
  children: React.ReactNode;
}) {
  return (
    <div className="rounded-xl border border-border bg-surface p-5">
      <div className="mb-4 flex items-center justify-between">
        <h2 className="font-semibold">{title}</h2>
        <span
          className={`rounded-full px-2.5 py-0.5 text-xs ${
            badge.includes("Local") || badge === "Disabled"
              ? "bg-green-400/10 text-green-400"
              : "bg-primary/10 text-primary"
          }`}
        >
          {badge}
        </span>
      </div>
      <div className="flex flex-col gap-1">{children}</div>
    </div>
  );
}
