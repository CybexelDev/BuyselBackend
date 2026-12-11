
import requests
import cloudinary.uploader

from django.core.files.uploadedfile import SimpleUploadedFile
from developer.models import PropertyVideo
from users.image_compression import compress_video


VIDEO_ID = 27
MAX_VIDEO_SIZE = 25 * 1024 * 1024

video_obj = PropertyVideo.objects.get(id=VIDEO_ID)

public_id = video_obj.video.public_id
video_url = video_obj.video.url

print("Downloading video...")

response = requests.get(video_url, timeout=180)
response.raise_for_status()

original_size = len(response.content)

print(f"Original size: {original_size / (1024 * 1024):.2f} MB")

original_file = SimpleUploadedFile(
    "property_video.mp4",
    response.content,
    content_type="video/mp4"
)

print("Compressing video...")

compressed_file = compress_video(original_file)

compressed_file.seek(0)
compressed_content = compressed_file.read()

compressed_size = len(compressed_content)

print(f"Compressed size: {compressed_size / (1024 * 1024):.2f} MB")

if compressed_size > MAX_VIDEO_SIZE:
    raise ValueError(
        "Compressed video is still above 25 MB. "
        "Original Cloudinary video has not been replaced."
    )

compressed_file.seek(0)

print("Uploading compressed video to Cloudinary...")

result = cloudinary.uploader.upload(
    compressed_file,
    resource_type="video",
    public_id=public_id,
    overwrite=True,
    invalidate=True
)

print("\nVideo replaced successfully!")
print(f"New size: {result['bytes'] / (1024 * 1024):.2f} MB")
print(f"Public ID: {result['public_id']}")
print(f"URL: {result['secure_url']}")
