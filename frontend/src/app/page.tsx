'use client'

import ChatInterface from '@/components/ChatInterface'
import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export default function Home() {
  const handleSendMessage = async (message: string) => {
    try {
      const response = await axios.post(`${API_URL}/api/v1/chat`, {
        message: message,
        user_id: 'default_user'
      })
      return response.data
    } catch (error) {
      console.error('Error sending message:', error)
      throw error
    }
  }

  return (
    <main className="container mx-auto p-4 h-screen flex flex-col">
      <div className="mb-6 text-center">
        <h1 className="text-4xl font-bold text-gray-800 mb-2">
          Personal Assistant
        </h1>
        <p className="text-gray-600">
          Powered by Knowledge Graphs and AI
        </p>
      </div>
      
      <div className="flex-1 max-w-4xl mx-auto w-full">
        <ChatInterface onSendMessage={handleSendMessage} />
      </div>
    </main>
  )
}