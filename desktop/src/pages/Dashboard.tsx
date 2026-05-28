import { useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useStore } from "../store";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import {
  Video,
  Globe,
  Calendar,
  Activity,
  Settings,
  Eye,
  Clock3,
  TrendingUp,
  Play,
  Loader2,
} from "lucide-react";

const mockStats = [
  { day: "Mon", videos: 2 },
  { day: "Tue", videos: 3 },
  { day: "Wed", videos: 1 },
  { day: "Thu", videos: 2 },
  { day: "Fri", videos: 2 },
  { day: "Sat", videos: 1 },
  { day: "Sun", videos: 3 },
];

export default function Dashboard() {
  const { channelConfig, resetSetup, fetchContentItems, fetchPipelineStatus, fetchCostReport, runPipeline, pipelineRunning, pipelineStatus, contentItems } = useStore();
  const navigate = useNavigate();

  useEffect(() => {
    fetchContentItems();
    fetchPipelineStatus();
    fetchCostReport();
  }, []);

  const publishedCount = contentItems.filter((c) => c.status === "published").length;
  const scheduledCount = contentItems.filter((c) => c.status === "scheduled").length;

  return (
    <div className="mx-auto w-full max-w-5xl space-y-6 p-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Dashboard</h1>
          <p className="text-sm text-zinc-400">{channelConfig.niche || "AI Video Factory"}</p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={async () => await runPipeline()}
            disabled={pipelineRunning}
            className="btn-primary flex items-center gap-1 text-sm"
          >
            {pipelineRunning ? <Loader2 className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
            {pipelineRunning ? "Running..." : "Run Pipeline"}
          </button>
          <button
            onClick={() => navigate("/content")}
            className="btn-secondary flex items-center gap-1 text-sm"
          >
            <Eye className="h-4 w-4" /> Content
          </button>
          <button
            onClick={() => navigate("/schedule")}
            className="btn-secondary flex items-center gap-1 text-sm"
          >
            <Clock3 className="h-4 w-4" /> Schedule
          </button>
          <button
            onClick={() => navigate("/analytics")}
            className="btn-secondary flex items-center gap-1 text-sm"
          >
            <TrendingUp className="h-4 w-4" /> Analytics
          </button>
          <button
            onClick={resetSetup}
            className="btn-secondary flex items-center gap-1 text-sm"
          >
            <Settings className="h-4 w-4" /> Settings
          </button>
        </div>
      </div>

      {pipelineStatus?.status === "completed" && (
        <div className="rounded-lg border border-emerald-700 bg-emerald-950/30 px-4 py-3 text-sm text-emerald-300">
          Pipeline completed — topic: <strong>{pipelineStatus.topic}</strong>
        </div>
      )}
      {pipelineStatus?.status === "failed" && (
        <div className="rounded-lg border border-red-700 bg-red-950/30 px-4 py-3 text-sm text-red-300">
          Pipeline failed: {pipelineStatus.error}
        </div>
      )}

      <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
        {[
          { icon: Video, label: "Published", value: String(publishedCount || contentItems.length), sub: "total videos" },
          { icon: Globe, label: "Scheduled", value: String(scheduledCount), sub: "upcoming" },
          { icon: Calendar, label: "Content Items", value: String(contentItems.length), sub: "in library" },
          { icon: Activity, label: "Pipeline", value: pipelineRunning ? "Running" : "Ready", sub: pipelineRunning ? "Processing..." : "Idle" },
        ].map(({ icon: Icon, label, value, sub }) => (
          <div key={label} className="card">
            <div className="flex items-center gap-2 text-zinc-400">
              <Icon className="h-4 w-4" />
              <span className="text-xs">{label}</span>
            </div>
            <p className="mt-2 text-2xl font-bold">{value}</p>
            <p className="text-xs text-zinc-500">{sub}</p>
          </div>
        ))}
      </div>

      <div className="card">
        <h2 className="mb-4 text-sm font-semibold text-zinc-300">
          Weekly Publishing (Last 7 Days)
        </h2>
        <ResponsiveContainer width="100%" height={200}>
          <BarChart data={mockStats}>
            <XAxis dataKey="day" stroke="#52525b" fontSize={12} />
            <YAxis stroke="#52525b" fontSize={12} />
            <Tooltip
              contentStyle={{
                background: "#18181b",
                border: "1px solid #27272a",
                borderRadius: "8px",
                color: "#f4f4f5",
              }}
            />
            <Bar dataKey="videos" fill="#818cf8" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div className="card">
        <h2 className="mb-3 text-sm font-semibold text-zinc-300">
          Recent Activity
        </h2>
        <div className="space-y-2 text-sm">
          {contentItems.length === 0 && !pipelineStatus ? (
            <div className="rounded-lg bg-zinc-800/50 px-3 py-4 text-center text-zinc-500">
              No pipeline runs yet. Click "Run Pipeline" to start.
            </div>
          ) : (
            <>
              {pipelineStatus?.status === "completed" && (
                <div className="flex items-center gap-2 rounded-lg bg-zinc-800/50 px-3 py-2">
                  <div className="h-1.5 w-1.5 rounded-full bg-emerald-500" />
                  <span>Pipeline completed — {pipelineStatus.topic}</span>
                </div>
              )}
              {contentItems.slice(0, 5).map((item) => (
                <div key={item.id} className="flex items-center gap-2 rounded-lg bg-zinc-800/50 px-3 py-2">
                  <div className={`h-1.5 w-1.5 rounded-full ${item.status === "published" ? "bg-emerald-500" : item.status === "failed" ? "bg-red-500" : "bg-amber-500"}`} />
                  <span>{item.title}</span>
                  <span className="ml-auto text-xs text-zinc-500">{item.status}</span>
                </div>
              ))}
            </>
          )}
        </div>
      </div>
    </div>
  );
}
