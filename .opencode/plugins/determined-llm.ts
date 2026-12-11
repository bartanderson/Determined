import { execFileSync, spawn } from "node:child_process"
import fs from "node:fs"
import path from "node:path"

const HEALTH_URL = "http://localhost:8083/health"
let startupPromise: Promise<void> | null = null

async function isServerReady(): Promise<boolean> {
  try {
    const controller = new AbortController()
    const timer = setTimeout(() => controller.abort(), 1000)
    const res = await fetch(HEALTH_URL, { signal: controller.signal })
    clearTimeout(timer)
    return res.ok
  } catch {
    return false
  }
}

function isAgentServerBooting(): boolean {
  try {
    const out = execFileSync(
      "powershell",
      [
        "-NoProfile",
        "-NonInteractive",
        "-Command",
        "(Get-CimInstance Win32_Process -Filter \"Name='llama-server.exe'\" | Where-Object { $_.CommandLine -match '--port\\s+8083' }).Count",
      ],
      { encoding: "utf8", timeout: 3000 }
    ).trim()
    return Number(out) > 0
  } catch {
    return false
  }
}

function launchServer(directory: string) {
  if (isAgentServerBooting()) return

  const localVenv = path.join(directory, ".venv", "Scripts", "python.exe")
  const pythonBin = fs.existsSync(localVenv) ? localVenv : "python"

  const child = spawn(
    pythonBin,
    ["-c", "from determined.agent import llm_client; llm_client.start_server(wait_seconds=180)"],
    {
      cwd: directory,
      detached: true,
      stdio: "ignore",
      env: { ...process.env, DETERMINED_LLM_PROFILE: "agent" },
    }
  )
  child.on("error", () => {})
  child.unref()
}

async function ensureServerReady(directory: string, timeoutMs = 180000): Promise<void> {
  if (await isServerReady()) return

  if (!startupPromise) {
    startupPromise = (async () => {
      launchServer(directory)
      const deadline = Date.now() + timeoutMs
      while (Date.now() < deadline) {
        if (await isServerReady()) return
        await new Promise((r) => setTimeout(r, 1500))
      }
    })().finally(() => {
      startupPromise = null
    })
  }

  return startupPromise
}

export default {
  id: "determined-llm",
  setup: async ({ directory }: { directory: string }) => {
    ensureServerReady(directory).catch(() => {})

    return {
      "chat.message": async () => {
        await ensureServerReady(directory)
      },
    }
  },
}
