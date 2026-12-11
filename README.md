# Multiagent Direction Project

Multiagent Direction Project is a research platform for studying how autonomous agents coordinate, share information, and make decisions within a command hierarchy.

The project uses a simulated search-and-rescue mission with a UAV, two ground rovers, and a command station. Each agent has different responsibilities, capabilities, and information. Communication can be delayed or interrupted, and agents must work within their available resources and assigned authority.

The research focuses on several related questions:

- How should tasks be assigned when agents have different capabilities and incomplete information?
- When is new information important enough to communicate?
- How do energy, bandwidth, and time constraints affect decisions?
- When should an agent act independently, and when should it request authorization?
- Can reinforcement learning or language models improve these decisions compared with deterministic rules?

The simulator provides a controlled environment for evaluating these questions. It supports rule-based policies, reinforcement learning, language-model policies, and predefined authority structures.

## Simulation Environment

The current environment models a search-and-rescue team with four participants.

| Agent | Responsibility |
|---|---|
| Command (C2) | Defines mission objectives, receives reports, and accepts mission completion. |
| UAV | Surveys the environment, relays information, and coordinates rover assignments. |
| Rover A | Performs ground-level observation and site inspection. |
| Rover B | Performs observation and specialized work, including debris removal. |

Agents operate using their own available information. A rover's observation is not automatically known to the UAV or C2. That information must be communicated through the simulated network.

The environment models:

- **Communication:** Radio range, transmission delays, bandwidth limits, message queues, and scheduled outages.
- **Resources:** Energy consumption for movement, sensing, communication, and physical work.
- **Local knowledge:** Observation timestamps, position updates, stale information, and agent-specific beliefs.
- **Capabilities:** Different sensing and work abilities, including tasks an agent cannot perform.
- **Authority:** Rules governing which agent may assign work, execute actions, or make particular decisions.
- **Mission conditions:** Observation requirements, task deadlines, terrain, obstacles, and changing environmental state.

Energy and communication behavior are modeled from parameters defined in each scenario. They are not measurements from physical robotic hardware.

### Simulation and verification

The simulator uses a deterministic execution model. Given the same scenario and decision sequence, it produces reproducible mission records.

Each run records agent positions, energy consumption, decisions, shutdowns, communication events, and changes to the environment.

These records can be checked independently using `src/check.py`, which verifies mission consistency, communication behavior, authority restrictions, confirmation requirements, and energy accounting.

This allows different decision policies to be compared while keeping the underlying scenario and simulation rules consistent.

## Decision Policies

The simulator supports several approaches to agent decision-making.

### Rule-based coordination

The baseline policies use predefined rules to select tasks and respond to observations. They account for capabilities, available information, and the conditions required to execute an action.

These policies provide a consistent reference for evaluating learned approaches.

### Reinforcement learning

The reinforcement-learning implementation uses Maskable Proximal Policy Optimization (PPO) through Stable-Baselines3.

The PPO policy selects which eligible rover the UAV should assign to a task, or whether the UAV should wait.

Training considers mission completion, elapsed time, energy consumption, and communication costs.

PPO does not control robot navigation or movement. Those behaviors are handled by the simulator.

### Language models

The project also supports language-model policies for selected coordination decisions, including task assignment, task responses, and observation reporting.

Experiments use a locally hosted Qwen model. Model outputs are recorded alongside the relevant decisions, allowing comparisons with deterministic policies.

The simulator continues to enforce capability and authority restrictions regardless of the policy making a recommendation.

### Hybrid coordination

Hybrid experiments combine PPO task-selection decisions with language-model recommendations.

The current implementation supports arbitration between the two approaches. Evaluating when and why the hybrid method improves decisions remains an active research question.

## Experimental Results

The project includes several experiment families examining different aspects of multi-agent coordination.

The results below are from simulated environments. Individual experiments vary in their scenarios, policies, and number of training seeds.

### PPO task assignment

In the original five-scenario evaluation, the trained PPO coordinator completed each mission 20 simulated seconds earlier than the supplied rule-based policy.

| Evaluation | Rule-based | PPO |
|---|---:|---:|
| Scenarios a, b, c | 80 / 80 / 140 s | 60 / 60 / 120 s |
| Held-out scenarios h1, h2 | 80 / 80 s | 60 / 60 s |
| Total | 460 s | 360 s |

The difference was consistent across the evaluated PPO seeds. However, PPO also consumed more modeled energy in the original comparison.

This highlights an important tradeoff: a faster task assignment is not necessarily more resource-efficient.

### Resource awareness

Battery experiments examined whether PPO could adapt its assignments when rover energy availability changed.

The battery-conditioned policies selected feasible agents in several controlled conditions. Other experiments exposed failures when the required work exceeded the available energy or when resource costs changed from those used during training.

These results suggest that providing resource information is important, but does not guarantee that a learned policy will apply it correctly in unfamiliar conditions.

### Language-model coordination

Language-model experiments evaluated task selection and information reporting.

In one recorded task-assignment scenario, an LLM selected a rover with fresher position information and completed the mission earlier than the compared PPO and rule-based assignments. This was a single scenario, not a general performance result.

Selective-reporting experiments showed a different outcome. The tested language model transmitted every observation, while a simple deterministic rule withheld some reports and reduced communication costs.

Changing the prompt to emphasize costs did not change the model's reporting decisions in that experiment.

### Delegated authority

Separate experiments examined how predefined authority grants affect mission outcomes during communication outages.

Allowing rovers to perform specific actions without additional tasking reduced completion time in the tested scenarios. However, some configurations also produced unnecessary work and additional communication failures.

These experiments evaluate predefined delegation rules. The project does not yet implement a learned policy that decides when authority should be delegated.

### Detailed terrain evaluation

The project also evaluates recorded policies against a more detailed terrain representation.

In one matched comparison, PPO and the rule-based coordinator completed the mission at the same simulated time. PPO avoided unnecessary rover movement and used less modeled energy.

This was a single transfer condition and does not establish general performance across different environments.

Additional results, checkpoint files, and supporting evidence are available in `deliverables/`.

## Getting Started

The simulation core is written in Python and runs on the CPU. PPO experiments require additional reinforcement-learning dependencies.

Python 3.10 or newer is required.

### Installation

```bash
git clone https://github.com/Grajera/multiagent-direction-project.git
cd multiagent-direction-project

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
```

### Run a simulation

```bash
python3 src/run_mission.py --scenario s2_confirm40
```

This runs the selected scenario and writes its mission records to `out/`.

To verify the latest run:

```bash
python3 -I src/check.py "$(ls -td out/*/ | head -1)"
```

The checker evaluates the recorded mission against the simulator's consistency, communication, authority, confirmation, and resource-accounting rules.

### Run the tests

```bash
python3 -m pytest tests/
```

### Evaluate PPO

The repository includes trained PPO checkpoints and tools for evaluating them without retraining.

```bash
python3 tools/rl_ppo.py --self-check

python3 tools/rl_experiment.py \
    --arms rule_based,ppo:0 \
    --seeds 0 \
    --out out/ppo_comparison
```

Training procedures, experiment configurations, and more extensive reproduction instructions are provided with the corresponding experiment packages.

## Visualization

The `isaac/` directory contains tools for visualizing recorded missions using NVIDIA Isaac Sim.

These tools reconstruct agent activity in a 3D environment and support comparisons between the rendered scene and the simulator's recorded observations.

Currently, Isaac Sim is used for playback and visual validation. It is not used for closed-loop control of the trained policies.

The primary simulation and reinforcement-learning experiments can run without Isaac Sim.

## Repository Structure

```text
src/           Simulation, agents, communication, and authority
scenarios/     Mission and experiment configurations
tests/         Automated tests
tools/         Training, evaluation, and analysis utilities
data/          Terrain and geometry assets
isaac/         3D visualization and validation
viz/           Plotting utilities
deliverables/  Experiment results and reproducibility packages
submission/    Class submission materials
docs/          Archived development records
```

Additional technical documentation:

- `DESIGN.md`: System design and experiment history
- `RUN.md`: Execution and reproduction instructions
- `SCENARIOS.md`: Scenario descriptions
- `CLAUDE.md`: Development instructions for AI-assisted coding

## Research Direction

The current experiments establish a foundation for studying task assignment, information availability, resource constraints, and hierarchical authority.

The next phase will examine decisions made by individual agents rather than focusing primarily on UAV task selection.

For example, a rover might discover new evidence while disconnected from command. It must decide whether to continue its assigned task, investigate the new information, communicate with a nearby agent, or act independently within its permitted authority.

Those choices involve competing costs. Sending information consumes bandwidth and time. Investigating consumes energy. Waiting for instructions may delay the mission. Acting independently may be faster, but only if the action is authorized and supported by sufficient information.

The broader objective is to develop and evaluate coordination methods that account for these tradeoffs using the information available to each agent.

The research remains simulation-based. Results are evaluated against declared scenarios and should not be interpreted as validated autonomous behavior on physical robots.
