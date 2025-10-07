import React, { useState, useEffect } from "react";
import axios from "axios";
import BlogPost from "./components/BlogPost";
import { FaVolumeUp, FaStop } from 'react-icons/fa';

function App() {
  const [query, setQuery] = useState("");
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [responseData, setResponseData] = useState(null);
  const [showBlogPost, setShowBlogPost] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);

  const handleSearch = async () => {
    if (!query.trim()) {
      setError("Please enter a search term");
      return;
    }
    try {
      setLoading(true);
      setError("");
      setResponseData(null); // Clear previous data
      
      const response = await axios.post(
        "http://localhost:8000/api/search/",
        { query: query.trim() },
        { 
          headers: { 
            "Content-Type": "application/json" 
          } 
        }
      );

      if (response.data) {
        // Handle the nested response structure
        const result = typeof response.data.content === 'object' 
          ? response.data.content.raw 
          : response.data.content;
          
        setResponseData({
          query: response.data.topic || query.trim(),
          result: result || "No content available"
        });
        
        setHistory((prev) => [query.trim(), ...prev.slice(0, 10)]);
      }
      setQuery("");
    } catch (err) {
      console.error("Search error:", err);
      const errMsg = err.response?.data?.error || err.message || "An error occurred";
      setError(errMsg);
    } finally {
      setLoading(false);
    }
  };

  const handleSpeak = (text) => {
    if (isSpeaking) {
      speechSynthesis.cancel();
      setIsSpeaking(false);
      return;
    }

    if ('speechSynthesis' in window) {
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.onend = () => setIsSpeaking(false);
      speechSynthesis.speak(utterance);
      setIsSpeaking(true);
    } else {
      // Fallback to our API if browser speech synthesis isn't available
      const audio = new Audio();
      audio.src = `http://localhost:8000/api/text-to-speech/`;
      audio.type = 'audio/mpeg';
      audio.play().catch(err => console.error('Error playing audio:', err));
    }
  };

  // Clean up speech synthesis on component unmount
  useEffect(() => {
    return () => {
      if (speechSynthesis) {
        speechSynthesis.cancel();
      }
    };
  }, []);

  return (
    <div className="flex min-h-screen bg-background-light text-gray-800 dark:bg-background-dark dark:text-gray-200 font-display">
      {/* Sidebar */}
      <aside className="hidden sm:flex w-64 flex-col bg-white dark:bg-background-dark/50 border-r dark:border-gray-800 p-4">
        <div className="flex items-center gap-2 mb-8">
          <div className="h-8 w-8 text-primary">
            <svg
              fill="none"
              viewBox="0 0 48 48"
              xmlns="http://www.w3.org/2000/svg"
            >
              <path
                d="M36.7273 44C33.9891 44 31.6043 39.8386 30.3636 33.69C29.123 39.8386 26.7382 44 24 44C21.2618 44 18.877 39.8386 17.6364 33.69C16.3957 39.8386 14.0109 44 11.2727 44C7.25611 44 4 35.0457 4 24C4 12.9543 7.25611 4 11.2727 4C14.0109 4 16.3957 8.16144 17.6364 14.31C18.877 8.16144 21.2618 4 24 4C26.7382 4 29.123 8.16144 30.3636 14.31C31.6043 8.16144 33.9891 4 36.7273 4C40.7439 4 44 12.9543 44 24C44 35.0457 40.7439 44 36.7273 44Z"
                fill="currentColor"
              />
            </svg>
          </div>
          <h1 className="text-xl font-bold">Blog Generator</h1>
        </div>

        {/* Navigation Buttons */}
        <div className="space-y-2 mb-6">
          <button
            onClick={() => {
              setShowBlogPost(false);
              setResponseData(null);
            }}
            className={`w-full flex items-center gap-2 p-3 rounded-lg font-medium text-sm ${
              !showBlogPost
                ? 'bg-primary/10 dark:bg-primary/20 text-primary'
                : 'hover:bg-gray-100 dark:hover:bg-gray-800'
            }`}
          >
            <span className="material-symbols-outlined">search</span>
            Generate Blog Post
          </button>
          <button
            onClick={() => {
              setShowBlogPost(true);
            }}
            className={`w-full flex items-center gap-2 p-3 rounded-lg font-medium text-sm ${
              showBlogPost
                ? 'bg-primary/10 dark:bg-primary/20 text-primary'
                : 'hover:bg-gray-100 dark:hover:bg-gray-800'
            }`}
          >
            <span className="material-symbols-outlined">article</span>
            View Latest Blog
          </button>
        </div>

        <button
          onClick={() => {
            setHistory([]);
            setResponseData(null);
          }}
          className="w-full flex items-center gap-2 p-3 bg-primary/10 dark:bg-primary/20 text-primary rounded-lg font-medium text-sm"
        >
          <span className="material-symbols-outlined">add</span>New Chat
        </button>

        <div className="mt-8 flex-grow">
          <h2 className="text-xs uppercase font-semibold text-gray-500 dark:text-gray-400 tracking-wider">
            History
          </h2>
          <nav className="mt-4 space-y-2">
            {history.length === 0 ? (
              <p className="text-sm text-gray-400">No recent searches</p>
            ) : (
              history.map((item, index) => (
                <div
                  key={index}
                  className="block p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 text-sm truncate cursor-pointer"
                  onClick={() => setQuery(item)}
                >
                  {item}
                </div>
              ))
            )}
          </nav>
        </div>
      </aside>

      {/* Main Chat Area */}
      <main className="flex-1 flex flex-col">
        <header className="border-b border-gray-200 dark:border-gray-800 p-4 sm:hidden">
          <h1 className="text-xl font-bold text-gray-900 dark:text-white">
            Chat
          </h1>
        </header>
        <div className="flex-grow overflow-y-auto p-6 space-y-6">
          {error && (
            <div className="bg-red-100 text-red-700 p-3 rounded-lg">
              {error}
            </div>
          )}
          {showBlogPost ? (
            <BlogPost />
          ) : (
            <div>
              {responseData && (
                <div>
                  <div className="flex gap-4 items-start">
                    <div className="h-8 w-8 rounded-full bg-gray-400 flex-shrink-0"></div>
                    <div className="bg-chat-user dark:bg-chat-user-dark rounded-xl p-4">
                      <p className="font-bold">You</p>
                      <p className="mt-1">{responseData.query}</p>
                    </div>
                  </div>

                  <div className="flex gap-4 items-start mt-4">
                    <div className="h-8 w-8 rounded-full bg-primary text-white flex items-center justify-center">
                      <svg
                        className="h-5 w-5"
                        fill="none"
                        viewBox="0 0 48 48"
                        xmlns="http://www.w3.org/2000/svg"
                      >
                        <path
                          d="M36.7273 44C33.9891 44 31.6043 39.8386 30.3636 33.69C29.123 39.8386 26.7382 44 24 44C21.2618 44 18.877 39.8386 17.6364 33.69C16.3957 39.8386 14.0109 44 11.2727 44C7.25611 44 4 35.0457 4 24C4 12.9543 7.25611 4 11.2727 4C14.0109 4 16.3957 8.16144 17.6364 14.31C18.877 8.16144 21.2618 4 24 4C26.7382 4 29.123 8.16144 30.3636 14.31C31.6043 8.16144 33.9891 4 36.7273 4C40.7439 4 44 12.9543 44 24C44 35.0457 40.7439 44 36.7273 44Z"
                          fill="currentColor"
                        />
                      </svg>
                    </div>
                    <div className="bg-chat-bot dark:bg-chat-bot-dark rounded-xl p-4 max-w-2xl w-full">
                      <div className="flex justify-between items-center">
                        <p className="font-bold">SearchEngineCo</p>
                        <button
                          onClick={() => handleSpeak(responseData.result)}
                          className={`p-2 rounded-full ${
                            isSpeaking ? 'bg-red-100 text-red-600' : 'bg-blue-100 text-blue-600 hover:bg-blue-200'
                          } transition-colors`}
                          title={isSpeaking ? 'Stop reading' : 'Read aloud'}
                        >
                          {isSpeaking ? <FaStop /> : <FaVolumeUp />}
                        </button>
                      </div>
                      <div className="mt-2 whitespace-pre-line">
                        {responseData.result ? (
                          <div className="prose dark:prose-invert max-w-none">
                            {responseData.result}
                          </div>
                        ) : (
                          <p>No results found. Try another search term.</p>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              )}
              
              {/* Input Area */}
              <div className="mt-6 max-w-3xl mx-auto">
                <div className="relative">
                  <textarea
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter' && !e.shiftKey) {
                        e.preventDefault();
                        handleSearch();
                      }
                    }}
                    placeholder="Ask me anything..."
                    className="w-full p-4 pr-14 rounded-2xl border border-gray-300 dark:border-gray-700 bg-white dark:bg-gray-800 focus:outline-none focus:ring-2 focus:ring-primary/50 resize-none"
                    rows={3}
                    disabled={loading}
                  />
                  <button
                    onClick={handleSearch}
                    disabled={loading || !query.trim()}
                    className="absolute right-3 bottom-3 rounded-lg bg-blue-500 p-2 text-white shadow-lg shadow-primary/30 hover:bg-blue-600 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {loading ? (
                      <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                    ) : (
                      <span className="material-symbols-outlined">send</span>
                    )}
                  </button>
                </div>
                <p className="text-center text-xs text-gray-500 dark:text-gray-400 mt-2">
                  SearchEngineCo can make mistakes. Verify important information.
                </p>
              </div>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

export default App;
