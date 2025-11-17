import customtkinter as ctk
from tkinter import messagebox, filedialog
import yt_dlp
import threading
import re

# Define format options
VIDEO_FORMATS = {
    "240p (Low Quality)": 'bestvideo[height<=240]+bestaudio/best[height<=240]',
    "360p (Standard Quality)": 'bestvideo[height<=360]+bestaudio/best[height<=360]',
    "480p (Medium Quality)": 'bestvideo[height<=480]+bestaudio/best[height<=480]',
    "720p (HD Quality)": 'bestvideo[height<=720]+bestaudio/best[height<=720]',
    "1080p (Full HD)": 'bestvideo[height<=1080]+bestaudio/best[height<=1080]',
    "4K (Ultra HD)": 'bestvideo[height<=2160]+bestaudio/best[height<=2160]',
}

AUDIO_FORMATS = {
    "MP3": 'bestaudio/best',
    "WAV": 'bestaudio/best',
    "M4A": 'bestaudio/best',
}

download_path = ""  # Global variable to store selected download folder

def progress_hook(d):
    if d['status'] == 'downloading':
        percent_str = d.get('_percent_str', '0.0%').strip()
        clean_percent = re.sub(r'\x1b\[[0-9;]*m', '', percent_str).replace('%', '').strip()
        try:
            percent_float = float(clean_percent)
            progress_bar.set(percent_float / 100)
            progress_label.configure(text=f"Downloading: {percent_float:.1f}%")
        except ValueError:
            progress_label.configure(text=f"Downloading: {percent_str}")
    elif d['status'] == 'finished':
        progress_label.configure(text="Download completed, processing...")

def choose_download_path():
    global download_path
    path = filedialog.askdirectory(title="Select Download Folder")
    if path:
        download_path = path
        path_label.configure(text=f"Save to: {download_path}")

def download_video_or_audio():
    global download_path
    url = url_entry.get().strip()
    content_type = type_var.get()
    selected_format = format_dropdown.get()

    if not url:
        messagebox.showerror("Error", "Please enter a video URL.")
        return

    if not download_path:
        messagebox.showerror("Error", "Please select a download folder.")
        return

    is_audio = content_type == "Audio"

    if is_audio:
        ext = selected_format.lower()  # mp3, wav, m4a
        ydl_opts = {
            'format': AUDIO_FORMATS[selected_format],
            'outtmpl': f'{download_path}/%(title)s.%(ext)s',  # Updated
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': ext,
                'preferredquality': '192',
            }],
            'progress_hooks': [progress_hook],
        }
    else:
        ydl_opts = {
            'format': VIDEO_FORMATS[selected_format],
            'outtmpl': f'{download_path}/%(title)s.%(ext)s',  # Updated
            'merge_output_format': 'mp4',
            'progress_hooks': [progress_hook],
        }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        progress_label.configure(text="Download completed successfully!")
        messagebox.showinfo("Success", "Download completed successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred:\n{str(e)}")

def start_download_thread():
    progress_bar.set(0)
    progress_label.configure(text="Starting download...")
    threading.Thread(target=download_video_or_audio, daemon=True).start()

def update_format_options(*args):
    if type_var.get() == "Video":
        format_dropdown.configure(values=list(VIDEO_FORMATS.keys()))
        format_dropdown.set("360p (Standard Quality)")
    else:
        format_dropdown.configure(values=list(AUDIO_FORMATS.keys()))
        format_dropdown.set("MP3")

# Configure appearance
ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("green")

# Create main window
app = ctk.CTk()
app.geometry("700x550")
app.title("🎉 Video & Audio Downloader 🚀")

# Title Label
title_label = ctk.CTkLabel(
    app,
    text="🎉Video & Audio Downloader 🚀",
    font=ctk.CTkFont(size=28, weight="bold"),
    text_color="#ff6347"
)
title_label.pack(pady=20)

# URL Entry
url_entry = ctk.CTkEntry(
    app,
    placeholder_text="Paste the video URL here...",
    width=600,
    height=40,
    corner_radius=15,
    border_width=2,
    fg_color="#ffffff"
)
url_entry.pack(pady=15)

# Type Dropdown (Video or Audio)
type_var = ctk.StringVar(value="Video")
type_dropdown = ctk.CTkOptionMenu(
    app,
    values=["Video", "Audio"],
    variable=type_var,
    command=update_format_options,
    dropdown_fg_color="#ffa07a",
    button_color="#20b2aa",
    button_hover_color="#3cb371"
)
type_dropdown.pack(pady=10)

# Format Dropdown (Quality or Audio Format)
format_dropdown = ctk.CTkOptionMenu(
    app,
    values=list(VIDEO_FORMATS.keys())
)
format_dropdown.set("360p (Standard Quality)")
format_dropdown.pack(pady=10)

# Path Selection
path_btn = ctk.CTkButton(
    app,
    text="Choose Download Folder",
    command=choose_download_path,
    width=250,
    height=40,
    fg_color="#ff69b4",
    hover_color="#ff1493"
)
path_btn.pack(pady=10)

path_label = ctk.CTkLabel(
    app,
    text="No folder selected yet.",
    font=ctk.CTkFont(size=12)
)
path_label.pack(pady=5)

# Download Button
download_btn = ctk.CTkButton(
    app,
    text="🚀 Download Now!",
    command=start_download_thread,
    width=250,
    height=50,
    corner_radius=20,
    fg_color="#20b2aa",
    hover_color="#3cb371"
)
download_btn.pack(pady=20)

# Progress Bar and Label
progress_bar = ctk.CTkProgressBar(app, width=600, height=20)
progress_bar.set(0)
progress_bar.pack(pady=10)

progress_label = ctk.CTkLabel(
    app,
    text="Progress will appear here...",
    text_color="#ff4500"
)
progress_label.pack(pady=10)

# Start the GUI loop
app.mainloop()
