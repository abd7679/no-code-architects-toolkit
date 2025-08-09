# Meme Generator

## 1. Overview

The `/v1/image/meme/generate` endpoint is part of the Flask API application and is responsible for generating memes by overlaying text on images. This endpoint is perfect for creating social media content, funny memes, or any image with text overlay.

## 2. Endpoint

**URL Path:** `/v1/image/meme/generate`
**HTTP Method:** `POST`

## 3. Request

### Headers

- `x-api-key` (required): The API key for authentication.
- `Content-Type: application/json`

### Body Parameters

The request body must be in JSON format and should include the following parameters:

| Parameter      | Type    | Required | Description                                                           |
|----------------|---------|----------|-----------------------------------------------------------------------|
| `image_url`    | string  | Yes      | The URL of the image to use as the meme template.                   |
| `text`         | string  | Yes      | The text to overlay on the image (1-200 characters).                |
| `font_size`    | integer | No       | The size of the font (20-200, default: 60).                         |
| `font_color`   | string  | No       | The color of the text (default: "white").                           |
| `font_family`  | string  | No       | The font family to use (default: "Arial").                          |
| `text_position`| string  | No       | Position of text: "top", "bottom", or "center" (default: "top").    |
| `webhook_url`  | string  | No       | The URL to receive a webhook notification upon completion.           |
| `id`           | string  | No       | An optional identifier for the request.                              |

### Validation Schema

```json
{
    "type": "object",
    "properties": {
        "image_url": {"type": "string", "format": "uri"},
        "text": {"type": "string", "minLength": 1, "maxLength": 200},
        "font_size": {"type": "integer", "minimum": 20, "maximum": 200},
        "font_color": {"type": "string"},
        "font_family": {"type": "string"},
        "text_position": {"type": "string", "enum": ["top", "bottom", "center"]},
        "webhook_url": {"type": "string", "format": "uri"},
        "id": {"type": "string"}
    },
    "required": ["image_url", "text"],
    "additionalProperties": false
}
```

### Example Request

```bash
curl -X POST "http://localhost:8080/v1/image/meme/generate" \
  -H "x-api-key: your-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "image_url": "https://example.com/template.jpg",
    "text": "POV: You just discovered the NCA Toolkit",
    "font_size": 80,
    "font_color": "white",
    "text_position": "top",
    "webhook_url": "https://your-webhook-url.com/callback",
    "id": "meme-001"
  }'
```

## 4. Response

### Success Response (200 OK)

```json
{
  "endpoint": "/v1/image/meme/generate",
  "code": 200,
  "id": "meme-001",
  "job_id": "12345678-1234-1234-1234-123456789012",
  "response": "https://storage.googleapis.com/your-bucket/generated-meme.png",
  "message": "success",
  "pid": 1234,
  "queue_id": 140234567890123,
  "run_time": 2.456,
  "queue_time": 0.123,
  "total_time": 2.579,
  "queue_length": 0,
  "build_number": "1.0.0"
}
```

### Error Response (500 Internal Server Error)

```json
{
  "endpoint": "/v1/image/meme/generate",
  "code": 500,
  "id": "meme-001",
  "job_id": "12345678-1234-1234-1234-123456789012",
  "response": null,
  "message": "Error message describing what went wrong",
  "pid": 1234,
  "queue_id": 140234567890123,
  "run_time": 0.123,
  "queue_time": 0.045,
  "total_time": 0.168,
  "queue_length": 0,
  "build_number": "1.0.0"
}
```

## 5. Features

### Text Positioning
- **Top**: Places text at the top of the image (10% from top)
- **Bottom**: Places text near the bottom of the image (85% from top)
- **Center**: Places text in the center of the image

### Font Customization
- **Font Size**: Automatically scales based on image width for optimal readability
- **Font Color**: Supports any valid color name or hex code
- **Font Family**: Uses available fonts in the system, with Arial as fallback

### Text Styling
- Automatic text centering horizontally
- Semi-transparent black background box for better text readability
- Proper text escaping for special characters

## 6. Use Cases

### Social Media Memes
```json
{
  "image_url": "https://example.com/drake-template.jpg",
  "text": "Using expensive APIs vs Using NCA Toolkit",
  "font_size": 60,
  "text_position": "bottom"
}
```

### Motivational Quotes
```json
{
  "image_url": "https://example.com/landscape.jpg",
  "text": "Dream big, code bigger",
  "font_size": 80,
  "font_color": "yellow",
  "text_position": "center"
}
```

### Announcement Banners
```json
{
  "image_url": "https://example.com/banner-bg.jpg",
  "text": "NEW FEATURE RELEASED!",
  "font_size": 100,
  "font_color": "red",
  "text_position": "top"
}
```

## 7. Technical Details

- **Processing**: Uses FFmpeg with drawtext filter for high-quality text overlay
- **Output Format**: PNG for best quality and transparency support
- **Font Handling**: Automatic font detection with fallback options
- **Scaling**: Responsive font sizing based on image dimensions
- **Cloud Storage**: Automatic upload to configured cloud storage provider

## 8. Error Handling

Common error scenarios:
- Invalid image URL or inaccessible image
- Text too long (over 200 characters)
- Invalid font size (outside 20-200 range)
- Missing required parameters
- FFmpeg processing errors

## 9. Performance

- **Average Processing Time**: 1-3 seconds depending on image size
- **Supported Image Formats**: JPEG, PNG, GIF, WebP
- **Maximum Image Size**: Limited by available system memory
- **Queue Support**: Requests are queued for processing to handle high load