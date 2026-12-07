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
  Display Brightness
  Audio and Sound

----------------------------------------------------------------

  help      - Operating instructions
  legend    - Supported diagnostic categories
  status    - Current diagnostic session
  next      - Begin the next queued concern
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
    },
    "Display Brightness": {
        "keywords": ("brightness", "bright", "dim", "dark", "contrast", "backlight", "glare", "dazzling", "brighter", "dimmer"),
        "checks": [
            ("Is the screen too bright?", "Lower brightness in Windows Settings > System > Display, or use the monitor controls."),
            ("Is the screen too dim?", "Increase brightness in Display settings or on the monitor."),
            ("Does brightness change unexpectedly?", "Check adaptive brightness settings if available.")
        ]
    },
    "Audio and Sound": {
        "keywords": ("audio", "sound", "volume", "loud", "quiet", "mute", "speaker", "headphone", "silent", "deafening", "quieter", "louder", "earbuds"),
        "checks": [
            ("Is the sound too loud?", "Lower the volume using the taskbar speaker control or volume keys."),
            ("Is the sound too quiet or absent?", "Check mute, volume and the selected output device in Windows Sound settings."),
            ("Is sound coming from the wrong device?", "Select the intended output device in Windows Sound settings.")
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

    # A monitor mentioned in a brightness request is not itself a display fault.
    if "Display Brightness" in matches and not re.search(
            r"\b(black screen|no display|flicker\w*|graphics)\b", text):
        if "Display and Graphics" in matches:
            matches.remove("Display and Graphics")
    return matches


def preferred_check(category, text):
    """Start with the condition most directly described by the user."""
    patterns = {
        "Display Brightness": (r"\b(too dim|too dark|brighter|increase brightness|raise brightness)\b",),
        "Audio and Sound": (r"\b(too quiet|silent|no sound|no audio|muted|louder|quieter than usual|cannot hear|can't hear)\b",),
    }
    return 1 if any(re.search(pattern, text) for pattern in patterns.get(category, ())) else 0


def interpret_answer(text):
    """Map common conversational replies without treating uncertainty as fact."""
    text = re.sub(r"[.!?,]+$", "", text.strip().lower().replace("’", "'"))
    text = " ".join(text.split())
    if text in {"yes", "y", "yeah", "yep", "correct", "it is", "it does", "that's right", "that worked", "fixed", "yes it is", "yes it does", "yes, it worked"}:
        return "yes"
    if text in {"no", "n", "nope", "not really", "it isn't", "it is not", "it doesn't", "not at all", "still slow", "still not working", "didn't work", "no it isn't", "no, it didn't"}:
        return "no"
    if text in {"unknown", "unsure", "not sure", "i don't know", "i do not know", "i don't think so", "i do not think so", "probably not", "maybe", "i think so", "not checked", "i haven't checked", "no idea", "how do i check", "how can i tell"}:
        return "unknown"
    return None


def main():
    print(BANNER)
    print("Sentinel: How can I assist you today?")

    category = None
    index = 0
    awaiting_resolution = False
    recommendation = None
    pending = []
    descriptions = {}
    checks = []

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
            print("Use next for queued concerns, reset to start over, or exit to close.")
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
            pending.clear()
            descriptions.clear()
            category = None
            index = 0
            awaiting_resolution = False
            recommendation = None
            print("Sentinel: How can I assist you today?")
            continue

        # Identify the diagnostic category.
        if category is None:
            if pending and text == "next":
                text = pending.pop(0).lower()
            if text == "next":
                print("Sentinel: No remaining concerns.")
                continue
            exact = [name for name in RULES if name.lower() == text]
            matches = exact or classify(text)

            if len(matches) == 1:
                category = matches[0]
                if category in pending:
                    pending.remove(category)
                index = 0
                recommendation = None
                awaiting_resolution = False
                original = descriptions.pop(category, text)
                checks = list(RULES[category]["checks"])
                preferred = preferred_check(category, original)
                checks.insert(0, checks.pop(preferred))
                print(f"Sentinel: Investigating {category}.")
                print("Sentinel:", checks[index][0])

            elif len(matches) > 1:
                pending = list(dict.fromkeys(pending + matches))
                descriptions.update({name: text for name in matches})
                print("Sentinel: Multiple categories match.")
                print("Please select one by name, or type next to investigate in order:")
                for name in matches:
                    print(f"  {name}")

            else:
                print("Sentinel: No supported symptom recognized. Try brightness, sound, black screen, slow computer, internet, overheating, application crash or storage. Type legend for categories or help for instructions.")

            continue

        # Validate answers before applying conditional rules.
        answer = interpret_answer(text)
        if answer is None:
            print("Sentinel: Please answer yes, no, or unknown. If you have not checked, say unknown.")
            continue
        if answer == "unknown" and category == "System Performance" and not awaiting_resolution:
            print("Sentinel: To check, press Ctrl+Shift+Esc in Windows and examine CPU, Memory and Disk in Task Manager.")


        # Determine whether a recommended action resolved the problem.
        if awaiting_resolution:
            if answer == "yes":
                print("Sentinel: Problem reported resolved.")
                category = None
                index = 0
                awaiting_resolution = False
                recommendation = None
                print("Sentinel: How else can I assist you?")
                if pending:
                    print("Sentinel: Remaining concerns: " + ", ".join(pending) + ". Type next to continue.")
                continue

            elif answer == "unknown":
                print("Sentinel: Resolution is not confirmed.")
                print("Sentinel: Did the recommendation resolve the problem?")
                continue

            else:
                awaiting_resolution = False
                recommendation = None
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
            if category == "System Performance":
                print("Sentinel: Check startup apps in Task Manager, available storage in Settings > System > Storage, and pending Windows updates. Save your work before restarting. If slowness persists, seek further diagnosis.")
            else:
                print("Further investigation may require a qualified technician.")
            category = None
            index = 0
            recommendation = None
            awaiting_resolution = False
            print("Sentinel: How else can I assist you?")
            if pending:
                print("Sentinel: Remaining concerns: " + ", ".join(pending) + ". Type next to continue.")


if __name__ == "__main__":
    main()
