import flet as ft
import yt_dlp
import threading
import os

import platform
import shutil
import stat

# Global cancel flag
cancel_event = threading.Event()

def ensure_ffmpeg_bundle():
    """
    Locate bundled FFmpeg binary for Android/Linux or system FFmpeg.
    Returns path to ffmpeg binary or None.
    """
    # 1. Check system PATH first (e.g. Windows dev env)
    system_ffmpeg = shutil.which("ffmpeg")
    if system_ffmpeg:
        return system_ffmpeg

    # 2. Check bundled binary (bin/ffmpeg)
    # On Android, we might need to copy this to an executable partition if it's in assets,
    # but for a simple Flet build, we try to ship it in a folder.
    # Note: Flet on Android might have permissions issues executing from some folders.
    # We assume 'bin/ffmpeg' is deployed relative to main.py.
    
    current_dir = os.path.dirname(os.path.abspath(__file__))
    bundled_ffmpeg = os.path.join(current_dir, "bin", "ffmpeg")
    
    if os.path.exists(bundled_ffmpeg):
        # Ensure executable permission
        try:
            st = os.stat(bundled_ffmpeg)
            os.chmod(bundled_ffmpeg, st.st_mode | stat.S_IEXEC)
        except Exception as e:
            print(f"Warning: Could not chmod ffmpeg: {e}")
            
        return bundled_ffmpeg
        
    return None

def main(page: ft.Page):
    page.title = "유튜브 다운로더"
    page.theme_mode = "dark"
    page.vertical_alignment = "center"
    page.window_width = 400
    page.window_height = 700
    
    # UI Elements
    url_input = ft.TextField(
        label="유튜브 URL",
        hint_text="https://youtu.be/...",
        width=350,
        text_align="left",
        border_color="#42A5F5"  # Blue 400
    )
    
    format_dropdown = ft.Dropdown(
        width=350,
        label="형식",
        options=[
            ft.dropdown.Option("audio_only", "오디오만 (MP3)"),
            ft.dropdown.Option("best", "최고화질 비디오 + 오디오"),
        ],
        value="audio_only"
    )
    
    progress_bar = ft.ProgressBar(width=350, value=0, visible=False)
    status_text = ft.Text("대기 중", size=14, color="#BDBDBD") # Grey 400
    
    def log_status(message):
        status_text.value = message
        page.update()

    def update_progress(d):
        if cancel_event.is_set():
            raise Exception("사용자가 다운로드를 취소했습니다.")

        if d['status'] == 'downloading':
            try:
                p = d.get('_percent_str', '0%').replace('%','')
                progress_bar.value = float(p) / 100
                progress_bar.visible = True
                status_text.value = f"다운로드 중: {d.get('_percent_str')} 남은 시간: {d.get('_eta_str')}초"
            except:
                pass
        elif d['status'] == 'finished':
            progress_bar.value = 1
            status_text.value = "다운로드 완료! 변환 중..."
        page.update()

    def download_thread(url, fmt):
        cancel_event.clear()
        
        # Determine FFmpeg path for Android/Bundle
        ffmpeg_path = ensure_ffmpeg_bundle()
        
        ydl_opts = {
            'progress_hooks': [update_progress],
            'outtmpl': '%(title)s.%(ext)s',
            'format': 'bestvideo+bestaudio/best',
        }
        
        if ffmpeg_path:
            ydl_opts['ffmpeg_location'] = ffmpeg_path
        
        is_audio_conversion = False
        if fmt == "audio_only":
            if ffmpeg_path:
                # Standard MP3 conversion
                ydl_opts['format'] = 'bestaudio/best'
                ydl_opts['postprocessors'] = [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }]
                is_audio_conversion = True
            else:
                # Fallback to M4A
                ydl_opts['format'] = 'bestaudio[ext=m4a]/bestaudio/best'
                log_status("FFmpeg 없음: MP3 변환 대신 고음질 원본(M4A)으로 다운로드합니다.")

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            msg = "성공! 저장되었습니다."
            if is_audio_conversion:
                msg += " (MP3)"
            elif fmt == "audio_only" and not ffmpeg_path:
                msg += " (M4A - MP3 변환 불가)"
            log_status(msg)
            
        except Exception as e:
            if "사용자가 다운로드를 취소했습니다" in str(e):
                log_status("다운로드가 취소되었습니다.")
            else:
                log_status(f"오류: {str(e)}")
        finally:
            btn_download.visible = True
            btn_cancel.visible = False
            url_input.read_only = False
            format_dropdown.disabled = False
            progress_bar.visible = False
            page.update()

    def on_download_click(e):
        if not url_input.value:
            url_input.error_text = "URL을 입력해주세요"
            page.update()
            return
        
        url_input.error_text = None
        
        # UI State for downloading
        btn_download.visible = False
        btn_cancel.visible = True
        url_input.read_only = True
        format_dropdown.disabled = True
        
        progress_bar.visible = True
        progress_bar.value = None # Indeterminate mode until first update
        log_status("준비 중...")
        page.update()

        t = threading.Thread(
            target=download_thread,
            args=(url_input.value, format_dropdown.value),
            daemon=True
        )
        t.start()

    def on_cancel_click(e):
        cancel_event.set()
        log_status("취소 중...")
        btn_cancel.disabled = True # Prevent double clicking
        page.update()

    btn_download = ft.ElevatedButton(
        text="다운로드 시작",
        icon="download",
        width=350,
        height=50,
        on_click=on_download_click,
        style=ft.ButtonStyle(
            color="#FFFFFF", # White
            bgcolor="#1E88E5", # Blue 600
        )
    )

    btn_cancel = ft.ElevatedButton(
        text="다운로드 취소",
        icon="cancel",
        width=350,
        height=50,
        visible=False,
        on_click=on_cancel_click,
        style=ft.ButtonStyle(
            color="#FFFFFF",
            bgcolor="#EF5350", # Red 400
        )
    )

    # Layout
    page.add(
        ft.Column(
            [
                ft.Icon(name="video_library", size=64, color="#42A5F5"), # Blue 400
                ft.Text("YT Downloader", size=30, weight="bold"),
                ft.Divider(height=20, color="transparent"),
                url_input,
                format_dropdown,
                ft.Divider(height=20, color="transparent"),
                ft.Stack([
                    btn_download,
                    btn_cancel
                ]),
                ft.Divider(height=10, color="transparent"),
                progress_bar,
                status_text,
            ],
            alignment="center",
            horizontal_alignment="center",
        )
    )

ft.app(target=main)
