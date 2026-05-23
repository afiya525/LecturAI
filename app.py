import streamlit as st
import os
import re
import yt_dlp
from google import genai
from google.genai import types
from youtube_transcript_api import YouTubeTranscriptApi
from pypdf import PdfReader

# ==========================================
# 🔧 CORE BUSINESS LOGIC & EXTRACTION UTILS
# ==========================================

def extract_youtube_id(url: str) -> str:
    """Extracts the unique 11-character video ID from YouTube URLs."""
    pattern = r'(?:https?:\/\/)?(?:www\.)?(?:youtube\.com\/(?:[^\/\n\s]+\/\S+\/|(?:v|e(?:mbed)?)\/|\S*?[?&]v=)|youtu\.be\/)([a-zA-Z0-9_-]{11})'
    match = re.search(pattern, url)
    return match.group(1) if match else None

def get_youtube_transcript(video_id: str) -> str:
    """Attempts to pull subtitles directly using common language codes."""
    try:
        transcript_list = YouTubeTranscriptApi.get_transcript(
            video_id, 
            languages=['en', 'en-US', 'en-GB', 'es', 'fr', 'de', 'hi']
        )
        return " ".join([item['text'] for item in transcript_list])
    except Exception:
        try:
            transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
            first_transcript = transcript_list.find_transcript(['en', 'en-US', 'en-GB', 'es', 'fr', 'de', 'hi'])
            if not first_transcript:
                first_transcript = next(iter(transcript_list))
            return " ".join([item['text'] for item in first_transcript.fetch()])
        except Exception:
            # Signal the parent app to fall back to audio processing
            return None

def download_youtube_audio(video_url: str) -> str:
    """
    Downloads lightweight audio from YouTube when transcripts are blocked
    and returns the precise resulting file path dynamically.
    """
    # Clean up any residual temporary audio files from prior executions
    for file in os.listdir('.'):
        if file.startswith('temp_audio_file.'):
            try:
                os.remove(file)
            except Exception:
                pass
                
    ydl_opts = {
        'format': 'm4a/bestaudio/best',
        'outtmpl': 'temp_audio_file.%(ext)s', # Force explicit extension tracking
        'quiet': True,
        'no_warnings': True,
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        # Extract metadata to accurately predict the file path extension beforehand
        info = ydl.extract_info(video_url, download=True)
        filename = ydl.prepare_filename(info)
    
    return filename

def extract_pdf_text(uploaded_file) -> str:
    """Reads through an uploaded PDF file and pieces together raw text data."""
    try:
        reader = PdfReader(uploaded_file)
        text = ""
        for page in reader.pages:
            content = page.extract_text()
            if content:
                text += content + "\n"
        if not text.strip():
            raise Exception("The PDF extracted text is empty. It might be a scanned image-only PDF.")
        return text
    except Exception as e:
        raise Exception(f"Failed to process PDF file: {str(e)}")

def generate_summary_from_text(text: str, api_key: str) -> str:
    """Sends raw text to Gemini for structured formatting."""
    client = genai.Client(api_key=api_key)
    
    system_prompt = (
        "You are an elite academic assistant. Your task is to process the provided text "
        "and convert it into beautifully styled, scannable, markdown-formatted study notes.\n\n"
        "You must structure your response EXACTLY into these three sections:\n"
        "## 🚀 Key Takeaways\n(Provide bullet points of core concepts, arguments, or insights.)\n\n"
        "## 📋 Action Items & Next Steps\n(List realistic things to try or practical study applications based on the text.)\n\n"
        "## 📖 Definitions Glossary\n(Extract technical terms, jargon, or acronyms and define them cleanly.)"
    )
    
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=f"Analyze and summarize the following source text:\n\n{text}",
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0.2,
        )
    )
    return response.text

def generate_summary_from_audio(audio_path: str, api_key: str) -> str:
    """Uploads audio directly to Gemini to bypass transcription limitations completely."""
    client = genai.Client(api_key=api_key)
    
    system_prompt = (
        "You are an elite academic assistant. Listen carefully to the attached audio track. "
        "Transcribe its content internally and write beautifully styled, markdown-formatted study notes.\n\n"
        "You must structure your response EXACTLY into these three sections:\n"
        "## 🚀 Key Takeaways\n(Provide bullet points of core concepts, arguments, or insights from the audio.)\n\n"
        "## 📋 Action Items & Next Steps\n(List realistic things to try or practical study applications based on the audio.)\n\n"
        "## 📖 Definitions Glossary\n(Extract technical terms, jargon, or acronyms mentioned in the audio and define them cleanly.)"
    )
    
    # Upload the file to Google's File API securely
    st.info("Uploading audio track safely to Gemini servers for listening...")
    audio_file = client.files.upload(file=audio_path)
    
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=[audio_file, "Please generate a structured summary from this audio."],
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0.2,
        )
    )
    
    # Clean up file on Google servers after processing
    client.files.delete(name=audio_file.name)
    return response.text

# ==========================================
# 🎨 STREAMLIT GRAPHICAL USER INTERFACE
# ==========================================

st.set_page_config(page_title="Smart TL;DR Summarizer", page_icon="📝", layout="centered")
st.title("📝 Smart Video & PDF TL;DR Summarizer")
st.caption("Instantly condense exhausting YouTube lectures or dense PDF chapters into scannable study notes.")

with st.sidebar:
    st.header("🔑 Authentication")
    api_key_input = st.text_input("Enter Gemini API Key", type="password", placeholder="AIzaSy...")
    st.markdown("[Get a free API key from Google AI Studio](https://aistudio.google.com/)")

api_key = api_key_input if api_key_input else os.environ.get("GEMINI_API_KEY")

tab1, tab2 = st.tabs(["🎥 YouTube Video URL", "📄 Upload PDF Document"])

with tab1:
    youtube_url = st.text_input("Paste YouTube Link Here:", placeholder="https://www.youtube.com/watch?v=...")
    if youtube_url:
        vid_id = extract_youtube_id(youtube_url)
        if vid_id:
            st.success(f"Video identified! ID: {vid_id}")
            st.image(f"https://img.youtube.com/vi/{vid_id}/hqdefault.jpg", use_container_width=True)
        else:
            st.error("Could not parse YouTube video ID.")

with tab2:
    uploaded_pdf = st.file_uploader("Drop your textbook chapter or research paper here:", type=["pdf"])

st.markdown("---")

if st.button("🚀 Generate TL;DR Summary", type="primary"):
    if not api_key:
        st.error("Missing Gemini API Key! Please check your sidebar configuration.")
    else:
        try:
            if youtube_url and not uploaded_pdf:
                vid_id = extract_youtube_id(youtube_url)
                if not vid_id:
                    st.error("Please enter a valid YouTube address first.")
                    st.stop()
                
                with st.spinner("Attempting quick-extract text captions..."):
                    extracted_text = get_youtube_transcript(vid_id)
                
                if extracted_text:
                    st.info("Text transcript grabbed successfully! Generating study guide...")
                    with st.spinner("Writing summary..."):
                        final_notes = generate_summary_from_text(extracted_text, api_key)
                else:
                    # Captions blocked by scrapers! Activating fallback mode
                    st.warning("YouTube transcript extraction was blocked. Activating Advanced Audio Analysis mode...")
                    with st.spinner("Downloading audio track from video (this may take a moment)..."):
                        audio_file_path = download_youtube_audio(youtube_url)
                    
                    with st.spinner("Gemini is listening to and analyzing the audio track..."):
                        final_notes = generate_summary_from_audio(audio_file_path, api_key)
                        
                    # Local cleanup
                    if os.path.exists(audio_file_path):
                        os.remove(audio_file_path)
                        
            elif uploaded_pdf:
                with st.spinner("Processing documents and extracting raw text..."):
                    extracted_text = extract_pdf_text(uploaded_pdf)
                with st.spinner("Writing summary..."):
                    final_notes = generate_summary_from_text(extracted_text, api_key)
            else:
                st.warning("Please provide input data!")
                st.stop()

            # Render final output notes
            st.success("✨ TL;DR Study Guide Generation Complete!")
            st.markdown(final_notes)
            st.markdown("---")
            st.download_button(
                label="📥 Export Notes as Markdown (.md)",
                data=final_notes,
                file_name="gemini_tldr_notes.md",
                mime="text/markdown"
            )
            
        except Exception as e:
            st.error(f"Something went wrong: {str(e)}")