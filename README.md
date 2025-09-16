# 📚 PDF Simplification Workflow

A modern web application that transforms complex academic/technical PDFs into clear, student-friendly study notes using AI-powered simplification.

## 🚀 Quick Start

### 1. Install Dependencies

**Backend:**
```bash
pip install -r requirements-api.txt
```

**Frontend:**
```bash
cd frontend
npm install
```

### 2. Setup Environment

```bash
# Copy and edit environment file
cp .env.example .env
# Add your API keys (iLovePDF, OpenAI/Anthropic)
```

### 3. Run the Application

**Backend:**
```bash
python app.py
```

**Frontend (in another terminal):**
```bash
cd frontend
npm start
```

### 4. Use the Interface

1. **Open**: http://localhost:3000
2. **Upload**: Drop your PDF file
3. **Configure**: Choose splitting options
4. **Process**: Click "Start Processing"
5. **Download**: Get your simplified study materials

## ✨ Features

- **🌐 Modern Web Interface**: Beautiful React frontend with real-time progress
- **📄 Smart PDF Splitting**: Multiple splitting modes (fixed chunks, custom ranges)
- **🤖 AI-Powered Simplification**: Converts complex content to 8th-grade reading level
- **📝 Multiple Outputs**: Individual PDFs, combined study guide, DOCX files
- **🔍 Quality Validation**: Automated checks for completeness and readability
- **📊 Analytics**: Interactive reports with processing statistics
- **⚡ Real-time Updates**: Live progress tracking via WebSocket

## 📁 Project Structure

```
simplify/
├── frontend/                 # React web interface
├── src/                     # Python backend modules
├── config/                  # Configuration
├── output/                  # Generated files
├── app.py                   # Main Flask server (run this!)
├── requirements-api.txt     # Python dependencies
└── .env.example            # Environment template
```

## 🛠️ API Endpoints

- `POST /api/upload` - Upload PDF file
- `POST /api/start-workflow` - Start processing
- `GET /api/status/<job_id>` - Get job status
- `GET /api/results/<job_id>` - Get results
- `GET /api/download/<job_id>/<type>` - Download files
- `GET /api/health` - Health check

## 🔧 Environment Variables (.env)

```bash
# Required API Keys
ILOVEPDF_API_KEY=your_ilovepdf_key
ANTHROPIC_API_KEY=your_anthropic_key
# or OPENAI_API_KEY=your_openai_key

# Optional Settings
DEFAULT_MODEL=claude-3-sonnet-20241022
PORT=5000
MAX_GLOSSARY_TERMS=20
```

## 📖 How It Works

1. **Upload PDF** → Drag & drop any academic PDF
2. **Smart Splitting** → Automatically split into chapters
3. **AI Processing** → Transform complex text to simple English
4. **Quality Check** → Validate structure and readability
5. **Generate Outputs** → Create PDFs, DOCX, and reports
6. **Download** → Get your simplified study materials

## 📊 Output Format

Each chapter becomes:

```markdown
# Chapter Title

## One-Line Idea
[Core concept in one sentence]

## Why It Matters
[Real-world relevance]

## Key Ideas
- **Important Term**: Simple definition
- Clear explanations in bullet points

## Glossary
1. **Term**: Definition (Page X)

## Practice Questions
**Question:** [Clear question]
**Answer:** [Complete answer]
```

## 🐛 Troubleshooting

**Backend issues:**
- Check Python 3.8+ installed
- Verify API keys in .env
- Port 5000 available

**Frontend issues:**
- Check Node.js 16+ installed
- Run `npm install` in frontend/
- Port 3000 available

## 🎯 Simple Commands

**Start Backend:**
```bash
python app.py
```

**Start Frontend:**
```bash
cd frontend && npm start
```

**That's it!** Open http://localhost:3000 and start simplifying PDFs! 📚✨