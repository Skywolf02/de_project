import json
import os
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

FIREWALL_RULES_FILE = 'firewall_rules.json'

class FirewallManager:
    def __init__(self):
        self.rules = []
        self.load_rules()
        self.status = "Enabled" # Default status

    def load_rules(self):
        """Loads firewall rules from a JSON file."""
        if os.path.exists(FIREWALL_RULES_FILE):
            try:
                with open(FIREWALL_RULES_FILE, 'r') as f:
                    self.rules = json.load(f)
                logger.info(f"Loaded {len(self.rules)} firewall rules.")
            except json.JSONDecodeError as e:
                logger.error(f"Error decoding firewall rules JSON: {e}")
                self.rules = []
        else:
            logger.info("No existing firewall rules file found.")
            self.rules = []

    def save_rules(self):
        """Saves current firewall rules to a JSON file."""
        try:
            with open(FIREWALL_RULES_FILE, 'w') as f:
                json.dump(self.rules, f, indent=4)
            logger.info(f"Saved {len(self.rules)} firewall rules.")
        except Exception as e:
            logger.error(f"Error saving firewall rules: {e}")

    def add_rule(self, app_name: str, rule_type: str, action: str) -> bool:
        """Adds a new firewall rule."""
        if not app_name or not rule_type or not action:
            logger.warning("Attempted to add rule with missing data.")
            return False
        
        new_rule = {
            "app_name": app_name,
            "type": rule_type, # e.g., "allow", "block"
            "action": action,
            "created_at": datetime.now().isoformat()
        }
        self.rules.append(new_rule)
        self.save_rules()
        logger.info(f"Added firewall rule: {app_name} - {action}")
        return True

    def get_rules(self) -> list:
        """Returns all current firewall rules."""
        return self.rules

    def toggle_status(self) -> str:
        """Toggles the firewall status between Enabled/Disabled."""
        self.status = "Disabled" if self.status == "Enabled" else "Enabled"
        logger.info(f"Firewall status toggled to: {self.status}")
        return self.status

    def get_status(self) -> str:
        """Returns the current firewall status."""
        return self.status

