# Distribution and runtime notes

## Platform contracts
- [OpenAI: Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) explains adding a custom skill.
- [OpenAI: Plugins in ChatGPT](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt) describes personal/plugin ZIP import and workspace permissions.
- [OpenAI: GitHub marketplace import and sync](https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github) describes admin import, supported manifest paths, role policy and refresh.
- [OpenAI: Package a plugin](https://developers.openai.com/plugins/build/plugins) specifies portable root plugin.json, skills/ and optional OpenAI extensions, plus .agents/plugins/marketplace.json.
- [Claude Code: Manage plugins](https://code.claude.com/docs/en/plugins/install) covers repository marketplaces and namespaced installation.
- [Claude Code: Skills](https://code.claude.com/docs/en/skills) describes skill discovery and plugin-prefixed invocation.
- [Remotion: ThreeCanvas](https://www.remotion.dev/docs/three-canvas) and [renderFrames](https://www.remotion.dev/docs/renderer/render-frames) document deterministic frame rendering.

These are distribution targets, not claims of having imported a package on the user's signed-in accounts. If an import is rejected, check the workspace's permissions and platform's validation messages. The standalone skill ZIP is available as a simpler fallback.

## Local and cloud separation
- Install the plugin to access reusable instructions. Install renderer tools on the computer/worker that will execute them, not by putting binaries into the plugin.
- With compatible shell/file tools the AI writes a new project and runs doctor → validate → preview → review → final. In a constrained web chat, it can create the project and hand it to a local/cloud worker.
- No remote render service has been provisioned. A future MCP app would need authenticated access, scoped job queues and artifact authorization; do not publish arbitrary command/file read tools. The repo uses skill-only packaging to avoid requiring a remote MCP capability that could restrict web support.
- Third-party tools have independent licenses (especially Remotion; review its license for the intended commercial/workspace use). The toolkit requires no paid image/video API, but compute and licensing may incur cost.

## Updating to v0.5.0

Use the new versioned repository ZIP to update an existing checkout. Preserve its Git history and private configuration. Publish the changed tracked files to your own repository, then refresh the configured marketplace or replace the locally installed skill with the new standalone ZIP. Platform availability varies by account. Natural Color needs no paid API or extra Python packages. For optional grading install FFmpeg/ffprobe with lut3d and libx264. See references/natural-color.md inside the skill.

Story planning and track validation use Python 3.10+ with the standard library. The optional 2D illustration demo also needs Pillow 10+, FFmpeg/libx264 and ffprobe. The bundled Blender and Three renderers use scene JSON. See README for the separate story workflow.

For v0.5.0, use the root plugin ZIP for ChatGPT where plugin import is supported, or the single-folder skill ZIP for direct import on Claude or ChatGPT. For Claude Code the repository contains its own marketplace and plugin manifest. Disable older duplicates after verifying the new version. Runtime tools are optional and task-specific. FFmpeg must include libass and a matching installed font to burn SRT captions. Inspect available filters with `ffmpeg -filters`. Google Drive requires an authorized host connector or mounted sync directory. No automatic account access, API keys or uploads are built in.
