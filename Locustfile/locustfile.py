from locust import User, between
from tasks.Vehicle_lead1 import VehicleLeadFlow
from tasks.Prospect import Prospect_flow

class ExcellonUser(User):
    wait_time = between(1, 2)
    tasks = [Prospect_flow]
