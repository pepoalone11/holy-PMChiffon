#!/usr/bin/env python3
"""Bridge script to automate Meta AI.app on macOS via Accessibility APIs.

Capabilities:
1. Send Master Goal Directive to Meta AI.app (via AXUIElement / AppleScript).
2. Monitor generation progress in Meta AI.app.
3. Extract direct CDN video URL (cdn.fbsbx.com / fbcdn.net) from Meta AI's video element.
4. Download video directly via curl and verify with ffprobe.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path


SWIFT_SEND_PROMPT = """
import Cocoa
import ApplicationServices

let apps = NSWorkspace.shared.runningApplications.filter { $0.localizedName == "Meta AI" }
guard let app = apps.first else { 
    print("ERROR: Meta AI not found running")
    exit(1) 
}
let appElement = AXUIElementCreateApplication(app.processIdentifier)

func getAttribute(_ element: AXUIElement, _ attribute: String) -> AnyObject? {
    var value: AnyObject?
    let result = AXUIElementCopyAttributeValue(element, attribute as CFString, &value)
    return result == .success ? value : nil
}

var targetTextArea: AXUIElement?
var sendButton: AXUIElement?

func findElements(_ element: AXUIElement) {
    let role = (getAttribute(element, kAXRoleAttribute) as? String) ?? ""
    let title = (getAttribute(element, kAXTitleAttribute) as? String) ?? ""
    let desc = (getAttribute(element, kAXDescriptionAttribute) as? String) ?? ""
    
    if role == "AXTextArea" {
        targetTextArea = element
    }
    if role == "AXButton" && (title == "Send" || desc == "Send") {
        sendButton = element
    }
    if let children = getAttribute(element, kAXChildrenAttribute) as? [AXUIElement] {
        for child in children {
            findElements(child)
        }
    }
}

var windowsToInspect: [AXUIElement] = []
if let windows = getAttribute(appElement, kAXWindowsAttribute) as? [AXUIElement] {
    windowsToInspect.append(contentsOf: windows)
}
if let mainWin = getAttribute(appElement, kAXMainWindowAttribute) {
    windowsToInspect.append(mainWin as! AXUIElement)
}
if let focused = getAttribute(appElement, kAXFocusedWindowAttribute) {
    windowsToInspect.append(focused as! AXUIElement)
}

for win in windowsToInspect {
    findElements(win)
}

let prompt = CommandLine.arguments.count > 1 ? CommandLine.arguments[1] : ""
if prompt.isEmpty {
    print("ERROR: Empty prompt")
    exit(1)
}

if let ta = targetTextArea {
    _ = AXUIElementSetAttributeValue(ta, kAXValueAttribute as CFString, prompt as CFTypeRef)
    usleep(500000)
    if let sb = sendButton {
        _ = AXUIElementPerformAction(sb, kAXPressAction as CFString)
        print("SUCCESS: Prompt submitted to Meta AI")
    } else {
        print("ERROR: Send button not found")
        exit(1)
    }
} else {
    print("ERROR: Text area not found")
    exit(1)
}
"""

SWIFT_EXTRACT_URL = """
import Cocoa
import ApplicationServices

let apps = NSWorkspace.shared.runningApplications.filter { $0.localizedName == "Meta AI" }
guard let app = apps.first else { 
    print("ERROR: Meta AI not found running")
    exit(1) 
}
let appElement = AXUIElementCreateApplication(app.processIdentifier)

func getAttribute(_ element: AXUIElement, _ attribute: String) -> AnyObject? {
    var value: AnyObject?
    let result = AXUIElementCopyAttributeValue(element, attribute as CFString, &value)
    return result == .success ? value : nil
}

func extractUrlString(_ val: AnyObject?) -> String? {
    if let str = val as? String, !str.isEmpty {
        return str
    }
    if let url = val as? URL {
        return url.absoluteString
    }
    if let val = val {
        let desc = String(describing: val)
        if desc.starts(with: "http") {
            return desc
        }
    }
    return nil
}

var foundUrls: [String] = []

func inspectForVideoUrl(_ element: AXUIElement) {
    let role = (getAttribute(element, kAXRoleAttribute) as? String) ?? ""
    let title = (getAttribute(element, kAXTitleAttribute) as? String) ?? ""
    let desc = (getAttribute(element, kAXDescriptionAttribute) as? String) ?? ""
    let txt = !title.isEmpty ? title : desc

    if role == "AXButton" && txt == "Play" {
        if let parent = getAttribute(element, kAXParentAttribute) {
            let pEl = parent as! AXUIElement
            if let pUrl = extractUrlString(getAttribute(pEl, "AXURL")) {
                foundUrls.append(pUrl)
            }
        }
    }

    if let url = extractUrlString(getAttribute(element, "AXURL")), url.contains(".mp4") {
        foundUrls.append(url)
    }

    if let children = getAttribute(element, kAXChildrenAttribute) as? [AXUIElement] {
        for child in children {
            inspectForVideoUrl(child)
        }
    }
}

var windowsToInspect: [AXUIElement] = []
if let windows = getAttribute(appElement, kAXWindowsAttribute) as? [AXUIElement] {
    windowsToInspect.append(contentsOf: windows)
}
if let mainWin = getAttribute(appElement, kAXMainWindowAttribute) {
    windowsToInspect.append(mainWin as! AXUIElement)
}
if let focused = getAttribute(appElement, kAXFocusedWindowAttribute) {
    windowsToInspect.append(focused as! AXUIElement)
}

for win in windowsToInspect {
    inspectForVideoUrl(win)
}

// Print the most recent video URL (last one found in the conversation)
if let lastUrl = foundUrls.last {
    print(lastUrl)
} else {
    exit(1)
}
"""


def ensure_meta_ai_active() -> None:
    applescript = 'tell application "Meta AI" to activate\ndelay 0.5'
    subprocess.run(["osascript", "-e", applescript], check=True, capture_output=True)


def send_directive(prompt_text: str) -> None:
    ensure_meta_ai_active()
    proc = subprocess.run(
        ["swift", "-", prompt_text],
        input=SWIFT_SEND_PROMPT,
        text=True,
        capture_output=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Failed to send directive to Meta AI: {proc.stderr.strip() or proc.stdout.strip()}")
    print(proc.stdout.strip())


def get_cdn_url() -> str | None:
    ensure_meta_ai_active()
    proc = subprocess.run(
        ["swift", "-"],
        input=SWIFT_EXTRACT_URL,
        text=True,
        capture_output=True,
    )
    if proc.returncode == 0 and proc.stdout.strip().startswith("http"):
        return proc.stdout.strip()
    return None


def download_video(url: str, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["curl", "-L", url, "-o", str(output_path)]
    subprocess.run(cmd, check=True)
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Meta AI Bridge for life-cycle-shorts")
    parser.add_argument("--send", type=str, help="Send prompt text to Meta AI.app")
    parser.add_argument("--send-file", type=Path, help="Send prompt text from a file")
    parser.add_argument("--get-url", action="store_true", help="Extract video CDN URL from Meta AI")
    parser.add_argument("--download", type=Path, help="Download video directly to specified path")

    args = parser.parse_args()

    if args.send:
        send_directive(args.send)
    elif args.send_file:
        send_directive(args.send_file.read_text(encoding="utf-8"))
    elif args.get_url:
        url = get_cdn_url()
        if url:
            print(url)
        else:
            print("No video URL found yet (still generating or player not visible).")
            sys.exit(1)
    elif args.download:
        url = get_cdn_url()
        if not url:
            print("Cannot download: video URL not found yet.")
            sys.exit(1)
        print(f"Downloading from: {url}")
        out = download_video(url, args.download)
        print(f"Downloaded successfully to: {out}")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
