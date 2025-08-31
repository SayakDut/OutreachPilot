'use client'

import { useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { api } from '@/lib/api'
import { useToast } from '@/hooks/use-toast'
import { useRouter } from 'next/navigation'

export default function NewCampaignPage() {
  const [formData, setFormData] = useState({
    name: '',
    brief: '',
  })
  const [step, setStep] = useState(1)
  const [createdCampaign, setCreatedCampaign] = useState<any>(null)
  const [selectedSegments, setSelectedSegments] = useState<string[]>(['Technology', 'Healthcare', 'Finance', 'Retail'])
  const [variantsPerSegment, setVariantsPerSegment] = useState(2)
  
  const queryClient = useQueryClient()
  const { toast } = useToast()
  const router = useRouter()

  // Create campaign mutation
  const createCampaignMutation = useMutation({
    mutationFn: (data: { name: string; brief: string }) => api.campaigns.create(data),
    onSuccess: (campaign) => {
      setCreatedCampaign(campaign)
      setStep(2)
      toast({
        title: "Campaign Created!",
        description: `Campaign "${campaign.name}" has been created successfully.`,
      })
      queryClient.invalidateQueries({ queryKey: ['campaigns'] })
    },
    onError: (error: any) => {
      toast({
        title: "Creation Failed",
        description: error.message || "Failed to create campaign",
        variant: "destructive",
      })
    },
  })

  // Generate variants mutation
  const generateVariantsMutation = useMutation({
    mutationFn: (data: { segments: string[]; variants_per_segment: number }) => 
      api.campaigns.generateVariants(createdCampaign.id, data),
    onSuccess: (variants) => {
      toast({
        title: "Variants Generated!",
        description: `Generated ${variants.length} email variants successfully.`,
      })
      setStep(3)
    },
    onError: (error: any) => {
      toast({
        title: "Generation Failed",
        description: error.message || "Failed to generate variants",
        variant: "destructive",
      })
    },
  })

  const handleCreateCampaign = (e: React.FormEvent) => {
    e.preventDefault()
    if (!formData.name.trim() || !formData.brief.trim()) {
      toast({
        title: "Missing Information",
        description: "Please fill in both campaign name and brief",
        variant: "destructive",
      })
      return
    }
    createCampaignMutation.mutate(formData)
  }

  const handleGenerateVariants = () => {
    if (selectedSegments.length === 0) {
      toast({
        title: "No Segments Selected",
        description: "Please select at least one target segment",
        variant: "destructive",
      })
      return
    }
    generateVariantsMutation.mutate({
      segments: selectedSegments,
      variants_per_segment: variantsPerSegment
    })
  }

  const toggleSegment = (segment: string) => {
    setSelectedSegments(prev =>
      prev.includes(segment)
        ? prev.filter(s => s !== segment)
        : [...prev, segment]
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
                <h1 className="text-2xl font-bold text-gray-900">Create Campaign</h1>
                <p className="text-sm text-gray-500">Set up your AI-powered email outreach campaign</p>
              </div>
            </div>
            <Button onClick={() => router.push('/')}>
              ← Back to Dashboard
            </Button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Progress Steps */}
        <div className="mb-8">
          <div className="flex items-center justify-center space-x-8">
            <div className={`flex items-center ${step >= 1 ? 'text-blue-600' : 'text-gray-400'}`}>
              <div className={`w-8 h-8 rounded-full flex items-center justify-center ${step >= 1 ? 'bg-blue-600 text-white' : 'bg-gray-200'}`}>
                1
              </div>
              <span className="ml-2">Campaign Details</span>
            </div>
            <div className={`flex items-center ${step >= 2 ? 'text-blue-600' : 'text-gray-400'}`}>
              <div className={`w-8 h-8 rounded-full flex items-center justify-center ${step >= 2 ? 'bg-blue-600 text-white' : 'bg-gray-200'}`}>
                2
              </div>
              <span className="ml-2">Generate Variants</span>
            </div>
            <div className={`flex items-center ${step >= 3 ? 'text-blue-600' : 'text-gray-400'}`}>
              <div className={`w-8 h-8 rounded-full flex items-center justify-center ${step >= 3 ? 'bg-blue-600 text-white' : 'bg-gray-200'}`}>
                3
              </div>
              <span className="ml-2">Ready to Send</span>
            </div>
          </div>
        </div>

        {/* Step 1: Campaign Details */}
        {step === 1 && (
          <Card>
            <CardHeader>
              <CardTitle>Campaign Details</CardTitle>
              <CardDescription>
                Provide basic information about your email campaign
              </CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleCreateCampaign} className="space-y-6">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Campaign Name *
                  </label>
                  <input
                    type="text"
                    value={formData.name}
                    onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                    placeholder="e.g., Q1 Product Launch Outreach"
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    required
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Campaign Brief *
                  </label>
                  <textarea
                    value={formData.brief}
                    onChange={(e) => setFormData({ ...formData, brief: e.target.value })}
                    placeholder="Describe your product/service and what you're offering. This will help AI generate personalized emails. e.g., 'We help B2B companies automate their email outreach with AI-powered personalization, reducing manual work by 80% and increasing response rates by 3x.'"
                    rows={6}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    required
                  />
                  <p className="text-sm text-gray-500 mt-1">
                    Be specific about your value proposition, target audience, and key benefits.
                  </p>
                </div>

                <Button 
                  type="submit" 
                  className="w-full"
                  disabled={createCampaignMutation.isPending}
                >
                  {createCampaignMutation.isPending ? 'Creating Campaign...' : 'Create Campaign'}
                </Button>
              </form>
            </CardContent>
          </Card>
        )}

        {/* Step 2: Generate Variants */}
        {step === 2 && (
          <Card>
            <CardHeader>
              <CardTitle>Generate AI Email Variants</CardTitle>
              <CardDescription>
                Our AI will create personalized email variants for different industry segments
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-6">
                <div className="bg-green-50 p-4 rounded-lg">
                  <h3 className="font-medium text-green-800">✅ Campaign Created Successfully!</h3>
                  <p className="text-green-700">Campaign: {createdCampaign?.name}</p>
                </div>

                <div>
                  <h4 className="font-medium mb-3">Select Target Segments:</h4>
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                    {['Technology', 'Healthcare', 'Finance', 'Retail'].map((segment) => (
                      <div
                        key={segment}
                        onClick={() => toggleSegment(segment)}
                        className={`p-3 rounded-lg text-center cursor-pointer border-2 transition-all ${
                          selectedSegments.includes(segment)
                            ? 'bg-blue-100 border-blue-500 text-blue-800'
                            : 'bg-gray-50 border-gray-200 text-gray-600 hover:bg-gray-100'
                        }`}
                      >
                        <div className="font-medium">{segment}</div>
                        <div className="text-sm">
                          {selectedSegments.includes(segment) ? '✓ Selected' : 'Click to select'}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                <div>
                  <h4 className="font-medium mb-3">Variants per Segment:</h4>
                  <div className="flex items-center space-x-4">
                    <input
                      type="range"
                      min="1"
                      max="5"
                      value={variantsPerSegment}
                      onChange={(e) => setVariantsPerSegment(parseInt(e.target.value))}
                      className="flex-1"
                    />
                    <span className="font-medium text-blue-600">{variantsPerSegment} variants each</span>
                  </div>
                  <p className="text-sm text-gray-600 mt-1">
                    Total variants: {selectedSegments.length * variantsPerSegment}
                  </p>
                </div>

                <div className="bg-yellow-50 p-4 rounded-lg">
                  <h4 className="font-medium text-yellow-800 mb-2">What happens next:</h4>
                  <ul className="text-yellow-700 space-y-1 text-sm">
                    <li>• AI analyzes your campaign brief</li>
                    <li>• Generates personalized subject lines and email content</li>
                    <li>• Creates variants optimized for each industry segment</li>
                    <li>• Takes about 30-60 seconds to complete</li>
                  </ul>
                </div>

                <Button 
                  onClick={handleGenerateVariants}
                  className="w-full"
                  disabled={generateVariantsMutation.isPending}
                >
                  {generateVariantsMutation.isPending ? 'Generating Variants...' : 'Generate AI Email Variants'}
                </Button>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Step 3: Ready to Send */}
        {step === 3 && (
          <Card>
            <CardHeader>
              <CardTitle>🎉 Campaign Ready!</CardTitle>
              <CardDescription>
                Your AI-generated email variants are ready to send
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-6">
                <div className="bg-green-50 p-4 rounded-lg">
                  <h3 className="font-medium text-green-800">✅ Email Variants Generated Successfully!</h3>
                  <p className="text-green-700">Your campaign is now ready to send to your leads.</p>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <Button 
                    onClick={() => router.push('/')}
                    className="w-full"
                  >
                    View Campaign in Dashboard
                  </Button>
                  <Button 
                    variant="outline"
                    onClick={() => {
                      setStep(1)
                      setFormData({ name: '', brief: '' })
                      setCreatedCampaign(null)
                    }}
                    className="w-full"
                  >
                    Create Another Campaign
                  </Button>
                </div>

                <div className="text-center text-sm text-gray-600">
                  <p>Next steps: Go to your dashboard to review variants and send emails to your leads.</p>
                </div>
              </div>
            </CardContent>
          </Card>
        )}
      </main>
    </div>
  )
}
