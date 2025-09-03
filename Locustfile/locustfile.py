from locust import User, between
from tasks.vehicle_lead import LeadDocumentFlow


class ExcellonUser(User):
    wait_time = between(1, 2)
    tasks = [LeadDocumentFlow]
