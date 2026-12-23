"""Managed-auth servers must not demand a credential the managed flow already covers.

Composio and native-OAuth servers connect through the product's managed flow.
If SERVER.md marks an env var required:true, the setup and Reconnect screens
ask the user for a key they do not need (issue #39).
"""
import glob
import os
import unittest

import yaml

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Servers whose auth block does not say "composio" but which are still managed
# by the product (Composio-backed stdio manifests and native OAuth).
MANAGED_BY_NAME = {
    "asana", "basecamp", "cal", "clickup", "discord", "dropbox", "freshdesk",
    "gmail", "google-calendar", "google-docs", "google-drive", "google-meet",
    "google-sheets", "hubspot", "intercom", "linear", "mailchimp",
    "microsoft-teams", "mixpanel", "n8n", "notion", "pipedrive", "quickbooks",
    "shopify", "spotify", "stripe", "telegram", "todoist", "trello", "twilio",
    "twitter", "whatsapp", "xero", "youtube", "zapier", "zendesk", "zoom",
    "confluence", "google-search-console", "instagram", "jira",
}


def front_matter(path):
    with open(path, newline="", encoding="utf-8") as f:
        text = f.read().replace("\r\n", "\n")
    return yaml.safe_load(text.split("---\n", 2)[1])


class ManagedAuthRequiredTest(unittest.TestCase):
    def test_managed_servers_do_not_require_credentials(self):
        checked = 0
        for path in sorted(glob.glob(os.path.join(REPO, "tools", "*", "SERVER.md"))):
            name = os.path.basename(os.path.dirname(path))
            doc = front_matter(path)
            auth = doc.get("auth") or {}
            managed = (
                name in MANAGED_BY_NAME
                or auth.get("method") == "composio"
                or auth.get("type") == "oauth2_mcp"
            )
            if not managed:
                continue
            checked += 1
            for var in doc.get("env") or []:
                self.assertFalse(
                    var.get("required"),
                    f"{name}: env {var.get('name')} is required:true but auth is managed",
                )
        self.assertGreaterEqual(checked, 41)


if __name__ == "__main__":
    unittest.main()
