'use client';

import { useState } from 'react';

export default function Home() {
  const [count, setCount] = useState(0);

  return (
    <div className="min-h-screen bg-gradient-to-b from-white to-gray-100 flex flex-col items-center justify-center p-4">
      <main className="max-w-4xl w-full space-y-8">
        <div className="text-center">
          <h1 className="text-4xl font-bold text-gray-900 sm:text-5xl">
            Frontend Features
          </h1>
          <p className="mt-4 text-xl text-gray-600">
            RAG Chatbot, BetterAuth, Personalization & Translation UI
          </p>
        </div>

        <div className="bg-white rounded-xl shadow-lg p-8">
          <div className="flex flex-col items-center">
            <p className="text-lg text-gray-700 mb-6">
              Welcome to the frontend implementation of RAG Chatbot, BetterAuth, Personalization & Translation UI
            </p>

            <div className="flex items-center space-x-4">
              <button
                onClick={() => setCount(count + 1)}
                className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2"
              >
                Count: {count}
              </button>
              <span className="text-gray-600">
                Clicked {count} {count === 1 ? 'time' : 'times'}
              </span>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold text-gray-800 mb-3">Authentication</h2>
            <p className="text-gray-600">
              Secure user registration and login with BetterAuth, collecting user software and hardware background.
            </p>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold text-gray-800 mb-3">RAG Chatbot</h2>
            <p className="text-gray-600">
              Interactive chatbot that responds to selected text from book content.
            </p>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold text-gray-800 mb-3">Personalization</h2>
            <p className="text-gray-600">
              Content adapted based on user background and preferences.
            </p>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold text-gray-800 mb-3">Translation</h2>
            <p className="text-gray-600">
              Urdu translation feature for enhanced accessibility.
            </p>
          </div>
        </div>
      </main>
    </div>
  );
}