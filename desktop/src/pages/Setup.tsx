import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useStore } from "../store";
import { invoke } from "@tauri-apps/api/core";
import { ChevronLeft, ChevronRight, Check } from "lucide-react";

const STEPS = ["Channel", "Content", "API Keys", "Voice", "Review"];

async function saveConfigToBridge(channel: Record<string, unknown>, creds: Record<string, unknown>) {
  try {
    await invoke("save_config", {
      configJson: JSON.stringify({ ...channel, ...creds }),
    });
  } catch {
    // Bridge not available (dev mode without Tauri)
  }
}

export default function Setup() {
  const [step, setStep] = useState(0);
  const { channelConfig, apiCredentials, setChannelConfig, setApiCredentials, completeSetup } = useStore();
  const navigate = useNavigate();

  const next = () => setStep((s) => Math.min(s + 1, STEPS.length - 1));
  const prev = () => setStep((s) => Math.max(s - 1, 0));
  const isLast = step === STEPS.length - 1;

  const handleFinish = () => {
    completeSetup();
    navigate("/dashboard");
  };

  useEffect(() => {
    if (isLast) saveConfigToBridge(channelConfig, apiCredentials);
  }, [step]);

  return (
    <div className="flex flex-1 items-center justify-center p-6">
      <div className="w-full max-w-xl">
        <div className="mb-8 flex items-center justify-between">
          {STEPS.map((s, i) => (
            <div key={s} className="flex items-center">
              <div
                className={`flex h-8 w-8 items-center justify-center rounded-full text-sm font-medium ${
                  i < step
                    ? "bg-brand-600 text-white"
                    : i === step
                    ? "border-2 border-brand-500 text-brand-400"
                    : "border-2 border-zinc-700 text-zinc-500"
                }`}
              >
                {i < step ? <Check className="h-4 w-4" /> : i + 1}
              </div>
              {i < STEPS.length - 1 && (
                <div
                  className={`mx-2 h-0.5 w-12 ${
                    i < step ? "bg-brand-600" : "bg-zinc-700"
                  }`}
                />
              )}
            </div>
          ))}
        </div>

        <div className="card min-h-[320px]">
          {step === 0 && (
            <div className="space-y-4">
              <h2 className="text-xl font-semibold">Channel Configuration</h2>
              <div>
                <label className="label">Channel Niche</label>
                <input
                  className="input"
                  placeholder="e.g., Health & Fitness"
                  value={channelConfig.niche}
                  onChange={(e) => setChannelConfig({ niche: e.target.value })}
                />
              </div>
              <div>
                <label className="label">Target Audience</label>
                <input
                  className="input"
                  placeholder="e.g., Men 25-45 interested in fitness"
                  value={channelConfig.targetAudience}
                  onChange={(e) => setChannelConfig({ targetAudience: e.target.value })}
                />
              </div>
              <div>
                <label className="label">Videos Per Day</label>
                <input
                  type="number"
                  min={1}
                  max={5}
                  className="input"
                  value={channelConfig.videosPerDay}
                  onChange={(e) => setChannelConfig({ videosPerDay: parseInt(e.target.value) || 1 })}
                />
              </div>
            </div>
          )}

          {step === 1 && (
            <div className="space-y-4">
              <h2 className="text-xl font-semibold">Content Preferences</h2>
              <div>
                <label className="label">Content Style</label>
                <select
                  className="input"
                  value={channelConfig.contentStyle}
                  onChange={(e) => setChannelConfig({ contentStyle: e.target.value as any })}
                >
                  <option value="ai_video">AI Video Generator</option>
                  <option value="talking_avatar">Talking Avatar</option>
                  <option value="storytelling">Storytelling</option>
                  <option value="educational_slideshow">Educational Slideshow</option>
                </select>
              </div>
              <div>
                <label className="label">Language</label>
                <select
                  className="input"
                  value={channelConfig.contentLanguage}
                  onChange={(e) => setChannelConfig({ contentLanguage: e.target.value })}
                >
                  <option>English</option>
                  <option>Spanish</option>
                  <option>Arabic</option>
                  <option>French</option>
                </select>
              </div>
            </div>
          )}

          {step === 2 && (
            <div className="space-y-4">
              <h2 className="text-xl font-semibold">API Credentials</h2>
              <p className="text-sm text-zinc-400">Stored securely on your machine.</p>
              <div>
                <label className="label">Gemini API Key</label>
                <input
                  className="input"
                  type="password"
                  placeholder="AI..."
                  value={apiCredentials.geminiApiKey}
                  onChange={(e) => setApiCredentials({ geminiApiKey: e.target.value })}
                />
              </div>
              <div>
                <label className="label">YouTube API Key</label>
                <input
                  className="input"
                  type="password"
                  placeholder="AIza..."
                  value={apiCredentials.youtubeApiKey}
                  onChange={(e) => setApiCredentials({ youtubeApiKey: e.target.value })}
                />
              </div>
            </div>
          )}

          {step === 3 && (
            <div className="space-y-4">
              <h2 className="text-xl font-semibold">Voice & Style</h2>
              <div>
                <label className="label">Voice Gender</label>
                <select
                  className="input"
                  value={channelConfig.voiceGender}
                  onChange={(e) => setChannelConfig({ voiceGender: e.target.value as any })}
                >
                  <option value="male">Male</option>
                  <option value="female">Female</option>
                </select>
              </div>
              <div>
                <label className="label">Voice Style</label>
                <select
                  className="input"
                  value={channelConfig.voiceStyle}
                  onChange={(e) => setChannelConfig({ voiceStyle: e.target.value as any })}
                >
                  <option value="natural">Natural</option>
                  <option value="energetic">Energetic</option>
                  <option value="calm">Calm</option>
                  <option value="professional">Professional</option>
                </select>
              </div>
            </div>
          )}

          {step === 4 && (
            <div className="space-y-4">
              <h2 className="text-xl font-semibold">Review Configuration</h2>
              <div className="space-y-2 text-sm">
                {[
                  ["Niche", channelConfig.niche],
                  ["Audience", channelConfig.targetAudience],
                  ["Style", channelConfig.contentStyle],
                  ["Videos/Day", String(channelConfig.videosPerDay)],
                  ["Language", channelConfig.contentLanguage],
                  ["Voice", `${channelConfig.voiceGender} / ${channelConfig.voiceStyle}`],
                  ["Gemini Key", apiCredentials.geminiApiKey ? "✓ Set" : "✗ Missing"],
                  ["YouTube Key", apiCredentials.youtubeApiKey ? "✓ Set" : "✗ Missing"],
                ].map(([k, v]) => (
                  <div key={k} className="flex justify-between border-b border-zinc-800 pb-1">
                    <span className="text-zinc-400">{k}</span>
                    <span className={v.includes("Missing") ? "text-red-400" : ""}>{v}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        <div className="mt-6 flex justify-between">
          <button
            onClick={prev}
            disabled={step === 0}
            className="btn-secondary flex items-center gap-1 disabled:opacity-30"
          >
            <ChevronLeft className="h-4 w-4" /> Back
          </button>
          {isLast ? (
            <button onClick={handleFinish} className="btn-primary flex items-center gap-1">
              Complete Setup <Check className="h-4 w-4" />
            </button>
          ) : (
            <button onClick={next} className="btn-primary flex items-center gap-1">
              Next <ChevronRight className="h-4 w-4" />
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
