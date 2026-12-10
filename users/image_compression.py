import io
import os
import shutil
import subprocess
import tempfile

from PIL import Image, ImageOps, UnidentifiedImageError
from django.core.files.uploadedfile import SimpleUploadedFile


MAX_IMAGE_SIZE = 120 * 1024

# FFmpeg configuration
FFMPEG_PATH = shutil.which("ffmpeg")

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


def compress_video(uploaded_file):

    if not uploaded_file:
        return uploaded_file

    content_type = getattr(uploaded_file, "content_type", "") or ""

    if not content_type.startswith("video/"):
        return uploaded_file

    if not FFMPEG_PATH:
        raise RuntimeError(
            "FFmpeg is not installed or not configured in PATH."
        )

    input_path = None
    output_path = None

    try:

        uploaded_file.seek(0)

        # Create temporary input file

        extension = os.path.splitext(uploaded_file.name)[1] or ".mp4"

        with tempfile.NamedTemporaryFile(
            suffix=extension,
            delete=False
        ) as input_temp:

            input_path = input_temp.name

            for chunk in uploaded_file.chunks():
                input_temp.write(chunk)

        # Create temporary output file

        with tempfile.NamedTemporaryFile(
            suffix=".mp4",
            delete=False
        ) as output_temp:

            output_path = output_temp.name

        # FFmpeg compression

        command = [
            FFMPEG_PATH,
            "-y",
            "-i", input_path,

            "-c:v", "libx264",
            "-crf", "28",
            "-preset", "fast",

            "-vf", "scale='min(1280,iw)':-2",

            "-c:a", "aac",
            "-b:a", "96k",

            "-movflags", "+faststart",

            "-pix_fmt", "yuv420p",

            output_path
        ]

        result = subprocess.run(
            command,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

        # Read compressed video

        with open(output_path, "rb") as compressed_file:
            data = compressed_file.read()

        if not data:
            raise ValueError("Compressed video is empty.")

        filename = (
            os.path.splitext(uploaded_file.name)[0] + ".mp4"
        )

        return SimpleUploadedFile(
            name=filename,
            content=data,
            content_type="video/mp4",
        )

    except subprocess.CalledProcessError as exc:

        error_message = exc.stderr.decode(
            "utf-8",
            errors="replace"
        )[-2000:]

        raise ValueError(
            f"Could not compress video '{uploaded_file.name}': "
            f"{error_message}"
        ) from exc

    except (OSError, ValueError) as exc:

        raise ValueError(
            f"Could not compress video '{uploaded_file.name}': {exc}"
        ) from exc

    finally:

        if input_path and os.path.exists(input_path):
            os.remove(input_path)

        if output_path and os.path.exists(output_path):
            os.remove(output_path)

        try:
            uploaded_file.seek(0)
        except (AttributeError, OSError):
            pass
