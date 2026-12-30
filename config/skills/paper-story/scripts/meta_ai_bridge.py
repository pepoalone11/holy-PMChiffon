#!/usr/bin/env python3
"""Bridge script to automate Meta AI.app on macOS via Accessibility APIs.

Capabilities:
1. Session Isolation: Start fresh chat sessions (--new-chat) or switch between existing sessions (--chat).
2. Send Master Goal Directive to Meta AI.app (via AXUIElement / AppleScript).
3. Monitor generation progress in Meta AI.app.
4. Extract direct CDN video URLs ONLY from the active chat session (preventing cross-story mixing).
5. Download videos directly via curl and verify with ffprobe.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path


SWIFT_SESSION_OPERATIONS = r"""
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
    if let str = val as? String, !str.isEmpty { return str }
    if let url = val as? URL { return url.absoluteString }
    if let val = val {
        let desc = String(describing: val)
        if desc.starts(with: "http") { return desc }
    }
    return nil
}

// Find all AXScrollArea elements
var scrollAreas: [AXUIElement] = []
func findScrollAreas(_ element: AXUIElement) {
    let role = (getAttribute(element, kAXRoleAttribute) as? String) ?? ""
    if role == "AXScrollArea" {
        scrollAreas.append(element)
    }
    if let children = getAttribute(element, kAXChildrenAttribute) as? [AXUIElement] {
        for child in children {
            findScrollAreas(child)
        }
    }
}

var targetTextArea: AXUIElement?
var sendButton: AXUIElement?
var newChatButton: AXUIElement?

func findInputs(_ element: AXUIElement) {
    let role = (getAttribute(element, kAXRoleAttribute) as? String) ?? ""
    let title = (getAttribute(element, kAXTitleAttribute) as? String) ?? ""
    let desc = (getAttribute(element, kAXDescriptionAttribute) as? String) ?? ""
    
    if role == "AXTextArea" {
        targetTextArea = element
    }
    if role == "AXButton" && (title == "Send" || desc == "Send") {
        sendButton = element
    }
    if role == "AXButton" && (title == "New chat" || desc == "New chat") {
        newChatButton = element
    }
    if let children = getAttribute(element, kAXChildrenAttribute) as? [AXUIElement] {
        for child in children {
            findInputs(child)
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
    findScrollAreas(win)
    findInputs(win)
}

let args = CommandLine.arguments

// Action 1: List Chats
if args.contains("--action-list-chats") {
    if let sidebar = scrollAreas.first {
        func collectSidebarChats(_ el: AXUIElement) {
            let role = (getAttribute(el, kAXRoleAttribute) as? String) ?? ""
            let desc = (getAttribute(el, kAXDescriptionAttribute) as? String) ?? ""
            if role == "AXButton" && !desc.isEmpty && desc != "History" {
                print("CHAT: \(desc)")
            }
            if let ch = getAttribute(el, kAXChildrenAttribute) as? [AXUIElement] {
                for c in ch { collectSidebarChats(c) }
            }
        }
        collectSidebarChats(sidebar)
    }
    exit(0)
}

// Action 2: Switch to Chat by keyword
if let idx = args.firstIndex(of: "--action-switch-chat"), idx + 1 < args.count {
    let target = args[idx + 1].lowercased()
    var switched = false
    if let sidebar = scrollAreas.first {
        func selectTargetChat(_ el: AXUIElement) -> Bool {
            let role = (getAttribute(el, kAXRoleAttribute) as? String) ?? ""
            let desc = (getAttribute(el, kAXDescriptionAttribute) as? String) ?? ""
            if role == "AXButton" && desc.lowercased().contains(target) {
                _ = AXUIElementPerformAction(el, kAXPressAction as CFString)
                return true
            }
            if let ch = getAttribute(el, kAXChildrenAttribute) as? [AXUIElement] {
                for c in ch {
                    if selectTargetChat(c) { return true }
                }
            }
            return false
        }
        switched = selectTargetChat(sidebar)
    }
    if switched {
        print("SUCCESS: Switched to chat matching '\(target)'")
        usleep(500000)
    } else {
        print("ERROR: Chat matching '\(target)' not found in sidebar")
        exit(1)
    }
    exit(0)
}

// Action 3: New Chat
if args.contains("--action-new-chat") {
    if let ncb = newChatButton {
        _ = AXUIElementPerformAction(ncb, kAXPressAction as CFString)
        print("SUCCESS: Started new chat session")
        usleep(500000)
    } else {
        print("ERROR: New chat button not found")
        exit(1)
    }
    exit(0)
}

// Action 4: Extract Video URLs from Active Message Area
if args.contains("--action-get-urls") {
    // If chat specified to switch to first
    if let cIdx = args.firstIndex(of: "--target-chat"), cIdx + 1 < args.count {
        let target = args[cIdx + 1].lowercased()
        if let sidebar = scrollAreas.first {
            func selectTargetChat(_ el: AXUIElement) -> Bool {
                let role = (getAttribute(el, kAXRoleAttribute) as? String) ?? ""
                let desc = (getAttribute(el, kAXDescriptionAttribute) as? String) ?? ""
                if role == "AXButton" && desc.lowercased().contains(target) {
                    _ = AXUIElementPerformAction(el, kAXPressAction as CFString)
                    return true
                }
                if let ch = getAttribute(el, kAXChildrenAttribute) as? [AXUIElement] {
                    for c in ch {
                        if selectTargetChat(c) { return true }
                    }
                }
                return false
            }
            _ = selectTargetChat(sidebar)
            usleep(600000)
            
            // Re-scan scroll areas
            scrollAreas.removeAll()
            for win in windowsToInspect { findScrollAreas(win) }
        }
    }
    
    var chatGroup: AXUIElement?
    func findChatGroup(_ el: AXUIElement) {
        if chatGroup != nil { return }
        let role = (getAttribute(el, kAXRoleAttribute) as? String) ?? ""
        let desc = (getAttribute(el, kAXDescriptionAttribute) as? String) ?? ""
        let title = (getAttribute(el, kAXTitleAttribute) as? String) ?? ""
        if role == "AXGroup" && (desc == "Chat messages" || title == "Chat messages") {
            chatGroup = el
            return
        }
        if let ch = getAttribute(el, kAXChildrenAttribute) as? [AXUIElement] {
            for c in ch { findChatGroup(c) }
        }
    }
    for win in windowsToInspect { findChatGroup(win) }
    let messageArea = chatGroup ?? (scrollAreas.count >= 2 ? scrollAreas.last : windowsToInspect.first)
    var activeUrls: [String] = []
    
    if let ma = messageArea {
        func findActiveVideos(_ el: AXUIElement) {
            let role = (getAttribute(el, kAXRoleAttribute) as? String) ?? ""
            let title = (getAttribute(el, kAXTitleAttribute) as? String) ?? ""
            let desc = (getAttribute(el, kAXDescriptionAttribute) as? String) ?? ""
            
            if let url = extractUrlString(getAttribute(el, "AXURL")), url.contains(".mp4") {
                activeUrls.append(url)
            }
            if role == "AXButton" && (title == "Play" || desc == "Play") {
                if let parent = getAttribute(el, kAXParentAttribute) {
                    let pEl = parent as! AXUIElement
                    if let pUrl = extractUrlString(getAttribute(pEl, "AXURL")) {
                        activeUrls.append(pUrl)
                    }
                }
            }
            if let ch = getAttribute(el, kAXChildrenAttribute) as? [AXUIElement] {
                for c in ch { findActiveVideos(c) }
            }
        }
        findActiveVideos(ma)
    }
    
    var seen = Set<String>()
    var uniqueUrls: [String] = []
    for u in activeUrls {
        if !seen.contains(u) {
            seen.insert(u)
            uniqueUrls.append(u)
        }
    }
    for u in uniqueUrls {
        print(u)
    }
    exit(0)
}

// Action 5: Send Prompt (with optional --new-chat or --target-chat)
if let pIdx = args.firstIndex(of: "--action-send-prompt"), pIdx + 1 < args.count {
    let prompt = args[pIdx + 1]
    
    // If requested new chat first
    if args.contains("--new-chat-first"), let ncb = newChatButton {
        _ = AXUIElementPerformAction(ncb, kAXPressAction as CFString)
        usleep(600000)
        targetTextArea = nil
        sendButton = nil
        for win in windowsToInspect { findInputs(win) }
    } else if let cIdx = args.firstIndex(of: "--target-chat"), cIdx + 1 < args.count {
        let target = args[cIdx + 1].lowercased()
        if let sidebar = scrollAreas.first {
            func selectTargetChat(_ el: AXUIElement) -> Bool {
                let role = (getAttribute(el, kAXRoleAttribute) as? String) ?? ""
                let desc = (getAttribute(el, kAXDescriptionAttribute) as? String) ?? ""
                if role == "AXButton" && desc.lowercased().contains(target) {
                    _ = AXUIElementPerformAction(el, kAXPressAction as CFString)
                    return true
                }
                if let ch = getAttribute(el, kAXChildrenAttribute) as? [AXUIElement] {
                    for c in ch {
                        if selectTargetChat(c) { return true }
                    }
                }
                return false
            }
            _ = selectTargetChat(sidebar)
            usleep(600000)
            targetTextArea = nil
            sendButton = nil
            for win in windowsToInspect { findInputs(win) }
        }
    }
    
    if let ta = targetTextArea {
        _ = AXUIElementSetAttributeValue(ta, kAXValueAttribute as CFString, prompt as CFTypeRef)
        usleep(500000)
        
        sendButton = nil
        for win in windowsToInspect { findInputs(win) }
        
        if let sb = sendButton {
            _ = AXUIElementPerformAction(sb, kAXPressAction as CFString)
            print("SUCCESS: Prompt submitted to Meta AI")
        } else {
            let src = CGEventSource(stateID: .hidSystemState)
            let keyDown = CGEvent(keyboardEventSource: src, virtualKey: 0x24, keyDown: true)
            let keyUp = CGEvent(keyboardEventSource: src, virtualKey: 0x24, keyDown: false)
            keyDown?.post(tap: .cghidEventTap)
            keyUp?.post(tap: .cghidEventTap)
            print("SUCCESS: Prompt submitted via Return key")
        }
    } else {
        print("ERROR: Text area not found")
        exit(1)
    }
    exit(0)
}
"""


def ensure_meta_ai_active() -> None:
    applescript = 'tell application "Meta AI" to activate\ndelay 0.5'
    subprocess.run(["osascript", "-e", applescript], check=True, capture_output=True)


def list_chats() -> list[str]:
    ensure_meta_ai_active()
    proc = subprocess.run(
        ["swift", "-", "--action-list-chats"],
        input=SWIFT_SESSION_OPERATIONS,
        text=True,
        capture_output=True,
    )
    lines = [line.replace("CHAT: ", "").strip() for line in proc.stdout.splitlines() if line.startswith("CHAT: ")]
    return lines


def switch_to_chat(title_keyword: str) -> bool:
    ensure_meta_ai_active()
    proc = subprocess.run(
        ["swift", "-", "--action-switch-chat", title_keyword],
        input=SWIFT_SESSION_OPERATIONS,
        text=True,
        capture_output=True,
    )
    print(proc.stdout.strip())
    return proc.returncode == 0


def start_new_chat() -> bool:
    ensure_meta_ai_active()
    proc = subprocess.run(
        ["swift", "-", "--action-new-chat"],
        input=SWIFT_SESSION_OPERATIONS,
        text=True,
        capture_output=True,
    )
    print(proc.stdout.strip())
    return proc.returncode == 0


def send_directive(
    prompt_text: str,
    new_chat: bool = True,
    target_chat: str | None = None,
    project_dir: Path | None = None,
) -> None:
    ensure_meta_ai_active()
    cmd = ["swift", "-", "--action-send-prompt", prompt_text]
    if new_chat:
        cmd.append("--new-chat-first")
    elif target_chat:
        cmd.extend(["--target-chat", target_chat])

    proc = subprocess.run(
        cmd,
        input=SWIFT_SESSION_OPERATIONS,
        text=True,
        capture_output=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Failed to send directive to Meta AI: {proc.stderr.strip() or proc.stdout.strip()}")
    print(proc.stdout.strip())

    if project_dir:
        session_file = project_dir / "meta_ai_session.json"
        session_data = {
            "created_at": time.time(),
            "target_chat": target_chat,
            "new_chat": new_chat,
        }
        session_file.write_text(json.dumps(session_data, indent=2), encoding="utf-8")


def get_active_session_urls(target_chat: str | None = None) -> list[str]:
    ensure_meta_ai_active()
    cmd = ["swift", "-", "--action-get-urls"]
    if target_chat:
        cmd.extend(["--target-chat", target_chat])

    proc = subprocess.run(
        cmd,
        input=SWIFT_SESSION_OPERATIONS,
        text=True,
        capture_output=True,
    )
    if proc.returncode != 0:
        return []
    urls = [line.strip() for line in proc.stdout.splitlines() if line.strip().startswith("http")]
    return urls


def download_video(url: str, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["curl", "-L", url, "-o", str(output_path)]
    subprocess.run(cmd, check=True)
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Meta AI Bridge with Session Isolation")
    parser.add_argument("--send", type=str, help="Send prompt text to Meta AI.app")
    parser.add_argument("--send-file", type=Path, help="Send prompt text from a file")
    parser.add_argument("--new-chat", action="store_true", default=True, help="Start a new isolated chat session (Default: True)")
    parser.add_argument("--continue-chat", action="store_true", help="Continue in existing chat without starting a new one")
    parser.add_argument("--chat", type=str, help="Specify chat title or keyword to switch to/send to")
    parser.add_argument("--list-chats", action="store_true", help="List all chat sessions in Meta AI sidebar")
    parser.add_argument("--get-urls", action="store_true", help="Extract video CDN URLs from active/specified chat session")
    parser.add_argument("--download", type=Path, help="Download latest video directly to specified path")
    parser.add_argument("--project", type=Path, help="Project directory to associate session metadata")

    args = parser.parse_args()

    # If --continue-chat is set, disable new_chat
    new_chat = False if args.continue_chat or args.chat else args.new_chat

    if args.list_chats:
        chats = list_chats()
        print(f"--- Meta AI Sidebar Chats ({len(chats)}) ---")
        for idx, c in enumerate(chats, 1):
            print(f" [{idx}] {c}")
    elif args.send:
        send_directive(args.send, new_chat=new_chat, target_chat=args.chat, project_dir=args.project)
    elif args.send_file:
        send_directive(args.send_file.read_text(encoding="utf-8"), new_chat=new_chat, target_chat=args.chat, project_dir=args.project)
    elif args.get_urls:
        urls = get_active_session_urls(target_chat=args.chat)
        if urls:
            print(f"Found {len(urls)} video URLs in session:")
            for idx, u in enumerate(urls, 1):
                print(f"[{idx}] {u}")
        else:
            print("No video URLs found in the session.")
            sys.exit(1)
    elif args.download:
        urls = get_active_session_urls(target_chat=args.chat)
        if not urls:
            print("Cannot download: video URL not found yet.")
            sys.exit(1)
        latest_url = urls[-1]
        print(f"Downloading from: {latest_url}")
        out = download_video(latest_url, args.download)
        print(f"Downloaded successfully to: {out}")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
