'use client'

import { useQuery } from '@tanstack/react-query'
import { useRouter } from 'next/navigation'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { CampaignsList } from '@/components/campaigns/campaigns-list'
import { api } from '@/lib/api'
import Link from 'next/link'

export default function CampaignsPage() {
  const router = useRouter()

  const { data: campaigns, isLoading } = useQuery({
    queryKey: ['campaigns'],
    queryFn: api.campaigns.list,
  })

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
                <h1 className="text-2xl font-bold text-gray-900">All Campaigns</h1>
                <p className="text-sm text-gray-500">Manage your email outreach campaigns</p>
              </div>
            </div>
            <div className="flex space-x-3">
              <Link href="/campaigns/new">
                <Button>Create New Campaign</Button>
              </Link>
              <Button variant="outline" onClick={() => router.push('/')}>
                ← Back to Dashboard
              </Button>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats Overview */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Total Campaigns</CardTitle>
              <span className="text-2xl">📧</span>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{campaigns?.length || 0}</div>
              <p className="text-xs text-muted-foreground">All time</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Active Campaigns</CardTitle>
              <span className="text-2xl">🚀</span>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {campaigns?.filter(c => c.status === 'active').length || 0}
              </div>
              <p className="text-xs text-muted-foreground">Currently running</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Draft Campaigns</CardTitle>
              <span className="text-2xl">📝</span>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {campaigns?.filter(c => c.status === 'draft').length || 0}
              </div>
              <p className="text-xs text-muted-foreground">Ready to launch</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Completed</CardTitle>
              <span className="text-2xl">✅</span>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {campaigns?.filter(c => c.status === 'completed').length || 0}
              </div>
              <p className="text-xs text-muted-foreground">Finished campaigns</p>
            </CardContent>
          </Card>
        </div>

        {/* Campaigns List */}
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <div>
                <CardTitle>All Campaigns</CardTitle>
                <CardDescription>
                  Manage and monitor your email outreach campaigns
                </CardDescription>
              </div>
              <Link href="/campaigns/new">
                <Button>Create Campaign</Button>
              </Link>
            </div>
          </CardHeader>
          <CardContent>
            <CampaignsList
              campaigns={campaigns || []}
              loading={isLoading}
              showActions={true}
            />
          </CardContent>
        </Card>
      </main>
    </div>
  )
}
