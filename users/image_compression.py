import io
import os
import shutil
import subprocess
import tempfile
import json
from PIL import Image, ImageOps, UnidentifiedImageError
from django.core.files.uploadedfile import SimpleUploadedFile
from static_ffmpeg import run

MAX_IMAGE_SIZE = 120 * 1024
MAX_VIDEO_SIZE = 25 * 1024 * 1024  
# FFmpeg configuration
FFMPEG_PATH = shutil.which("ffmpeg")
FFPROBE_PATH = shutil.which("ffprobe")

def compress_image(uploaded_file):
    if not uploaded_file:
        return uploaded_file

    content_type = getattr(uploaded_file, "content_type", "") or ""

    if not content_type.startswith("image/"):
        return uploaded_file

    try:
        uploaded_file.seek(0)

        with Image.open(uploaded_file) as original:
            image = ImageOps.exif_transpose(original)
            image.load()

            if image.mode in ("RGBA", "LA") or (
                image.mode == "P" and "transparency" in image.info
            ):
                rgba = image.convert("RGBA")
                background = Image.new("RGB", rgba.size, (255, 255, 255))
                background.paste(rgba, mask=rgba.getchannel("A"))
                image = background
            else:
                image = image.convert("RGB")

            max_dimension = 2400
            quality = 85

            while True:
                current = image.copy()

                if max(current.size) > max_dimension:
                    current.thumbnail(
                        (max_dimension, max_dimension),
                        Image.Resampling.LANCZOS,
                    )

                output = io.BytesIO()
                current.save(
                    output,
                    format="JPEG",
                    quality=quality,
                    optimize=True,
                    progressive=True,
                )

                data = output.getvalue()

                if len(data) <= MAX_IMAGE_SIZE:
                    break

                if quality > 30:
                    quality = max(quality - 10, 30)
                else:
                    max_dimension = int(max_dimension * 0.75)
                    quality = 70

                if max_dimension < 100:
                    raise ValueError(
                        "Unable to compress image to 150 KB."
                    )

            filename = os.path.splitext(uploaded_file.name)[0] + ".jpg"

            return SimpleUploadedFile(
                name=filename,
                content=data,
                content_type="image/jpeg",
            )

    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ValueError(
            f"Could not compress '{uploaded_file.name}': {exc}"
        ) from exc

    finally:
        try:
            uploaded_file.seek(0)
        except (AttributeError, OSError):
            pass


def get_executable_path(env_name, executable_name):

    # 1. Check environment variable
    configured_path = os.environ.get(env_name)

    if configured_path and os.path.isfile(configured_path):
        return configured_path

    # 2. Search system PATH
    detected_path = shutil.which(executable_name)

    if detected_path:
        return detected_path

    # 3. Check common Windows installation location
    if os.name == "nt":

        possible_paths = [
            os.path.join(
                os.environ.get("LOCALAPPDATA", ""),
                "Microsoft",
                "WinGet",
                "Packages",
                "Gyan.FFmpeg.Shared_Microsoft.Winget.Source_8wekyb3d8bbwe",
                "ffmpeg-9.1-full_build-shared",
                "bin",
                executable_name + ".exe"
            )
        ]

        for path in possible_paths:

            if os.path.isfile(path):
                return path

    return None


FFMPEG_PATH = get_executable_path(
    "FFMPEG_PATH",
    "ffmpeg"
)

FFPROBE_PATH = get_executable_path(
    "FFPROBE_PATH",
    "ffprobe"
)


def validate_ffmpeg():

    if not FFMPEG_PATH or not os.path.isfile(FFMPEG_PATH):
        raise RuntimeError(
            "FFmpeg not found. Install FFmpeg or configure FFMPEG_PATH."
        )

    if not FFPROBE_PATH or not os.path.isfile(FFPROBE_PATH):
        raise RuntimeError(
            "FFprobe not found. Install FFmpeg or configure FFPROBE_PATH."
        )

    try:

        subprocess.run(
            [FFMPEG_PATH, "-version"],
            capture_output=True,
            check=True,
            timeout=15
        )

        subprocess.run(
            [FFPROBE_PATH, "-version"],
            capture_output=True,
            check=True,
            timeout=15
        )

    except (OSError, subprocess.SubprocessError) as exc:

        raise RuntimeError(
            f"FFmpeg executable validation failed: {exc}"
        ) from exc



def compress_video(uploaded_file):

    if not uploaded_file:
        return uploaded_file

    content_type = getattr(uploaded_file, "content_type", "") or ""

    if not content_type.startswith("video/"):
        return uploaded_file

    validate_ffmpeg()

    input_path = None
    output_path = None

    try:

        original_position = uploaded_file.tell()
        uploaded_file.seek(0)

        extension = os.path.splitext(
            getattr(uploaded_file, "name", "")
        )[1] or ".mp4"

        # Save original video temporarily
        with tempfile.NamedTemporaryFile(
            suffix=extension,
            delete=False
        ) as temp:

            input_path = temp.name

            for chunk in uploaded_file.chunks():
                temp.write(chunk)

        # Create output file
        with tempfile.NamedTemporaryFile(
            suffix=".mp4",
            delete=False
        ) as temp:

            output_path = temp.name

        # Get video duration and audio information
        probe = subprocess.run(
            [
                FFPROBE_PATH,
                "-v", "error",
                "-show_entries",
                "format=duration:stream=codec_type,duration",
                "-of", "json",
                input_path
            ],
            capture_output=True,
            text=True,
            check=True,
            timeout=120
        )

        probe_data = json.loads(probe.stdout)

        format_duration = probe_data.get(
            "format", {}
        ).get("duration")

        stream_durations = [
            float(stream["duration"])
            for stream in probe_data.get("streams", [])
            if stream.get("codec_type") == "video"
            and stream.get("duration")
        ]

        duration = (
            float(format_duration)
            if format_duration
            else max(stream_durations, default=0)
        )

        if duration <= 0:
            raise ValueError("Invalid video duration.")

        has_audio = any(
            stream.get("codec_type") == "audio"
            for stream in probe_data.get("streams", [])
        )

        # Reserve 2 MB for MP4/container overhead
        target_bytes = MAX_VIDEO_SIZE - (2 * 1024 * 1024)

        audio_bitrate = 64_000 if has_audio else 0

        video_bitrate = int(
            (target_bytes * 8 / duration * 0.90)
            - audio_bitrate
        )

        if video_bitrate < 40_000:
            raise ValueError(
                "Video is too long to compress below 25 MB "
                "with acceptable quality."
            )

        compressed_data = None

        # Try progressively smaller resolutions and bitrates
        resolutions = [1280, 960, 854, 640, 480, 360]

        bitrate_factors = [
            1.0,
            0.85,
            0.70,
            0.55,
            0.40,
            0.30,
            0.20,
            0.12,
            0.08
        ]

        for resolution in resolutions:

            for factor in bitrate_factors:

                current_bitrate = int(
                    video_bitrate * factor
                )

                if current_bitrate < 40_000:
                    continue

                command = [
                    FFMPEG_PATH,
                    "-y",
                    "-i", input_path,

                    "-map", "0:v:0",
                    "-map", "0:a:0?",

                    "-vf",
                    f"scale=w='min({resolution},iw)':h=-2",

                    "-c:v", "libx264",
                    "-b:v", str(current_bitrate),
                    "-maxrate", str(current_bitrate),
                    "-bufsize", str(current_bitrate * 2),

                    "-preset", "medium",
                    "-pix_fmt", "yuv420p",

                    "-movflags", "+faststart",
                    "-f", "mp4"
                ]

                if has_audio:
                    command.extend([
                        "-c:a", "aac",
                        "-b:a", str(audio_bitrate),
                        "-ac", "2"
                    ])

                command.append(output_path)

                # Compress video
                subprocess.run(
                    command,
                    capture_output=True,
                    check=True,
                    timeout=600
                )

                if not os.path.exists(output_path):
                    continue

                output_size = os.path.getsize(output_path)

                if 0 < output_size <= MAX_VIDEO_SIZE:

                    with open(output_path, "rb") as file:
                        compressed_data = file.read()

                    break

            if compressed_data:
                break

        # Final size validation
        if not compressed_data:
            raise ValueError(
                "Unable to compress video below 25 MB. "
                "Please upload a shorter video."
            )

        if len(compressed_data) > MAX_VIDEO_SIZE:
            raise ValueError(
                "Compressed video exceeds the 25 MB limit."
            )

        filename = (
            os.path.splitext(uploaded_file.name)[0] + ".mp4"
        )

        return SimpleUploadedFile(
            name=filename,
            content=compressed_data,
            content_type="video/mp4"
        )

    except subprocess.CalledProcessError as exc:

        error = exc.stderr

        if isinstance(error, bytes):
            error = error.decode(
                "utf-8",
                errors="replace"
            )

        raise ValueError(
            f"Video compression failed: "
            f"{error[-2000:] if error else str(exc)}"
        ) from exc

    except (ValueError, OSError, subprocess.SubprocessError,
            json.JSONDecodeError) as exc:

        raise ValueError(
            f"Video processing failed: {str(exc)}"
        ) from exc

    finally:

        if input_path and os.path.exists(input_path):
            os.remove(input_path)

        if output_path and os.path.exists(output_path):
            os.remove(output_path)

        try:
            uploaded_file.seek(original_position)
        except (AttributeError, OSError, UnboundLocalError):
            pass




# def compress_video(uploaded_file):

#     if not uploaded_file:
#         return uploaded_file

#     content_type = getattr(uploaded_file, "content_type", "") or ""

#     if not content_type.startswith("video/"):
#         return uploaded_file

#     if not FFMPEG_PATH:
#         raise RuntimeError("FFmpeg is not installed or not configured in PATH.")

#     input_path = None
#     output_path = None

#     try:
#         uploaded_file.seek(0)

#         extension = os.path.splitext(uploaded_file.name)[1] or ".mp4"

#         with tempfile.NamedTemporaryFile(suffix=extension, delete=False) as temp:
#             input_path = temp.name

#             for chunk in uploaded_file.chunks():
#                 temp.write(chunk)

#         with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as temp:
#             output_path = temp.name

#         # Get video duration
#         probe = subprocess.run(
#             [FFMPEG_PATH, "-i", input_path],
#             stdout=subprocess.PIPE,
#             stderr=subprocess.PIPE
#         )

#         import re

#         output = probe.stderr.decode("utf-8", errors="replace")

#         match = re.search(
#             r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)",
#             output
#         )

#         if not match:
#             raise ValueError("Unable to determine video duration.")

#         h, m, s = match.groups()
#         duration = int(h) * 3600 + int(m) * 60 + float(s)

#         if duration <= 0:
#             raise ValueError("Invalid video duration.")

#         # Keep a safety margin below 25 MB
#         target_bytes = 23 * 1024 * 1024
#         audio_bitrate = 96_000

#         video_bitrate = int(
#             (target_bytes * 8 / duration) - audio_bitrate
#         )

#         if video_bitrate <= 0:
#             raise ValueError("Video is too long to compress to 25 MB.")

#         compressed_data = None

#         for attempt in range(8):

#             current_bitrate = int(
#                 video_bitrate * (0.75 ** attempt)
#             )

#             if current_bitrate < 50_000:
#                 break

#             command = [
#                 FFMPEG_PATH,
#                 "-y",
#                 "-i", input_path,
#                 "-map", "0:v:0",
#                 "-map", "0:a:0?",
#                 "-vf", "scale='min(1280,iw)':-2",
#                 "-c:v", "libx264",
#                 "-b:v", str(current_bitrate),
#                 "-preset", "ultrafast",
#                 "-maxrate", str(current_bitrate),
#                 "-bufsize", str(current_bitrate * 2),
#                 "-c:a", "aac",
#                 "-b:a", str(audio_bitrate),
#                 "-pix_fmt", "yuv420p",
#                 "-movflags", "+faststart",
#                 "-f", "mp4",
#                 output_path
#             ]

#             subprocess.run(
#                 command,
#                 check=True,
#                 stdout=subprocess.PIPE,
#                 stderr=subprocess.PIPE
#             )

#             with open(output_path, "rb") as file:
#                 compressed_data = file.read()

#             if compressed_data and len(compressed_data) <= MAX_VIDEO_SIZE:
#                 break

#         else:
#             raise ValueError(
#                 "Unable to compress video below 25 MB. "
#                 "Please upload a shorter video."
#             )

#         if not compressed_data or len(compressed_data) > MAX_VIDEO_SIZE:
#             raise ValueError("Compressed video exceeds 25 MB.")

#         filename = os.path.splitext(uploaded_file.name)[0] + ".mp4"

#         return SimpleUploadedFile(
#             name=filename,
#             content=compressed_data,
#             content_type="video/mp4"
#         )

#     except subprocess.CalledProcessError as exc:

#         error = exc.stderr.decode(
#             "utf-8", errors="replace"
#         )[-2000:]

#         raise ValueError(
#             f"Video compression failed: {error}"
#         ) from exc

#     finally:

#         if input_path and os.path.exists(input_path):
#             os.remove(input_path)

#         if output_path and os.path.exists(output_path):
#             os.remove(output_path)

#         try:
#             uploaded_file.seek(0)
#         except (AttributeError, OSError):
#             pass


# def compress_video(uploaded_file):

#     if not uploaded_file:
#         return uploaded_file

#     content_type = getattr(uploaded_file, "content_type", "") or ""

#     if not content_type.startswith("video/"):
#         return uploaded_file

#     if not FFMPEG_PATH:
#         raise RuntimeError(
#             "FFmpeg is not installed or not configured in PATH."
#         )

#     input_path = None
#     output_path = None

#     try:

#         uploaded_file.seek(0)

#         # Create temporary input file

#         extension = os.path.splitext(uploaded_file.name)[1] or ".mp4"

#         with tempfile.NamedTemporaryFile(
#             suffix=extension,
#             delete=False
#         ) as input_temp:

#             input_path = input_temp.name

#             for chunk in uploaded_file.chunks():
#                 input_temp.write(chunk)

#         # Create temporary output file

#         with tempfile.NamedTemporaryFile(
#             suffix=".mp4",
#             delete=False
#         ) as output_temp:

#             output_path = output_temp.name

#         # FFmpeg compression

#         command = [
#             FFMPEG_PATH,
#             "-y",
#             "-i", input_path,

#             "-c:v", "libx264",
#             "-crf", "28",
#             "-preset", "fast",

#             "-vf", "scale='min(1280,iw)':-2",

#             "-c:a", "aac",
#             "-b:a", "96k",

#             "-movflags", "+faststart",

#             "-pix_fmt", "yuv420p",

#             output_path
#         ]

#         result = subprocess.run(
#             command,
#             check=True,
#             stdout=subprocess.PIPE,
#             stderr=subprocess.PIPE,
#         )

#         # Read compressed video

#         with open(output_path, "rb") as compressed_file:
#             data = compressed_file.read()

#         if not data:
#             raise ValueError("Compressed video is empty.")
#         if len(data) > MAX_VIDEO_SIZE:
#             raise ValueError(
#                 "Video compression failed to reach the maximum "
#                 "allowed size of 25Mb. Please upload a shorter video."
#             )

#         filename = (
#             os.path.splitext(uploaded_file.name)[0] + ".mp4"
#         )

#         return SimpleUploadedFile(
#             name=filename,
#             content=data,
#             content_type="video/mp4",
#         )

#     except subprocess.CalledProcessError as exc:

#         error_message = exc.stderr.decode(
#             "utf-8",
#             errors="replace"
#         )[-2000:]

#         raise ValueError(
#             f"Could not compress video '{uploaded_file.name}': "
#             f"{error_message}"
#         ) from exc

#     except (OSError, ValueError) as exc:

#         raise ValueError(
#             f"Could not compress video '{uploaded_file.name}': {exc}"
#         ) from exc

#     finally:

#         if input_path and os.path.exists(input_path):
#             os.remove(input_path)

#         if output_path and os.path.exists(output_path):
#             os.remove(output_path)

#         try:
#             uploaded_file.seek(0)
#         except (AttributeError, OSError):
#             pass
