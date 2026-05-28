import { useNavigate } from "react-router-dom";
import { Video, Zap, TrendingUp } from "lucide-react";

export default function Onboarding() {
  const navigate = useNavigate();

  return (
    <div className="flex flex-1 items-center justify-center p-6">
      <div className="w-full max-w-2xl space-y-8 text-center">
        <div className="space-y-4">
          <div className="mx-auto flex h-20 w-20 items-center justify-center rounded-2xl bg-brand-600/20">
            <Video className="h-10 w-10 text-brand-400" />
          </div>
          <h1 className="text-4xl font-bold tracking-tight">
            AI Video Factory
          </h1>
          <p className="text-lg text-zinc-400">
            Automated short-form video publishing pipeline.
            <br />
            Research → Script → AI Video → Publish — on autopilot.
          </p>
        </div>

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div className="card text-left">
            <Zap className="mb-2 h-6 w-6 text-brand-400" />
            <h3 className="font-semibold">100% Automated</h3>
            <p className="mt-1 text-sm text-zinc-400">
              From trend research to publishing — zero manual work.
            </p>
          </div>
          <div className="card text-left">
            <TrendingUp className="mb-2 h-6 w-6 text-brand-400" />
            <h3 className="font-semibold">Multi-Platform</h3>
            <p className="mt-1 text-sm text-zinc-400">
              YouTube Shorts, TikTok, and Instagram Reels daily.
            </p>
          </div>
        </div>

        <div className="space-y-3">
          <button
            onClick={() => navigate("/setup")}
            className="btn-primary w-full py-3 text-base"
          >
            Start Setup
          </button>
          <p className="text-xs text-zinc-500">
            One-time configuration. Takes 5 minutes.
          </p>
        </div>
      </div>
    </div>
  );
}
