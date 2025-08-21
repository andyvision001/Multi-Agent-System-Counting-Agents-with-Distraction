# Multi-Agent-System-Counting-Agents-with-Distraction
This Python project uses the SPADE framework to create a multi-agent system with two counting agents that increment and exchange a counter value. A third distracting agent sends random numbers to disrupt them. Each agent employs a finite state machine to manage behavior, transitioning between sending, receiving &amp; distracted states for interaction.

Features
- Counting Agents: Two agents take turns incrementing and exchanging a counter value, simulating a coordinated counting process.
- Distraction Mechanism: A third agent periodically sends random numbers to the counting agents, with a 50% chance of distracting them, causing them to enter a distracted state.
- Finite State Machine: Each counting agent uses an FSM with three states: SendingState, ReceivingState, and DistractedState, to manage their behavior.
- Asynchronous Communication: Utilizes SPADE's asynchronous messaging for agent interactions, with configurable delays for counting and distraction tasks.
- Randomized Distraction: The distracting agent randomly selects a target and sends a random number between 1 and 999.

Requirements
- Python 3.8+
- SPADE (pip install spade)
- asyncio for asynchronous operations
- Windows users may need to enable the WindowsSelectorEventLoopPolicy (included in the code).

Configuration
- COUNTING_AGENTS_COUNT_DELAY: Delay (in seconds) for counting agents' responses.
- DISTRACTING_AGENT_START_DELAY: Initial delay before the distracting agent starts sending messages.
- DISTRACTING_AGENT_PERIOD: Frequency (in seconds) of distraction attempts.

How It Works
- Counting Agents: One agent starts by incrementing the counter and sending it to the other. They alternate between sending and receiving states, printing the counter value when received from their partner.
- Distracting Agent: After an initial delay, it periodically sends a random number to one of the counting agents. If a counting agent receives a number from the distracting agent, it has a 50% chance of entering the distracted state, where it pauses incrementing and reports the distraction.
- State Transitions:
  > SendingState: Increments counter, sends it to the partner, and moves to ReceivingState.
  > ReceivingState: Waits for a message. If from the partner, it updates the counter and moves to SendingState. If from the distracting agent, it may move to DistractedState     (50% chance) or stay in ReceivingState.
  > DistractedState: Reports distraction, sends the current counter without incrementing, and returns to ReceivingState.
