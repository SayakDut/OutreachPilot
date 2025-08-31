'use client'

import { useParams, useRouter } from 'next/navigation'
import { useQuery } from '@tanstack/react-query'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { api } from '@/lib/api'

export default function CampaignDetailPage() {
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

  if (campaignLoading) {
    return (
      <div className="min-h-screen bg-gray-50">
        <div className="container mx-auto px-4 py-8">
          <div className="text-center">Loading campaign...</div>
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
                <h1 className="text-2xl font-bold text-gray-900">{campaign.name}</h1>
                <p className="text-sm text-gray-500">Campaign Details</p>
              </div>
            </div>
            <div className="flex space-x-3">
              <Button variant="outline" onClick={() => router.push(`/campaigns/${campaignId}/edit`)}>
                Edit Campaign
              </Button>
              <Button onClick={() => router.push('/')}>
                ← Back to Dashboard
              </Button>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Campaign Overview */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 mb-8">
          <div className="lg:col-span-2">
            <Card>
              <CardHeader>
                <CardTitle>Campaign Overview</CardTitle>
                <CardDescription>Basic campaign information</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Campaign Name</label>
                    <p className="text-gray-900">{campaign.name}</p>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Brief</label>
                    <p className="text-gray-900">{campaign.brief}</p>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Status</label>
                    <Badge variant="secondary">{campaign.status}</Badge>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Created</label>
                    <p className="text-gray-900">{new Date(campaign.created_at).toLocaleDateString()}</p>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>

          <div>
            <Card>
              <CardHeader>
                <CardTitle>Quick Actions</CardTitle>
                <CardDescription>Manage this campaign</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  <Button className="w-full" onClick={() => router.push(`/campaigns/${campaignId}/send`)}>
                    Send Campaign
                  </Button>
                  <Button variant="outline" className="w-full" onClick={() => router.push(`/campaigns/${campaignId}/analytics`)}>
                    View Analytics
                  </Button>
                  <Button variant="outline" className="w-full" onClick={() => router.push(`/campaigns/${campaignId}/edit`)}>
                    Edit Campaign
                  </Button>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>

        {/* Email Variants */}
        <Card>
          <CardHeader>
            <CardTitle>Email Variants</CardTitle>
            <CardDescription>
              AI-generated email variants for different segments
              {variants && ` (${variants.length} variants)`}
            </CardDescription>
          </CardHeader>
          <CardContent>
            {variantsLoading ? (
              <div className="text-center py-8">Loading variants...</div>
            ) : variants && variants.length > 0 ? (
              <div className="space-y-6">
                {variants.map((variant, index) => (
                  <div key={variant.id} className="border rounded-lg p-6">
                    <div className="flex items-center justify-between mb-4">
                      <div>
                        <h3 className="text-lg font-semibold">Variant {index + 1}</h3>
                        <Badge variant="outline">{variant.segment}</Badge>
                      </div>
                      <div className="text-sm text-gray-500">
                        Model: {variant.model}
                      </div>
                    </div>
                    
                    <div className="space-y-4">
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Subject Line</label>
                        <div className="bg-gray-50 p-3 rounded border">
                          {variant.subject}
                        </div>
                      </div>
                      
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Email Body</label>
                        <div 
                          className="bg-gray-50 p-3 rounded border prose prose-sm max-w-none"
                          dangerouslySetInnerHTML={{ __html: variant.body }}
                        />
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-8">
                <p className="text-gray-500 mb-4">No email variants generated yet.</p>
                <Button onClick={() => router.push(`/campaigns/${campaignId}/generate`)}>
                  Generate Variants
                </Button>
              </div>
            )}
          </CardContent>
        </Card>
      </main>
    </div>
  )
}
