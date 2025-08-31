// API Response Types
export interface ApiResponse<T = any> {
  success: boolean
  message?: string
  data?: T
}

export interface ApiError {
  code: number
  message: string
  details?: Record<string, any>
}

// Campaign Types
export interface Campaign {
  id: string
  name: string
  brief: string
  status: string
  created_at: string
}

export interface CampaignCreate {
  name: string
  brief: string
}

// Lead Types
export interface Lead {
  id: string
  email: string
  company?: string
  industry?: string
  company_size?: number
  pain_point?: string
}

export interface LeadCreate {
  email: string
  company?: string
  industry?: string
  company_size?: number
  pain_point?: string
}

export interface LeadUploadResponse {
  inserted: number
  skipped: number
  errors: string[]
}

// Variant Types
export interface Variant {
  id: string
  campaign_id: string
  segment: string
  subject: string
  body: string
  model: string
  prompt_hash: string
  created_at: string
}

export interface VariantGenerateRequest {
  segments: string[]
  variants_per_segment: number
}

// Email Sending Types
export interface SegmentRules {
  industry?: string[]
  size_min?: number
  size_max?: number
}

export interface SendCampaignRequest {
  provider?: 'resend' | 'sendgrid'
  segment_rules?: SegmentRules
  target_url?: string
  variant_ids?: string[]
}

export interface SendCampaignResponse {
  queued: number
  provider: string
  failures: number
  failure_details: string[]
}

// Metrics Types
export interface VariantMetrics {
  variant_id: string
  segment: string
  sent: number
  opens: number
  clicks: number
  open_rate: number
  ctr: number
  subject_preview: string
}

export interface CampaignMetrics {
  campaign_id: string
  campaign_name: string
  total_sent: number
  total_opens: number
  total_clicks: number
  overall_open_rate: number
  overall_ctr: number
  variants: VariantMetrics[]
}

// UI Component Types
export interface WizardStep {
  id: string
  title: string
  description: string
  completed: boolean
  current: boolean
}

export interface FileUploadState {
  file: File | null
  uploading: boolean
  progress: number
  error?: string
}

export interface ToastMessage {
  id: string
  type: 'success' | 'error' | 'warning' | 'info'
  title: string
  description?: string
  duration?: number
}

// Form Types
export interface CampaignFormData {
  name: string
  brief: string
  segments: string[]
  variants_per_segment: number
  provider?: 'resend' | 'sendgrid'
  segment_rules?: SegmentRules
  target_url?: string
}

// Chart Data Types
export interface ChartDataPoint {
  name: string
  value: number
  label?: string
}

export interface MetricsChartData {
  variant_id: string
  segment: string
  sent: number
  opens: number
  clicks: number
  open_rate: number
  ctr: number
}

// Auth Types
export interface AuthState {
  isAuthenticated: boolean
  adminPass?: string
}

// Navigation Types
export interface NavItem {
  title: string
  href: string
  icon?: React.ComponentType<{ className?: string }>
  description?: string
}

// Table Types
export interface TableColumn<T = any> {
  key: keyof T
  title: string
  sortable?: boolean
  render?: (value: any, row: T) => React.ReactNode
}

export interface TableProps<T = any> {
  data: T[]
  columns: TableColumn<T>[]
  loading?: boolean
  pagination?: {
    page: number
    pageSize: number
    total: number
    onPageChange: (page: number) => void
  }
}

// Filter Types
export interface FilterOption {
  label: string
  value: string
}

export interface FilterState {
  industry?: string[]
  company_size_min?: number
  company_size_max?: number
  search?: string
}
