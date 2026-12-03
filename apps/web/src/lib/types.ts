// TypeScript mirrors of the backend response schemas (services/api/app/schemas).
// Keep these in sync with the Pydantic models that feed the admin API.

export interface RequestEvent {
  request_id: string;
  created_at: string;
  method: string;
  path: string;
  query_params_redacted: Record<string, string>;
  headers_redacted: Record<string, string>;
  source_ip: string | null;
  user_agent: string | null;
  auth_type: string | null;
  auth_present: boolean | null;
  auth_valid: boolean | null;
  auth_error_code: string | null;
  response_status: number;
  duration_ms: number;
  request_bytes: number;
  response_bytes: number;
}

export interface RequestEventPage {
  items: RequestEvent[];
  total: number;
  limit: number;
  offset: number;
}

export interface StatsResponse {
  total_requests: number;
  successful_auth: number;
  failed_auth: number;
  auth_success_rate: number;
}

export interface SettingsResponse {
  app_name: string;
  environment: string;
  persistence_backend: string;
  max_recorded_events: number;
  max_request_body_bytes: number;
  api_key_header: string;
  custom_header_name: string;
  cors_origins: string[];
}

export interface ErrorDetail {
  code: string;
  message: string;
}

export interface AuthResponse {
  success: boolean;
  authenticated: boolean;
  auth_type: string;
  request_id: string;
  timestamp: string;
  principal: string | null;
  error: ErrorDetail | null;
}

// Query parameters accepted by GET /admin/api/v1/requests.
export interface RequestFilters {
  method?: string;
  path?: string;
  response_status?: number;
  auth_type?: string;
  auth_valid?: boolean;
  sort?: string;
  order?: "asc" | "desc";
  limit?: number;
  offset?: number;
}
