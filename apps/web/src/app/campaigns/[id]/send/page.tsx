'use client'

import { useState } from 'react'
import { useParams, useRouter } from 'next/navigation'
import { useQuery, useMutation } from '@tanstack/react-query'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { api } from '@/lib/api'

export default function SendCampaignPage() {
  const params = useParams()
  const router = useRouter()
  const campaignId = params.id as string
  const [selectedVariants, setSelectedVariants] = useState<string[]>([])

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

  const sendMutation = useMutation({
    mutationFn: (data: any) => api.campaigns.send(campaignId, data),
    onSuccess: (response) => {
      const message = `Campaign sent successfully! ${response.queued} emails queued with ${response.provider}.`
      if (response.failures > 0) {
        alert(`${message}\n\nNote: ${response.failures} emails failed to send.`)
      } else {
        alert(message)
      }
      router.push(`/campaigns/${campaignId}/analytics`)
    },
    onError: (error: any) => {
      console.error('Failed to send campaign:', error)
      const errorMessage = error?.response?.data?.detail || 'Failed to send campaign. Please try again.'
      alert(`Error: ${errorMessage}`)
    }
  })

  const handleVariantToggle = (variantId: string) => {
    setSelectedVariants(prev =>
      prev.includes(variantId)
        ? prev.filter(id => id !== variantId)
        : [...prev, variantId]
    )
  }

  const handleSendCampaign = () => {
    if (selectedVariants.length === 0) {
      alert('Please select at least one email variant to send.')
      return
    }

    // Send campaign with selected variants
    sendMutation.mutate({
      provider: 'resend', // Default provider
      target_url: 'https://example.com', // Demo tracking URL
      variant_ids: selectedVariants // Send only selected variants
    })
  }

  if (campaignLoading || variantsLoading) {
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
                <h1 className="text-2xl font-bold text-gray-900">Send Campaign</h1>
                <p className="text-sm text-gray-500">{campaign.name}</p>
              </div>
            </div>
            <div className="flex space-x-3">
              <Button variant="outline" onClick={() => router.push(`/campaigns/${campaignId}`)}>
                Cancel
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
        <Card className="mb-8">
          <CardHeader>
            <CardTitle>Campaign Overview</CardTitle>
            <CardDescription>Review your campaign before sending</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Campaign Name</label>
                <p className="text-gray-900">{campaign.name}</p>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Status</label>
                <Badge variant="secondary">{campaign.status}</Badge>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Email Variants</label>
                <p className="text-gray-900">{variants?.length || 0} variants available</p>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Select Email Variants */}
        <Card className="mb-8">
          <CardHeader>
            <div className="flex items-center justify-between">
              <div>
                <CardTitle>Select Email Variants</CardTitle>
                <CardDescription>
                  Choose which email variants to include in this campaign send
                </CardDescription>
              </div>
              {variants && variants.length > 0 && (
                <div className="flex space-x-2">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setSelectedVariants(variants.map(v => v.id))}
                    disabled={selectedVariants.length === variants.length}
                  >
                    Select All
                  </Button>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setSelectedVariants([])}
                    disabled={selectedVariants.length === 0}
                  >
                    Clear All
                  </Button>
                </div>
              )}
            </div>
          </CardHeader>
          <CardContent>
            {variants && variants.length > 0 ? (
              <div className="space-y-4">
                {variants.map((variant, index) => (
                  <div
                    key={variant.id}
                    className={`border rounded-lg p-4 transition-all ${
                      selectedVariants.includes(variant.id)
                        ? 'border-blue-500 bg-blue-50 ring-2 ring-blue-200'
                        : 'border-gray-200 hover:border-gray-300'
                    }`}
                  >
                    <div className="flex items-center justify-between mb-3">
                      <div className="flex items-center space-x-3">
                        <input
                          type="checkbox"
                          id={`variant-${variant.id}`}
                          checked={selectedVariants.includes(variant.id)}
                          onChange={(e) => {
                            e.stopPropagation()
                            handleVariantToggle(variant.id)
                          }}
                          className="h-5 w-5 text-blue-600 border-gray-300 rounded focus:ring-blue-500 focus:ring-2 cursor-pointer"
                        />
                        <label
                          htmlFor={`variant-${variant.id}`}
                          className="cursor-pointer"
                        >
                          <h3 className="font-medium">Variant {index + 1}</h3>
                          <Badge variant="outline">{variant.segment}</Badge>
                        </label>
                      </div>
                      <div className="text-sm text-gray-500">
                        {selectedVariants.includes(variant.id) && (
                          <span className="text-blue-600 font-medium">✓ Selected</span>
                        )}
                      </div>
                    </div>

                    <div
                      className="ml-7 cursor-pointer"
                      onClick={() => handleVariantToggle(variant.id)}
                    >
                      <div className="mb-2">
                        <label className="block text-xs font-medium text-gray-500 mb-1">Subject Line</label>
                        <p className="text-sm text-gray-900 font-medium">{variant.subject}</p>
                      </div>

                      <div>
                        <label className="block text-xs font-medium text-gray-500 mb-1">Preview</label>
                        <div className="text-sm text-gray-700">
                          {variant.body.replace(/<[^>]*>/g, '').substring(0, 150)}...
                        </div>
                      </div>

                      <div className="mt-3 text-xs text-gray-400">
                        Click anywhere to {selectedVariants.includes(variant.id) ? 'deselect' : 'select'} this variant
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-8">
                <p className="text-gray-500 mb-4">No email variants available.</p>
                <Button onClick={() => router.push(`/campaigns/${campaignId}`)}>
                  Generate Variants First
                </Button>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Send Configuration */}
        <Card className="mb-8">
          <CardHeader>
            <CardTitle>Send Configuration</CardTitle>
            <CardDescription>Configure how your campaign will be sent</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="bg-yellow-50 p-4 rounded-lg mb-6">
              <h4 className="font-medium text-yellow-800 mb-2">📧 Demo Mode</h4>
              <p className="text-yellow-700 text-sm">
                This is a demo version. In the full version, you would select your lead lists and configure sending schedules.
                For now, this will simulate sending to 3 demo leads.
              </p>
            </div>

            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Target Leads</label>
                <p className="text-gray-600">3 demo leads (In full version: Upload and select your lead lists)</p>
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Selected Variants</label>
                <div className="flex items-center space-x-2">
                  <p className="text-gray-600">
                    {selectedVariants.length} variant{selectedVariants.length !== 1 ? 's' : ''} selected
                  </p>
                  {selectedVariants.length > 0 && (
                    <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                      Ready to send
                    </span>
                  )}
                </div>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Send Button */}
        <Card>
          <CardContent className="pt-6">
            <div className="flex space-x-4">
              <Button
                onClick={handleSendCampaign}
                disabled={sendMutation.isPending || selectedVariants.length === 0}
                className="flex-1"
              >
                {sendMutation.isPending ? 'Sending Campaign...' : 'Send Campaign Now'}
              </Button>
              <Button
                variant="outline"
                onClick={() => router.push(`/campaigns/${campaignId}`)}
                className="flex-1"
              >
                Save as Draft
              </Button>
            </div>
          </CardContent>
        </Card>
      </main>
    </div>
  )
}
