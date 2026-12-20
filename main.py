import subprocess
import yt_dlp

def main():
    url = input("URL: ")
    download_path = input("Download Path: ").strip().strip('\'"')
    format_selector = get_format_selector(url)

    video_codec = input("Video Codec (Enter to skip): ").strip().lower()
    audio_codec = input("Audio Codec (Enter to skip): ").strip().lower()

    download_video(
        url,
        download_path,
        format_selector,
        video_codec,
        audio_codec,
    )



# 列出所有有效Format的資訊，並讓使用者選擇要下載的Format ID
def get_format_selector(url):
    ydl_opts = {
        "quiet": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)

    formats = info["formats"]

    print("\nAvailable formats:")
    print("-" *80)

    for fmt in formats:
        print(
            f"ID: {fmt.get('format_id'):<8}"
            f"EXT: {fmt.get('ext', 'N/A'):<6}"
            f"RES: {fmt.get('resolution', 'N/A'):<12}"
            f"FPS: {round(fmt.get('fps'), 3) if fmt.get('fps') is not None else 'N/A':<7}"
            f"VCODEC: {fmt.get('vcodec', 'N/A'):<15}"
            f"ACODEC: {fmt.get('acodec', 'N/A'):<8}"
        )

    print("-" *80)

    return input("Format ID: ").strip()



# 將使用者輸入的 Video Codec 映射成 FFmpeg Encoder
def get_video_encoder(video_codec):
    video_codecs = {
        "h264": "libx264",
        "h265": "libx265",
        "vp9": "libvpx-vp9",
        "av1": "libaom-av1",
    }
    return video_codecs.get(video_codec)



# 將使用者輸入的 Audio Codec 映射成 FFmpeg Encoder
def get_audio_encoder(audio_codec):
    audio_codecs = {
        "aac": "aac",
        "mp3": "libmp3lame",
        "opus": "libopus",
        "flac": "flac",
    }
    return audio_codecs.get(audio_codec)




# 使用 FFmpeg 獨立轉換 Video / Audio Codec
def convert_media(
        input_file,
        output_file,
        video_codec,
        audio_codec,
):
    command = ["ffmpeg", "-i", str(input_file)]

    # Video Codec
    video_encoder = get_video_encoder(video_codec)
    if video_encoder:
        command.extend(["-c:v", video_encoder])
    else:
        command.extend(["-c:v", "copy"])

    # Audio Codec
    audio_encoder = get_audio_encoder(audio_codec)
    if audio_encoder:
        command.extend(["-c:a", audio_encoder])
    else:
        command.extend(["-c:a", "copy"])

    command.extend(["-y", str(output_file)])

    print("\nFFmpeg command:")
    print(" ".join(command))

    subprocess.run(command, check=True)



# 下載影片
def download_video(
        url,
        download_path,
        format_id,
        video_format,
        audio_format,
):

    # 如果沒有任何 Codec 需要轉換，就直接使用原本的 yt-dlp 流程
    need_conversion = bool(video_format or audio_format)
    
    ydl_opts = {
        "format": format_id,
        "paths": {
            "home": download_path,
        },
        "outtmpl": {
            "default": "%(title)s.%(ext)s"
        },
    }

    # 若 Codec 需要轉換，使用 MKV 作為中間格式，方便後續轉換
    if need_conversion:
        ydl_opts["merge_output_format"] = "mkv"

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        # yt-dlp 最終產生的檔案名稱
        input_file = ydl.prepare_filename(info)

        # 使用 MKV 作為 FFmpeg 的中間檔案
        if need_conversion:
            input_file = input_file.with_suffix(".mkv")
            output_file = input_file.with_name(f"{input_file.stem}_converted.mkv")

            convert_media(
                input_file,
                output_file,
                video_format,
                audio_format,
            )

            print(
                f"\nConversion completed:\n{output_file}"
            )

        ydl.download([url])



if __name__ == "__main__":
    main()