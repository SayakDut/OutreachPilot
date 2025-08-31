'use client'

import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import Link from 'next/link'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { AdminPassGate } from '@/components/auth/admin-pass-gate'
import { StatsCards } from '@/components/dashboard/stats-cards'
import { CampaignsList } from '@/components/campaigns/campaigns-list'
import { api } from '@/lib/api'

export default function DashboardPage() {
  // Fetch health status
  const { data: healthStatus, isLoading: healthLoading } = useQuery({
    queryKey: ['health'],
    queryFn: api.health,
  })

  // Fetch campaigns data
  const { data: campaigns, isLoading: campaignsLoading } = useQuery({
    queryKey: ['campaigns'],
    queryFn: api.campaigns.list,
  })

  // Fetch leads summary
  const { data: leadsSummary, isLoading: leadsLoading } = useQuery({
    queryKey: ['leads', 'summary'],
    queryFn: api.leads.getSummary,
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
                <h1 className="text-2xl font-bold text-gray-900">OutreachPilot</h1>
                <p className="text-sm text-gray-500">AI-Powered B2B Email Outreach</p>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats Cards */}
        <StatsCards
          campaigns={campaigns || []}
          leadsSummary={leadsSummary}
          loading={campaignsLoading || leadsLoading}
        />

        {/* API Health Status */}
        <div className="mb-8">
          <Card>
            <CardHeader>
              <CardTitle>API Status</CardTitle>
              <CardDescription>Backend connectivity</CardDescription>
            </CardHeader>
            <CardContent>
              {healthLoading ? (
                <p className="text-gray-500">Checking...</p>
              ) : healthStatus ? (
                <div className="space-y-2">
                  <p className="text-green-600 font-semibold">✅ Connected</p>
                  <p className="text-sm text-gray-600">
                    Service: {healthStatus.service}
                  </p>
                  <p className="text-sm text-gray-600">
                    Version: {healthStatus.version}
                  </p>
                </div>
              ) : (
                <div className="space-y-2">
                  <p className="text-red-600 font-semibold">❌ Disconnected</p>
                  <p className="text-sm text-gray-600">
                    Unable to connect to backend API
                  </p>
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* Quick Actions */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <Card className="hover:shadow-md transition-shadow">
            <CardHeader>
              <CardTitle className="text-lg">Create Campaign</CardTitle>
              <CardDescription>
                Start a new email outreach campaign
              </CardDescription>
            </CardHeader>
            <CardContent>
              <Link href="/campaigns/new">
                <Button className="w-full">New Campaign</Button>
              </Link>
            </CardContent>
          </Card>

          <Card className="hover:shadow-md transition-shadow">
            <CardHeader>
              <CardTitle className="text-lg">Manage Leads</CardTitle>
              <CardDescription>
                Upload and manage your leads database
              </CardDescription>
            </CardHeader>
            <CardContent>
              <Link href="/leads">
                <Button variant="outline" className="w-full">Upload Leads</Button>
              </Link>
            </CardContent>
          </Card>

          <Card className="hover:shadow-md transition-shadow">
            <CardHeader>
              <CardTitle className="text-lg">View Analytics</CardTitle>
              <CardDescription>
                Analyze campaign performance
              </CardDescription>
            </CardHeader>
            <CardContent>
              <Button variant="outline" className="w-full" disabled>
                View Reports (Coming Soon)
              </Button>
            </CardContent>
          </Card>
        </div>

        {/* Campaigns List */}
        <div className="mb-8">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-semibold text-gray-900">Recent Campaigns</h2>
            <Link href="/campaigns">
              <Button variant="outline" size="sm">
                View All
              </Button>
            </Link>
          </div>
          <CampaignsList
            campaigns={campaigns || []}
            loading={campaignsLoading}
            showActions={true}
          />
        </div>

        {/* Getting Started */}
        {(!campaigns || campaigns.length === 0) && !campaignsLoading && (
          <Card>
            <CardHeader>
              <CardTitle>Welcome to OutreachPilot</CardTitle>
              <CardDescription>
                Your AI-powered B2B email outreach platform is ready!
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="text-center p-4">
                  <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-3">
                    <span className="text-blue-600 font-bold">1</span>
                  </div>
                  <h3 className="font-medium mb-2">Upload Leads</h3>
                  <p className="text-sm text-gray-600">Import your B2B contacts via CSV</p>
                </div>
                <div className="text-center p-4">
                  <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-3">
                    <span className="text-blue-600 font-bold">2</span>
                  </div>
                  <h3 className="font-medium mb-2">Create Campaign</h3>
                  <p className="text-sm text-gray-600">Generate AI-powered email variants</p>
                </div>
                <div className="text-center p-4">
                  <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-3">
                    <span className="text-blue-600 font-bold">3</span>
                  </div>
                  <h3 className="font-medium mb-2">Send & Track</h3>
                  <p className="text-sm text-gray-600">Launch emails and monitor results</p>
                </div>
              </div>
            </CardContent>
          </Card>
        )}
      </main>
    </div>
  )
}
