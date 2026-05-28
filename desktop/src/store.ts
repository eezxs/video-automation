import { create } from "zustand";
import { invoke } from "@tauri-apps/api/core";

type ContentStyle = "ai_video" | "talking_avatar" | "storytelling" | "educational_slideshow";
type ContentStatus = "draft" | "scheduled" | "published" | "failed";
type ContentFilter = ContentStatus | "all";

interface Scene {
  scene_number: number;
  duration_seconds: number;
  visual_description: string;
  voiceover_text: string;
}

interface ContentItem {
  id: string;
  title: string;
  status: ContentStatus;
  script: string;
  scenes: Scene[];
  hook: string;
  hashtags: string[];
  platforms: string[];
  thumbnailUrl?: string;
  createdAt: string;
  scheduledAt?: string;
  duration: number;
}

interface ChannelConfig {
  niche: string;
  targetAudience: string;
  videosPerDay: number;
  targetCountries: string[];
  contentLanguage: string;
  contentStyle: ContentStyle;
  voiceGender: "male" | "female";
  voiceStyle: "natural" | "energetic" | "calm" | "professional";
}

interface ApiCredentials {
  geminiApiKey: string;
  youtubeApiKey: string;
  tiktokAccessToken: string;
  instagramAccessToken: string;
}

interface PlatformMetrics {
  platform: string;
  followers: number;
  totalViews: number;
  totalLikes: number;
  totalComments: number;
  totalShares: number;
  growthRate: number;
}

interface DailyPoint {
  date: string;
  views: number;
  likes: number;
}

interface CostBreakdownItem {
  agent: string;
  cost: number;
  model: string;
}

interface AnalyticsData {
  overview: {
    totalViews: number;
    totalLikes: number;
    totalComments: number;
    totalShares: number;
    subscribers: number;
    revenue: number;
  };
  byPlatform: PlatformMetrics[];
  daily: DailyPoint[];
  topContent: { title: string; views: number; platform: string; publishedAt: string }[];
  costPerVideo: {
    totalCost: number;
    byAgent: CostBreakdownItem[];
    averagePerVideo: number;
  };
}

interface PipelineStatus {
  status: string;
  run_id?: string;
  topic?: string;
  images_generated?: boolean;
  audio_generated?: boolean;
  publish_results?: Record<string, string>;
  cost?: Record<string, unknown>;
  error?: string;
  message?: string;
}

interface AppState {
  configured: boolean;
  channelConfig: ChannelConfig;
  apiCredentials: ApiCredentials;
  contentItems: ContentItem[];
  selectedContentId: string | null;
  contentFilter: ContentFilter;
  analyticsData: AnalyticsData;
  pipelineStatus: PipelineStatus | null;
  pipelineRunning: boolean;
  selectContent: (id: string | null) => void;
  setContentFilter: (filter: ContentFilter) => void;
  addContentItem: (item: ContentItem) => void;
  updateContentStatus: (id: string, status: ContentStatus) => void;
  setChannelConfig: (config: Partial<ChannelConfig>) => void;
  setApiCredentials: (creds: Partial<ApiCredentials>) => void;
  completeSetup: () => void;
  resetSetup: () => void;
  fetchContentItems: () => Promise<void>;
  fetchCostReport: () => Promise<void>;
  fetchPipelineStatus: () => Promise<void>;
  runPipeline: () => Promise<void>;
}

const defaultChannel: ChannelConfig = {
  niche: "",
  targetAudience: "",
  videosPerDay: 2,
  targetCountries: ["US", "GB", "CA", "AU"],
  contentLanguage: "English",
  contentStyle: "ai_video",
  voiceGender: "male",
  voiceStyle: "natural",
};

const defaultCreds: ApiCredentials = {
  geminiApiKey: "",
  youtubeApiKey: "",
  tiktokAccessToken: "",
  instagramAccessToken: "",
};

const defaultAnalytics: AnalyticsData = {
  overview: { totalViews: 0, totalLikes: 0, totalComments: 0, totalShares: 0, subscribers: 0, revenue: 0 },
  byPlatform: [],
  daily: [],
  topContent: [],
  costPerVideo: { totalCost: 0, byAgent: [], averagePerVideo: 0 },
};

function parseContentItems(json: string): ContentItem[] {
  try {
    const raw = JSON.parse(json);
    if (Array.isArray(raw) && raw.length > 0) return raw as ContentItem[];
  } catch { /* ignore */ }
  return [];
}

function parseCostReport(json: string) {
  try {
    return JSON.parse(json);
  } catch {
    return { totalCost: 0, byAgent: [], averagePerVideo: 0 };
  }
}

function parsePipelineStatus(json: string): PipelineStatus | null {
  try {
    return JSON.parse(json);
  } catch {
    return null;
  }
}

export const useStore = create<AppState>((set, get) => ({
  configured: false,
  channelConfig: defaultChannel,
  apiCredentials: defaultCreds,
  contentItems: [],
  analyticsData: defaultAnalytics,
  selectedContentId: null,
  contentFilter: "all",
  pipelineStatus: null,
  pipelineRunning: false,

  selectContent: (id) => set({ selectedContentId: id }),
  setContentFilter: (filter) => set({ contentFilter: filter }),

  addContentItem: (item) =>
    set((state) => ({
      contentItems: [...state.contentItems, item],
    })),

  updateContentStatus: (id, status) =>
    set((state) => ({
      contentItems: state.contentItems.map((c) =>
        c.id === id ? { ...c, status } : c
      ),
    })),

  setChannelConfig: (config) =>
    set((state) => ({
      channelConfig: { ...state.channelConfig, ...config },
    })),

  setApiCredentials: (creds) =>
    set((state) => ({
      apiCredentials: { ...state.apiCredentials, ...creds },
    })),

  completeSetup: () => set({ configured: true }),
  resetSetup: () =>
    set({
      configured: false,
      channelConfig: defaultChannel,
      apiCredentials: defaultCreds,
    }),

  fetchContentItems: async () => {
    try {
      const json = await invoke<string>("get_content_items");
      const items = parseContentItems(json);
      if (items.length > 0) set({ contentItems: items });
    } catch { /* use existing data */ }
  },

  fetchCostReport: async () => {
    try {
      const json = await invoke<string>("get_cost_report");
      const report = parseCostReport(json);
      set((state) => ({
        analyticsData: {
          ...state.analyticsData,
          costPerVideo: report,
        },
      }));
    } catch { /* use existing data */ }
  },

  fetchPipelineStatus: async () => {
    try {
      const json = await invoke<string>("get_latest_results");
      const status = parsePipelineStatus(json);
      if (status && status.status === "completed") {
        set({
          pipelineStatus: status,
          contentItems: [
            {
              id: status.run_id || "latest",
              title: status.topic || "Latest Video",
              status: "published",
              script: "",
              hook: "",
              hashtags: [],
              platforms: Object.keys(status.publish_results || {}),
              createdAt: new Date().toISOString(),
              duration: 0,
              scenes: [],
            },
            ...get().contentItems,
          ],
        });
      } else {
        set({ pipelineStatus: status });
      }
    } catch { /* ignore */ }
  },

  runPipeline: async () => {
    set({ pipelineRunning: true });
    try {
      const json = await invoke<string>("run_pipeline");
      const result = parsePipelineStatus(json);
      set({ pipelineStatus: result, pipelineRunning: false });
      if (result?.status === "completed") {
        get().fetchContentItems();
        get().fetchCostReport();
      }
    } catch {
      set({ pipelineRunning: false });
    }
  },
}));
