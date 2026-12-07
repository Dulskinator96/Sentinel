"""Sentinel: an interactive rule-based computer diagnostic assistant."""

import re

BANNER = """
================================================================
                       S E N T I N E L
                  Computer Diagnostic Assistant
================================================================

  Display and Graphics
  System Performance
  Network Connectivity
  Hardware and Temperature
  Software and Applications
  Storage

----------------------------------------------------------------

  help      - Operating instructions
  legend    - Supported diagnostic categories
  status    - Current diagnostic session
  reset     - Begin a new session
  exit      - Close Sentinel

================================================================
"""

# Each category contains symptom keywords and ordered diagnostic rules.
RULES = {
    "Display and Graphics": {
        "keywords": ("black screen", "no display", "monitor",
                     "flickering", "graphics"),
        "checks": [
            ("Is the display cable loose or disconnected?",
             "Reconnect the display cable securely."),
            ("Is the monitor using the wrong input source?",
             "Select the input matching the connected cable."),
            ("Is the monitor failing to power on?",
             "Check the monitor power connection.")
        ]
    },
    "System Performance": {
        "keywords": ("slow", "lag", "performance", "freezing"),
        "checks": [
            ("Is CPU utilization unusually high in Task Manager?",
             "Identify unnecessary CPU-intensive applications."),
            ("Is memory utilization unusually high?",
             "Close unnecessary applications to reduce memory usage."),
            ("Is disk utilization consistently near 100 percent?",
             "Identify processes responsible for high disk activity.")
        ]
    },
    "Network Connectivity": {
        "keywords": ("internet", "network", "wifi", "wi-fi",
                     "connection", "offline"),
        "checks": [
            ("Are other devices also unable to connect?",
             "Check the shared router and internet service."),
            ("Is this device disconnected from its network?",
             "Reconnect the device to the correct network."),
            ("Is airplane mode enabled?",
             "Disable airplane mode and reconnect.")
        ]
    },
    "Hardware and Temperature": {
        "keywords": ("overheat", "temperature", "fan", "hot",
                     "hardware", "shutdown", "power"),
        "checks": [
            ("Are the ventilation openings obstructed?",
             "Clear external ventilation obstructions."),
            ("Is a cooling fan failing to operate?",
             "Power down the computer and arrange a cooling inspection."),
            ("Does the computer shut down unexpectedly under load?",
             "Stop demanding workloads and investigate cooling and power.")
        ]
    },
    "Software and Applications": {
        "keywords": ("application", "software", "crash",
                     "program", "app", "update"),
        "checks": [
            ("Did the problem begin after a software update?",
             "Check the update history and known compatibility issues."),
            ("Is the problem limited to one application?",
             "Save available work and restart the affected application."),
            ("Does the application report a specific error?",
             "Record the error message and consult official documentation.")
        ]
    },
    "Storage": {
        "keywords": ("storage", "disk", "drive", "ssd",
                     "space", "hard drive"),
        "checks": [
            ("Is the drive nearly full?",
             "Review storage usage and remove only unnecessary files."),
            ("Is an external drive missing from the system?",
             "Check its external cable and connection."),
            ("Is the drive reporting errors?",
             "Back up accessible important files and investigate drive health.")
        ]
    }
}


def classify(text):
    """Identify matching categories without silently resolving ambiguity."""
    matches = []

    for category, data in RULES.items():
        if any(re.search(r"\b" + re.escape(word) + r"\w*\b", text)
               for word in data["keywords"]):
            matches.append(category)

    return matches


def main():
    print(BANNER)
    print("Sentinel: How can I assist you today?")

    category = None
    index = 0
    awaiting_resolution = False
    recommendation = None

    while True:
        try:
            text = input("\nYou > ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\nSentinel: Session closed.")
            break

        # Global commands remain available throughout diagnosis.
        if text == "exit":
            print("Sentinel: Session closed.")
            break

        elif text == "help":
            print("Sentinel: Describe your computer problem.")
            print("Answer diagnostic questions with yes, no, or unknown.")
            print("Example: My monitor has a black screen.")
            continue

        elif text == "legend":
            for name in RULES:
                print(f"  {name}")
            continue

        elif text == "status":
            print(f"Category: {category or 'Not selected'}")
            print(f"Diagnostic step: {index + 1 if category else 0}")
            print(f"Recommendation: {recommendation or 'None'}")
            continue

        elif text == "reset":
            category = None
            index = 0
            awaiting_resolution = False
            recommendation = None
            print("Sentinel: How can I assist you today?")
            continue

        # Identify the diagnostic category.
        if category is None:
            exact = [name for name in RULES if name.lower() == text]
            matches = exact or classify(text)

            if len(matches) == 1:
                category = matches[0]
                index = 0
                print(f"Sentinel: Investigating {category}.")
                print("Sentinel:", RULES[category]["checks"][index][0])

            elif len(matches) > 1:
                print("Sentinel: Multiple categories match.")
                print("Please select one:")
                for name in matches:
                    print(f"  {name}")

            else:
                print("Sentinel: Please describe the problem in more detail.")

            continue

        # Validate answers before applying conditional rules.
        if text in ("y", "yes"):
            answer = "yes"
        elif text in ("n", "no"):
            answer = "no"
        elif text in ("unknown", "unsure", "not sure"):
            answer = "unknown"
        else:
            print("Sentinel: Please answer yes, no, or unknown.")
            continue

        checks = RULES[category]["checks"]

        # Determine whether a recommended action resolved the problem.
        if awaiting_resolution:
            if answer == "yes":
                print("Sentinel: Problem reported resolved.")
                category = None
                index = 0
                awaiting_resolution = False
                recommendation = None
                print("Sentinel: How else can I assist you?")
                continue

            elif answer == "unknown":
                print("Sentinel: Resolution is not confirmed.")
                print("Sentinel: Did the recommendation resolve the problem?")
                continue

            else:
                awaiting_resolution = False
                index += 1

        # Apply the current diagnostic rule.
        elif answer == "yes":
            recommendation = checks[index][1]
            print("Sentinel: Possible cause identified.")
            print("Sentinel:", recommendation)
            print("Sentinel: Did the recommendation resolve the problem?")
            awaiting_resolution = True
            continue

        elif answer == "unknown":
            print("Sentinel: This condition remains unconfirmed.")
            index += 1

        else:
            index += 1

        # Continue investigating or acknowledge diagnostic limitations.
        if index < len(checks):
            print("Sentinel:", checks[index][0])
        else:
            print("Sentinel: Available diagnostic rules exhausted.")
            print("The underlying cause remains unconfirmed.")
            print("Further investigation may require a qualified technician.")
            category = None
            index = 0
            recommendation = None
            awaiting_resolution = False
            print("Sentinel: How else can I assist you?")


if __name__ == "__main__":
    main()
