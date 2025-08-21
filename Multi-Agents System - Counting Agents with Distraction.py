import time
import datetime
import asyncio
import random
from spade.agent import Agent
from spade.behaviour import PeriodicBehaviour, FSMBehaviour, State
from spade.template import Template
from spade.message import Message

#UNCOMMENT THIS LINE IF YOU CANNOT RUN THE PROGRAM (WINDOWS, PYTHON 3.8+)
asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

COUNTING_AGENTS_COUNT_DELAY = 3
DISTRACTING_AGENT_START_DELAY = 12
DISTRACTING_AGENT_PERIOD = 10

COUNTING_AGENT_ONE_LOGIN = "andyvision_agent@jabber.sytes24.pl/1"
COUNTING_AGENT_ONE_PASSWORD = "2580"

COUNTING_AGENT_TWO_LOGIN = "andyvision_agent@jabber.sytes24.pl/2"
COUNTING_AGENT_TWO_PASSWORD = "2580"

DISTRACTING_AGENT_LOGIN = "andyvision_agent@jabber.sytes24.pl/3"
DISTRACTING_AGENT_PASSWORD = "2580"

SENDING_STATE = "sending_state"
RECEIVING_STATE = "receiving_state"
DISTRACTED_STATE = "distracted_state"

def print_by_agent(agent, string):
    print(f"[{agent.jid}]: {string}")

class CountingStateMachineBehaviour(FSMBehaviour):       
    async def on_end(self):
        await self.agent.stop()
        
#This state simply waits for some time (specified in agent), then increments 
# the counter and sends it to other agent (specified in agent)
class SendingState(State):
    async def run(self):
        await asyncio.sleep(self.agent.response_delay)
        self.agent.counter = self.agent.counter + 1
        msg = Message(to = self.agent.other_agent_name)   
        msg.body = str(self.agent.counter)
        while await self.receive(timeout = 0) is not None:
            pass
        await self.send(msg)
        self.set_next_state(RECEIVING_STATE)
        
#This state waits for getting a counter, if it is not from other agent (specified in agent)
# it has a 50/50 chance to get distracted 
class ReceivingState(State):
    async def run(self):
        msg = await self.receive(timeout = 1000000)
        #If we got a number from our partner - we are good
        if str(msg.sender) == self.agent.other_agent_name:
            self.agent.counter = int(msg.body)
            print_by_agent(self.agent, f"{self.agent.counter}")
            self.set_next_state(SENDING_STATE)
            #If it is from someone else - 50% chance to get distracted
        elif bool(random.getrandbits(1)):
            self.agent.counter = int(msg.body)
            print_by_agent(self.agent, f"{self.agent.counter}")
            self.set_next_state(DISTRACTED_STATE)
            #But we also have 50% chance that we didn't get distracted
        else:
            self.set_next_state(RECEIVING_STATE)
 
#Idk what it was supposed to do so it does the same as sending but without incrementing   
# plus it says about being distracted       
class DistractedState(State):
    async def run(self):
        print_by_agent(self.agent, "Damn, I got distracted")
        await asyncio.sleep(self.agent.response_delay)
        msg = Message(to = self.agent.other_agent_name)   
        msg.body = str(self.agent.counter)
        while await self.receive(timeout = 0) is not None:
            pass
        await self.send(msg)
        self.set_next_state(RECEIVING_STATE)
        

#Agent that is counting
class CountingAgent(Agent):
    def __init__(self, login, password, other_agent_name, start_counting = False, response_delay = 5):
        super().__init__(login, password)
        self.other_agent_name = other_agent_name
        self.start_counting = start_counting
        self.response_delay = response_delay
        self.counter = 0
        
    async def setup(self):
        fsm = CountingStateMachineBehaviour()
        
        fsm.add_state(name = SENDING_STATE, state = SendingState(), initial = self.start_counting)
        fsm.add_state(name = RECEIVING_STATE, state = ReceivingState(), initial = not self.start_counting)
        fsm.add_state(name = DISTRACTED_STATE, state = DistractedState())
        
        fsm.add_transition(source = SENDING_STATE, dest = RECEIVING_STATE)
        fsm.add_transition(source = RECEIVING_STATE, dest = SENDING_STATE)
        fsm.add_transition(source = RECEIVING_STATE, dest = DISTRACTED_STATE)
        fsm.add_transition(source = DISTRACTED_STATE, dest = RECEIVING_STATE)
        fsm.add_transition(source = RECEIVING_STATE, dest = RECEIVING_STATE)
        
        self.add_behaviour(fsm)
        
#Distracting agent
class DistractingAgent(Agent):
    def __init__(self, login, password, delay, period, agents_to_distract):
        super().__init__(login, password)
        self.delay = delay
        self.period = period
        self.agents_to_distract = agents_to_distract
        
    class DistractingTask(PeriodicBehaviour):
         async def run(self):
             agent_to_distract = random.choice(self.agent.agents_to_distract)
             random_number = random.randint(1, 999)
             print_by_agent(self.agent, f"Trying to distract {agent_to_distract} by sending {random_number}")
             msg = Message(to = agent_to_distract)   
             msg.body = str(random_number)
             await self.send(msg)
             
    async def setup(self):
        self.periodicTask = self.DistractingTask(self.period, datetime.datetime.now() + datetime.timedelta(seconds = self.delay))
        self.add_behaviour(self.periodicTask)
        
if __name__ == '__main__':
    counting_agent_one = CountingAgent(COUNTING_AGENT_ONE_LOGIN, COUNTING_AGENT_ONE_PASSWORD, COUNTING_AGENT_TWO_LOGIN, False, COUNTING_AGENTS_COUNT_DELAY)
    future = counting_agent_one.start()
    future.result()
    
    counting_agent_two = CountingAgent(COUNTING_AGENT_TWO_LOGIN, COUNTING_AGENT_TWO_PASSWORD, COUNTING_AGENT_ONE_LOGIN, True, COUNTING_AGENTS_COUNT_DELAY)
    future = counting_agent_two.start()
    future.result()
    
    distracting_agent = DistractingAgent(DISTRACTING_AGENT_LOGIN, DISTRACTING_AGENT_PASSWORD, DISTRACTING_AGENT_START_DELAY, DISTRACTING_AGENT_PERIOD, [COUNTING_AGENT_ONE_LOGIN, COUNTING_AGENT_TWO_LOGIN])
    future = distracting_agent.start()
    future.result()
    
    while counting_agent_one.is_alive() or counting_agent_two.is_alive() or distracting_agent.is_alive():
        try:
            time.sleep(1)
        except KeyboardInterrupt:
            counting_agent_one.stop()
            counting_agent_two.stop()
            distracting_agent.stop()
            break
        
    print("Agents finished")