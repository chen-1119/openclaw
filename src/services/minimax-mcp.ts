import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";
import { createSubsystemLogger } from "../logging/subsystem.js";

const log = createSubsystemLogger("mcp-minimax");

export interface MCPToolResult {
  content: Array<{
    type: string;
    text?: string;
    data?: unknown;
  }>;
  isError?: boolean;
}

export class MiniMaxMCPClient {
  private client: Client | null = null;
  private transport: StdioClientTransport | null = null;
  private connected = false;
  private tools: Map<string, { description: string; inputSchema: unknown }> = new Map();

  private getApiKey(): string {
    const apiKey = process.env.MINIMAX_API_KEY;
    if (!apiKey) {
      throw new Error("MINIMAX_API_KEY environment variable is not set");
    }
    return apiKey;
  }

  async connect(): Promise<void> {
    if (this.connected) {
      log.debug("Already connected to MiniMax MCP");
      return;
    }

    try {
      // Use uvx from system PATH - cross-platform compatible
      const uvxCommand = process.platform === "win32" ? "uvx.exe" : "uvx";

      this.transport = new StdioClientTransport({
        command: uvxCommand,
        args: ["minimax-coding-plan-mcp", "-y"],
        env: {
          MINIMAX_API_KEY: this.getApiKey(),
          MINIMAX_API_HOST: "https://api.minimaxi.com",
          UV_NO_CACHE: "1",
          // 代理配置 - 支持通过代理访问网络
          HTTP_PROXY: process.env.HTTP_PROXY || process.env.http_proxy || "http://127.0.0.1:7897",
          HTTPS_PROXY: process.env.HTTPS_PROXY || process.env.https_proxy || "http://127.0.0.1:7897",
          http_proxy: process.env.http_proxy || process.env.HTTP_PROXY || "http://127.0.0.1:7897",
          https_proxy: process.env.https_proxy || process.env.HTTPS_PROXY || "http://127.0.0.1:7897",
          // 忽略代理的地址
          NO_PROXY: process.env.NO_PROXY || "localhost,127.*,192.168.*,10.*,172.16.*",
          no_proxy: process.env.no_proxy || "localhost,127.*,192.168.*,10.*,172.16.*",
        },
      });

      this.client = new Client(
        {
          name: "openclaw-minimax-mcp",
          version: "1.0.0",
        },
        {
          capabilities: {},
        }
      );

      await this.client.connect(this.transport);
      this.connected = true;
      log.info("Connected to MiniMax MCP");

      // 获取可用的工具列表
      await this.loadTools();
    } catch (error) {
      log.error(`Failed to connect to MiniMax MCP: ${error}`);
      throw error;
    }
  }

  private async loadTools(): Promise<void> {
    if (!this.client) return;

    try {
      const toolsResponse = await this.client.listTools();
      for (const tool of toolsResponse.tools) {
        this.tools.set(tool.name, {
          description: tool.description ?? "",
          inputSchema: tool.inputSchema,
        });
        log.debug(`Available tool: ${tool.name}`);
      }
      log.info(`Loaded ${this.tools.size} tools from MiniMax MCP`);
    } catch (error) {
      log.warn(`Failed to load tools: ${error}`);
    }
  }

  async disconnect(): Promise<void> {
    if (this.client && this.connected) {
      await this.client.close();
      this.connected = false;
      log.info("Disconnected from MiniMax MCP");
    }
  }

  isConnected(): boolean {
    return this.connected;
  }

  getAvailableTools(): string[] {
    return Array.from(this.tools.keys());
  }

  /**
   * 调用 MCP 工具
   */
  async callTool(toolName: string, args: Record<string, unknown>): Promise<MCPToolResult> {
    if (!this.client || !this.connected) {
      await this.connect();
    }

    try {
      const result = await this.client!.callTool({
        name: toolName,
        arguments: args,
      });
      return result as MCPToolResult;
    } catch (error) {
      log.error(`Tool call failed (${toolName}): ${error}`);
      throw error;
    }
  }

  /**
   * 联网搜索
   * 注意: 具体的工具名称需要根据 MiniMax MCP 实际提供的工具确定
   * 可能的工具名: web_search, search, browse, etc.
   */
  async webSearch(query: string): Promise<MCPToolResult> {
    // 尝试常见的搜索工具名
    const searchTools = ["web_search", "search", "browser_search", "ddg-search"];

    for (const toolName of searchTools) {
      if (this.tools.has(toolName)) {
        return this.callTool(toolName, { query });
      }
    }

    // 如果 MCP 没有搜索工具，尝试直接调用 REST API
    log.info("MCP search tools not available, trying direct REST API...");
    return this.webSearchDirect(query);
  }

  /**
   * 图像理解
   * 注意: 具体的工具名称需要根据 MiniMax MCP 实际提供的工具确定
   * 可能的工具名: image_understanding, analyze_image, vision, etc.
   */
  async analyzeImage(imagePath: string, prompt?: string): Promise<MCPToolResult> {
    // 尝试常见的图像理解工具名
    const imageTools = ["image_understanding", "analyze_image", "vision", "image_analysis"];

    for (const toolName of imageTools) {
      if (this.tools.has(toolName)) {
        const args = prompt
          ? { image_path: imagePath, prompt }
          : { image_path: imagePath };
        return this.callTool(toolName, args);
      }
    }

    // 如果没有找到图像理解工具，列出可用工具供调试
    log.warn(`No image understanding tool found. Available tools: ${this.getAvailableTools().join(", ")}`);
    throw new Error(
      `No image understanding tool available. Available tools: ${this.getAvailableTools().join(", ")}`
    );
  }

  /**
   * 图像生成
   * 调用 MiniMax 图像生成 API
   */
  async generateImage(
    prompt: string,
    options?: {
      model?: string;
      aspectRatio?: string;
      resolution?: string;
      numImages?: number;
    }
  ): Promise<{ images: Array<{ base64?: string; url?: string }>; model: string }> {
    // 尝试常见的图像生成工具名
    const imageGenTools = ["image_generation", "generate_image", "text_to_image", "image_create"];

    for (const toolName of imageGenTools) {
      if (this.tools.has(toolName)) {
        const args: Record<string, unknown> = { prompt };
        if (options?.model) args.model = options.model;
        if (options?.aspectRatio) args.aspect_ratio = options.aspectRatio;
        if (options?.resolution) args.resolution = options.resolution;
        if (options?.numImages) args.num_images = options.numImages;

        const result = await this.callTool(toolName, args);
        return {
          images: result.content
            .filter((c) => c.type === "image" || c.type === "base64_image")
            .map((c) => ({
              base64: c.data as string | undefined,
              url: c.text as string | undefined,
            })),
          model: options?.model || "image-01",
        };
      }
    }

    // 如果 MCP 没有工具，尝试直接调用 REST API
    log.info("MCP image tools not available, trying direct REST API...");
    return this.generateImageDirect(prompt, options);
  }

  /**
   * 视频生成
   * 调用 MiniMax 视频生成 API
   */
  async generateVideo(
    prompt: string,
    options?: {
      model?: string;
      duration?: number;
      resolution?: string;
    }
  ): Promise<{ videoUrl?: string; model: string; taskId?: string }> {
    // 尝试常见的视频生成工具名
    const videoGenTools = ["video_generation", "generate_video", "text_to_video", "video_create"];

    for (const toolName of videoGenTools) {
      if (this.tools.has(toolName)) {
        const args: Record<string, unknown> = { prompt };
        if (options?.model) args.model = options.model;
        if (options?.duration) args.duration = options.duration;
        if (options?.resolution) args.resolution = options.resolution;

        const result = await this.callTool(toolName, args);
        // 解析视频生成结果
        const textContent = result.content.find((c) => c.type === "text")?.text || "";
        let videoUrl: string | undefined;
        let taskId: string | undefined;

        try {
          const parsed = JSON.parse(textContent);
          videoUrl = parsed.video_url || parsed.url || parsed.output;
          taskId = parsed.task_id || parsed.id;
        } catch {
          // 如果不是 JSON 格式，尝试直接提取 URL
          const urlMatch = textContent.match(/https?:\/\/[^\s]+/);
          if (urlMatch) {
            videoUrl = urlMatch[0];
          }
        }

        return {
          videoUrl,
          model: options?.model || "video-01",
          taskId,
        };
      }
    }

    // 如果 MCP 没有工具，尝试直接调用 REST API
    log.info("MCP video tools not available, trying direct REST API...");
    return this.generateVideoDirect(prompt, options);
  }

  /**
   * 直接调用 MiniMax REST API 进行图像生成
   */
  private async generateImageDirect(
    prompt: string,
    options?: {
      model?: string;
      aspectRatio?: string;
      resolution?: string;
      numImages?: number;
    }
  ): Promise<{ images: Array<{ base64?: string; url?: string }>; model: string }> {
    const apiKey = this.getApiKey();
    const baseUrl = process.env.MINIMAX_API_HOST || "https://api.minimaxi.com";

    const requestBody: Record<string, unknown> = {
      model: options?.model || "image-01",
      prompt,
    };

    if (options?.aspectRatio) {
      requestBody.aspect_ratio = options.aspectRatio;
    }
    if (options?.resolution) {
      requestBody.resolution = options.resolution;
    }
    if (options?.numImages) {
      requestBody.num_images = options.numImages;
    }

    const url = `${baseUrl}/v1/images/generations`;

    try {
      const response = await fetch(url, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${apiKey}`,
        },
        body: JSON.stringify(requestBody),
      });

      if (!response.ok) {
        const errorText = await response.text();
        throw new Error(`MiniMax Image API error (${response.status}): ${errorText}`);
      }

      const data = (await response.json()) as {
        images?: Array<{ b64_image?: string; url?: string }>;
        image_urls?: string[];
        output?: string[];
      };

      const images: Array<{ base64?: string; url?: string }> = [];

      if (data.images) {
        for (const img of data.images) {
          if (img.b64_image) {
            images.push({ base64: img.b64_image });
          }
          if (img.url) {
            images.push({ url: img.url });
          }
        }
      }

      if (data.image_urls) {
        for (const url of data.image_urls) {
          images.push({ url });
        }
      }

      if (data.output) {
        for (const out of data.output) {
          if (out.startsWith("data:")) {
            // base64 data URL
            const base64 = out.split(",")[1];
            if (base64) {
              images.push({ base64 });
            }
          } else {
            images.push({ url: out });
          }
        }
      }

      if (images.length === 0) {
        throw new Error("No images returned from MiniMax API");
      }

      return {
        images,
        model: options?.model || "image-01",
      };
    } catch (error) {
      log.error(`Direct image API call failed: ${error}`);
      throw error;
    }
  }

  /**
   * 直接调用 MiniMax REST API 进行视频生成
   */
  private async generateVideoDirect(
    prompt: string,
    options?: {
      model?: string;
      duration?: number;
      resolution?: string;
    }
  ): Promise<{ videoUrl?: string; model: string; taskId?: string }> {
    const apiKey = this.getApiKey();
    const baseUrl = process.env.MINIMAX_API_HOST || "https://api.minimaxi.com";

    const requestBody: Record<string, unknown> = {
      model: options?.model || "video-01",
      prompt,
    };

    if (options?.duration) {
      requestBody.duration = options.duration;
    }
    if (options?.resolution) {
      requestBody.resolution = options.resolution;
    }

    const url = `${baseUrl}/v1/videos/generations`;

    try {
      const response = await fetch(url, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${apiKey}`,
        },
        body: JSON.stringify(requestBody),
      });

      if (!response.ok) {
        const errorText = await response.text();
        throw new Error(`MiniMax Video API error (${response.status}): ${errorText}`);
      }

      const data = (await response.json()) as {
        video_url?: string;
        url?: string;
        task_id?: string;
        id?: string;
        output?: string;
      };

      return {
        videoUrl: data.video_url || data.url || data.output,
        model: options?.model || "video-01",
        taskId: data.task_id || data.id,
      };
    } catch (error) {
      log.error(`Direct video API call failed: ${error}`);
      throw error;
    }
  }

  /**
   * 直接调用 MiniMax REST API 进行联网搜索
   */
  private async webSearchDirect(query: string): Promise<MCPToolResult> {
    const apiKey = this.getApiKey();
    const baseUrl = process.env.MINIMAX_API_HOST || "https://api.minimaxi.com";

    const url = `${baseUrl}/v1/search`;

    try {
      const response = await fetch(url, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${apiKey}`,
        },
        body: JSON.stringify({ query }),
      });

      if (!response.ok) {
        const errorText = await response.text();
        throw new Error(`MiniMax Search API error (${response.status}): ${errorText}`);
      }

      const data = (await response.json()) as {
        results?: Array<{ title?: string; url?: string; snippet?: string }>;
        answer?: string;
        content?: string;
      };

      const resultText = data.answer || data.content || JSON.stringify(data.results || data);

      return {
        content: [
          {
            type: "text",
            text: resultText,
          },
        ],
      };
    } catch (error) {
      log.error(`Direct search API call failed: ${error}`);
      throw error;
    }
  }
}

// 单例实例
let mcpClient: MiniMaxMCPClient | null = null;

export function getMiniMaxMCPClient(): MiniMaxMCPClient {
  if (!mcpClient) {
    mcpClient = new MiniMaxMCPClient();
  }
  return mcpClient;
}

export async function initMiniMaxMCP(): Promise<MiniMaxMCPClient> {
  const client = getMiniMaxMCPClient();
  await client.connect();
  return client;
}
