# IT Support Agent

A Python-based IT support assistant designed to retrieve internal
IT policies, create service requests, and track existing tickets.

The project uses a fictional enterprise knowledge base and
demonstrates local AI inference, workflow automation, and
security screening.

## Features

- Knowledge retrieval across 15 IT policies
- Service request creation and tracking using SQLite
- Sensitive-data screening and incident escalation
- Microsoft Foundry Local and Phi model integration
- Streamlit web interface
- Automated unit testing and scenario evaluation

## Technologies

Python, Microsoft Foundry Local, Microsoft Phi, SQLite,
Streamlit, and GitHub.

## Getting Started

Create a virtual environment and install the dependencies.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Run the application

```bash
python agent.py --engine baseline
```

### Launch the web interface

```bash
python -m streamlit run web_ui.py
```

### Run the tests

```bash
python -m unittest discover -s tests -v
python evaluate.py --engine baseline
```

## Development Results

All 10 Python unit tests passed.

The initial evaluation passed 28 of 30 simulated scenarios
(93.3%). Improvements to password-policy retrieval and
incident detection increased the baseline result to 30 of
30 scenarios (100%).

These results measure application logic, retrieval,
and request handling. They do not represent LLM response
accuracy.

## Development Status

The core application and browser interface are functional.
Phi-4 Mini was downloaded and loaded through Foundry Local.
Full model inference and answer accuracy evaluation are
pending testing on compatible local hardware.

## Prompt Engineering

Microsoft Copilot was used to review the original system
prompt and identify improvements to policy grounding,
citation validation, sensitive-data protection, and
human escalation.

Selected recommendations were incorporated into the
agent's system instructions. Security screening and
ticket operations are enforced separately through Python.

## Limitations

All policies and service requests use synthetic information.
The security screening is a rule-based prototype rather
than a production data protection system.
