import { useState, useMemo } from "react";
import { useStore, type ContentItem } from "../store";
import {
  Calendar,
  ChevronLeft,
  ChevronRight,
  Globe,
  Clock,
  CheckCircle2,
  Clock3,
  CircleDashed,
  AlertCircle,
  Film,
  Trash2,
} from "lucide-react";

const statusConfig = {
  draft: { icon: CircleDashed, label: "Draft", color: "text-zinc-400", bg: "bg-zinc-800" },
  scheduled: { icon: Clock3, label: "Scheduled", color: "text-blue-400", bg: "bg-blue-900/30" },
  published: { icon: CheckCircle2, label: "Published", color: "text-green-400", bg: "bg-green-900/30" },
  failed: { icon: AlertCircle, label: "Failed", color: "text-red-400", bg: "bg-red-900/30" },
};

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
const PLATFORM_COLORS: Record<string, string> = {
  youtube: "bg-red-600",
  tiktok: "bg-zinc-300",
  instagram: "bg-pink-600",
};

export default function ScheduleManager() {
  const { contentItems, updateContentStatus } = useStore();
  const [currentDate, setCurrentDate] = useState(new Date(2026, 4, 1));
  const [draggedItem, setDraggedItem] = useState<string | null>(null);

  const year = currentDate.getFullYear();
  const month = currentDate.getMonth();

  const calendarDays = useMemo(() => {
    const firstDay = new Date(year, month, 1).getDay();
    const daysInMonth = new Date(year, month + 1, 0).getDate();
    const cells: (number | null)[] = [];
    for (let i = 0; i < firstDay; i++) cells.push(null);
    for (let d = 1; d <= daysInMonth; d++) cells.push(d);
    while (cells.length % 7 !== 0) cells.push(null);
    return cells;
  }, [year, month]);

  const today = new Date();

  const scheduledItems = useMemo(() => {
    const map = new Map<string, ContentItem[]>();
    contentItems.forEach((item) => {
      const dateKey = item.scheduledAt
        ? item.scheduledAt.split("T")[0]
        : item.createdAt.split("T")[0];
      if (!map.has(dateKey)) map.set(dateKey, []);
      map.get(dateKey)!.push(item);
    });
    return map;
  }, [contentItems]);

  const prevMonth = () => setCurrentDate(new Date(year, month - 1, 1));
  const nextMonth = () => setCurrentDate(new Date(year, month + 1, 1));

  const handleDragStart = (id: string) => setDraggedItem(id);
  const handleDrop = (day: number) => {
    if (!draggedItem) return;
    const date = new Date(year, month, day);
    const iso = date.toISOString().split("T")[0] + "T06:00:00Z";
    updateContentStatus(draggedItem, "scheduled");
    setDraggedItem(null);
  };
  const handleDragOver = (e: React.DragEvent) => e.preventDefault();

  return (
    <div className="mx-auto w-full max-w-6xl space-y-6 p-6">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <Calendar className="h-5 w-5 text-brand-400" />
          <h1 className="text-2xl font-bold">Schedule Manager</h1>
        </div>
        <div className="flex items-center gap-1">
          <button onClick={prevMonth} className="btn-secondary p-2">
            <ChevronLeft className="h-4 w-4" />
          </button>
          <span className="min-w-[140px] text-center text-sm font-medium text-zinc-300">
            {MONTHS[month]} {year}
          </span>
          <button onClick={nextMonth} className="btn-secondary p-2">
            <ChevronRight className="h-4 w-4" />
          </button>
        </div>
      </div>

      {/* Calendar Grid */}
      <div className="rounded-xl border border-zinc-800 bg-zinc-900/80 shadow-lg">
        <div className="grid grid-cols-7 border-b border-zinc-800">
          {DAYS.map((d) => (
            <div key={d} className="px-3 py-2 text-center text-xs font-medium text-zinc-500">
              {d}
            </div>
          ))}
        </div>
        <div className="grid grid-cols-7">
          {calendarDays.map((day, i) => {
            const dateKey = day ? `${year}-${String(month + 1).padStart(2, "0")}-${String(day).padStart(2, "0")}` : null;
            const items = dateKey ? scheduledItems.get(dateKey) ?? [] : [];
            const isToday = day === today.getDate() && month === today.getMonth() && year === today.getFullYear();
            const isPast = day ? new Date(year, month, day) < new Date(today.getFullYear(), today.getMonth(), today.getDate()) : false;

            return (
              <div
                key={i}
                onDragOver={handleDragOver}
                onDrop={() => day && handleDrop(day)}
                className={`min-h-[120px] border-b border-r border-zinc-800 px-2 py-1.5 transition-colors ${
                  isToday ? "bg-brand-600/5" : isPast ? "bg-zinc-950/30" : "hover:bg-zinc-800/30"
                }`}
              >
                {day && (
                  <>
                    <div className={`mb-1 flex h-6 w-6 items-center justify-center rounded-full text-xs ${
                      isToday ? "bg-brand-600 text-white font-bold" : "text-zinc-400"
                    }`}>
                      {day}
                    </div>
                    <div className="space-y-1">
                      {items.slice(0, 3).map((item) => {
                        const cfg = statusConfig[item.status];
                        const StatusIcon = cfg.icon;
                        return (
                          <div
                            key={item.id}
                            draggable
                            onDragStart={() => handleDragStart(item.id)}
                            className={`cursor-grab rounded px-1.5 py-1 text-xs active:cursor-grabbing ${cfg.bg}`}
                          >
                            <div className="flex items-center gap-1">
                              <StatusIcon className={`h-2.5 w-2.5 ${cfg.color}`} />
                              <span className="truncate text-zinc-300">{item.title}</span>
                            </div>
                            <div className="mt-0.5 flex items-center gap-1">
                              <Clock className="h-2.5 w-2.5 text-zinc-500" />
                              <span className="text-zinc-500">{item.duration}s</span>
                              {item.platforms.slice(0, 2).map((p) => (
                                <div key={p} className={`h-1.5 w-1.5 rounded-full ${PLATFORM_COLORS[p] ?? "bg-zinc-600"}`} />
                              ))}
                            </div>
                          </div>
                        );
                      })}
                      {items.length > 3 && (
                        <p className="text-xs text-zinc-500">+{items.length - 3} more</p>
                      )}
                    </div>
                  </>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* Unscheduled / Draft Items */}
      <div className="card">
        <h2 className="mb-3 text-sm font-semibold text-zinc-300">Unscheduled Content</h2>
        <div className="space-y-2">
          {contentItems
            .filter((c) => c.status === "draft" || c.status === "failed")
            .map((item) => {
              const cfg = statusConfig[item.status];
              const StatusIcon = cfg.icon;
              return (
                <div
                  key={item.id}
                  draggable
                  onDragStart={() => handleDragStart(item.id)}
                  className="flex items-center gap-3 rounded-lg border border-zinc-800 bg-zinc-800/50 px-3 py-2.5 active:cursor-grabbing"
                >
                  <Film className="h-4 w-4 text-zinc-500" />
                  <div className="flex-1">
                    <p className="text-sm font-medium text-zinc-200">{item.title}</p>
                    <div className="flex items-center gap-2 text-xs text-zinc-500">
                      <StatusIcon className={`h-3 w-3 ${cfg.color}`} />
                      <span>{cfg.label}</span>
                      <span>·</span>
                      <span>{item.duration}s</span>
                    </div>
                  </div>
                  <button
                    onClick={() => {
                      const date = new Date();
                      date.setDate(date.getDate() + 1);
                      updateContentStatus(item.id, "scheduled");
                    }}
                    className="btn-primary text-xs"
                  >
                    Schedule Tomorrow
                  </button>
                </div>
              );
            })}
          {contentItems.filter((c) => c.status === "draft" || c.status === "failed").length === 0 && (
            <p className="py-4 text-center text-xs text-zinc-500">All content scheduled</p>
          )}
        </div>
      </div>
    </div>
  );
}
