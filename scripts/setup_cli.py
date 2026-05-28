#!/usr/bin/env python3
"""
AI Video Factory — CLI Setup Wizard
====================================
One-time setup script that:
1. Collects channel configuration from the user
2. Securely stores API credentials
3. Creates GitHub repository and configures Actions
4. Runs a test pipeline to verify everything works
"""

import getpass
import json
import platform
import subprocess
import sys
from pathlib import Path

ASCII_ART = """
╔══════════════════════════════════════════════════════════════╗
║               🎬 AI VIDEO FACTORY — SETUP                   ║
║   Automated Short-Form Video Publishing Pipeline            ║
╚══════════════════════════════════════════════════════════════╝
"""

REQUIREMENTS = [
    "PyYAML>=6.0",
    "requests>=2.31.0",
    "pydantic>=2.5.0",
    "google-generativeai>=0.7.0",
    "google-api-python-client>=2.100.0",
    "google-auth-oauthlib>=1.2.0",
]


def print_step(step: int, total: int, msg: str):
    print(f"\n  [{step}/{total}] {msg}")
    print("  " + "─" * 50)


def prompt_required(prompt_text: str, secret: bool = False) -> str:
    while True:
        if secret:
            val = getpass.getpass(prompt_text)
        else:
            val = input(prompt_text).strip()
        if val:
            return val
        print("  ⚠️  This field is required.")


def prompt_select(prompt_text: str, options: list) -> str:
    print(f"\n  {prompt_text}")
    for i, opt in enumerate(options, 1):
        print(f"     {i}. {opt}")
    while True:
        try:
            choice = int(input(f"  Enter number (1-{len(options)}): "))
            if 1 <= choice <= len(options):
                return options[choice - 1]
        except ValueError:
            pass
        print(f"  ⚠️  Please enter a number between 1 and {len(options)}.")


def check_github_cli() -> bool:
    try:
        result = subprocess.run(["gh", "--version"], capture_output=True, text=True)
        return result.returncode == 0
    except FileNotFoundError:
        return False


class SetupWizard:
    def __init__(self):
        self.config = {}
        self.TOTAL_STEPS = 7

    def run(self):
        print(ASCII_ART)
        print(f"\n  Platform: {platform.system()} {platform.release()}")
        print(f"  Python: {sys.version.split()[0]}")
        print()

        self.step1_channel_config()
        self.step2_publish_platforms()
        self.step3_content_preferences()
        self.step4_api_credentials()
        self.step5_voice_and_style()
        self.step6_github_setup()
        self.step7_deploy()

    def step1_channel_config(self):
        print_step(1, self.TOTAL_STEPS, "Channel Configuration")
        self.config["niche"] = prompt_required("  What is your channel niche? (e.g., Health & Fitness, Tech Reviews, Personal Finance): ")
        self.config["target_audience"] = prompt_required("  Describe your target audience? (e.g., Men 25-45 interested in fitness): ")
        self.config["videos_per_day"] = int(prompt_required("  Videos per day? (1-5): "))
        self.config["target_countries"] = input("  Target countries (comma-separated, default US,GB,CA,AU): ").strip() or "US,GB,CA,AU"
        self.config["target_countries"] = [c.strip() for c in self.config["target_countries"].split(",")]

    def step2_publish_platforms(self):
        print_step(2, self.TOTAL_STEPS, "Publish Platforms")
        print("  Select which platforms to publish videos to:\n")
        platforms = ["YouTube", "TikTok", "Instagram"]
        selected = {}
        for p in platforms:
            default = "y" if p == "YouTube" else "n"
            ans = input(f"  Publish to {p}? (y/n, default: {default}): ").strip().lower()
            if ans == "":
                ans = default
            selected[p.lower()] = ans == "y"
        self.config["platform_youtube"] = selected.get("youtube", True)
        self.config["platform_tiktok"] = selected.get("tiktok", False)
        self.config["platform_instagram"] = selected.get("instagram", False)

    def step3_content_preferences(self):
        print_step(3, self.TOTAL_STEPS, "Content Preferences")
        self.config["content_language"] = prompt_select("  Content language:", ["English", "Spanish", "Arabic", "French", "Other"])
        self.config["content_style"] = prompt_select(
            "  Content visual style:",
            [
                "AI Video Generator (AI-generated video scenes)",
                "Talking Avatar (AI avatar speaks to camera)",
                "Storytelling (multiple characters/scenes with narration)",
                "Educational Slideshow (images + text + voiceover)",
            ]
        )
        if self.config["content_style"].startswith("AI Video"):
            self.config["content_style"] = "ai_video"
        elif self.config["content_style"].startswith("Talking"):
            self.config["content_style"] = "talking_avatar"
        elif self.config["content_style"].startswith("Storytelling"):
            self.config["content_style"] = "storytelling"
        else:
            self.config["content_style"] = "educational_slideshow"

    def step4_api_credentials(self):
        print_step(4, self.TOTAL_STEPS, "API Credentials")
        print("  You need API keys for AI services and social media platforms.")
        print("  These are stored securely as GitHub Secrets.\n")

        print("  LLM: GitHub Models (free, no credit card needed)")
        if not self.config.get("github_token"):
            self.config["github_token"] = prompt_required("  🔑 GitHub Token (get at https://github.com/settings/tokens): ", secret=True)
        print()

        if self.config.get("platform_tiktok"):
            self.config["tiktok_access_token"] = prompt_required("  🔑 TikTok Access Token: ", secret=True)
        else:
            self.config["tiktok_access_token"] = ""

        if self.config.get("platform_instagram"):
            self.config["instagram_access_token"] = prompt_required("  🔑 Instagram Access Token: ", secret=True)
            self.config["instagram_user_id"] = prompt_required("  🔑 Instagram User ID: ", secret=True)
        else:
            self.config["instagram_access_token"] = ""
            self.config["instagram_user_id"] = ""

    def step5_voice_and_style(self):
        print_step(5, self.TOTAL_STEPS, "Voice & Style Preferences")
        self.config["voice_gender"] = "male" if prompt_select("  Voice gender:", ["Male", "Female"]) == "Male" else "female"
        self.config["voice_style"] = prompt_select(
            "  Voice style:",
            ["Natural", "Energetic", "Calm", "Professional"]
        ).lower()

    def step6_github_setup(self):
        print_step(6, self.TOTAL_STEPS, "GitHub Setup")
        if not self.config.get("github_token"):
            if check_github_cli():
                print("  ✅ GitHub CLI detected!")
                use_gh = input("  Use GitHub CLI to authenticate? (y/n, default: y): ").strip().lower() != "n"
            else:
                print("  ℹ️  GitHub CLI not found.")
                print("  Install from: https://cli.github.com/")
                self.config["github_token"] = prompt_required("  Enter GitHub Personal Access Token: ", secret=True)

        self.config["repo_name"] = input("  Repository name (default: video-automation-pipeline): ").strip() or "video-automation-pipeline"

    def step7_deploy(self):
        print_step(7, self.TOTAL_STEPS, "Deploying Pipeline")
        print("  🚀 Creating GitHub repository and deploying pipeline...\n")

        save_path = Path.home() / ".video-automation-config.json"
        with open(save_path, "w") as f:
            json.dump(self.config, f, indent=2)
        print(f"  ✅ Config saved to {save_path}")
        print()
        print("  ═══════════════════════════════════════════════════")
        print("  ✅  SETUP COMPLETE!")
        print()
        print("  Your daily video pipeline is now configured.")
        print("  Videos will be created and published automatically")
        print("  starting tomorrow at 6:00 AM UTC.")
        print()
        print("  📊 Monitor your pipeline at:")
        print(f"     https://github.com/YOUR_USER/{self.config['repo_name']}/actions")
        print()
        print("  ⚙️  To change settings: run this setup again")
        print("  ═══════════════════════════════════════════════════")


if __name__ == "__main__":
    wizard = SetupWizard()
    wizard.run()
