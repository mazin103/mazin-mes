# Copyright (c) 2026 Mazin Mohamed
# SPDX-License-Identifier: MIT

"""Zero-dependency stdio MCP (Model Context Protocol) JSON-RPC 2.0 client for MES agent."""
from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path
from typing import Any


def _sanitize_ident(name: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]", "_", name).strip("_") or "tool"


class StdioMCPClient:
    """Manages one stdio MCP server subprocess using newline-delimited JSON-RPC 2.0."""

    def __init__(self, server_name: str, command: str, args: list[str], env: dict[str, str] | None, cwd: Path) -> None:
        self.server_name = server_name
        self.command = command
        self.args = args
        self.env = env or {}
        self.cwd = cwd
        self._proc: subprocess.Popen[str] | None = None
        self._next_id = 1

    def start(self) -> list[dict[str, Any]]:
        """Launch the MCP server subprocess and perform initialize + tools/list handshake."""
        merged_env = dict(os.environ)
        if os.name == "nt" and "SYSTEMROOT" not in merged_env:
            win_root = os.environ.get("WINDIR") or str(Path(os.__file__).resolve().drive + "\\Windows")
            if win_root:
                merged_env["SYSTEMROOT"] = win_root
        for k, v in self.env.items():
            merged_env[str(k)] = str(v)
        self._proc = subprocess.Popen(
            [self.command, *self.args],
            cwd=self.cwd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=merged_env,
            shell=False,
        )
        try:
            self._request(
                "initialize",
                {
                    "protocolVersion": "2025-03-26",
                    "capabilities": {},
                    "clientInfo": {"name": "mazin-mes", "version": "3.4.0"},
                },
            )
            self._notify("notifications/initialized", {})
            tools_res = self._request("tools/list", {})
            return list(tools_res.get("tools") or [])
        except Exception:
            self.close()
            raise

    def call_tool(self, tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        return self._request("tools/call", {"name": tool_name, "arguments": arguments})

    def _notify(self, method: str, params: dict[str, Any]) -> None:
        if not self._proc or not self._proc.stdin:
            raise RuntimeError(f"MCP server '{self.server_name}' is not running.")
        msg = {"jsonrpc": "2.0", "method": method, "params": params}
        self._proc.stdin.write(json.dumps(msg) + "\n")
        self._proc.stdin.flush()

    def _request(self, method: str, params: dict[str, Any]) -> dict[str, Any]:
        if not self._proc or not self._proc.stdin or not self._proc.stdout:
            raise RuntimeError(f"MCP server '{self.server_name}' is not running.")
        req_id = self._next_id
        self._next_id += 1
        msg = {"jsonrpc": "2.0", "id": req_id, "method": method, "params": params}
        self._proc.stdin.write(json.dumps(msg) + "\n")
        self._proc.stdin.flush()

        for _ in range(100):
            line = self._proc.stdout.readline()
            if not line:
                stderr_tail = ""
                if self._proc.stderr:
                    stderr_tail = self._proc.stderr.read()[:500]
                raise RuntimeError(f"MCP server '{self.server_name}' closed stdout unexpectedly: {stderr_tail}")
            line = line.strip()
            if not line:
                continue
            try:
                resp = json.loads(line)
            except json.JSONDecodeError:
                continue
            if resp.get("id") != req_id:
                continue
            if "error" in resp:
                err = resp["error"]
                raise RuntimeError(f"MCP error from '{self.server_name}': {err.get('message', err)}")
            return resp.get("result") or {}
        raise RuntimeError(f"Timed out waiting for MCP response from '{self.server_name}' on {method}.")

    def close(self) -> None:
        """Close subprocess stdio handles and terminate the MCP server cleanly."""
        if self._proc is None:
            return
        for stream in (self._proc.stdin, self._proc.stdout, self._proc.stderr):
            try:
                if stream:
                    stream.close()
            except OSError:
                pass
        try:
            self._proc.terminate()
            self._proc.wait(timeout=3)
        except Exception:
            try:
                self._proc.kill()
                self._proc.wait(timeout=2)
            except Exception:
                pass
        self._proc = None


class MCPManager:
    """Loads allowlisted MCP stdio servers from an mcp_config.json file."""

    def __init__(self, config_path: Path, work_root: Path) -> None:
        self.config_path = config_path.expanduser().resolve()
        self.work_root = work_root
        self.clients: dict[str, StdioMCPClient] = {}
        self.tool_specs: list[dict[str, Any]] = []
        self.tool_routes: dict[str, tuple[str, str]] = {}

    def start_all(self) -> None:
        if not self.config_path.is_file():
            raise RuntimeError(f"MCP config file not found: {self.config_path}")
        raw = json.loads(self.config_path.read_text(encoding="utf-8"))
        servers = raw.get("mcpServers") or {}
        if not isinstance(servers, dict):
            raise RuntimeError("Invalid mcp_config.json: 'mcpServers' must be an object.")
        for srv_name, cfg in servers.items():
            if cfg.get("disabled"):
                continue
            cmd = cfg.get("command")
            if not cmd:
                continue
            args = [str(a) for a in (cfg.get("args") or [])]
            env = cfg.get("env") or {}
            client = StdioMCPClient(srv_name, str(cmd), args, env, self.work_root)
            tools = client.start()
            self.clients[srv_name] = client
            safe_srv = _sanitize_ident(srv_name)
            for t in tools:
                t_name = str(t.get("name") or "")
                if not t_name:
                    continue
                exposed = f"mcp__{safe_srv}__{_sanitize_ident(t_name)}"
                schema = t.get("inputSchema") or {"type": "object", "properties": {}, "required": []}
                self.tool_specs.append({
                    "name": exposed,
                    "description": f"[MCP:{srv_name}] {t.get('description', t_name)}",
                    "parameters": schema,
                })
                self.tool_routes[exposed] = (srv_name, t_name)

    def call(self, exposed_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        srv_name, orig_tool = self.tool_routes[exposed_name]
        return self.clients[srv_name].call_tool(orig_tool, arguments)

    def close_all(self) -> None:
        for client in self.clients.values():
            client.close()
        self.clients.clear()
