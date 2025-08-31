'use client'

import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useRouter } from 'next/navigation'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { api } from '@/lib/api'
import { useToast } from '@/hooks/use-toast'

export default function LeadsPage() {
  const [file, setFile] = useState<File | null>(null)
  const [dragActive, setDragActive] = useState(false)
  const queryClient = useQueryClient()
  const { toast } = useToast()
  const router = useRouter()

  // Fetch leads
  const { data: leads, isLoading: leadsLoading } = useQuery({
    queryKey: ['leads'],
    queryFn: () => api.leads.list({ limit: 100 }),
  })

  // Fetch leads summary
  const { data: leadsSummary, isLoading: summaryLoading } = useQuery({
    queryKey: ['leads', 'summary'],
    queryFn: api.leads.getSummary,
  })

  // Upload mutation
  const uploadMutation = useMutation({
    mutationFn: (file: File) => api.leads.upload(file),
    onSuccess: (data) => {
      toast({
        title: "Upload Successful!",
        description: `Inserted ${data.inserted} leads, skipped ${data.skipped}`,
      })
      queryClient.invalidateQueries({ queryKey: ['leads'] })
      queryClient.invalidateQueries({ queryKey: ['leads', 'summary'] })
      setFile(null)
    },
    onError: (error: any) => {
      toast({
        title: "Upload Failed",
        description: error.message || "Failed to upload leads",
        variant: "destructive",
      })
    },
  })

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true)
    } else if (e.type === "dragleave") {
      setDragActive(false)
    }
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const droppedFile = e.dataTransfer.files[0]
      if (droppedFile.type === 'text/csv' || droppedFile.name.endsWith('.csv')) {
        setFile(droppedFile)
      } else {
        toast({
          title: "Invalid File Type",
          description: "Please upload a CSV file",
          variant: "destructive",
        })
      }
    }
  }

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const selectedFile = e.target.files[0]
      if (selectedFile.type === 'text/csv' || selectedFile.name.endsWith('.csv')) {
        setFile(selectedFile)
      } else {
        toast({
          title: "Invalid File Type",
          description: "Please upload a CSV file",
          variant: "destructive",
        })
      }
    }
  }

  const handleUpload = () => {
    if (file) {
      uploadMutation.mutate(file)
    }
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
                <h1 className="text-2xl font-bold text-gray-900">Manage Leads</h1>
                <p className="text-sm text-gray-500">Upload and manage your B2B contacts</p>
              </div>
            </div>
            <Button onClick={() => router.push('/')}>
              ← Back to Dashboard
            </Button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <Card>
            <CardHeader>
              <CardTitle>Total Leads</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {summaryLoading ? '...' : leadsSummary?.total_leads || 0}
              </div>
            </CardContent>
          </Card>
          
          <Card>
            <CardHeader>
              <CardTitle>Industries</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {summaryLoading ? '...' : leadsSummary?.by_industry?.length || 0}
              </div>
            </CardContent>
          </Card>
          
          <Card>
            <CardHeader>
              <CardTitle>Company Sizes</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {summaryLoading ? '...' : leadsSummary?.by_size?.length || 0}
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Upload Section */}
        <Card className="mb-8">
          <CardHeader>
            <CardTitle>Upload Leads</CardTitle>
            <CardDescription>
              Upload a CSV file with your B2B contacts. Required columns: email, company, industry, company_size, pain_point
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div
              className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
                dragActive ? 'border-blue-500 bg-blue-50' : 'border-gray-300'
              }`}
              onDragEnter={handleDrag}
              onDragLeave={handleDrag}
              onDragOver={handleDrag}
              onDrop={handleDrop}
            >
              {file ? (
                <div className="space-y-4">
                  <div className="text-green-600">
                    ✅ File selected: {file.name}
                  </div>
                  <div className="text-sm text-gray-600">
                    Size: {(file.size / 1024).toFixed(1)} KB
                  </div>
                  <div className="flex gap-4 justify-center">
                    <Button 
                      onClick={handleUpload}
                      disabled={uploadMutation.isPending}
                    >
                      {uploadMutation.isPending ? 'Uploading...' : 'Upload Leads'}
                    </Button>
                    <Button 
                      variant="outline" 
                      onClick={() => setFile(null)}
                    >
                      Remove
                    </Button>
                  </div>
                </div>
              ) : (
                <div className="space-y-4">
                  <div className="text-gray-600">
                    <div className="text-4xl mb-4">📄</div>
                    <p>Drag and drop your CSV file here, or click to browse</p>
                  </div>
                  <input
                    type="file"
                    accept=".csv"
                    onChange={handleFileChange}
                    className="hidden"
                    id="file-upload"
                    ref={(input) => {
                      if (input) {
                        (window as any).fileInput = input
                      }
                    }}
                  />
                  <Button
                    variant="outline"
                    className="cursor-pointer"
                    onClick={() => {
                      const input = document.getElementById('file-upload') as HTMLInputElement
                      input?.click()
                    }}
                  >
                    Choose CSV File
                  </Button>
                </div>
              )}
            </div>
            
            {/* CSV Format Example */}
            <div className="mt-6 p-4 bg-gray-50 rounded-lg">
              <h4 className="font-medium mb-2">CSV Format Example:</h4>
              <pre className="text-sm text-gray-600 overflow-x-auto">
{`email,company,industry,company_size,pain_point
john@techcorp.com,TechCorp,Technology,50,Need automation
sarah@retail.com,RetailCo,Retail,200,Inventory issues`}
              </pre>
            </div>
          </CardContent>
        </Card>

        {/* Leads List */}
        <Card>
          <CardHeader>
            <CardTitle>Recent Leads</CardTitle>
            <CardDescription>
              Your uploaded B2B contacts
            </CardDescription>
          </CardHeader>
          <CardContent>
            {leadsLoading ? (
              <p className="text-gray-500">Loading leads...</p>
            ) : leads && leads.length > 0 ? (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b">
                      <th className="text-left p-2">Email</th>
                      <th className="text-left p-2">Company</th>
                      <th className="text-left p-2">Industry</th>
                      <th className="text-left p-2">Size</th>
                      <th className="text-left p-2">Pain Point</th>
                    </tr>
                  </thead>
                  <tbody>
                    {leads.slice(0, 10).map((lead) => (
                      <tr key={lead.id} className="border-b">
                        <td className="p-2">{lead.email}</td>
                        <td className="p-2">{lead.company || '-'}</td>
                        <td className="p-2">{lead.industry || '-'}</td>
                        <td className="p-2">{lead.company_size || '-'}</td>
                        <td className="p-2 max-w-xs truncate">{lead.pain_point || '-'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                {leads.length > 10 && (
                  <p className="text-gray-500 text-center mt-4">
                    Showing 10 of {leads.length} leads
                  </p>
                )}
              </div>
            ) : (
              <p className="text-gray-500">No leads found. Upload a CSV file to get started!</p>
            )}
          </CardContent>
        </Card>
      </main>
    </div>
  )
}
