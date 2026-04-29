import { useState, useRef, useEffect } from 'react'
import './App.css'

const API_URL = 'http://localhost:5000/api'

function App() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [isListening, setIsListening] = useState(false)
  const [isProcessing, setIsProcessing] = useState(false)
  const [error, setError] = useState(null)
  const [showTodos, setShowTodos] = useState(false)
  const [todos, setTodos] = useState([])
  const messagesEndRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  useEffect(() => {
    fetchTodos()
  }, [messages])

  const fetchTodos = async () => {
    try {
      const response = await fetch(`${API_URL}/todos`)
      const data = await response.json()
      setTodos(data.todos)
    } catch (err) {
      // Ignore
    }
  }

  const sendMessage = async (text) => {
    if (!text.trim()) return

    setIsProcessing(true)
    setError(null)

    const userMessage = { role: 'user', content: text }
    setMessages(prev => [...prev, userMessage])

    try {
      const response = await fetch(`${API_URL}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text })
      })

      if (!response.ok) throw new Error('Failed to get response')

      const data = await response.json()
      const assistantMessage = { role: 'assistant', content: data.response }
      setMessages(prev => [...prev, assistantMessage])

      // Text-to-speech
      speakText(data.response)

    } catch (err) {
      setError(err.message)
    } finally {
      setIsProcessing(false)
    }
  }

  const speakText = (text) => {
    const utterance = new SpeechSynthesisUtterance(text)
    utterance.rate = 1
    utterance.pitch = 1
    window.speechSynthesis.speak(utterance)
  }

  const startVoiceInput = () => {
    if (!('webkitSpeechRecognition' in window)) {
      setError('Voice recognition not supported in this browser')
      return
    }

    const recognition = new window.webkitSpeechRecognition()
    recognition.continuous = false
    recognition.interimResults = false

    recognition.onstart = () => {
      setIsListening(true)
      setError(null)
    }

    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript
      setInput(transcript)
      sendMessage(transcript)
    }

    recognition.onerror = (event) => {
      setError(`Voice error: ${event.error}`)
      setIsListening(false)
    }

    recognition.onend = () => {
      setIsListening(false)
    }

    recognition.start()
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    sendMessage(input)
    setInput('')
  }

  const clearChat = async () => {
    try {
      await fetch(`${API_URL}/clear`, { method: 'POST' })
      setMessages([])
    } catch (err) {
      setError('Failed to clear chat')
    }
  }

  return (
    <div className="app">
      <header className="header">
        <h1>Voice AI Assistant</h1>
        <div className="header-buttons">
          <button
            className={`todos-btn ${showTodos ? 'active' : ''}`}
            onClick={() => setShowTodos(!showTodos)}
          >
            📋 Todos ({todos.length})
          </button>
          <button className="clear-btn" onClick={clearChat}>Clear Chat</button>
        </div>
      </header>

      <div className="main-content">
        <div className="chat-container">
          {messages.length === 0 && (
            <div className="empty-state">
              <p>Start a conversation!</p>
              <p className="subtitle">Try: "Add task: Buy groceries" or "What's on my todo list?"</p>
            </div>
          )}

          {messages.map((msg, index) => (
            <div key={index} className={`message ${msg.role}`}>
              <div className="message-content">
                {msg.content}
              </div>
            </div>
          ))}
          {isProcessing && (
            <div className="message assistant">
              <div className="message-content processing">
                <span className="dot"></span>
                <span className="dot"></span>
                <span className="dot"></span>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {showTodos && (
          <div className="todos-panel">
            <h2>Your Todo List</h2>
            {todos.length === 0 ? (
              <p className="no-todos">No todos yet!</p>
            ) : (
              <ul className="todos-list">
                {todos.map(todo => (
                  <li key={todo.id} className={todo.completed ? 'completed' : ''}>
                    <span>{todo.task}</span>
                  </li>
                ))}
              </ul>
            )}
            <p className="todo-hint">
              Tell me to "add a task", "list tasks", "complete task #1", or "delete task #2"
            </p>
          </div>
        )}
      </div>

      {error && <div className="error">{error}</div>}

      <form className="input-container" onSubmit={handleSubmit}>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Type your message..."
          disabled={isProcessing}
        />
        <button type="submit" disabled={isProcessing || !input.trim()}>
          Send
        </button>
        <button
          type="button"
          className={`mic-btn ${isListening ? 'listening' : ''}`}
          onClick={startVoiceInput}
          disabled={isProcessing || isListening}
        >
          {isListening ? '🎙️' : '🎤'}
        </button>
      </form>
    </div>
  )
}

export default App