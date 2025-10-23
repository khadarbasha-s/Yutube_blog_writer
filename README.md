# CrewAI Blog Generation System

A powerful AI-powered blog generation system that leverages the CrewAI framework to create high-quality, well-researched blog posts with text-to-speech capabilities.

## 🚀 Features

- **Multi-Agent System**: Utilizes specialized AI agents for research and content creation
- **Automated Research**: Automatically gathers and synthesizes information from various sources
- **High-Quality Content**: Generates well-structured, engaging blog posts
- **Text-to-Speech**: Converts generated content into natural-sounding speech
- **Web Interface**: User-friendly React-based frontend
- **RESTful API**: Django-powered backend for processing requests

## 🏗️ Project Structure

```
CrewAI/
├── agents/               # AI agent definitions and crew orchestration
│   ├── __init__.py
│   ├── agents.py        # Agent definitions (researcher, writer, etc.)
│   ├── crew.py          # Crew orchestration logic
│   └── tasks.py         # Task definitions for agents
├── backend/             # Django backend
│   ├── manage.py
│   ├── requirements.txt
│   └── ...
└── frontend/            # React frontend
    ├── public/
    ├── src/
    └── ...
```

## 🛠️ Setup & Installation

### Prerequisites
- Python 3.8+
- Node.js 16+
- pip (Python package manager)
- npm or yarn

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run migrations:
   ```bash
   python manage.py migrate
   ```

5. Start the development server:
   ```bash
   python manage.py runserver
   ```

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   # or
   yarn install
   ```

3. Start the development server:
   ```bash
   npm start
   # or
   yarn start
   ```

## 🚀 Usage

1. Start both the backend and frontend servers
2. Open the web interface in your browser (typically http://localhost:3000)
3. Enter your blog topic and preferences
4. Let the AI agents research and generate your blog post
5. Listen to the generated content using the text-to-speech feature

## 🤖 AI Agents

- **Researcher Agent**: Gathers and analyzes information on the given topic
- **Writer Agent**: Crafts well-structured, engaging blog content
- **Voice Agent**: Converts text content to speech (optional)

## 📚 Technologies Used

- **Backend**:
  - Python 3.11
  - Django 5.2
  - CrewAI
  - gTTS (Google Text-to-Speech)

- **Frontend**:
  - React
  - Axios for API calls
  - Material-UI for components

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built using the amazing [CrewAI](https://www.crewai.com/) framework
- Text-to-speech powered by Google's TTS service
- Icons from [Material-UI](https://mui.com/)

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
