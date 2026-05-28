import { useStore } from "../store";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  LineChart,
  Line,
  CartesianGrid,
} from "recharts";
import {
  Eye,
  Heart,
  MessageCircle,
  Share2,
  Users,
  DollarSign,
  TrendingUp,
  TrendingDown,
  CreditCard,
} from "lucide-react";

export default function AnalyticsDashboard() {
  const { analyticsData } = useStore();
  const { overview, byPlatform, daily, topContent } = analyticsData;

  const statCards = [
    { icon: Eye, label: "Total Views", value: formatNum(overview.totalViews), change: "+18%" },
    { icon: Heart, label: "Likes", value: formatNum(overview.totalLikes), change: "+12%" },
    { icon: MessageCircle, label: "Comments", value: formatNum(overview.totalComments), change: "+8%" },
    { icon: Share2, label: "Shares", value: formatNum(overview.totalShares), change: "+22%" },
    { icon: Users, label: "Subscribers", value: formatNum(overview.subscribers), change: "+15%" },
    { icon: DollarSign, label: "Revenue", value: `$${overview.revenue.toFixed(2)}`, change: "+10%" },
  ];

  return (
    <div className="mx-auto w-full max-w-6xl space-y-6 p-6">
      <div>
        <h1 className="text-2xl font-bold">Analytics</h1>
        <p className="text-sm text-zinc-400">Cross-platform performance overview</p>
      </div>

      {/* Stat Cards */}
      <div className="grid grid-cols-3 gap-4 sm:grid-cols-6">
        {statCards.map(({ icon: Icon, label, value, change }) => (
          <div key={label} className="card">
            <div className="flex items-center gap-1.5 text-zinc-500">
              <Icon className="h-3.5 w-3.5" />
              <span className="text-xs">{label}</span>
            </div>
            <p className="mt-1.5 text-lg font-bold">{value}</p>
            <div className="mt-0.5 flex items-center gap-0.5 text-xs text-green-400">
              <TrendingUp className="h-3 w-3" />
              {change}
            </div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Views Over Time */}
        <div className="card">
          <h2 className="mb-4 text-sm font-semibold text-zinc-300">Views (Last 7 Days)</h2>
          <ResponsiveContainer width="100%" height={220}>
            <LineChart data={daily}>
              <CartesianGrid strokeDasharray="3 3" stroke="#27272a" />
              <XAxis dataKey="date" stroke="#52525b" fontSize={11} />
              <YAxis stroke="#52525b" fontSize={11} />
              <Tooltip
                contentStyle={{
                  background: "#18181b",
                  border: "1px solid #27272a",
                  borderRadius: "8px",
                  color: "#f4f4f5",
                }}
              />
              <Line type="monotone" dataKey="views" stroke="#818cf8" strokeWidth={2} dot={{ fill: "#818cf8", r: 3 }} />
              <Line type="monotone" dataKey="likes" stroke="#34d399" strokeWidth={2} dot={{ fill: "#34d399", r: 3 }} />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* Platform Breakdown */}
        <div className="card">
          <h2 className="mb-4 text-sm font-semibold text-zinc-300">Platform Performance</h2>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={byPlatform}>
              <CartesianGrid strokeDasharray="3 3" stroke="#27272a" />
              <XAxis dataKey="platform" stroke="#52525b" fontSize={11} />
              <YAxis stroke="#52525b" fontSize={11} />
              <Tooltip
                contentStyle={{
                  background: "#18181b",
                  border: "1px solid #27272a",
                  borderRadius: "8px",
                  color: "#f4f4f5",
                }}
              />
              <Bar dataKey="totalViews" fill="#818cf8" radius={[4, 4, 0, 0]} name="Views" />
              <Bar dataKey="totalLikes" fill="#34d399" radius={[4, 4, 0, 0]} name="Likes" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Platform Details Table */}
      <div className="card">
        <h2 className="mb-4 text-sm font-semibold text-zinc-300">Platform Breakdown</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-zinc-800 text-xs text-zinc-500">
                <th className="pb-2 pr-4 font-medium">Platform</th>
                <th className="pb-2 pr-4 font-medium">Followers</th>
                <th className="pb-2 pr-4 font-medium">Views</th>
                <th className="pb-2 pr-4 font-medium">Likes</th>
                <th className="pb-2 pr-4 font-medium">Comments</th>
                <th className="pb-2 pr-4 font-medium">Shares</th>
                <th className="pb-2 font-medium">Growth</th>
              </tr>
            </thead>
            <tbody>
              {byPlatform.map((p) => (
                <tr key={p.platform} className="border-b border-zinc-800/50 text-zinc-300">
                  <td className="py-3 pr-4 font-medium">{p.platform}</td>
                  <td className="py-3 pr-4">{formatNum(p.followers)}</td>
                  <td className="py-3 pr-4">{formatNum(p.totalViews)}</td>
                  <td className="py-3 pr-4">{formatNum(p.totalLikes)}</td>
                  <td className="py-3 pr-4">{p.totalComments}</td>
                  <td className="py-3 pr-4">{formatNum(p.totalShares)}</td>
                  <td className="py-3">
                    <span className="flex items-center gap-0.5 text-green-400">
                      <TrendingUp className="h-3 w-3" />
                      {p.growthRate}%
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Cost Per Video */}
      <div className="card">
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-sm font-semibold text-zinc-300">Cost Per Video</h2>
          <span className="text-lg font-bold text-brand-400">${analyticsData.costPerVideo.averagePerVideo.toFixed(2)}</span>
        </div>
        <div className="space-y-2">
          {analyticsData.costPerVideo.byAgent.map((item) => (
            <div key={item.agent} className="flex items-center gap-3 text-sm">
              <CreditCard className="h-3.5 w-3.5 text-zinc-500" />
              <span className="w-32 text-zinc-400">{item.agent}</span>
              <div className="flex-1">
                <div className="h-2 rounded-full bg-zinc-800">
                  <div
                    className="h-2 rounded-full bg-brand-600"
                    style={{
                      width: `${analyticsData.costPerVideo.totalCost > 0 ? (item.cost / analyticsData.costPerVideo.totalCost) * 100 : 0}%`,
                    }}
                  />
                </div>
              </div>
              <span className="w-16 text-right font-medium text-zinc-300">
                ${item.cost.toFixed(2)}
              </span>
              <span className="w-20 text-right text-xs text-zinc-500">{item.model}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Top Performing Content */}
      <div className="card">
        <h2 className="mb-4 text-sm font-semibold text-zinc-300">Top Performing Content</h2>
        <div className="space-y-2">
          {topContent.map((item, i) => (
            <div
              key={i}
              className="flex items-center gap-3 rounded-lg border border-zinc-800 bg-zinc-800/30 px-3 py-2.5"
            >
              <span className="text-xs font-bold text-zinc-500">#{i + 1}</span>
              <div className="flex-1 min-w-0">
                <p className="truncate text-sm font-medium text-zinc-200">{item.title}</p>
                <div className="flex items-center gap-2 text-xs text-zinc-500">
                  <span>{item.platform}</span>
                  <span>·</span>
                  <span>{item.publishedAt}</span>
                </div>
              </div>
              <div className="text-right">
                <p className="text-sm font-bold text-brand-400">{formatNum(item.views)}</p>
                <p className="text-xs text-zinc-500">views</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function formatNum(n: number): string {
  if (n >= 1000) return `${(n / 1000).toFixed(1)}k`;
  return String(n);
}
