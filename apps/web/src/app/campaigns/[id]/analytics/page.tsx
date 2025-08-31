'use client'

import { useParams, useRouter } from 'next/navigation'
import { useQuery } from '@tanstack/react-query'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { api } from '@/lib/api'

export default function CampaignAnalyticsPage() {
  const params = useParams()
  const router = useRouter()
  const campaignId = params.id as string

  const { data: campaign, isLoading: campaignLoading } = useQuery({
    queryKey: ['campaign', campaignId],
    queryFn: () => api.campaigns.get(campaignId),
    enabled: !!campaignId,
  })

  const { data: variants, isLoading: variantsLoading } = useQuery({
    queryKey: ['campaign-variants', campaignId],
    queryFn: () => api.campaigns.getVariants(campaignId),
    enabled: !!campaignId,
  })

  const { data: metrics, isLoading: metricsLoading } = useQuery({
    queryKey: ['campaign-metrics', campaignId],
    queryFn: () => api.campaigns.getMetrics(campaignId),
    enabled: !!campaignId,
  })

  if (campaignLoading) {
    return (
      <div className="min-h-screen bg-gray-50">
        <div className="container mx-auto px-4 py-8">
          <div className="text-center">Loading campaign analytics...</div>
        </div>
      </div>
    )
  }

  if (!campaign) {
    return (
      <div className="min-h-screen bg-gray-50">
        <div className="container mx-auto px-4 py-8">
          <div className="text-center">
            <h1 className="text-2xl font-bold text-gray-900 mb-4">Campaign Not Found</h1>
            <Button onClick={() => router.push('/')}>Back to Dashboard</Button>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div className="flex items-center">
              <div className="h-8 w-8 bg-blue-600 rounded mr-3 flex items-center justify-center">
                <span className="text-white font-bold">OP</span>
              </div>
              <div>
                <h1 className="text-2xl font-bold text-gray-900">Campaign Analytics</h1>
                <p className="text-sm text-gray-500">{campaign.name}</p>
              </div>
            </div>
            <div className="flex space-x-3">
              <Button variant="outline" onClick={() => router.push(`/campaigns/${campaignId}`)}>
                Back to Campaign
              </Button>
              <Button onClick={() => router.push('/')}>
                ← Dashboard
              </Button>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Campaign Overview */}
        <Card className="mb-8">
          <CardHeader>
            <CardTitle>Campaign Overview</CardTitle>
            <CardDescription>Performance summary for {campaign.name}</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Status</label>
                <Badge variant="secondary">{campaign.status}</Badge>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Created</label>
                <p className="text-gray-900">{new Date(campaign.created_at).toLocaleDateString()}</p>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Email Variants</label>
                <p className="text-gray-900">{variants?.length || 0}</p>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Total Sent</label>
                <p className="text-gray-900">{metrics?.total_sent || 0}</p>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Performance Metrics */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Emails Sent</CardTitle>
              <span className="text-2xl">📧</span>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{metrics?.total_sent || 0}</div>
              <p className="text-xs text-muted-foreground">Total emails delivered</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Open Rate</CardTitle>
              <span className="text-2xl">👁️</span>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {metrics?.open_rate ? `${(metrics.open_rate * 100).toFixed(1)}%` : '--'}
              </div>
              <p className="text-xs text-muted-foreground">
                {metrics?.total_opened || 0} opens
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Response Rate</CardTitle>
              <span className="text-2xl">💬</span>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {metrics?.response_rate ? `${(metrics.response_rate * 100).toFixed(1)}%` : '--'}
              </div>
              <p className="text-xs text-muted-foreground">
                {metrics?.total_responses || 0} responses
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Click Rate</CardTitle>
              <span className="text-2xl">🖱️</span>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {metrics?.click_rate ? `${(metrics.click_rate * 100).toFixed(1)}%` : '--'}
              </div>
              <p className="text-xs text-muted-foreground">
                {metrics?.total_clicks || 0} clicks
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Variant Performance */}
        <Card className="mb-8">
          <CardHeader>
            <CardTitle>Variant Performance</CardTitle>
            <CardDescription>
              Compare performance across different email variants
            </CardDescription>
          </CardHeader>
          <CardContent>
            {variants && variants.length > 0 ? (
              <div className="space-y-4">
                {variants.map((variant, index) => (
                  <div key={variant.id} className="border rounded-lg p-4">
                    <div className="flex items-center justify-between mb-3">
                      <div>
                        <h3 className="font-medium">Variant {index + 1}</h3>
                        <Badge variant="outline">{variant.segment}</Badge>
                      </div>
                      <div className="text-sm text-gray-500">
                        Model: {variant.model}
                      </div>
                    </div>
                    
                    <div className="mb-3">
                      <label className="block text-xs font-medium text-gray-500 mb-1">Subject Line</label>
                      <p className="text-sm text-gray-900">{variant.subject}</p>
                    </div>

                    <div className="grid grid-cols-4 gap-4 text-center">
                      <div>
                        <div className="text-lg font-semibold">0</div>
                        <div className="text-xs text-gray-500">Sent</div>
                      </div>
                      <div>
                        <div className="text-lg font-semibold">--</div>
                        <div className="text-xs text-gray-500">Open Rate</div>
                      </div>
                      <div>
                        <div className="text-lg font-semibold">--</div>
                        <div className="text-xs text-gray-500">Response Rate</div>
                      </div>
                      <div>
                        <div className="text-lg font-semibold">--</div>
                        <div className="text-xs text-gray-500">Click Rate</div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-8">
                <div className="text-3xl mb-3">📊</div>
                <p className="text-gray-500 mb-4">No email variants to analyze</p>
                <Button onClick={() => router.push(`/campaigns/${campaignId}`)}>
                  Generate Variants
                </Button>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Demo Notice */}
        <Card>
          <CardContent className="pt-6">
            <div className="bg-blue-50 p-4 rounded-lg">
              <h4 className="font-medium text-blue-800 mb-2">📊 Demo Analytics</h4>
              <p className="text-blue-700 text-sm">
                This is a demo version showing sample analytics structure. In the full version, you would see:
              </p>
              <ul className="text-blue-700 text-sm mt-2 space-y-1">
                <li>• Real-time email tracking and engagement metrics</li>
                <li>• Detailed recipient interaction history</li>
                <li>• A/B testing results between variants</li>
                <li>• Geographic and demographic breakdowns</li>
                <li>• Response sentiment analysis</li>
              </ul>
            </div>
          </CardContent>
        </Card>
      </main>
    </div>
  )
}
