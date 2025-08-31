'use client'

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { useRouter } from 'next/navigation'

interface Campaign {
  id: string
  name: string
  status: string
  created_at: string
}

interface CampaignsListProps {
  campaigns: Campaign[]
  loading: boolean
  showActions?: boolean
}

export function CampaignsList({ campaigns, loading, showActions = false }: CampaignsListProps) {
  const router = useRouter()

  const handleViewCampaign = (campaignId: string) => {
    router.push(`/campaigns/${campaignId}`)
  }

  const handleEditCampaign = (campaignId: string) => {
    router.push(`/campaigns/${campaignId}/edit`)
  }

  if (loading) {
    return (
      <Card>
        <CardContent className="p-6">
          <p className="text-gray-500">Loading campaigns...</p>
        </CardContent>
      </Card>
    )
  }

  if (campaigns.length === 0) {
    return (
      <Card>
        <CardContent className="p-6">
          <p className="text-gray-500">No campaigns found. Create your first campaign to get started!</p>
        </CardContent>
      </Card>
    )
  }

  return (
    <div className="space-y-4">
      {campaigns.map((campaign) => (
        <Card key={campaign.id}>
          <CardHeader>
            <div className="flex items-center justify-between">
              <div>
                <CardTitle className="text-lg">{campaign.name}</CardTitle>
                <CardDescription>
                  Status: {campaign.status} • Created: {new Date(campaign.created_at).toLocaleDateString()}
                </CardDescription>
              </div>
              {showActions && (
                <div className="flex space-x-2">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => handleViewCampaign(campaign.id)}
                  >
                    View
                  </Button>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => handleEditCampaign(campaign.id)}
                  >
                    Edit
                  </Button>
                </div>
              )}
            </div>
          </CardHeader>
        </Card>
      ))}
    </div>
  )
}
