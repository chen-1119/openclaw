import type { FeishuMessageEvent } from "./bot.js";

export const feishuLoopbackListeners = new Set<(event: FeishuMessageEvent, accountId?: string) => void>();

/**
 * Emit a loopback event so other agents in the same process can receive it.
 * This bypasses Feishu's restriction where bot messages cannot trigger other bots.
 */
export function emitFeishuLoopback(event: FeishuMessageEvent, accountId?: string) {
  // Only log in debug mode to reduce noise
  if (process.env.DEBUG?.includes("loopback")) {
    console.log(`[LOOPBACK DEBUG] loopback triggered for account ${accountId}, listeners count: ${feishuLoopbackListeners.size}`);
  }
  for (const listener of feishuLoopbackListeners) {
    // Use setTimeout to avoid blocking the sender and to break the synchronous call stack
    setTimeout(() => {
      try {
        listener(event, accountId);
      } catch (e) {
        console.error("feishu loopback error:", e);
      }
    }, 100);
  }
}
