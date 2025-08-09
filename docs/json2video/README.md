# JSON2Video System

The JSON2Video system is a comprehensive solution for automatically generating videos from JSON configurations. It combines random video clips from your library with AI-generated speech and captions to create engaging content.

## Features

- **Random Video Clip Selection**: Automatically selects random clips from organized video libraries
- **AI-Powered Text-to-Speech**: Uses Replicate's Kokoro TTS model for high-quality speech generation
- **Automatic Captioning**: Adds captions to videos with customizable styling
- **Cloud Storage Integration**: Supports Google Drive, Google Cloud Storage, and S3-compatible storage
- **Queue Management**: Handles multiple requests with proper queuing
- **RESTful API**: Easy-to-use HTTP API with authentication

## Quick Start

### 1. Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.json2video.example .env
# Edit .env with your actual values
```

### 2. Setup

```bash
# Run the setup script
python setup_json2video.py
```

### 3. Add Video Content

Add your video files to the library structure:
```
video_library/
├── tech/           # Technology videos
├── lifestyle/      # Lifestyle videos
├── education/      # Educational content
└── entertainment/  # Entertainment videos
```

### 4. Start the Server

```bash
# Set environment variables and start
export API_KEY="your-api-key"
export LOCAL_STORAGE_PATH="/tmp"
export REPLICATE_API_TOKEN="your-replicate-token"
python app.py
```

### 5. Test the API

```bash
python test_json2video.py
```

## API Usage

### Endpoint

```
POST /v1/json2video
```

### Headers

```
Content-Type: application/json
X-API-Key: your-api-key
```

### Request Body

```json
{
  "id": "unique_request_id",
  "niche": "tech",
  "speech_text": "Your text to convert to speech",
  "library_path": "/path/to/video/library",
  "clip_count": 3,
  "clip_duration": 5,
  "captions": true,
  "output": "mp4",
  "webhook_url": "https://your-webhook.com/callback"
}
```

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `id` | string | Yes | Unique identifier for the request |
| `niche` | string | Yes | Video category (folder name in library) |
| `speech_text` | string | Yes | Text to convert to speech |
| `library_path` | string | Yes | Path to your video library |
| `clip_count` | integer | No | Number of clips to use (default: 3) |
| `clip_duration` | number | No | Duration per clip in seconds (default: 5) |
| `captions` | boolean | No | Enable captions (default: true) |
| `output` | string | No | Output format: mp4, avi, mov (default: mp4) |
| `webhook_url` | string | No | URL to receive completion notification |

### Response

#### Success (200 OK)

```json
{
  "success": true,
  "video_path": "/path/to/generated/video.mp4",
  "job_id": "unique-job-id",
  "metadata": {
    "niche": "tech",
    "clip_count": 3,
    "speech_duration": 15.2,
    "captions_enabled": true,
    "output_format": "mp4",
    "resolution": "1080x1920"
  }
}
```

#### Queued (202 Accepted)

```json
{
  "code": 202,
  "job_id": "unique-job-id",
  "message": "Request queued for processing",
  "queue_length": 2
}
```

#### Error (400/500)

```json
{
  "success": false,
  "error": "Error description",
  "job_id": "unique-job-id"
}
```

## Configuration

### Environment Variables

#### Required

- `API_KEY`: Authentication key for API access
- `LOCAL_STORAGE_PATH`: Directory for temporary files and outputs
- `REPLICATE_API_TOKEN`: Your Replicate API token for Kokoro TTS

#### Optional - Google Drive Integration

- `GCP_SA_CREDENTIALS`: Google Cloud service account JSON credentials
- `GDRIVE_USER`: Google Drive user email for delegation

#### Optional - Cloud Storage

- `GCP_BUCKET_NAME`: Google Cloud Storage bucket
- `S3_ENDPOINT_URL`: S3-compatible storage endpoint
- `S3_ACCESS_KEY`: S3 access key
- `S3_SECRET_KEY`: S3 secret key
- `S3_BUCKET_NAME`: S3 bucket name
- `S3_REGION`: S3 region

### Voice Options

The system supports multiple voice options for TTS:

| Voice ID | Description | Language |
|----------|-------------|----------|
| `default` / `af_bella` | High-quality female voice | American English |
| `female` / `af_bella` | Same as default | American English |
| `male` / `am_michael` | Male voice | American English |
| `british_female` / `bf_emma` | Female voice | British English |
| `british_male` / `bm_lewis` | Male voice | British English |

## Video Library Management

### Directory Structure

Organize your videos by niche (category):

```
video_library/
├── tech/
│   ├── ai_demos/
│   │   ├── demo1.mp4
│   │   └── demo2.mp4
│   └── coding/
│       └── tutorial.mp4
├── lifestyle/
│   ├── fitness/
│   └── cooking/
└── education/
    ├── science/
    └── history/
```

### Supported Formats

- `.mp4` (recommended)
- `.avi`
- `.mov`
- `.mkv`
- `.webm`
- `.m4v`

### Library Management API

The system provides utilities for managing your video library:

```python
from services.v1.json2video.library_manager import LibraryManager

manager = LibraryManager('/path/to/library')

# List available niches
niches = manager.list_niches()

# Get niche information
info = manager.get_niche_info('tech')

# Validate library structure
report = manager.validate_library_structure()

# Get random clips
clips = manager.get_random_clips('tech', count=3)
```

## Cloud Integration

### Google Drive Upload

To automatically upload generated videos to Google Drive:

1. Set up a Google Cloud service account
2. Enable Google Drive API
3. Set `GCP_SA_CREDENTIALS` and `GDRIVE_USER` environment variables
4. Use the `/gdrive-upload` endpoint

```bash
curl -X POST \
  -H "X-API-Key: your-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "file_url": "file:///path/to/video.mp4",
    "filename": "my-video.mp4",
    "folder_id": "google-drive-folder-id"
  }' \
  http://localhost:8080/gdrive-upload
```

### Cloud Storage

Generated videos can be automatically uploaded to cloud storage:

- **Google Cloud Storage**: Set `GCP_BUCKET_NAME`
- **AWS S3**: Set S3 environment variables
- **DigitalOcean Spaces**: Set S3-compatible variables

## Troubleshooting

### Common Issues

#### "No video files found in niche"

- Ensure video files are in the correct niche folder
- Check that files have supported extensions
- Verify the library path is correct

#### "Replicate Kokoro API failed"

- Check your `REPLICATE_API_TOKEN` is valid
- Ensure you have sufficient Replicate credits
- Check network connectivity

#### "Font matching error"

- This is a non-blocking warning for caption rendering
- Ensure the `fonts/` directory exists with font files
- The system will use fallback fonts if needed

### Logging

Enable detailed logging:

```python
import logging
logging.basicConfig(level=logging.INFO)
```

Logs include:
- Video selection process
- TTS generation status
- Video processing steps
- Error details

### Performance Tips

1. **Video Library**: Keep videos under 100MB for faster processing
2. **Clip Duration**: Shorter clips (3-10 seconds) work best
3. **Speech Text**: Limit to 500 characters for optimal TTS performance
4. **Storage**: Use SSD storage for `LOCAL_STORAGE_PATH`

## Examples

### Basic Video Generation

```python
import requests

payload = {
    "id": "demo_001",
    "niche": "tech",
    "speech_text": "Welcome to our latest tech demo showcasing AI capabilities.",
    "library_path": "/path/to/video/library",
    "clip_count": 2,
    "captions": True
}

response = requests.post(
    "http://localhost:8080/v1/json2video",
    json=payload,
    headers={"X-API-Key": "your-api-key"}
)

print(response.json())
```

### Batch Processing

```python
import requests
import time

videos_to_generate = [
    {"niche": "tech", "text": "AI is transforming technology..."},
    {"niche": "lifestyle", "text": "Healthy living starts with..."},
    {"niche": "education", "text": "Learning new skills is essential..."}
]

for i, video in enumerate(videos_to_generate):
    payload = {
        "id": f"batch_{i:03d}",
        "niche": video["niche"],
        "speech_text": video["text"],
        "library_path": "/path/to/library",
        "webhook_url": "https://your-app.com/webhook"
    }
    
    response = requests.post(
        "http://localhost:8080/v1/json2video",
        json=payload,
        headers={"X-API-Key": "your-api-key"}
    )
    
    print(f"Queued video {i}: {response.json()}")
    time.sleep(1)  # Rate limiting
```

## API Reference

### Health Check

```
GET /health
```

Returns server status and build information.

### Video Generation

```
POST /v1/json2video
```

Main endpoint for video generation.

### Google Drive Upload

```
POST /gdrive-upload
```

Upload files to Google Drive.

### Cloud Storage Upload

```
POST /v1/s3/upload
```

Upload files to S3-compatible storage.

## Support

For issues and questions:

1. Check the logs for detailed error messages
2. Run the setup script to validate your configuration
3. Test individual components (library, TTS, video processing)
4. Review the troubleshooting section

## License

This project is licensed under the GNU General Public License v2.0.