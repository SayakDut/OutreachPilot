'use client'

import { useState, useEffect } from 'react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { pingHealth } from '@/lib/ping'
import { useRouter } from 'next/navigation'
import Link from 'next/link'

export function Dashboard() {
  const router = useRouter()
  const [healthStatus, setHealthStatus] = useState<any>(null)
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    const checkHealth = async () => {
      setIsLoading(true)
      const result = await pingHealth()
      setHealthStatus(result)
      setIsLoading(false)
    }
    
    checkHealth()
  }, [])

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="container mx-auto px-4 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">OutreachPilot Dashboard</h1>
          <p className="text-gray-600 mt-2">Manage your email campaigns and leads</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {/* Health Status Card */}
          <Card>
            <CardHeader>
              <CardTitle>API Status</CardTitle>
              <CardDescription>Backend connectivity</CardDescription>
            </CardHeader>
            <CardContent>
              {isLoading ? (
                <p className="text-gray-500">Checking...</p>
              ) : healthStatus?.success ? (
                <div className="space-y-2">
                  <p className="text-green-600 font-semibold">✅ Connected</p>
                  <p className="text-sm text-gray-600">
                    Service: {healthStatus.data?.service}
                  </p>
                  <p className="text-sm text-gray-600">
                    Version: {healthStatus.data?.version}
                  </p>
                </div>
              ) : (
                <div className="space-y-2">
                  <p className="text-red-600 font-semibold">❌ Disconnected</p>
                  <p className="text-sm text-gray-600">
                    Error: {healthStatus?.error}
                  </p>
                </div>
              )}
            </CardContent>
          </Card>

          {/* Campaigns Card */}
          <Card>
            <CardHeader>
              <CardTitle>Campaigns</CardTitle>
              <CardDescription>Manage email campaigns</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <p className="text-2xl font-bold">0</p>
                <p className="text-sm text-gray-600">Active campaigns</p>
                <Link href="/campaigns/new">
                  <Button className="w-full">Create Campaign</Button>
                </Link>
              </div>
            </CardContent>
          </Card>

          {/* Leads Card */}
          <Card>
            <CardHeader>
              <CardTitle>Leads</CardTitle>
              <CardDescription>Manage your lead database</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <p className="text-2xl font-bold">0</p>
                <p className="text-sm text-gray-600">Total leads</p>
                <Link href="/leads">
                  <Button className="w-full" variant="outline">Upload Leads</Button>
                </Link>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Quick Actions */}
        <div className="mt-8">
          <Card>
            <CardHeader>
              <CardTitle>Quick Actions</CardTitle>
              <CardDescription>Get started with OutreachPilot</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <Link href="/campaigns/new">
                  <Button className="h-20 flex flex-col items-center justify-center w-full">
                    <span className="text-lg mb-1">📧</span>
                    <span>Create Campaign</span>
                  </Button>
                </Link>
                <Button
                  variant="outline"
                  className="h-20 flex flex-col items-center justify-center"
                  onClick={() => router.push('/analytics')}
                >
                  <span className="text-lg mb-1">📊</span>
                  <span>View Analytics</span>
                </Button>
                <Link href="/leads">
                  <Button variant="outline" className="h-20 flex flex-col items-center justify-center w-full">
                    <span className="text-lg mb-1">👥</span>
                    <span>Manage Leads</span>
                  </Button>
                </Link>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}
