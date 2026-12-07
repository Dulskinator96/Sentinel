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

  specs     - Examine detected system configuration
  refresh   - Refresh read-only system inventory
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



# Read-only inventory. Each probe is optional; missing data is never a diagnosis.
import json
import platform
import subprocess

PROBE = r"""
$ErrorActionPreference = 'Stop'
function Read-Probe([scriptblock]$Query) {
    try { & $Query } catch { $null }
}
function Decode-ID($Values) {
    -join ($Values | Where-Object { $_ -ne 0 } | ForEach-Object { [char]$_ })
}
[ordered]@{
    os = Read-Probe { Get-CimInstance Win32_OperatingSystem | Select-Object Caption,Version,BuildNumber,TotalVisibleMemorySize,FreePhysicalMemory }
    computer = Read-Probe { Get-CimInstance Win32_ComputerSystem | Select-Object Manufacturer,Model,PCSystemType }
    cpu = @(Read-Probe { Get-CimInstance Win32_Processor | Select-Object Name,LoadPercentage })
    gpu = @(Read-Probe { Get-CimInstance Win32_VideoController | Select-Object Name,DriverVersion })
    displays = @(Read-Probe {
        Get-CimInstance -Namespace root/wmi -ClassName WmiMonitorID | Where-Object Active | ForEach-Object {
            [ordered]@{ id=$_.InstanceName; brand=(Decode-ID $_.ManufacturerName); model=(Decode-ID $_.UserFriendlyName) }
        }
    })
    connections = @(Read-Probe { Get-CimInstance -Namespace root/wmi -ClassName WmiMonitorConnectionParams | Where-Object Active | Select-Object InstanceName,VideoOutputTechnology })
    brightness = @(Read-Probe { Get-CimInstance -Namespace root/wmi -ClassName WmiMonitorBrightness | Where-Object Active | Select-Object InstanceName,CurrentBrightness })
    audio = @(Read-Probe { Get-CimInstance Win32_SoundDevice | Select-Object Name,Manufacturer,Status })
    disks = @(Read-Probe { Get-CimInstance Win32_LogicalDisk -Filter 'DriveType=3' | Select-Object DeviceID,Size,FreeSpace })
    network = @(Read-Probe { Get-NetAdapter | Select-Object Name,InterfaceDescription,Status })
} | ConvertTo-Json -Depth 5 -Compress
"""

def inventory():
    if platform.system() != "Windows":
        return {}, "Windows inventory unavailable on " + platform.system()
    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
             "[Console]::OutputEncoding=[Text.Encoding]::UTF8; " + PROBE],
            capture_output=True, encoding="utf-8", errors="replace", timeout=25)
        if result.returncode:
            return {}, "Windows inventory query failed."
        data = json.loads(result.stdout)
        if not isinstance(data, dict):
            return {}, "Unexpected inventory format."
        return data, "Read-only Windows inventory collected; missing fields are unknown."
    except (OSError, subprocess.TimeoutExpired, ValueError):
        return {}, "Inventory unavailable or timed out."

def rows(data, key):
    value = data.get(key)
    if isinstance(value, dict):
        return [value]
    return [v for v in value if isinstance(v, dict)] if isinstance(value, list) else []

BRANDS = {"DEL":"Dell", "ACR":"Acer", "SAM":"Samsung", "GSM":"LG",
          "AUS":"ASUS", "HWP":"HP", "HPN":"HP", "LEN":"Lenovo",
          "SNY":"Sony", "VIZ":"Vizio", "PHL":"Philips", "BNQ":"BenQ",
          "MSI":"MSI", "AOC":"AOC"}

def show_inventory(data, note):
    print("Sentinel:", note)
    for key in ("os", "computer", "cpu", "gpu", "displays", "connections",
                "brightness", "audio", "disks", "network"):
        items = rows(data, key)
        print(key + ":")
        if not items:
            print("  Unknown / unavailable")
        for item in items:
            # Do not print device instance identifiers or serial numbers.
            print("  " + "; ".join(
                str(k) + "=" + str(BRANDS.get(v, v) if k == "brand" and isinstance(v, str) else v)
                for k, v in item.items() if k not in ("id", "InstanceName") and v is not None))

def context_guidance(category, data, description):
    """Correlate the current intent with measured configuration, not guesses."""
    if category == "Display Brightness":
        displays = rows(data, "displays")
        connections = {r.get("InstanceName"): r.get("VideoOutputTechnology")
                       for r in rows(data, "connections") if r.get("InstanceName")}
        controls = {r.get("InstanceName"): r.get("CurrentBrightness")
                    for r in rows(data, "brightness") if r.get("InstanceName")}
        for d in displays:
            ident = d.get("id")
            brand = BRANDS.get(d.get("brand"), d.get("brand") or "Unknown brand")
            model = d.get("model") or "Unknown model"
            connection = connections.get(ident)
            print("Sentinel: Detected display:", brand, model,
                  "| connection:", {4:"DVI",5:"HDMI",10:"DisplayPort",11:"Embedded DisplayPort",6:"LVDS",2147483648:"Internal"}.get(connection,"Unknown"))
            if ident and ident in controls:
                print("Sentinel: Reported brightness:", controls[ident], "%.")
        if len(displays) > 1:
            print("Sentinel: Multiple displays detected. Use Settings > System > Display > Identify to locate the affected screen.")
        if controls:
            print("Sentinel: A brightness-capable display was detected. Use Settings > System > Display > Brightness if the slider is available for the affected screen.")
        if any(connections.get(d.get("id")) in (4,5,10) for d in displays):
            print("Sentinel: An external digital display was detected. Use its physical menu or TV remote if Windows has no brightness slider. HDMI alone does not establish that a display is a TV.")
        print("Sentinel: For a brand/model-specific menu, use the exact model's official manual; menu paths are not inferred from brand alone.")
    elif category == "Audio and Sound":
        for item in rows(data, "audio"):
            print("Sentinel: Detected audio controller:", item.get("Name") or "Unknown")
        print("Sentinel: Controllers do not establish the active playback endpoint. Open Settings > System > Sound and examine Output. Select the intended speakers, headphones or HDMI display; use Volume or Volume mixer for the affected app.")
    elif category == "System Performance":
        for cpu in rows(data, "cpu"):
            load = cpu.get("LoadPercentage")
            if isinstance(load, (int,float)):
                print("Sentinel: CPU snapshot:", cpu.get("Name"), load, "%.")
                if load >= 85:
                    print("Sentinel: High CPU snapshot; inspect Task Manager > Processes sorted by CPU. A single sample does not prove sustained load.")
        for os in rows(data, "os"):
            total, free = os.get("TotalVisibleMemorySize"), os.get("FreePhysicalMemory")
            if isinstance(total,(int,float)) and total > 0 and isinstance(free,(int,float)):
                used = 100*(1-free/total)
                print(f"Sentinel: Physical memory snapshot: {used:.1f}% used.")
                if used >= 85:
                    print("Sentinel: High memory usage; inspect Task Manager > Processes sorted by Memory.")
    if category in ("System Performance", "Storage"):
        for disk in rows(data, "disks"):
            size, free = disk.get("Size"), disk.get("FreeSpace")
            if isinstance(size,(int,float)) and size > 0 and isinstance(free,(int,float)):
                pct = 100*free/size
                print(f"Sentinel: {disk.get('DeviceID')} free space: {pct:.1f}% ({free/1073741824:.1f} GiB).")
                if pct < 10:
                    print("Sentinel: Low free space; review Settings > System > Storage. Do not delete unfamiliar system files.")
    elif category == "Network Connectivity":
        for adapter in rows(data, "network"):
            print("Sentinel: Adapter:", adapter.get("Name"), "|", adapter.get("Status"))
        print("Sentinel: Adapter status alone does not prove internet connectivity.")
    elif category == "Display and Graphics":
        for gpu in rows(data, "gpu"):
            print("Sentinel: Graphics adapter:", gpu.get("Name"), "| driver:", gpu.get("DriverVersion"))
    elif category == "Hardware and Temperature":
        print("Sentinel: Reliable CPU/GPU temperatures are not available through this inventory. Do not infer overheating from CPU utilization.")



def performance_samples():
    """Collect three independent Windows counter snapshots, two seconds apart."""
    if platform.system() != "Windows":
        return {}, "Performance counters require Windows."
    script = r"""
$ErrorActionPreference='Stop'
$samples = @(for ($i=0; $i -lt 3; $i++) {
    $cpu = Get-CimInstance Win32_PerfFormattedData_PerfOS_Processor -Filter "Name='_Total'"
    $mem = Get-CimInstance Win32_OperatingSystem
    $disks = @(Get-CimInstance Win32_PerfFormattedData_PerfDisk_PhysicalDisk | Where-Object Name -ne '_Total' | Select-Object Name,PercentIdleTime,AvgDiskQueueLength)
    [ordered]@{cpu=$cpu.PercentProcessorTime; memory=(100*(1-$mem.FreePhysicalMemory/$mem.TotalVisibleMemorySize)); disks=$disks}
    if ($i -lt 2) { Start-Sleep -Seconds 2 }
})
$media = @(Get-PhysicalDisk -ErrorAction SilentlyContinue | Select-Object FriendlyName,MediaType,DeviceId)
$system = Get-CimInstance Win32_OperatingSystem | Select-Object SystemDrive
$mapping = @(Get-Partition -ErrorAction SilentlyContinue | Where-Object DriveLetter | Select-Object DiskNumber,DriveLetter)
$processes = @(Get-CimInstance Win32_PerfFormattedData_PerfProc_Process | Where-Object {$_.Name -notin @('_Total','Idle')} | Sort-Object PercentProcessorTime -Descending | Select-Object -First 5 Name,PercentProcessorTime,WorkingSetPrivate)
[ordered]@{samples=$samples; media=$media; system=$system; mapping=$mapping; processes=$processes} | ConvertTo-Json -Depth 6 -Compress
"""
    try:
        p = subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-Command",
                            "[Console]::OutputEncoding=[Text.Encoding]::UTF8; "+script],
                           capture_output=True,encoding="utf-8",errors="replace",timeout=35)
        if p.returncode:
            return {}, "Performance counter query failed."
        result = json.loads(p.stdout)
        return (result, "Three short-window samples collected.") if isinstance(result,dict) else ({}, "Invalid counter data.")
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return {}, "Performance counters unavailable."

def evaluate_performance(data):
    """Return evidence-based findings and only questions not resolved by evidence."""
    samples = rows(data, "samples")
    findings, questions = [], []
    def evaluate(label, values, threshold, question, action):
        if len(values) != 3 or any(not isinstance(v,(int,float)) or not 0 <= v <= 100 for v in values):
            findings.append(label + ": insufficient measurements.")
            questions.append((question, action))
        elif all(v >= threshold for v in values):
            findings.append(f"{label}: {values}; repeatedly high. {action}")
        else:
            findings.append(f"{label}: {values}; threshold not sustained in this short window. Intermittent pressure remains possible.")
    evaluate("CPU (%)",[x.get("cpu") for x in samples],85,
             "Is CPU utilization unusually high in Task Manager?",
             "Inspect Task Manager > Processes sorted by CPU.")
    evaluate("Memory (%)",[x.get("memory") for x in samples],85,
             "Is memory utilization unusually high?",
             "Inspect Task Manager > Processes sorted by Memory; save work before closing unnecessary apps.")
    names = sorted({d.get("Name") for x in samples for d in rows(x,"disks") if isinstance(d.get("Name"),str)})
    if not names:
        questions.append(("Is disk utilization consistently near 100 percent?","Inspect Task Manager > Performance > Disk and Processes sorted by Disk."))
    for name in names:
        values = []
        for sample in samples:
            matches = [d for d in rows(sample,"disks") if d.get("Name")==name]
            idle = matches[0].get("PercentIdleTime") if matches else None
            values.append(round(100-idle,1) if isinstance(idle,(int,float)) and 0<=idle<=100 else None)
        evaluate("Disk "+name+" active time (%)",values,90,
                 "Is disk "+name+" consistently busy?",
                 "Inspect disk response time and processes sorted by Disk in Task Manager.")
    system = rows(data,"system")
    drive = system[0].get("SystemDrive") if system else None
    if drive:
        findings.append("Windows system drive: "+str(drive))
    for disk in rows(data,"media"):
        findings.append("Physical disk: "+str(disk.get("FriendlyName"))+"; media: "+str(disk.get("MediaType")))
    for part in rows(data,"mapping"):
        findings.append("Partition mapping: disk "+str(part.get("DiskNumber"))+" -> "+str(part.get("DriveLetter"))+":")
    # PhysicalDisk DeviceId is not assumed equivalent to Get-Disk Number.
    for proc in rows(data,"processes"):
        findings.append("Process counter: "+str(proc.get("Name"))+"; CPU counter="+str(proc.get("PercentProcessorTime"))+" (may exceed 100 on multicore systems).")
    return findings, questions


def normalize_keywords(text):
    """Correct only unambiguous, close matches to supported symptom words."""
    from difflib import SequenceMatcher
    vocabulary = {word for rule in RULES.values() for word in rule["keywords"]
                  if word.isalpha() and len(word) >= 5}
    def correct(match):
        token = match.group()
        if token in vocabulary or len(token) < 5:
            return token
        scores = sorted(((SequenceMatcher(None, token, word).ratio(), word)
                         for word in vocabulary if abs(len(token)-len(word)) <= 2
                         and token[0] == word[0]), reverse=True)
        if scores and scores[0][0] >= 0.84 and (len(scores) == 1 or
                scores[0][0] - scores[1][0] >= 0.04):
            return scores[0][1]
        return token
    return re.sub(r"\b[a-z]+\b", correct, text.lower())


def classify(text):
    """Identify matching categories without silently resolving ambiguity."""
    text = normalize_keywords(text)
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
    text = normalize_keywords(text)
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
    data, note = inventory()
    print("Sentinel:", note)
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

        elif text in ("specs", "refresh"):
            if text == "refresh":
                data, note = inventory()
            show_inventory(data, note)
            continue

        elif text == "help":
            print("Sentinel: Describe your computer problem.")
            print("Answer diagnostic questions with yes, no, or unknown.")
            print("Example: My monitor has a black screen.")
            print("Use specs to examine hardware, refresh to update readings, next for queued concerns, reset to start over, or exit to close.")
            continue

        elif text == "legend":
            for name in RULES:
                print(f"  {name}")
            continue

        elif text == "status":
            print(f"Category: {category or 'Not selected'}")
            print(f"Diagnostic step: {index + 1 if category else 0}")
            print("Pending concerns: " + (", ".join(pending) or "None"))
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
                context_guidance(category, data, original)
                if category == "System Performance":
                    print("Sentinel: Sampling CPU, memory and disk activity; please wait.")
                    measured, message = performance_samples()
                    print("Sentinel:", message)
                    findings, checks = evaluate_performance(measured)
                    for finding in findings:
                        print("Sentinel:", finding)
                    if not checks:
                        print("Sentinel: No additional utilization questions are necessary for this sample window.")
                        print("Sentinel: If slowness persists, reproduce it and repeat the investigation. Check startup apps and disk response time; no root cause is confirmed by these readings alone.")
                        recommendation = "Review the measured findings and repeat under the affected workload."
                        awaiting_resolution = True
                        print("Sentinel: Did the guidance resolve the problem?")
                        continue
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
        if text in ("how do i check", "how can i tell", "how do i check?") and category == "System Performance" and not awaiting_resolution:
            print("Sentinel: Press Ctrl+Shift+Esc, open Processes, and examine the CPU, Memory or Disk column relevant to the current question.")
            print("Sentinel:", checks[index][0])
            continue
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
