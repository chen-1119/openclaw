---
name: gemini-image-generator
description: "Generate images using Google Gemini Imagen model. Use when: user wants to create article covers, content images, or any visual content. NOT for: analyzing existing images, or when image generation is not needed."
homepage: https://ai.google.dev
metadata: { "openclaw": { "emoji": "🎨", "requires": { "env": ["GEMINI_API_KEY"] } } }
---

# Gemini Image Generation Skill

Generate images using Google Gemini's Imagen model through the Generative Language API.

## When to Use

**USE this skill when:**

- User wants to create article covers or featured images
- User wants to generate content images for blog posts or social media
- User wants to create thumbnails or visual content
- User describes a scene or concept and needs a generated image

**DON'T use this skill when:**

- User wants to analyze or understand an existing image (use image tool instead)
- User wants to edit or modify an existing image
- Offline image generation is required

## Capabilities

### Image Generation

Generate images using text prompts with Google Gemini's Imagen model.

```bash
# Generate an image with a text prompt
gemini-image-generate "A beautiful sunset over mountain peaks with vibrant orange and pink colors"
```

### Generation Parameters

The tool supports the following parameters:
- **prompt**: Text description of the desired image (required)
- **aspect_ratio**: Image aspect ratio (optional, default: 1:1)
  - Supported: 1:1, 3:4, 4:3, 9:16, 16:9, 9:21, 21:9
- **person_generation**: Whether to generate images with people (optional)
  - Values: ALLOWED, DISALLOWED
- **number_of_images**: Number of images to generate (optional, default: 1, max: 4)

## Examples

### Generate Article Cover
```
Prompt: "Modern tech workspace with floating holographic displays, minimalist design, warm lighting"
Aspect Ratio: 16:9
```

### Generate Content Image
```
Prompt: "Data visualization showing AI workflow with neural network nodes"
Aspect Ratio: 4:3
```

### Generate Square Image
```
Prompt: "Abstract art composition with geometric shapes in blue and gold"
Aspect Ratio: 1:1
```

## Notes

- Generated images are returned as base64-encoded PNG data
- The tool returns image data that can be saved or displayed directly
- Image generation may take a few seconds depending on complexity
- For best results, provide detailed and specific prompts
