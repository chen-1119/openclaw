import { createSubsystemLogger } from "../logging/subsystem.js";
import { buildWorkspaceSkillStatus, type SkillStatusReport } from "./skills-status.js";
import type { OpenClawConfig } from "../config/config.js";

const log = createSubsystemLogger("gateway/skill-health-monitor");

const DEFAULT_SKILL_CHECK_INTERVAL_MS = 10 * 60_000; // 10 minutes
const DEFAULT_STARTUP_GRACE_MS = 60_000;

export type SkillHealthMonitorDeps = {
  getConfig: () => OpenClawConfig | undefined;
  getWorkspaceDir: () => string;
  checkIntervalMs?: number;
  startupGraceMs?: number;
  abortSignal?: AbortSignal;
};

export type SkillHealthMonitor = {
  stop: () => void;
  checkNow: () => Promise<SkillStatusReport>;
};

export function startSkillHealthMonitor(deps: SkillHealthMonitorDeps): SkillHealthMonitor {
  const {
    getConfig,
    getWorkspaceDir,
    checkIntervalMs = DEFAULT_SKILL_CHECK_INTERVAL_MS,
    startupGraceMs = DEFAULT_STARTUP_GRACE_MS,
    abortSignal,
  } = deps;

  let stopped = false;
  let timer: ReturnType<typeof setInterval> | null = null;
  let lastCheckResult: SkillStatusReport | null = null;
  let lastCheckTime = 0;

  async function runCheck(): Promise<SkillStatusReport | null> {
    if (stopped) {
      return null;
    }

    try {
      const config = getConfig();
      const workspaceDir = getWorkspaceDir();

      if (!workspaceDir) {
        log.warn?.("no workspace directory configured");
        return null;
      }

      const report = buildWorkspaceSkillStatus(workspaceDir, { config });

      // Check for unhealthy skills
      const unhealthySkills = report.skills.filter((skill) => {
        // Skill is unhealthy if:
        // 1. It's not disabled but has missing requirements
        // 2. It's not disabled but is not eligible
        // 3. It has missing config checks
        return (
          !skill.disabled &&
          (skill.missing.length > 0 || !skill.eligible || skill.configChecks.length > 0)
        );
      });

      if (unhealthySkills.length > 0) {
        log.warn?.(
          `skill health check found ${unhealthySkills.length} unhealthy skill(s): ${unhealthySkills.map((s) => s.name).join(", ")}`
        );

        for (const skill of unhealthySkills) {
          const issues: string[] = [];
          if (skill.missing.length > 0) {
            issues.push(`missing requirements: ${skill.missing.map((r) => r.name).join(", ")}`);
          }
          if (!skill.eligible) {
            issues.push("not eligible");
          }
          if (skill.configChecks.length > 0) {
            issues.push(
              `config issues: ${skill.configChecks.map((c) => c.name).join(", ")}`
            );
          }
          log.warn?.(`  - ${skill.name}: ${issues.join("; ")}`);
        }
      } else {
        log.info?.(`all ${report.skills.length} skill(s) are healthy`);
      }

      lastCheckResult = report;
      lastCheckTime = Date.now();
      return report;
    } catch (err) {
      log.error?.(`skill health check failed: ${String(err)}`);
      return null;
    }
  }

  function stop() {
    stopped = true;
    if (timer) {
      clearInterval(timer);
      timer = null;
    }
    log.info?.("stopped");
  }

  // Initial check after startup grace period
  const initialCheckTimeout = setTimeout(() => {
    if (!stopped) {
      void runCheck();
    }
  }, startupGraceMs);

  if (abortSignal?.aborted) {
    stopped = true;
    clearTimeout(initialCheckTimeout);
  } else {
    abortSignal?.addEventListener("abort", stop, { once: true });

    // Start periodic checks
    timer = setInterval(() => void runCheck(), checkIntervalMs);
    if (typeof timer === "object" && "unref" in timer) {
      timer.unref();
    }

    log.info?.(
      `started (interval: ${Math.round(checkIntervalMs / 1000)}s, grace: ${Math.round(startupGraceMs / 1000)}s)`
    );
  }

  return {
    stop,
    checkNow: runCheck,
  };
}
