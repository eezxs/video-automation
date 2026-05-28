import { useState } from "react";
import { useStore, type ContentStatus, type ContentFilter } from "../store";
import {
  Video,
  FileText,
  AlignLeft,
  Grid3X3,
  Hash,
  Clock,
  Globe,
  Play,
  Pause,
  Film,
  X,
  ChevronRight,
  CheckCircle2,
  AlertCircle,
  Clock3,
  CircleDashed,
} from "lucide-react";

const statusConfig: Record<ContentStatus, { icon: typeof CircleDashed; label: string; color: string }> = {
  draft: { icon: CircleDashed, label: "Draft", color: "text-zinc-400" },
  scheduled: { icon: Clock3, label: "Scheduled", color: "text-blue-400" },
  published: { icon: CheckCircle2, label: "Published", color: "text-green-400" },
  failed: { icon: AlertCircle, label: "Failed", color: "text-red-400" },
};

const filters: { key: ContentFilter; label: string }[] = [
  { key: "all", label: "All" },
  { key: "draft", label: "Draft" },
  { key: "scheduled", label: "Scheduled" },
  { key: "published", label: "Published" },
  { key: "failed", label: "Failed" },
];

type RightTab = "details" | "scenes" | "hashtags";

export default function ContentPreview() {
  const {
    contentItems,
    selectedContentId,
    contentFilter,
    selectContent,
    setContentFilter,
  } = useStore();

  const [centerTab, setCenterTab] = useState<"script" | "captions">("script");
  const [rightTab, setRightTab] = useState<RightTab>("details");
  const [isPlaying, setIsPlaying] = useState(false);

  const filtered = contentFilter === "all"
    ? contentItems
    : contentItems.filter((c) => c.status === contentFilter);

  const selected = contentItems.find((c) => c.id === selectedContentId) ?? null;

  const handlePlayToggle = () => setIsPlaying((p) => !p);

  return (
    <div className="flex h-screen overflow-hidden">
      {/* Left: Content Library */}
      <div className="flex w-72 flex-col border-r border-zinc-800 bg-zinc-900/50">
        <div className="flex items-center gap-2 border-b border-zinc-800 px-4 py-3">
          <Film className="h-4 w-4 text-brand-400" />
          <h2 className="text-sm font-semibold">Content Library</h2>
          <span className="ml-auto text-xs text-zinc-500">{filtered.length}</span>
        </div>

        <div className="flex gap-1 border-b border-zinc-800 px-2 py-2">
          {filters.map((f) => (
            <button
              key={f.key}
              onClick={() => { setContentFilter(f.key); selectContent(null); }}
              className={`rounded-md px-2 py-1 text-xs font-medium transition-colors ${
                contentFilter === f.key
                  ? "bg-brand-600/20 text-brand-400"
                  : "text-zinc-400 hover:text-zinc-200"
              }`}
            >
              {f.label}
            </button>
          ))}
        </div>

        <div className="flex-1 overflow-y-auto">
          {filtered.length === 0 ? (
            <div className="flex flex-col items-center gap-2 px-4 py-8 text-center text-xs text-zinc-500">
              <Video className="h-8 w-8 opacity-30" />
              <p>No content yet</p>
            </div>
          ) : (
            <div className="space-y-0.5 p-2">
              {filtered.map((item) => {
                const StatusIcon = statusConfig[item.status].icon;
                return (
                  <button
                    key={item.id}
                    onClick={() => selectContent(item.id)}
                    className={`w-full rounded-lg px-3 py-2.5 text-left transition-colors ${
                      selected?.id === item.id
                        ? "bg-brand-600/15 ring-1 ring-brand-500/30"
                        : "hover:bg-zinc-800/50"
                    }`}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div className="min-w-0 flex-1">
                        <p className="truncate text-sm font-medium text-zinc-200">
                          {item.title}
                        </p>
                        <div className="mt-1 flex items-center gap-2 text-xs text-zinc-500">
                          <StatusIcon className={`h-3 w-3 ${statusConfig[item.status].color}`} />
                          <span>{item.duration}s</span>
                          {item.platforms.length > 0 && (
                            <>
                              <span>·</span>
                              <Globe className="h-3 w-3" />
                              <span>{item.platforms.length}</span>
                            </>
                          )}
                        </div>
                      </div>
                    </div>
                  </button>
                );
              })}
            </div>
          )}
        </div>
      </div>

      {/* Center: Preview + Script/Captions */}
      <div className="flex flex-1 flex-col overflow-hidden">
        {!selected ? (
          <div className="flex flex-1 items-center justify-center">
            <div className="text-center">
              <Video className="mx-auto h-12 w-12 text-zinc-700" />
              <p className="mt-3 text-sm text-zinc-500">Select content to preview</p>
            </div>
          </div>
        ) : (
          <>
            {/* Video Preview */}
            <div className="relative flex items-center justify-center bg-black" style={{ minHeight: "360px" }}>
              <div className="absolute inset-0 flex items-center justify-center">
                <div className="rounded-xl border border-zinc-700 bg-zinc-900 px-6 py-4 text-center">
                  <Video className="mx-auto h-8 w-8 text-zinc-600" />
                  <p className="mt-1 text-xs text-zinc-500">{selected.title}</p>
                </div>
              </div>

              {/* Playback Controls */}
              <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/80 to-transparent px-4 py-3">
                <div className="flex items-center gap-3">
                  <button
                    onClick={handlePlayToggle}
                    className="flex h-8 w-8 items-center justify-center rounded-full bg-white/20 text-white hover:bg-white/30"
                  >
                    {isPlaying ? <Pause className="h-4 w-4" /> : <Play className="h-4 w-4" />}
                  </button>
                  <div className="flex-1">
                    <div className="h-1 rounded-full bg-zinc-600">
                      <div className="h-1 w-1/3 rounded-full bg-brand-500" />
                    </div>
                  </div>
                  <span className="text-xs text-zinc-400">0:00 / 0:{String(selected.duration).padStart(2, "0")}</span>
                </div>
              </div>
            </div>

            {/* Tabs: Script | Captions */}
            <div className="flex border-b border-zinc-800 bg-zinc-900/50">
              {[
                { key: "script" as const, icon: FileText, label: "Script" },
                { key: "captions" as const, icon: AlignLeft, label: "Captions" },
              ].map(({ key, icon: Icon, label }) => (
                <button
                  key={key}
                  onClick={() => setCenterTab(key)}
                  className={`flex items-center gap-1.5 px-4 py-2.5 text-xs font-medium transition-colors ${
                    centerTab === key
                      ? "border-b-2 border-brand-500 text-brand-400"
                      : "text-zinc-400 hover:text-zinc-200"
                  }`}
                >
                  <Icon className="h-3.5 w-3.5" />
                  {label}
                </button>
              ))}
            </div>

            {/* Tab Content */}
            <div className="flex-1 overflow-y-auto p-4">
              {centerTab === "script" && (
                <div className="space-y-3">
                  <div className="rounded-lg border border-zinc-800 bg-zinc-900/50 px-4 py-3">
                    <p className="text-xs text-zinc-500">Hook</p>
                    <p className="mt-1 text-base font-medium text-brand-300">{selected.hook}</p>
                  </div>
                  <div className="rounded-lg border border-zinc-800 bg-zinc-900/50 px-4 py-3">
                    <p className="text-xs text-zinc-500">Full Script</p>
                    <p className="mt-1 text-sm text-zinc-300">{selected.script}</p>
                  </div>
                </div>
              )}
              {centerTab === "captions" && (
                <div className="space-y-2">
                  {selected.scenes.map((scene) => (
                    <div
                      key={scene.scene_number}
                      className="flex gap-3 rounded-lg border border-zinc-800 bg-zinc-900/50 px-3 py-2"
                    >
                      <span className="mt-0.5 text-xs font-medium text-zinc-500">
                        {formatTime(scene.duration_seconds)}
                      </span>
                      <p className="text-sm text-zinc-300">{scene.voiceover_text}</p>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </>
        )}
      </div>

      {/* Right: Properties Panel */}
      <div className="w-72 border-l border-zinc-800 bg-zinc-900/50">
        <div className="flex items-center border-b border-zinc-800 px-4 py-3">
          <h2 className="text-sm font-semibold">Properties</h2>
          {selected && (
            <button onClick={() => selectContent(null)} className="ml-auto text-zinc-500 hover:text-zinc-300">
              <X className="h-4 w-4" />
            </button>
          )}
        </div>

        {!selected ? (
          <div className="px-4 py-8 text-center text-xs text-zinc-500">
            <p>No content selected</p>
          </div>
        ) : (
          <>
            {/* Right Tabs */}
            <div className="flex border-b border-zinc-800">
              {[
                { key: "details" as const, icon: FileText, label: "Details" },
                { key: "scenes" as const, icon: Grid3X3, label: "Scenes" },
                { key: "hashtags" as const, icon: Hash, label: "Hashtags" },
              ].map(({ key, icon: Icon, label }) => (
                <button
                  key={key}
                  onClick={() => setRightTab(key)}
                  className={`flex flex-1 items-center justify-center gap-1 py-2.5 text-xs font-medium transition-colors ${
                    rightTab === key
                      ? "border-b-2 border-brand-500 text-brand-400"
                      : "text-zinc-500 hover:text-zinc-300"
                  }`}
                >
                  <Icon className="h-3 w-3" />
                  {label}
                </button>
              ))}
            </div>

            <div className="space-y-3 overflow-y-auto p-4">
              {rightTab === "details" && (
                <>
                  <DetailRow icon={CheckCircle2} label="Status" value={selected.status} />
                  <DetailRow icon={Clock} label="Duration" value={`${selected.duration}s`} />
                  <DetailRow icon={Globe} label="Platforms" value={selected.platforms.join(", ") || "None"} />
                  <DetailRow icon={Clock3} label="Created" value={new Date(selected.createdAt).toLocaleDateString()} />
                  {selected.scheduledAt && (
                    <DetailRow icon={Clock} label="Scheduled" value={new Date(selected.scheduledAt).toLocaleDateString()} />
                  )}
                  <DetailRow icon={Film} label="Scenes" value={`${selected.scenes.length}`} />
                </>
              )}

              {rightTab === "scenes" && (
                <div className="space-y-2">
                  {selected.scenes.length === 0 ? (
                    <p className="text-xs text-zinc-500">No scenes</p>
                  ) : (
                    selected.scenes.map((scene, i) => (
                      <div key={scene.scene_number} className="rounded-lg border border-zinc-800 bg-zinc-900/50 px-3 py-2">
                        <div className="flex items-center justify-between text-xs">
                          <span className="font-medium text-zinc-300">Scene {i + 1}</span>
                          <span className="text-zinc-500">{scene.duration_seconds}s</span>
                        </div>
                        <p className="mt-1 text-xs text-zinc-500 line-clamp-2">{scene.visual_description}</p>
                        <p className="mt-1 text-xs text-zinc-400 line-clamp-2">{scene.voiceover_text}</p>
                      </div>
                    ))
                  )}
                </div>
              )}

              {rightTab === "hashtags" && (
                <div className="flex flex-wrap gap-1.5">
                  {selected.hashtags.length === 0 ? (
                    <p className="text-xs text-zinc-500">No hashtags</p>
                  ) : (
                    selected.hashtags.map((tag) => (
                      <span
                        key={tag}
                        className="rounded-full bg-brand-600/15 px-2.5 py-0.5 text-xs text-brand-400"
                      >
                        {tag}
                      </span>
                    ))
                  )}
                </div>
              )}
            </div>
          </>
        )}
      </div>
    </div>
  );
}

function DetailRow({ icon: Icon, label, value }: { icon: typeof Clock; label: string; value: string }) {
  return (
    <div className="flex items-center justify-between text-xs">
      <div className="flex items-center gap-1.5 text-zinc-500">
        <Icon className="h-3 w-3" />
        <span>{label}</span>
      </div>
      <span className="font-medium capitalize text-zinc-300">{value}</span>
    </div>
  );
}

function formatTime(seconds: number): string {
  const m = Math.floor(seconds / 60);
  const s = seconds % 60;
  return `${m}:${String(s).padStart(2, "0")}`;
}
