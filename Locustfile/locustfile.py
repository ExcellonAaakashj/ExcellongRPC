from locust import User, between, SequentialTaskSet, task
from tasks.Vehicle_lead import VehicleLead_Flow
from tasks.Prospect import Prospect_flow
from tasks.Quote import Quote_flow


class All_flows(SequentialTaskSet):
    @task
    def vehicle_lead_flow(self):
        flow = VehicleLead_Flow(self.user)
        flow.run()
    @task
    def quote_flow(self):
        flow = Quote_flow(self.user)
        flow.run()
    @task
    def prospect_flow(self):
        flow = Prospect_flow(self.user)
        flow.run()


class ExcellonUser(User):
    wait_time = between(1, 2)
    tasks = [All_flows]
