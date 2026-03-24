import { Type } from "@sinclair/typebox";
import { getMiniMaxMCPClient } from "../../services/minimax-mcp.js";
import type { AnyAgentTool } from "./common.js";
import { jsonResult, readStringParam } from "./common.js";

const MiniMaxSearchSchema = Type.Object({
  query: Type.String({ description: "Search query string to search the web." }),
});

const MiniMaxImageSchema = Type.Object({
  image_path: Type.String({ description: "Path to the image file to analyze." }),
  prompt: Type.Optional(
    Type.String({ description: "Specific question about the image." }),
  ),
});

// MiniMax Image Generation Schema
const MiniMaxImageGenerateSchema = Type.Object({
  prompt: Type.String({ description: "Text description of the image to generate." }),
  model: Type.Optional(Type.String({ description: "Image model to use (default: image-01)" })),
  aspect_ratio: Type.Optional(Type.String({ description: "Aspect ratio: 1:1, 3:4, 4:3, 9:16, 16:9" })),
  resolution: Type.Optional(Type.String({ description: "Resolution: 1024x1024, 512x512, etc." })),
  num_images: Type.Optional(Type.Integer({ description: "Number of images to generate (1-4)" })),
});

// MiniMax Video Generation Schema
const MiniMaxVideoGenerateSchema = Type.Object({
  prompt: Type.String({ description: "Text description of the video to generate." }),
  model: Type.Optional(Type.String({ description: "Video model to use (default: video-01)" })),
  duration: Type.Optional(Type.Number({ description: "Video duration in seconds (3-10)" })),
  resolution: Type.Optional(Type.String({ description: "Resolution: 720p, 1080p" })),
});

/**
 * Create a tool that calls MiniMax MCP for web search
 */
export function createMiniMaxSearchTool(): AnyAgentTool {
  return {
    label: "MiniMax Search",
    name: "minimax_search",
    description:
      "Search the web using MiniMax AI. Use this tool when you need to search for information on the internet. Returns AI-synthesized answers with web search results.",
    parameters: MiniMaxSearchSchema,
    execute: async (_toolCallId, args) => {
      try {
        const client = getMiniMaxMCPClient();
        const params = args as Record<string, unknown>;
        const query = readStringParam(params, "query", { required: true });

        const result = await client.webSearch(query);

        return jsonResult({
          success: true,
          query,
          result,
        });
      } catch (error) {
        return jsonResult({
          error: "minimax_search_failed",
          message: String(error),
        });
      }
    },
  };
}

/**
 * Create a tool that calls MiniMax MCP for image understanding
 */
export function createMiniMaxImageTool(): AnyAgentTool {
  return {
    label: "MiniMax Image Analysis",
    name: "minimax_image",
    description:
      "Analyze and understand images using MiniMax AI vision capabilities. Use this tool when you need to describe, explain, or answer questions about an image.",
    parameters: MiniMaxImageSchema,
    execute: async (_toolCallId, args) => {
      try {
        const client = getMiniMaxMCPClient();
        const params = args as Record<string, unknown>;
        const imagePath = readStringParam(params, "image_path", { required: true });
        const prompt = readStringParam(params, "prompt");

        const result = await client.analyzeImage(imagePath, prompt);

        return jsonResult({
          success: true,
          image_path: imagePath,
          prompt: prompt ?? "Describe this image",
          result,
        });
      } catch (error) {
        return jsonResult({
          error: "minimax_image_failed",
          message: String(error),
        });
      }
    },
  };
}

/**
 * Create a tool that generates images using MiniMax AI
 */
export function createMiniMaxImageGenerateTool(): AnyAgentTool {
  return {
    label: "MiniMax Image Generation",
    name: "minimax_image_generate",
    description:
      "Generate images using MiniMax AI text-to-image capabilities. Use this tool to create images from text descriptions for article covers, content images, or any visual content.",
    parameters: MiniMaxImageGenerateSchema,
    execute: async (_toolCallId, args) => {
      try {
        const client = getMiniMaxMCPClient();
        const params = args as Record<string, unknown>;
        const prompt = readStringParam(params, "prompt", { required: true });
        const model = readStringParam(params, "model") || "image-01";
        const aspectRatio = readStringParam(params, "aspect_ratio");
        const resolution = readStringParam(params, "resolution");
        const numImages = params.num_images as number | undefined;

        const result = await client.generateImage(prompt, {
          model,
          aspectRatio,
          resolution,
          numImages,
        });

        return jsonResult({
          success: true,
          prompt,
          ...result,
          model: result.model || model,
        });
      } catch (error) {
        // 安全：不要在错误信息中暴露 API key
        const errorMessage = String(error);
        const sanitizedMessage = errorMessage.replace(/key=[^&\s]+/gi, "key=***REDACTED***");
        return jsonResult({
          error: "minimax_image_generate_failed",
          message: sanitizedMessage,
        });
      }
    },
  };
}

/**
 * Create a tool that generates videos using MiniMax AI
 */
export function createMiniMaxVideoGenerateTool(): AnyAgentTool {
  return {
    label: "MiniMax Video Generation",
    name: "minimax_video_generate",
    description:
      "Generate videos using MiniMax AI text-to-video or image-to-video capabilities. Use this tool to create short videos from text descriptions or images.",
    parameters: MiniMaxVideoGenerateSchema,
    execute: async (_toolCallId, args) => {
      try {
        const client = getMiniMaxMCPClient();
        const params = args as Record<string, unknown>;
        const prompt = readStringParam(params, "prompt", { required: true });
        const model = readStringParam(params, "model") || "video-01";
        const duration = params.duration as number | undefined;
        const resolution = readStringParam(params, "resolution");

        const result = await client.generateVideo(prompt, {
          model,
          duration,
          resolution,
        });

        return jsonResult({
          success: true,
          prompt,
          ...result,
          model: result.model || model,
        });
      } catch (error) {
        // 安全：不要在错误信息中暴露 API key
        const errorMessage = String(error);
        const sanitizedMessage = errorMessage.replace(/key=[^&\s]+/gi, "key=***REDACTED***");
        return jsonResult({
          error: "minimax_video_generate_failed",
          message: sanitizedMessage,
        });
      }
    },
  };
}
