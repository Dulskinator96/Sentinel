# Sentinel: Computer Diagnostic Assistant

**Student:** Daniel Dulsky  
**Course:** Artificial Intelligence  
**Assignment:** 2.3: Building a Rule-Based AI System with Python

## Part 1: AI-Assisted Brainstorming

### Idea 1: Technical Knowledge Assistant (Prism)

**Suggestion:** Build an interactive assistant that helps users navigate technical subjects such as software development, database systems, networking, computer hardware, graphics and artificial intelligence. A user could describe a technical question in ordinary language and receive guidance about the relevant subject and where to begin investigating it.

**How the rules would work:** Associate each knowledge domain with a predefined collection of keywords and phrases. IF the user's input contains terms such as SQL, database or query, THEN classify the request under database systems and provide relevant guidance. IF multiple domains match, THEN request clarification. IF no recognized terms appear, THEN ask the user to describe the request in more detail.

### Idea 2: Interactive Computer Diagnostic Assistant (Sentinel)

**Suggestion:** Develop an interactive troubleshooting assistant that guides users through common computer problems, including display failures, poor performance, network connectivity, overheating, application errors and storage issues. Rather than immediately recommending a solution, the assistant would ask targeted questions and use the answers to narrow down possible causes.

**How the rules would work:** IF a user reports a black screen, THEN begin a display investigation and ask whether the display cable is loose or disconnected. IF the user confirms that condition, THEN recommend reconnecting the cable. IF the condition is denied or the recommendation does not resolve the issue, THEN investigate another possible cause, such as an incorrect monitor input. The assistant would maintain the current diagnostic session and acknowledge when its available rules cannot establish a cause.

### Idea 3: Computer Hardware Recommendation Assistant (Vanguard)

**Suggestion:** Create an assistant that helps users choose computer components or upgrades based on their budget, intended workload and existing hardware. It could guide someone who wants to improve gaming performance, run development software or perform everyday computing without purchasing unnecessary or incompatible components.

**How the rules would work:** IF the intended workload is gaming and graphics performance is the primary limitation, THEN prioritize a graphics card upgrade within the stated budget. IF the workload involves memory-intensive applications and available memory is insufficient, THEN prioritize a compatible memory upgrade. IF a proposed component exceeds the budget or conflicts with known system specifications, THEN exclude it or request additional compatibility information before making a recommendation. These decisions would rely on predefined conditions rather than machine learning.

### Selected Idea

I selected Sentinel because it demonstrates conditional reasoning beyond basic keyword classification. Its interactive diagnostic process evaluates multiple conditions, eliminates unsupported potential causes and continues investigating when an initial recommendation does not resolve the problem.

## Part 2: Rules and Logic

### Diagnostic Rules

| Category | IF condition | THEN action |
|---|---|---|
| Display and Graphics | Display cable is disconnected | Reconnect the cable securely. |
| Display and Graphics | Incorrect monitor input | Select the correct input. |
| Display and Graphics | Monitor fails to power on | Check its power connection. |
| System Performance | High CPU utilization | Identify unnecessary CPU-intensive applications. |
| System Performance | High memory utilization | Close unnecessary applications. |
| System Performance | High disk utilization | Identify processes responsible for disk activity. |
| Network Connectivity | Other devices cannot connect | Check the shared router and internet service. |
| Network Connectivity | Device disconnected from network | Reconnect to the correct network. |
| Network Connectivity | Airplane mode enabled | Disable airplane mode and reconnect. |
| Hardware and Temperature | Obstructed ventilation | Clear external ventilation obstructions. |
| Hardware and Temperature | Cooling fan malfunction | Power down and arrange a cooling inspection. |
| Hardware and Temperature | Unexpected shutdown under load | Stop demanding workloads and investigate cooling and power. |
| Software and Applications | Problem began after update | Investigate update compatibility. |
| Software and Applications | Problem limited to one application | Save available work and restart the application. |
| Software and Applications | Application reports an error | Record the error and consult official documentation. |
| Storage | Drive nearly full | Review storage usage and remove unnecessary files. |
| Storage | External drive missing | Check its external connection. |
| Storage | Drive reports errors | Back up accessible important files and investigate drive health. |
| Display Brightness | Screen too bright | Lower brightness using Windows or monitor controls. |
| Display Brightness | Screen too dim | Increase brightness using available controls. |
| Display Brightness | Brightness changes unexpectedly | Examine adaptive brightness settings if available. |
| Audio and Sound | Sound too loud | Lower output volume. |
| Audio and Sound | Sound too quiet or absent | Examine mute, volume and output selection. |
| Audio and Sound | Wrong output device | Select the intended output in Sound settings. |

### Configuration and Evidence Rules

- IF a symptom word has an unambiguous close spelling match (similarity at least 0.84 and lead at least 0.04), THEN normalize it before classification.
- IF Windows inventory is available, THEN use detected display, graphics, audio, network and storage information to contextualize guidance; otherwise report missing information.
- IF an external digital display is detected and Windows has no brightness slider, THEN recommend the display controls or TV remote where applicable. HDMI does not prove the device is a television.
- IF drive free space is below 10%, THEN flag low capacity and recommend reviewing storage usage.
- IF three CPU or memory samples are each at least 85%, or three disk activity samples are each at least 90%, THEN flag repeated pressure and recommend relevant Task Manager investigation.
- IF measurements are available but thresholds are not sustained, THEN report the short-window finding without redundant utilization questions. IF measurements are insufficient, THEN ask targeted questions.
- These thresholds are diagnostic heuristics, not proof of a fault. The program does not change system settings.

### General Reasoning Rules

- IF one category matches, THEN begin its investigation.
- IF multiple categories match, THEN queue the concerns and request category selection or the next command.
- IF no category matches, THEN request additional information.
- IF a condition is confirmed, THEN recommend its corresponding action.
- IF a condition is denied, THEN investigate the next condition.
- IF a condition is unknown, THEN acknowledge uncertainty and continue.
- IF a recommendation succeeds, THEN conclude the diagnosis.
- IF a recommendation fails, THEN investigate another potential cause.
- IF resolution is unknown, THEN request confirmation.
- IF rules are exhausted, THEN acknowledge diagnostic limitations.
- IF an answer is invalid, THEN request a supported response.

## Part 3: Python Implementation

Sentinel uses Python input(), `if`, `elif`, and `else` statements, dictionaries,
regular expressions, functions and session variables to implement
interactive diagnostic reasoning. Comments and docstrings explain
the implementation.

### Installation and operation

Use Python 3.11 or later (recommended). Full hardware examination requires Windows 10/11, Windows PowerShell and available CIM/WMI and performance counter providers. Other operating systems retain the interactive rules but lack Windows telemetry.

```powershell
 git clone https://github.com/Dulskinator96/Sentinel.git
 cd Sentinel
 python -m pip install -r requirements.txt
 python sentinel.py
```

No external Python dependencies are required. System examination is read-only. Startup inventory and performance sampling may take several seconds.

| Command | Function |
|---|---|
| specs | Show detected system configuration |
| refresh | Refresh inventory |
| next | Begin the next queued concern |
| help | Operating instructions |
| legend | Supported diagnostic categories |
| status | Current diagnostic session |
| reset | Begin a new session |
| exit | Close Sentinel |

Answer diagnostic questions with yes, no or unknown.

### Execution Results

The following three cases are historical regression evidence from the earlier six-category implementation, executed on Windows with Python 3.11.15, December 6, 2026. They are not claimed as executions of the final eight-category revision.

#### Case 1: Display and Graphics

Inputs: My monitor has a black screen; yes; yes; exit.

Expected: Investigate cable connectivity and conclude upon reported resolution.

Actual output:

    Sentinel: Investigating Display and Graphics.
    Sentinel: Is the display cable loose or disconnected?
    Sentinel: Possible cause identified.
    Sentinel: Reconnect the display cable securely.
    Sentinel: Did the recommendation resolve the problem?
    Sentinel: Problem reported resolved.
    Sentinel: How else can I assist you?
    Sentinel: Session closed.

Exit code: 0.

#### Case 2: Network Connectivity

Inputs: I cannot connect to the internet; no; yes; yes; exit.

Expected: Eliminate the shared network condition and investigate the individual device.

Actual output:

    Sentinel: Investigating Network Connectivity.
    Sentinel: Are other devices also unable to connect?
    Sentinel: Is this device disconnected from its network?
    Sentinel: Possible cause identified.
    Sentinel: Reconnect the device to the correct network.
    Sentinel: Did the recommendation resolve the problem?
    Sentinel: Problem reported resolved.
    Sentinel: How else can I assist you?
    Sentinel: Session closed.

Exit code: 0.

#### Case 3: System Performance

Inputs: My computer is running slowly; yes; no; yes; yes; exit.

Expected: Continue investigating memory utilization after an unsuccessful CPU recommendation.

Actual output:

    Sentinel: Investigating System Performance.
    Sentinel: Is CPU utilization unusually high in Task Manager?
    Sentinel: Possible cause identified.
    Sentinel: Identify unnecessary CPU-intensive applications.
    Sentinel: Did the recommendation resolve the problem?
    Sentinel: Is memory utilization unusually high?
    Sentinel: Possible cause identified.
    Sentinel: Close unnecessary applications to reduce memory usage.
    Sentinel: Did the recommendation resolve the problem?
    Sentinel: Problem reported resolved.
    Sentinel: How else can I assist you?
    Sentinel: Session closed.

Exit code: 0.

These scripted inputs were supplied to the actual Python program.
The results demonstrate program behavior, not confirmed physical
computer repairs or exhaustive diagnostic coverage.

### Final revision validation

The user reported that the spelling-correction revision worked after testing the misspelled brightness request. A complete final-revision transcript and three independently documented final-revision cases remain to be captured. Suggested reproducible inputs: `brighness too high`, `My internet is not working`, and `My computer is running slowly`. Actual hardware readings vary by machine; reported resolution is not proof of a physical repair.

## Part 4: Reflection

Sentinel demonstrates how a rule-based artificial intelligence
system can use predefined knowledge to assist users with computer
troubleshooting. The system identifies a diagnostic category from
the user's description and evaluates conditions through follow-up
questions. Each response influences the next action. The final implementation also examines Windows hardware and samples performance counters, applying fixed thresholds before asking questions. Instead of
immediately assuming a cause, Sentinel investigates potential
conditions and recommends corrective actions when the user confirms
a relevant symptom. If the recommendation is unsuccessful, the
system continues investigating other possible causes.

One challenge during development was distinguishing keyword
classification from meaningful conditional reasoning. An initial
idea, Prism, focused primarily on categorizing technical requests.
Through collaboration with AI, I selected Sentinel because it
provided an opportunity to develop a more interactive reasoning
process. Misspelled symptom words exposed a usability limitation, so controlled spelling normalization was added. Another challenge involved preserving the intended
functionality while refining the implementation. AI-generated
recommendations needed examination to ensure they remained aligned
with the assignment rather than introducing unnecessary complexity.

Validation was another important consideration. Instead of relying
on AI-generated claims that the program worked, I executed the
Python implementation on my Windows workstation. The results
demonstrated direct conditional reasoning, elimination of an
unsupported condition and continued investigation following an
unsuccessful recommendation. These executions provided evidence
of actual program behavior while also establishing the limitations
of the validation.

Unlike modern machine learning systems, Sentinel does not learn
patterns from training data or automatically improve its knowledge.
Its behavior depends on explicitly programmed rules. This makes
its decisions predictable and relatively easy to examine, but
limits its ability to address unfamiliar symptoms or complex
relationships outside its predefined knowledge. Machine learning
could improve symptom recognition and identify patterns across
larger diagnostic datasets, although its decisions might be more
difficult to explain.

This assignment demonstrated that effective artificial intelligence
does not necessarily require machine learning. Carefully structured
rules, conditional reasoning and session management can produce
useful, explainable behavior while maintaining low computational
requirements and avoiding external dependencies.
