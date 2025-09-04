from locust import User, between
from tasks.Vehicle_lead1 import VehicleLeadFlow


class ExcellonUser(User):
    wait_time = between(1, 2)
    tasks = [VehicleLeadFlow]
