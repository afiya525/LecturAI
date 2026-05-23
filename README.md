# 🧠 LecturAI

LecturAI is an intelligent, multimodal academic assistant that condenses exhausting YouTube lectures and dense textbook PDFs into highly structured, scannable study notes. 

Built using **Streamlit** and powered by **Gemini 2.5 Flash**, LecturAI bypasses standard scraping limitations by employing a resilient dual-extraction pipeline (Text Captions ➔ Intelligent Audio Analysis).

---

## 🚀 Features

- **Dual YouTube Extraction Pipeline**: LecturAI attempts to fetch text captions instantly using multiple language codes. If blocked by YouTube's anti-bot protections, it seamlessly drops back to extracting and uploading the video's audio track for deep-listening analysis.
- **Academic PDF Parser**: Strips text cleanly from multi-page research papers, slide decks, or textbook chapters.
- **Strict Layout Enforcement**: Generated study guides are systematically split into three non-negotiable, high-utility sections:
  1. `🚀 Key Takeaways` (Core arguments, theories, and high-level concepts)
  2. `📋 Action Items & Next Steps` (Practical applications, experiments, and practice directions)
  3. `📖 Definitions Glossary` (Jargon, technical terms, and formulas explained cleanly)
- **One-Click Export**: Download your finished study guides as native Markdown (`.md`) files instantly.

---

## 🛠️ Tech Stack

- **Frontend Interface**: [Streamlit](https://streamlit.io/)
- **Large Language Model**: [Google GenAI SDK](https://github.com/google/generative-ai-python) (`gemini-2.5-flash`)
- **Data Gathering Utilities**: `youtube-transcript-api`, `yt-dlp`, and `pypdf`

---

## 📋 Installation & Local Setup

### 1. Clone or Create the Project Directory
Ensure your local project directory structure looks exactly like this:
```text
LecturAI/
│
├── app.py
└── requirements.txt