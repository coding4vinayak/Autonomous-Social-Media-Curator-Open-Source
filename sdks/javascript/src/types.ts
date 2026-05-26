/** Public types — auto-keep-in-sync with the OpenAPI schema. */

export type Role = "owner" | "admin" | "editor" | "approver" | "viewer";

export type PostStatus =
  | "draft"
  | "pending_approval"
  | "approved"
  | "scheduled"
  | "publishing"
  | "published"
  | "failed";

export type Platform =
  | "twitter"
  | "linkedin"
  | "facebook"
  | "instagram"
  | "threads"
  | "tiktok"
  | "youtube"
  | "pinterest"
  | "reddit"
  | "mastodon"
  | "bluesky"
  | "discord"
  | "slack"
  | "telegram"
  | "webhook";

export interface AccessToken {
  access_token: string;
  token_type: "bearer";
}

export interface Me {
  id: number;
  email: string;
  name: string;
  role: Role;
  org_id: number | null;
  email_verified: boolean;
}

export interface Account {
  id: number;
  platform: Platform;
  handle: string;
  display_name: string;
  status: string;
}

export interface PostTargetIn {
  account_id: number;
  body?: string;
  media_ids?: number[];
  scheduled_at?: string | null; // ISO 8601
}

export interface PostIn {
  body: string;
  targets: PostTargetIn[];
  category?: string;
  tags?: string[];
  require_approval?: boolean;
}

export interface Post {
  id: number;
  body: string;
  status: PostStatus;
}

export interface CalendarEntry {
  id: number;
  post_id: number;
  account_id: number;
  scheduled_at: string;
  status: string;
  body: string;
}

export interface AnalyticsRow {
  platform: Platform;
  impressions: number;
  likes: number;
  comments: number;
  shares: number;
  clicks: number;
}

export interface WebhookSub {
  id: number;
  url: string;
  events: string;
  description: string;
  active: boolean;
}

export interface WebhookSubCreated extends WebhookSub {
  /** Returned only on create — store securely; used to verify signatures. */
  secret: string;
}

export type WebhookEvent =
  | "post.published"
  | "post.failed"
  | "post.scheduled"
  | "engagement.received"
  | "approval.requested"
  | "approval.decided"
  | "*";
