import { Type } from "@sinclair/typebox";
import type { OpenClawConfig } from "../../config/config.js";
import type { AnyAgentTool } from "./common.js";
import { jsonResult, readStringParam } from "./common.js";

const GeminiImageSchema = Type.Object({
  prompt: Type.String({ description: "Text description of the image to generate." }),
  model: Type.Optional(Type.String({ description: "Image model to use (default: imagen-3.0-generate-001)" })),
  aspect_ratio: Type.Optional(Type.String({ description: "Aspect ratio: 1:1, 3:4, 4:3, 9:16, 16:9, 9:21, 21:9" })),
  person_generation: Type.Optional(Type.String({ description: "Allow person generation: ALLOWED, DISALLOWED" })),
  number_of_images: Type.Optional(Type.Integer({ description: "Number of images to generate (1-4)" })),
  negative_prompt: Type.Optional(Type.String({ description: "What to avoid in the image" })),
});

interface GeminiImageResponse {
  predictions: Array<{
    promptPromptRevision: number;
    seed: number;
    base64ImageBytes: string;
  }>;
}

async function generateWithGemini(
  apiKey: string,
  prompt: string,
  options?: {
    model?: string;
    aspectRatio?: string;
    personGeneration?: string;
    numberOfImages?: number;
    negativePrompt?: string;
  }
): Promise<{ images: Array<{ base64: string; mimeType: string }> }> {
  const endpoint = "https://generativelanguage.googleapis.com/v1beta/models/imagen-3.0-generate-001:predict";

  const requestBody: Record<string, unknown> = {
    prompt: {
      text: prompt,
    },
  };

  if (options?.aspectRatio) {
    requestBody.aspect_ratio = options.aspectRatio;
  }
  if (options?.personGeneration) {
    requestBody.person_generation = options.personGeneration;
  }
  if (options?.numberOfImages) {
    requestBody.number_of_images = options.numberOfImages;
  }
  if (options?.negativePrompt) {
    requestBody.negative_prompt = { text: options.negativePrompt };
  }

  const url = `${endpoint}?key=${apiKey}`;

  const response = await fetch(url, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(requestBody),
  });

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(`Gemini Image API error (${response.status}): ${errorText}`);
  }

  const data = (await response.json()) as GeminiImageResponse;

  const images = data.predictions.map((pred) => ({
    base64: pred.base64ImageBytes,
    mimeType: "image/png",
  }));

  return { images };
}

export function createGeminiImageTool(options?: {
  config?: OpenClawConfig;
}): AnyAgentTool | null {
  // 从配置获取 Gemini API Key
  const apiKey = options?.config?.tools?.web?.search?.gemini?.apiKey as string | undefined;

  if (!apiKey) {
    return null;
  }

  return {
    label: "Gemini Image Generation",
    name: "gemini_image",
    description:
      "Generate images using Google Gemini's Imagen model. Use this tool to create article covers, content images, or any visual content. Provide a detailed text description of the desired image.",
    parameters: GeminiImageSchema,
    execute: async (_toolCallId, args) => {
      try {
        const params = args as Record<string, unknown>;
        const prompt = readStringParam(params, "prompt", { required: true });
        const model = readStringParam(params, "model");
        const aspectRatio = readStringParam(params, "aspect_ratio");
        const personGeneration = readStringParam(params, "person_generation");
        const numberOfImages = params.number_of_images as number | undefined;
        const negativePrompt = readStringParam(params, "negative_prompt");

        const result = await generateWithGemini(apiKey, prompt, {
          model,
          aspectRatio,
          personGeneration,
          numberOfImages,
          negativePrompt,
        });

        return jsonResult({
          success: true,
          prompt,
          images: result.images,
          imageCount: result.images.length,
          model: "imagen-3.0-generate-001",
        });
      } catch (error) {
        // 安全：不要在错误信息中暴露 API key
        const errorMessage = String(error);
        const sanitizedMessage = errorMessage.replace(/key=[^&\s]+/gi, "key=***REDACTED***");
        return jsonResult({
          error: "gemini_image_failed",
          message: sanitizedMessage,
        });
      }
    },
  };
}
